"""TEST-ONLY Phase 94 chaos (Q-33, JRN-453; pockets P, Q, R): 200 TEST students × 180 answers through the batch save on 4 worker processes,
with a simulated NeetLive device per student. The simulated device follows the player's rules: a durable queue, the highest revision sent,
retries with jitter after Retry-After, and a reload resyncs from the server. Each mode ends with flush → submit → grade, and then compares:
- the device's final answers vs the server's graded answers (answers lost: must be 0)
- the score vs the score the device's final answers earn by the key
Modes:
- kill: SIGKILL a worker mid-save twice, restart it
- drop: 30 % of requests fail (15 % never sent, 15 % applied but the reply lost)
- offline_refresh: 20 % of devices go offline for 5 s (scaled from 60 s) while answering; 20 % reload mid-paper (memory lost, durable queue kept)
- stepdown: a 3-node disposable replica set in /tmp; the primary steps down twice mid-save
Isolated DB only. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/chaos_iso94.py [modes…]"""
import asyncio, json, os, random, secrets, shutil, signal, subprocess, sys, time, uuid
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ['TEJAS_SUITE_SITE'] = 'neet'
MODES = [m for m in sys.argv[1:] if not m.startswith('-')] or ['kill', 'drop', 'offline_refresh', 'stepdown']
W, N, Q = 4, int(os.environ.get('CHAOS_N', '200')), 180
BASE = 8930
RS_PORTS = (27110, 27111, 27112)


def start_rs():
    for i, p in enumerate(RS_PORTS):
        d = f'/tmp/rs94_{i}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        subprocess.Popen(['mongod', '--replSet', 'rs94', '--port', str(p), '--dbpath', d, '--bind_ip', '127.0.0.1', '--wiredTigerCacheSizeGB', '0.25',
                          '--quiet', '--logpath', f'{d}/log'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    cfg = {'_id': 'rs94', 'members': [{'_id': i, 'host': f'127.0.0.1:{p}'} for i, p in enumerate(RS_PORTS)]}
    subprocess.run(['mongosh', '--quiet', '--port', str(RS_PORTS[0]), '--eval', f'rs.initiate({json.dumps(cfg)})'], check=True, capture_output=True)
    for _ in range(60):
        r = subprocess.run(['mongosh', '--quiet', '--port', str(RS_PORTS[0]), '--eval', 'db.hello().isWritablePrimary'], capture_output=True, text=True)
        if r.stdout.strip() == 'true':
            break
        time.sleep(1)
    return 'mongodb://' + ','.join(f'127.0.0.1:{p}' for p in RS_PORTS) + '/?replicaSet=rs94&retryWrites=true'


def stop_rs():
    for p in RS_PORTS:
        subprocess.run(['mongosh', '--quiet', '--port', str(p), '--eval', 'db.getSiblingDB("admin").shutdownServer({force:true})'], capture_output=True)
    time.sleep(1)
    for i in range(3):
        shutil.rmtree(f'/tmp/rs94_{i}', ignore_errors=True)


def step_down():
    for p in RS_PORTS:
        r = subprocess.run(['mongosh', '--quiet', '--port', str(p), '--eval', 'db.hello().isWritablePrimary'], capture_output=True, text=True)
        if r.stdout.strip() == 'true':
            subprocess.run(['mongosh', '--quiet', '--port', str(p), '--eval', 'db.adminCommand({replSetStepDown: 20, secondaryCatchUpPeriodSecs: 5, force: true})'], capture_output=True)
            return p


class Lost(Exception):
    pass


async def run_mode(mode):
    import httpx
    import book_publishing_iso170 as T  # noqa: F401
    from book_publishing_iso170 import H, mkstaff
    from structure_iso173 import mkset
    from neet180_iso23 import paper, RULES
    from tejas import structure
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    await mkstaff('owner', 'own94c')
    qs = paper()
    sid = await mkset('CHAOS94 ' + mode, exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=qs, rules=dict(RULES),
                      live_enabled=True, catalog_order=1)
    key = {q['id']: q['answer'] for q in qs}
    env = dict(os.environ)
    procs = {}

    def spawn(i):
        procs[i] = subprocess.Popen([sys.executable, '-u', str(HERE / 'capacity_iso91.py'), '--worker', str(BASE + i)], env=env, cwd=str(HERE.parent),
                                    stdout=subprocess.DEVNULL, stderr=open(f'/tmp/chaos94_w{i}.log', 'a'))
    for i in range(W):
        spawn(i)
    lim = httpx.Limits(max_connections=120, max_keepalive_connections=120)
    client = httpx.AsyncClient(timeout=20, limits=lim)
    for _ in range(200):
        try:
            if [(await client.get(f'http://127.0.0.1:{BASE + i}/api/health')).status_code for i in range(W)] == [200] * W:
                break
        except httpx.HTTPError:
            await asyncio.sleep(0.25)
    rr = [0]
    sem = asyncio.Semaphore(60)
    stats = {'requests': 0, 'save_requests': 0, 'failed': 0, 'dropped_before': 0, 'reply_lost': 0, 'conflicts': 0, 'refreshes': 0, 'offline': 0}

    async def call(method, path, jar, chaos=True, **kw):
        async with sem:
            rr[0] += 1
            url = f'http://127.0.0.1:{BASE + rr[0] % W}{path}'
            x = random.random()
            stats['requests'] += 1
            stats['save_requests'] += int(chaos)
            if chaos and mode == 'drop' and x < 0.15:
                stats['dropped_before'] += 1
                raise Lost()
            try:
                r = await client.request(method, url, cookies=jar, **kw)
            except httpx.HTTPError:
                stats['failed'] += 1
                raise Lost()
            if chaos and mode == 'drop' and x > 0.85:
                stats['reply_lost'] += 1
                raise Lost()
            return r

    def body(r):
        j = r.json()
        return j.get('data', j) if isinstance(j, dict) and 'meta' in j else j

    async def must(method, path, jar, **kw):
        for i in range(200):
            try:
                r = await call(method, path, jar, chaos=False, **kw)
                if r.status_code < 500 and r.status_code != 429:
                    return r
            except Lost:
                pass
            await asyncio.sleep(min(2, 0.1 * 2 ** min(i, 4)) + random.random() * 0.2)
        raise AssertionError('never answered: ' + path)

    async def device(n):
        rnd = random.Random(n)
        r = await must('POST', '/api/auth/phone/signup', None, json={'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
        jar = dict(r.cookies)
        await must('POST', f'/api/sets/{sid}/preflight', jar, json={})
        rs = await must('POST', f'/api/sets/{sid}/start', jar, json={'start_key': 'c94-' + uuid.uuid4().hex[:10], 'device_checked': True})
        assert rs.status_code == 200, (rs.status_code, rs.text[:300])
        a = body(rs)
        aid, qids = a['id'], [q['id'] for q in a['questions']]
        server, drafts, sent, final = {}, {}, {}, {}
        after = [0.0]

        def edit(qid, v):
            rev = max(server.get(qid, (0, ''))[0], sent.get(qid, 0)) + 1
            drafts[qid] = {'value': v, 'marked': False, 'revision': rev, 'request_id': str(uuid.uuid4())}
            final[qid] = v

        async def flush():
            if not drafts or time.time() < after[0]:
                return
            items = [{'question_id': q, **d} for q, d in list(drafts.items())[:50]]
            for x in items:
                sent[x['question_id']] = max(sent.get(x['question_id'], 0), x['revision'])
            try:
                r = await call('POST', f'/api/attempts/{aid}/answers/batch', jar, headers={'X-NL-Batch': '1'}, json={'batch_id': str(uuid.uuid4()), 'answers': items})
            except Lost:
                after[0] = time.time() + 0.2 + rnd.random() * 0.6
                return
            if r.status_code in (429, 503) or r.status_code >= 500:
                after[0] = time.time() + float(r.headers.get('retry-after') or 0.5) + rnd.random() * 0.5
                return
            assert r.status_code == 200, r.text[:200]
            res = body(r)
            for x in items:
                q, got = x['question_id'], res['answers'].get(x['question_id'])
                if got and got['request_id'] == x['request_id']:
                    server[q] = (got['revision'], got['request_id'])
                    if drafts.get(q, {}).get('request_id') == x['request_id']:
                        del drafts[q]
                    elif q in drafts:
                        drafts[q]['revision'] = max(drafts[q]['revision'], got['revision'] + 1)
                elif got:
                    stats['conflicts'] += 1

        async def refresh():   # memory lost; the durable queue stays; the server copy is read again
            stats['refreshes'] += 1
            sent.clear()
            v = body(await must('GET', f'/api/attempts/{aid}', jar))
            server.clear()
            for q, x in (v.get('answers') or {}).items():
                server[q] = (x['revision'], x['request_id'])
            for q in [q for q, d in drafts.items() if server.get(q, (0, ''))[1] == d['request_id']]:
                del drafts[q]

        plan = [(q, rnd.choice('ABCD')) for q in qids]
        plan += [(q, rnd.choice(['A', 'B', 'C', 'D', ''])) for q in rnd.sample(qids, 36)]   # 20 % changed or cleared later
        offline_at = rnd.randrange(len(plan)) if mode == 'offline_refresh' and rnd.random() < 0.2 else -1
        refresh_at = {rnd.randrange(len(plan)), rnd.randrange(len(plan))} if mode == 'offline_refresh' and rnd.random() < 0.2 else set()
        off_until = 0
        for i, (q, v) in enumerate(plan):
            edit(q, v)
            if i == offline_at:
                stats['offline'] += 1; off_until = time.time() + 5
            if i in refresh_at:
                await refresh()
            if time.time() >= off_until and (rnd.random() < 0.5 or i == len(plan) - 1):   # 1–3 changes ride in a batch
                await flush()
            await asyncio.sleep(rnd.uniform(0.005, 0.03))
        t_end = time.time() + 120
        while drafts and time.time() < t_end:   # submit sends the queue first
            await flush(); await asyncio.sleep(0.05)
        left = len(drafts)
        await must('POST', f'/api/attempts/{aid}/submit', jar, json={'manual': True})
        return aid, jar, final, left

    async def chaos_task():
        if mode == 'kill':
            for at, i in ((8, 1), (20, 3)):
                await asyncio.sleep(at if i == 1 else 12)
                procs[i].send_signal(signal.SIGKILL); procs[i].wait()
                stats.setdefault('killed', []).append(i)
                await asyncio.sleep(3); spawn(i)
        if mode == 'stepdown':
            for _ in range(2):
                await asyncio.sleep(10)
                stats.setdefault('stepped_down', []).append(await asyncio.to_thread(step_down))
    t0 = time.time()
    ct = asyncio.create_task(chaos_task())
    try:
        devs = await asyncio.gather(*[device(n) for n in range(N)])
    except BaseException:
        for p in procs.values():
            p.kill()
        await H.tdbmod.client.drop_database(H.TEST_DB)
        raise
    save_wall = time.time() - t0
    ct.cancel()
    lost = wrong_score = unsent = 0
    for aid, jar, final, left in devs:
        unsent += left
        for _ in range(300):
            r = await must('GET', f'/api/attempts/{aid}/results', jar)
            if r.status_code == 200 and (body(r) or {}).get('summary'):
                break
            await asyncio.sleep(0.3)
        sm = body(r)['summary']
        doc = await H.TDB.tejas_attempts.find_one({'id': aid}, {'answers': 1})
        got = {q: x.get('normalized_value', '') for q, x in (doc.get('answers') or {}).items()}
        lost += sum(1 for q, v in final.items() if got.get(q, '') != v)
        c = sum(1 for q, v in final.items() if v and v == key[q]); wr = sum(1 for q, v in final.items() if v and v != key[q])
        wrong_score += int((sm.get('score'), sm.get('correct'), sm.get('incorrect')) != (4 * c - wr, c, wr))
    for p in procs.values():
        p.terminate()
    for p in procs.values():
        try:
            p.wait(10)
        except subprocess.TimeoutExpired:
            p.kill()
    await client.aclose()
    await H.tdbmod.client.drop_database(H.TEST_DB)
    edits = sum(len(f) for _, _, f, _ in devs)
    return {'mode': mode, 'students': N, 'answers_final': edits, 'answers_lost': lost, 'score_mismatches': wrong_score, 'unsent_at_submit': unsent,
            'save_wall_s': round(save_wall, 1), **stats}


def main():
    mode = os.environ.get('CHAOS_MODE')
    if mode:   # one mode in this process (its own disposable DB, and for stepdown its own replica set)
        out = asyncio.run(run_mode(mode))
        print('CHAOS_ROW', json.dumps(out), flush=True)
        return
    rows = []
    for m in MODES:
        env = dict(os.environ, CHAOS_MODE=m, ISO_TEST_DB_NAME='tejas_isolated_book170_chaos94' + secrets.token_hex(3))
        if m == 'stepdown':
            try:
                env['MONGO_URL'] = start_rs()
            except Exception as e:  # noqa: BLE001
                rows.append({'mode': m, 'skipped': f'replica set could not start in the pod: {e!r}'[:200]}); print(rows[-1]); continue
        try:
            r = subprocess.run([sys.executable, '-u', __file__], env=env, cwd=str(HERE.parent), capture_output=True, text=True, timeout=1500)
        finally:
            if m == 'stepdown':
                stop_rs()
        row = next((json.loads(l[10:]) for l in r.stdout.splitlines() if l.startswith('CHAOS_ROW ')), {'mode': m, 'error': (r.stdout + r.stderr)[-600:]})
        rows.append(row); print(json.dumps(row), flush=True)
    ok = [r for r in rows if r.get('answers_lost') == 0 and r.get('score_mismatches') == 0 and r.get('conflicts') == 0 and r.get('unsent_at_submit') == 0
          and (r['mode'] != 'kill' or len(r.get('killed', [])) == 2) and (r['mode'] != 'stepdown' or len([x for x in r.get('stepped_down', []) if x]) == 2)
          and (r['mode'] != 'drop' or r.get('dropped_before', 0) + r.get('reply_lost', 0) >= 0.27 * r.get('save_requests', r['requests']))]
    Path('/app/memory/neetlive/CHAOS_P94.json').write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(('PASS' if r in ok else 'FAIL'), r.get('mode'), '0 answers lost' if r in ok else r)
    print(f'TOTAL {len(rows)} PASS {len(ok)} FAIL {len(rows) - len(ok)}')


if __name__ == '__main__':
    main()
