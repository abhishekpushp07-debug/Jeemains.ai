"""TEST-ONLY Phase 100 T / U / Q-60 / Q-61: the scale pieces on real workers. One disposable NEET DB, 4 real uvicorn workers, one local
redis-server stand-in (disposable, random port, a TEST password) serving the shared cache (REDIS_URL, db 0) and the queue wake-ups
(QUEUE_URL, db 1). Three runs of the student journey (catalogue, live status, start, 3 batch saves, submit, result, board):
  OFF  no infra env (today's path), M students: the numbers today.
  ON   both stand-ins on, M students: the numbers with them (Q-61, recorded).
  KILL both on, N students; the stand-in is killed after the first save wave: student-visible errors must be 0 (Q-60), every attempt graded,
       every worker's Infra card says fallback and Live day raises the alert.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/infra_rehearsal100.py   (about 4 min; M=300, N=1000 by default)"""
import asyncio, json, os, random, secrets, statistics, subprocess, sys, time, uuid
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_inf100' + secrets.token_hex(3))
sys.path.insert(0, str(HERE))
M, N = int(os.environ.get('INF_M', '300')), int(os.environ.get('INF_N', '1000'))
PORTS = [8960 + i for i in range(4)]
BH = {'X-NL-Batch': '1'}
PASS = 'TESTSECRET' + str(random.randint(10 ** 8, 10 ** 9))
REPORT = {}


def worker(port):
    import iso_harness_book170 as H  # noqa: F401  (binds the shared disposable DB)
    import uvicorn
    from tejas import shared_cache as SC, queue_adapter as QA, grade_sweeper as GS, exam_site
    H.use_neet()
    exam_site.SITE.update({'grade_sweep': True, 'infra_card': True, 'live_day': True})
    SC._throwaway = lambda: False   # TEST-only: this rehearsal's DB is throw-away, the cache must still run

    async def main():
        await SC.start(); await QA.start()
        asyncio.create_task(GS.sweep_loop())
        await uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=port, log_level='warning', lifespan='off', access_log=False, timeout_keep_alive=120)).serve()
    asyncio.run(main())


if len(sys.argv) > 2 and sys.argv[1] == '--worker':
    worker(int(sys.argv[2])); sys.exit(0)

import httpx  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from live_day_iso98 import day_paper, qs, item, ist_day  # noqa: E402
from tejas import structure  # noqa: E402

PROCS = []


def url(i, p):
    return f'http://127.0.0.1:{PORTS[i % 4]}{p}'


def data(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


def workers_up(env):
    for pr in PROCS:
        pr.terminate()
    for pr in PROCS:
        pr.wait(10)
    PROCS.clear()
    PROCS.extend(subprocess.Popen([sys.executable, '-u', __file__, '--worker', str(p)], env=env, cwd=str(HERE.parent), stdout=subprocess.DEVNULL,
                                  stderr=open(f'/tmp/inf100_worker_{p}.log', 'w')) for p in PORTS)
    for p in PORTS:
        for _ in range(120):
            try:
                if httpx.get(f'http://127.0.0.1:{p}/api/health', timeout=2).status_code == 200:
                    break
            except Exception:  # noqa: BLE001
                time.sleep(0.5)


async def journey(c, sid, n, ojar, kill=None):
    sem = asyncio.Semaphore(50)
    lat, bad = defaultdict(list), []

    async def call(i, op, method, p, **kw):
        async with sem:
            t0 = time.perf_counter()
            r = await c.request(method, url(i, p), **kw)
            lat[op].append((time.perf_counter() - t0) * 1000)
        if r.status_code >= 400:
            bad.append((op, r.status_code, r.text[:120]))
        return r

    async def signup(i):
        r = await call(i, 'signup', 'POST', '/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
        return {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())}
    jars = await asyncio.gather(*[signup(i) for i in range(n)])
    questions = qs('INF')

    async def begin(i):
        await call(i, 'catalogue', 'GET', '/api/catalog/exams', headers=jars[i])
        await call(i, 'status', 'GET', '/api/live/status', headers=jars[i])
        await call(i, 'schedule', 'GET', '/api/series/all-india-jee', headers=jars[i])   # the shared-cache read (aits:series-sets)
        await call(i, 'preflight', 'POST', f'/api/sets/{sid}/preflight', json={}, headers=jars[i])
        r = await call(i, 'start', 'POST', f'/api/sets/{sid}/start', json={'start_key': 'inf-' + uuid.uuid4().hex[:12], 'device_checked': True}, headers=jars[i])
        return data(r)['id'] if r.status_code == 200 else None

    async def save(i, aid, part):
        items = [item(q['id'], q['answer']) for q in questions[part * 20:(part + 1) * 20]]
        await call(i, 'save', 'POST', f'/api/attempts/{aid}/answers/batch', json={'batch_id': str(uuid.uuid4()), 'answers': items}, headers={**jars[i], **BH})
    aids = await asyncio.gather(*[begin(i) for i in range(n)])
    await asyncio.gather(*[save(i, aids[i], 0) for i in range(n) if aids[i]])
    if kill:
        kill()
    await asyncio.gather(*[save(i, aids[i], 1) for i in range(n) if aids[i]])
    await asyncio.gather(*[call(i, 'schedule', 'GET', '/api/series/all-india-jee', headers=jars[i]) for i in range(n)])
    await asyncio.gather(*[save(i, aids[i], 2) for i in range(n) if aids[i]])
    await asyncio.gather(*[call(i, 'submit', 'POST', f'/api/attempts/{aids[i]}/submit', json={'manual': True}, headers=jars[i]) for i in range(n) if aids[i]])
    end = time.time() + 120
    while time.time() < end and await H.TDB.tejas_attempts.count_documents({'id': {'$in': aids}, 'grading_status': 'ready'}) < n:
        await asyncio.sleep(0.5)
    graded = await H.TDB.tejas_attempts.count_documents({'id': {'$in': aids}, 'grading_status': 'ready'})
    await asyncio.gather(*[call(i, 'result', 'GET', f'/api/attempts/{aids[i]}/results', headers=jars[i]) for i in range(n) if aids[i]])
    await asyncio.gather(*[call(i, 'board', 'GET', f'/api/attempts/{aids[i]}/leaderboard', headers=jars[i]) for i in range(n) if aids[i]])
    p50 = {op: round(statistics.median(v), 1) for op, v in lat.items()}
    p95 = {op: round(sorted(v)[int(len(v) * 0.95) - 1], 1) for op, v in lat.items()}
    from collections import Counter
    return {'started': sum(1 for a in aids if a), 'graded': graded, 'bad': bad, 'bad_by': dict(Counter(f'{op} {code}' for op, code, _ in bad)), 'p50': p50, 'p95': p95}


async def cards(c, ojar):
    out = []
    for i in range(4):
        r = await c.get(url(i, '/api/admin/infra'), headers=ojar)
        out.append({p['piece']: p['status'] for p in data(r)['pieces']} if r.status_code == 200 else r.status_code)
    return out


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    t = time.time()
    sid = await day_paper(ist_day(t), {'opens_at': t - 3600, 'last_start_at': t + 4 * 3600, 'closes_at': t + 7 * 3600, 'archive_at': t + 8 * 3600}, 'INF')
    own, _ = await mkstaff('owner', 'own100r')
    ojar = {'Cookie': '; '.join(f'{k}={v}' for k, v in own.cookies.items())}
    base = {k: v for k, v in os.environ.items() if k not in ('REDIS_URL', 'QUEUE_URL', 'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN', 'MEDIA_CDN_URL')}
    async with httpx.AsyncClient(timeout=60, limits=httpx.Limits(max_connections=200, max_keepalive_connections=200)) as c:
        workers_up(base)
        st = await cards(c, ojar)
        off = await journey(c, sid, M, ojar)
        off_n = await journey(c, sid, N, ojar)   # the same load as the kill run, today's path
        REPORT['off_n_bad'] = off_n['bad_by']; REPORT['off_n_graded'] = off_n['graded']
        check(f'T: no infra env: every worker\'s card says shared cache + queue "not set"; {M} students, 0 errors, all graded',
              all(s['shared_cache'] == 'not set' and s['queue'] == 'not set' for s in st) and not off['bad'] and off['graded'] == M, {'cards': st[0], 'bad': off['bad'][:3], 'graded': off['graded']})
        port = random.randint(20000, 40000)
        srv = subprocess.Popen(['redis-server', '--port', str(port), '--requirepass', PASS, '--save', '', '--appendonly', 'no'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.6)
        workers_up({**base, 'REDIS_URL': f'redis://:{PASS}@127.0.0.1:{port}/0', 'QUEUE_URL': f'redis://:{PASS}@127.0.0.1:{port}/1'})
        on = await journey(c, sid, M, ojar)
        st = await cards(c, ojar)
        check(f'U: stand-ins on: every worker\'s card says connected; {M} students, 0 errors, all graded',
              all(s['shared_cache'] == 'connected' and s['queue'] == 'connected' for s in st) and not on['bad'] and on['graded'] == M, {'cards': st[0], 'bad': on['bad'][:3], 'graded': on['graded']})

        def kill():
            srv.terminate(); srv.wait(5)
        killed = await journey(c, sid, N, ojar, kill=kill)
        st = await cards(c, ojar)
        ld = data(await c.get(url(0, '/api/admin/live-day'), headers=ojar))
        check(f'Q-60: the stand-in killed mid-load ({N} students): 0 student-visible errors, all {N} started and graded',
              not killed['bad'] and killed['started'] == N and killed['graded'] == N, {'bad': killed['bad'][:5], 'started': killed['started'], 'graded': killed['graded']})
        check('REQ-581: after the kill every worker that touched it shows fallback on its card; Live day raises the alert',
              all(s['shared_cache'] == 'fallback' for s in st) and any('fallback' in a['text'] for a in ld['alerts']), {'cards': st, 'alerts': [a['text'] for a in ld['alerts']][:2]})
        REPORT.update(bad=dict(off=off['bad_by'], on=on['bad_by'], kill=killed['bad_by']), off_p50=off['p50'], on_p50=on['p50'], kill_p50=killed['p50'], off_p95=off['p95'], on_p95=on['p95'], kill_p95=killed['p95'])
        REPORT['on_vs_off_p50_pct'] = {k: round((on['p50'][k] - off['p50'][k]) * 100 / off['p50'][k], 1) for k in off['p50'] if off['p50'][k]}


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        for pr in PROCS:
            pr.terminate()
        for pr in PROCS:
            pr.wait(10)
        subprocess.run(['pkill', '-f', f'redis-server .*{PASS}'], check=False)
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
    print('INFRA_REH100', json.dumps(REPORT))
    Path('/root/p2/p100_rehearsal.json').write_text(json.dumps(REPORT, indent=1))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
