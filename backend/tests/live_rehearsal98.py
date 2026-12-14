"""TEST-ONLY Phase 98 T / S (Q-52, Q-53, Q-54, JRN-490, JRN-491): a TEST live-day rehearsal on 4 real workers and one disposable NEET DB.
1,000 TEST students sign up; 900 start, save and submit while the owner's dashboard is polled every 10 s; mid-way "Naye start roko" goes On:
100 new starts get the calm 429 and the 900 open attempts keep saving and submitting (0 answers lost); Off again, the 100 start and finish.
Checks: the dashboard's counts against this tool's own (≤ 5 %), the dashboard's share of the workers' CPU (≤ 1 %), students in a test now.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/live_rehearsal98.py"""
import asyncio, json, os, subprocess, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_ld98' + uuid.uuid4().hex[:6])
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import httpx  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from capacity_iso91 import proc_cpu_ms  # noqa: E402
from live_day_iso98 import day_paper, qs, item, ist_day  # noqa: E402
from tejas import structure, live_counters as LC  # noqa: E402

N, B = int(os.environ.get('LD_N', '1000')), int(os.environ.get('LD_B', '100'))
PORTS = [8940 + i for i in range(4)]
BH = {'X-NL-Batch': '1'}
REPORT, COUNT = {}, {'starts': 0, 'saves': 0, 'submits': 0, 'paused_starts': 0, 'other': 0}


def url(i, p):
    return f'http://127.0.0.1:{PORTS[i % 4]}{p}'


def data(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); await LC.ensure()
    t = time.time()
    w = {'opens_at': t - 3600, 'last_start_at': t + 4 * 3600, 'closes_at': t + 7 * 3600, 'archive_at': t + 8 * 3600}
    sid = await day_paper(ist_day(t), w, 'REH')
    questions = qs('REH')
    own, _ = await mkstaff('owner', 'own98r')
    ojar = {'Cookie': '; '.join(f'{k}={v}' for k, v in own.cookies.items())}
    sem = asyncio.Semaphore(50)
    limits = httpx.Limits(max_connections=200, max_keepalive_connections=200)
    async with httpx.AsyncClient(timeout=60, limits=limits) as c:
        async def call(i, method, p, **kw):
            async with sem:
                return await c.request(method, url(i, p), **kw)

        polls, stop = [], asyncio.Event()

        async def poller():
            while not stop.is_set():
                r = await c.get(url(0, '/api/admin/live-day'), headers=ojar)
                polls.append((time.time(), r.status_code, data(r).get('in_test') if r.status_code == 200 else None))
                try:
                    await asyncio.wait_for(stop.wait(), 10)
                except asyncio.TimeoutError:
                    pass

        cpu0 = {p: proc_cpu_ms(pr.pid) for p, pr in zip(PORTS, PROCS)}
        t_run = time.time()
        poll_task = asyncio.create_task(poller())

        async def signup(i):
            r = await call(i, 'POST', '/api/auth/phone/signup', json={'phone': '94' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
            assert r.status_code == 200, r.text
            return {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())}
        jars = await asyncio.gather(*[signup(i) for i in range(N)])

        def tally(kind, r):
            if r.status_code < 400:
                COUNT[kind] += 1
            elif r.status_code == 429 and kind == 'starts':
                COUNT['paused_starts'] += 1
            else:
                COUNT['other'] += 1
            return r

        async def begin(i):
            await call(i, 'POST', f'/api/sets/{sid}/preflight', json={}, headers=jars[i])
            r = tally('starts', await call(i, 'POST', f'/api/sets/{sid}/start', json={'start_key': 'reh-' + uuid.uuid4().hex[:12], 'device_checked': True}, headers=jars[i]))
            return data(r)['id'] if r.status_code == 200 else None

        async def save(i, aid, part):
            items = [item(q['id'], q['answer']) for q in questions[part * 20:(part + 1) * 20]]
            tally('saves', await call(i, 'POST', f'/api/attempts/{aid}/answers/batch', json={'batch_id': str(uuid.uuid4()), 'answers': items}, headers={**jars[i], **BH}))

        async def submit(i, aid):
            tally('submits', await call(i, 'POST', f'/api/attempts/{aid}/submit', json={'manual': True}, headers=jars[i]))

        A = N - B
        aids = await asyncio.gather(*[begin(i) for i in range(A)])
        await asyncio.gather(*[save(i, aids[i], 0) for i in range(A)])
        await asyncio.gather(*[save(i, aids[i], 1) for i in range(A)])
        active_db = await H.TDB.tejas_attempts.count_documents({'set_id': sid, 'status': 'active'})
        dash = data(await c.get(url(1, '/api/admin/live-day'), headers=ojar))
        REPORT['in_test'] = {'dashboard': dash['in_test'], 'db': active_db}
        r = await c.put(url(2, '/api/admin/live-day/switch'), headers=ojar, json={'name': 'starts', 'on': True})
        check('JRN-491: "Naye start roko" On mid-rehearsal (through a worker)', r.status_code == 200, r.text[:160])
        await asyncio.sleep(6)   # every worker's switch cache is at most 5 s old
        before_paused = COUNT['paused_starts']
        async def finish(i):
            await save(i, aids[i], 2)
            await submit(i, aids[i])
        late = await asyncio.gather(*[begin(i) for i in range(A, N)], *[finish(i) for i in range(A)])
        b_aids = late[:B]
        paused = COUNT['paused_starts'] - before_paused
        kept = [d async for d in H.TDB.tejas_attempts.aggregate([{'$match': {'set_id': sid, 'id': {'$in': aids}}},
                                                                 {'$project': {'n': {'$size': {'$filter': {'input': {'$objectToArray': '$answers'}, 'cond': {'$ne': ['$$this.v.normalized_value', '']}}}}, 'status': 1}}])]
        lost = sum(60 - d['n'] for d in kept)
        check(f'JRN-491 / Q-54: while paused, all {B} new starts get the calm 429 and the {A} open attempts saved + submitted: 0 answers lost',
              paused == B and all(x is None for x in b_aids) and lost == 0 and len(kept) == A and all(d['status'] == 'completed' for d in kept),
              {'paused': paused, 'lost': lost, 'kept': len(kept), 'other': COUNT['other']})
        r = await c.put(url(3, '/api/admin/live-day/switch'), headers=ojar, json={'name': 'starts', 'on': False})
        await asyncio.sleep(6)
        b_aids = await asyncio.gather(*[begin(i) for i in range(A, N)])
        await asyncio.gather(*[save(i, b_aids[i - A], 0) for i in range(A, N) if b_aids[i - A]])
        await asyncio.gather(*[submit(i, b_aids[i - A]) for i in range(A, N) if b_aids[i - A]])
        check(f'JRN-491: Off again: the {B} start and finish', all(b_aids), sum(1 for x in b_aids if x))
        t_end = time.time()
        stop.set(); await poll_task
        cpu1 = {p: proc_cpu_ms(pr.pid) for p, pr in zip(PORTS, PROCS)}
        await asyncio.sleep(11)
        for i in range(4):   # each worker hands in its last counts (a request after 10 s)
            await c.get(url(i, '/api/live/status'))
        await asyncio.sleep(1)
        minutes = int((time.time() - t_run) // 60) + 2
        got = await LC.read(minutes)
        dash_counts = {k: sum(m[k] for m in got['minutes']) for k in ('starts', 'saves', 'submits')}
        tool = {k: COUNT[k] for k in ('starts', 'saves', 'submits')}
        diff = {k: round(abs(dash_counts[k] - tool[k]) * 100 / max(1, tool[k]), 2) for k in tool}
        REPORT['counts'] = {'dashboard': dash_counts, 'tool': tool, 'diff_pct': diff, 'workers_seen': got['workers'], 'errors': got['errors'], 'cache': got['cache']}
        check('Q-53 / JRN-490: the dashboard counts are within 5 % of the tool\'s own (starts, saves, submits) on 4 workers',
              all(v <= 5 for v in diff.values()) and got['workers'] >= 4, REPORT['counts'])
        q = [x async for x in H.TDB.tejas_live_minutes.find({}, {'_id': 0, 'w': 1})]
        REPORT['buckets'] = {'docs': len(q), 'workers': len({x['w'] for x in q}), 'minutes': minutes}
        # S / Q-52: the dashboard's share of the workers' CPU
        c0 = proc_cpu_ms(PROCS[0].pid)
        for _ in range(30):
            await c.get(url(0, '/api/admin/live-day'), headers=ojar)
            await asyncio.sleep(0.6)   # past the 8 s numbers cache? no: measure the cached and the uncached read alike below
        per_cached = (proc_cpu_ms(PROCS[0].pid) - c0) / 30
        c0 = proc_cpu_ms(PROCS[0].pid)
        for _ in range(5):
            await asyncio.sleep(8.2)
            await c.get(url(0, '/api/admin/live-day'), headers=ojar)
        per_fresh = (proc_cpu_ms(PROCS[0].pid) - c0) / 5
        total = sum(cpu1[p] - cpu0[p] for p in PORTS)
        share = per_fresh * len(polls) / total * 100 if total else None
        REPORT['cpu'] = {'rehearsal_s': round(t_end - t_run, 1), 'workers_cpu_ms': round(total), 'polls': len(polls), 'poll_codes': sorted({p[1] for p in polls}),
                         'dashboard_cpu_ms_fresh': round(per_fresh, 2), 'dashboard_cpu_ms_cached': round(per_cached, 2), 'share_pct': round(share, 3) if share is not None else None}
        check('Q-52 / S: the dashboard used ≤ 1 % of the workers\' CPU during the rehearsal (polled every 10 s)', share is not None and share <= 1 and set(p[1] for p in polls) == {200}, REPORT['cpu'])
        check('JRN-490: "students in a test now" matched the DB at the mid-point (within 5 %)',
              abs(REPORT['in_test']['dashboard'] - REPORT['in_test']['db']) <= max(1, 0.05 * REPORT['in_test']['db']), REPORT['in_test'])


PROCS = []


async def run():
    PROCS.extend(subprocess.Popen([sys.executable, '-u', str(HERE / 'capacity_iso91.py'), '--worker', str(p)], env=dict(os.environ), cwd=str(HERE.parent),
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for p in PORTS)
    try:
        for p in PORTS:
            for _ in range(120):
                try:
                    if httpx.get(f'http://127.0.0.1:{p}/api/health', timeout=2).status_code == 200:
                        break
                except Exception:  # noqa: BLE001
                    time.sleep(0.5)
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        for pr in PROCS:
            pr.terminate()
        for pr in PROCS:
            pr.wait(10)
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
    print('REHEARSAL98', json.dumps(REPORT, default=str))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
