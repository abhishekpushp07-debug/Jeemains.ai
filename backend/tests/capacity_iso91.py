"""TEST-ONLY Phase 91 (REQ-475/476, JRN-429/430): the measured per-request cost of a NEET live paper on this preview machine.
Real app over real HTTP: W uvicorn worker processes (default 4; CAP_WORKERS), each the real FastAPI app bound to ONE shared disposable NEET DB
(tejas_isolated_book170_<hex>, dropped at the end), round-robin like a load balancer. N TEST students (CAP_N, default 200) sign up, check the session,
start a 180-question TEST mock, load the paper, save 20 answers each, submit (graded in the worker), read the result and the leaderboard; signed-out
visitors read the public routes. Per path: requests, throughput at the given concurrency, p50 / p95, bytes in / out, MongoDB reads / writes (the DB
profiler on the TEST DB), worker CPU ms (/proc), worker memory. Picture bytes per paper carry from CAPACITY_91.json (`--pictures-from-preview` re-reads the preview's TEST p35 paper, read-only; off by default).
Writes memory/neetlive/CAPACITY_91.json. `--compare` re-runs and checks every measured number against that file within ±20 % (JRN-430).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/capacity_iso91.py [--compare]
"""
import asyncio, json, os, secrets, statistics, subprocess, sys, time, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTF = Path('/app/memory/neetlive/CAPACITY_91.json')
W, N, AT_ONCE, SAVES = int(os.environ.get('CAP_WORKERS', '4')), int(os.environ.get('CAP_N', '200')), int(os.environ.get('CAP_AT_ONCE', '50')), int(os.environ.get('CAP_SAVES', '20'))
SESSION = int(os.environ.get('CAP_SESSION_CHECKS', '0'))   # Phase 97: warm session checks + a sign-in wave (0 = off)
BOARD = int(os.environ.get('CAP_BOARD_READS', '0'))   # Phase 96: board reads after grading, and again during a second wave's submits (0 = off)
BATCH = int(os.environ.get('CAP_BATCH', '0'))   # Phase 94: answers per batch request on /answers/batch (0 = the one-answer save)
BASE_PORT = 8910
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_cap91' + secrets.token_hex(3))
sys.path.insert(0, str(HERE))


def worker(port):
    import iso_harness_book170 as H  # noqa: F401  (binds the shared disposable DB)
    import uvicorn
    H.use_neet()
    uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=port, log_level='warning', lifespan='off', access_log=False, timeout_keep_alive=120)).run()


def proc_cpu_ms(pid):
    f = open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()
    return (int(f[11]) + int(f[12])) * 1000 / os.sysconf('SC_CLK_TCK')


def proc_rss_mb(pid):
    return next(int(l.split()[1]) for l in open(f'/proc/{pid}/status') if l.startswith('VmRSS')) / 1024


def pct(xs, p):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(len(xs) * p))] * 1000, 1) if xs else None


async def main(compare):
    import book_publishing_iso170 as T  # noqa: F401
    from book_publishing_iso170 import H, mkstaff
    from structure_iso173 import mkset
    from neet180_iso23 import paper, RULES
    from tejas import structure
    import httpx
    assert H.TEST_DB == os.environ['ISO_TEST_DB_NAME'] and H.TEST_DB.startswith('tejas_isolated_')
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own91')
    sid = await mkset('CAP91', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(), rules=dict(RULES),
                      live_enabled=True, catalog_order=1)
    procs = [subprocess.Popen([sys.executable, '-u', __file__, '--worker', str(BASE_PORT + i)], env=dict(os.environ), cwd=str(HERE.parent),
                              stdout=subprocess.DEVNULL, stderr=open(f'/tmp/cap91_worker_{BASE_PORT + i}.log', 'w')) for i in range(W)]
    ports = [BASE_PORT + i for i in range(W)]
    out = {'where': f'this preview pod: {os.cpu_count()} vCPU shared, local MongoDB (one mongod), {W} uvicorn worker processes on 127.0.0.1, '
                    f'the load generator on the same pod; {N} TEST students, {AT_ONCE} requests in flight at most', 'workers': W, 'students': N,
           'at_once': AT_ONCE, 'saves_per_student': SAVES, 'paths': {}}
    try:
        async with httpx.AsyncClient(timeout=30) as probe:
            for _ in range(200):
                try:
                    if [(await probe.get(f'http://127.0.0.1:{p}/api/health')).status_code for p in ports] == [200] * W:
                        break
                except httpx.HTTPError:
                    await asyncio.sleep(0.25)
        await H.TDB.command('profile', 0); await H.TDB.drop_collection('system.profile')
        await H.TDB.create_collection('system.profile', capped=True, size=1024 * 1024 * 1024)   # 1 GB: never wraps in a run
        await H.TDB.command('profile', 2)
        rr = [0]
        sem = asyncio.Semaphore(AT_ONCE)
        lim = httpx.Limits(max_connections=AT_ONCE * 2, max_keepalive_connections=AT_ONCE * 2)
        client = httpx.AsyncClient(timeout=60, limits=lim)

        def url(path):
            rr[0] += 1
            return f'http://127.0.0.1:{ports[rr[0] % W]}{path}'

        async def call(method, path, jar=None, **kw):
            async with sem:
                body = json.dumps(kw['json']).encode() if 'json' in kw else b''
                t0 = time.perf_counter()
                r = await client.request(method, url(path), cookies=jar, **kw)
                return r, time.perf_counter() - t0, len(body)

        async def profile_counts(since, until):
            reads = writes = 0
            async for d in H.TDB['system.profile'].find({'ns': {'$regex': f'^{H.TEST_DB}\\.(?!system)'}, 'ts': {'$gte': since, '$lt': until}}, {'op': 1, 'command': 1}):
                op = d.get('op')
                if op in ('query', 'getmore'):
                    reads += 1
                elif op in ('insert', 'update', 'remove'):
                    writes += 1
                elif op == 'command':
                    c = d.get('command') or {}
                    if any(k in c for k in ('aggregate', 'count', 'distinct', 'find')):
                        reads += 1
                    elif any(k in c for k in ('findAndModify', 'insert', 'update', 'delete')):
                        writes += 1
            return reads, writes

        async def phase(name, calls):
            from datetime import datetime, timezone
            ts0 = datetime.now(timezone.utc)
            c0 = sum(proc_cpu_ms(p.pid) for p in procs)
            t0 = time.perf_counter()
            res = await asyncio.gather(*calls)
            wall = time.perf_counter() - t0
            await asyncio.sleep(0.4)   # background grading / profiler settle
            c1 = sum(proc_cpu_ms(p.pid) for p in procs)
            r1, w1 = await profile_counts(ts0, datetime.now(timezone.utc)); r0 = w0 = 0
            n = len(res)
            codes = [r.status_code for r, _, _ in res]
            out['paths'][name] = {'requests': n, 'ok': sum(1 for c in codes if c < 400), 'codes': {str(c): codes.count(c) for c in sorted(set(codes))}, 'rps_at_concurrency': round(n / wall, 1),
                                  'p50_ms': pct([t for _, t, _ in res], .5), 'p95_ms': pct([t for _, t, _ in res], .95),
                                  'bytes_out_avg': round(statistics.mean(len(r.content) for r, _, _ in res)), 'bytes_in_avg': round(statistics.mean(b for _, _, b in res)),
                                  'db_reads_per_req': round((r1 - r0) / n, 2), 'db_writes_per_req': round((w1 - w0) / n, 2), 'cpu_ms_per_req': round((c1 - c0) / n, 2)}
            print(name, out['paths'][name])
            return res

        async def signup():
            r, t, b = await call('POST', '/api/auth/phone/signup', json={'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
            return r, t, b
        phones = ['93' + str(uuid.uuid4().int)[:8] for _ in range(N)]
        res = await phase('signup', [call('POST', '/api/auth/phone/signup', json={'phone': ph, 'pin': '8261', 'confirm_pin': '8261'}) for ph in phones])
        jars = [dict(r.cookies) for r, _, _ in res if r.status_code == 200]
        await phase('session_check', [call('GET', '/api/auth/me', jar=j) for j in jars])
        if SESSION:   # Phase 97 O / P: many warm session checks, then every student signs in again (correct PIN)
            t_s = time.perf_counter()
            await phase('session_checks_warm', [call('GET', '/api/auth/me', jar=jars[i % len(jars)]) for i in range(SESSION)])
            out['session_checks_per_s'] = round(SESSION / (time.perf_counter() - t_s))
            t_s = time.perf_counter()
            await phase('signin', [call('POST', '/api/auth/phone', json={'phone': ph, 'pin': '8261'}) for ph in phones])
            out['signins_per_min'] = round(len(phones) / (time.perf_counter() - t_s) * 60)
        await phase('preflight', [call('POST', f'/api/sets/{sid}/preflight', jar=j, json={}) for j in jars])
        PH = {'X-NL-Pack': '1'} if os.environ.get('CAP_PACK') == '1' else {}   # Phase 93: the questions by pack reference (the NeetLive website's way)
        res = await phase('start', [call('POST', f'/api/sets/{sid}/start', jar=j, headers=PH, json={'start_key': 'cap91-' + uuid.uuid4().hex[:10], 'device_checked': True}) for j in jars])
        aids = [r.json().get('id') or (r.json().get('data') or {}).get('id') for r, _, _ in res]
        res = await phase('paper_open', [call('GET', f'/api/attempts/{a}', jar=j, headers=PH) for a, j in zip(aids, jars)])
        qs = res[0][0].json().get('questions') or (res[0][0].json().get('data') or {}).get('questions')
        if PH:   # each student reads the shared pack once (a CDN would answer all but the first; here every read reaches the app)
            pk = (res[0][0].json().get('data') or res[0][0].json()).get('pack')
            pres = await phase('pack', [call('GET', '/api' + pk['url'], jar=j) for j in jars])
            qs = pres[0][0].json().get('questions') or (pres[0][0].json().get('data') or {}).get('questions')
            await phase('pack_304', [call('GET', '/api' + pk['url'], headers={'If-None-Match': pres[0][0].headers.get('etag')}) for j in jars])
        qids = [q['id'] for q in (qs or [])][:SAVES]
        if BATCH:
            def items(ks):
                return [{'question_id': qids[k], 'value': 'ABCD'[k % 4], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())} for k in ks]
            await phase('answer_save', [call('POST', f'/api/attempts/{a}/answers/batch', jar=j, headers={'X-NL-Batch': '1'},
                                             json={'batch_id': str(uuid.uuid4()), 'answers': items(range(k, min(k + BATCH, len(qids))))})
                                        for a, j in zip(aids, jars) for k in range(0, len(qids), BATCH)])
        else:
            await phase('answer_save', [call('PUT', f'/api/attempts/{a}/answers/{q}', jar=j, json={'value': 'ABCD'[k % 4], 'revision': 1, 'request_id': str(uuid.uuid4())})
                                        for a, j in zip(aids, jars) for k, q in enumerate(qids)])
        await phase('submit_and_grade', [call('POST', f'/api/attempts/{a}/submit', jar=j, json={'manual': True}) for a, j in zip(aids, jars)])
        t_sub, pending, polls = time.perf_counter(), list(zip(aids, jars)), 0
        while pending and time.perf_counter() - t_sub < 180:   # each student asks until the result is ready (202 = still grading)
            got = await asyncio.gather(*[call('GET', f'/api/attempts/{a}/results', jar=j) for a, j in pending])
            polls += len(pending)
            pending = [p for p, (r, _, _) in zip(pending, got) if r.status_code != 200]
            if pending:
                await asyncio.sleep(1)
        out['graded'] = len(aids) - len(pending)
        out['grading'] = {'all_ready_after_s': round(time.perf_counter() - t_sub, 1), 'result_polls': polls, 'note': 'grading runs in the workers as a background job after submit'}
        await phase('result', [call('GET', f'/api/attempts/{a}/results', jar=j) for a, j in zip(aids, jars)])
        await phase('leaderboard', [call('GET', f'/api/attempts/{a}/leaderboard', jar=j) for a, j in zip(aids, jars)])
        if BOARD:   # Phase 96 O / P: many board reads once the class is ready, then the same during a second wave's submit storm
            t_b = time.perf_counter()
            while time.perf_counter() - t_b < 120:
                r, _, _ = await call('GET', f'/api/attempts/{aids[0]}/leaderboard', jar=jars[0])
                if (r.json().get('data') or r.json()).get('state') == 'ready':
                    break
                await asyncio.sleep(1)
            out['board_ready_after_s'] = round(time.perf_counter() - t_b, 1)
            reads = lambda k: [call('GET', f'/api/attempts/{aids[i % len(aids)]}/leaderboard', jar=jars[i % len(jars)]) for i in range(k)]  # noqa: E731
            t_r = time.perf_counter()
            res = await phase('board_reads', reads(BOARD))
            out['board_reads_per_min'] = round(BOARD / (time.perf_counter() - t_r) * 60)
            out['board_ready_rows'] = sum(1 for r, _, _ in res if r.status_code == 200 and ((r.json() or {}).get('data') or {}).get('state') == 'ready')
            res = await phase('signup_wave2', [signup() for _ in range(N)])
            jars2 = [dict(r.cookies) for r, _, _ in res if r.status_code == 200]
            await phase('preflight_wave2', [call('POST', f'/api/sets/{sid}/preflight', jar=j, json={}) for j in jars2])
            res = await phase('start_wave2', [call('POST', f'/api/sets/{sid}/start', jar=j, json={'start_key': 'cap96-' + uuid.uuid4().hex[:10], 'device_checked': True}) for j in jars2])
            aids2 = [r.json().get('id') or (r.json().get('data') or {}).get('id') for r, _, _ in res]
            await phase('answer_save_wave2', [call('PUT', f'/api/attempts/{a}/answers/{q}', jar=j, json={'value': 'ABCD'[k % 4], 'revision': 1, 'request_id': str(uuid.uuid4())})
                                              for a, j in zip(aids2, jars2) for k, q in enumerate(qids)])
            await asyncio.gather(phase('submit_storm_wave2', [call('POST', f'/api/attempts/{a}/submit', jar=j, json={'manual': True}) for a, j in zip(aids2, jars2)]),
                                 phase('board_reads_during_storm', reads(BOARD)))
        pub = ['/api/series/all-india-neet/days', '/api/guides', '/api/public/neet-ug/pyq', '/api/health']
        await phase('public_routes', [call('GET', pub[i % len(pub)]) for i in range(N * 2)])
        out['worker_rss_mb'] = [round(proc_rss_mb(p.pid), 1) for p in procs]
        await client.aclose()
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(10)
            except subprocess.TimeoutExpired:
                p.kill()
        await H.TDB.command('profile', 0)
        await H.tdbmod.client.drop_database(H.TEST_DB)
    # the preview is never read by default; --pictures-from-preview re-reads the TEST p35 paper's crop sizes (read-only), else the recorded numbers carry
    out['pictures'] = pictures() if '--pictures-from-preview' in sys.argv else {**json.loads(OUTF.read_text()).get('pictures', {}), 'source': 'recorded in CAPACITY_91.json'}
    out['measured_at'] = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())
    if compare:
        base = json.loads(OUTF.read_text())
        bad = []
        for name, m in base['paths'].items():
            for k in ('bytes_out_avg', 'db_reads_per_req', 'db_writes_per_req', 'cpu_ms_per_req', 'rps_at_concurrency'):
                a, b = m[k], out['paths'][name][k]
                if max(a, b) > 0 and abs(a - b) / max(a, b) > 0.20 and abs(a - b) > 1:
                    bad.append((name, k, a, b))
        print('COMPARE', 'PASS' if not bad else 'FAIL', bad)
        Path('/tmp/capacity_91_rerun.json').write_text(json.dumps(out, indent=1))
    elif '--write' in sys.argv:
        OUTF.write_text(json.dumps(out, indent=1))
    else:
        Path('/tmp/capacity_91_last.json').write_text(json.dumps(out, indent=1))
    n = len(out['paths']) + 1
    shed = {k: m['codes'].get('503', 0) for k, m in out['paths'].items() if m['codes'].get('503')}
    f = sum((m['requests'] - m['ok'] - m['codes'].get('503', 0)) > 0 or m['codes'].get('503', 0) > 0.05 * m['requests']
            for m in out['paths'].values()) + (out['graded'] != len(aids))
    print('SHED_503 (load shedding, allowed up to 5 % a path)', shed)
    print('GRADING91', json.dumps(out.get('grading')))
    print('CAPACITY91', 'ALL OK' if not f else 'SOME FAILED', json.dumps({k: (v['ok'], v['requests']) for k, v in out['paths'].items()}))
    print(f'TOTAL {n} PASS {n - f} FAIL {f}')
    if f:
        sys.exit(1)


def pictures():
    """Read-only on the preview DB: the TEST p35 paper's real crops (the same files a student's pack is cut from)."""
    from pymongo import MongoClient
    from dotenv import dotenv_values
    env = dotenv_values('/app/backend/.env')
    db = MongoClient(env['MONGO_URL'])[env['DB_NAME']]
    s = db.tejas_sets.find_one({'source': {'$regex': '^Owner-uploaded TEST'}, 'exam': 'NEET UG', 'questions.q_refs.0': {'$exists': True}}, {'questions': 1, 'title': 1, 'id': 1})
    if not s:
        return {'note': 'no TEST paper with pictures on the preview'}
    q_ids = [r['file_id'] for q in s['questions'] for k in ('q_refs', 'c_refs') for r in (q.get(k) or [])]
    s_ids = [r['file_id'] for q in s['questions'] for r in (q.get('s_refs') or [])]
    size = {f['id']: int(f.get('size') or 0) for f in db.tejas_files.find({'id': {'$in': q_ids + s_ids}}, {'id': 1, 'size': 1})}
    qb, sb = sum(size.get(i, 0) for i in q_ids), sum(size.get(i, 0) for i in s_ids)
    return {'paper': s.get('title'), 'questions': len(s['questions']), 'question_pictures': len(q_ids), 'question_picture_bytes': qb,
            'solution_pictures': len(s_ids), 'solution_picture_bytes': sb, 'avg_picture_bytes': round((qb + sb) / max(1, len(q_ids) + len(s_ids)))}


if __name__ == '__main__':
    if '--worker' in sys.argv:
        worker(int(sys.argv[sys.argv.index('--worker') + 1]))
    else:
        asyncio.run(main('--compare' in sys.argv))
