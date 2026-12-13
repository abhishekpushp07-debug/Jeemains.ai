"""TEST-ONLY Phase 100 I: MongoDB connection-pool sizing per worker, measured. One real uvicorn worker on one disposable NEET DB, the same
student journey (sign-up, start, 3 batch saves, submit, result) with 16 requests in flight (one worker's admission limit), at TEJAS_DB_POOL_SIZE 8 / 16 / 32 (today) / 64.
Records p50 / p95 per step, errors, and the peak MongoDB connections the worker opened (serverStatus, sampled every 100 ms).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/pool_iso100.py"""
import asyncio, json, os, secrets, statistics, subprocess, sys, time, uuid
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_pool100' + secrets.token_hex(3))
sys.path.insert(0, str(HERE))
import httpx  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS  # noqa: E402
from live_day_iso98 import day_paper, qs, item, ist_day  # noqa: E402
from tejas import structure  # noqa: E402

N, PORT, SIZES = int(os.environ.get('POOL_N', '200')), 8990, [8, 16, 32, 64]
INFLIGHT = int(os.environ.get('POOL_INFLIGHT', '16'))   # one worker: below its admission limits (read 16, live 32), so the pool is what varies
BH = {'X-NL-Batch': '1'}
OUT = {}


async def run_size(size, sid):
    env = {**os.environ, 'TEJAS_DB_POOL_SIZE': str(size)}
    pr = subprocess.Popen([sys.executable, '-u', str(HERE / 'capacity_iso91.py'), '--worker', str(PORT)], env=env, cwd=str(HERE.parent),
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(120):
        try:
            if httpx.get(f'http://127.0.0.1:{PORT}/api/health', timeout=2).status_code == 200:
                break
        except Exception:  # noqa: BLE001
            time.sleep(0.5)
    base = (await H.TDB.command('serverStatus'))['connections']['current']
    peak, stop = [base], asyncio.Event()

    async def sample():
        while not stop.is_set():
            peak.append((await H.TDB.command('serverStatus'))['connections']['current'])
            await asyncio.sleep(0.1)
    lat, bad, sem = defaultdict(list), [], asyncio.Semaphore(INFLIGHT)
    questions = qs('POOL')
    async with httpx.AsyncClient(base_url=f'http://127.0.0.1:{PORT}', timeout=60, limits=httpx.Limits(max_connections=100)) as c:
        async def call(op, method, p, **kw):
            async with sem:
                t0 = time.perf_counter(); r = await c.request(method, p, **kw); lat[op].append((time.perf_counter() - t0) * 1000)
            if r.status_code >= 400:
                bad.append((op, r.status_code, r.text[:160]))
            return r
        s = asyncio.create_task(sample())

        async def one(i):
            r = await call('signup', 'POST', '/api/auth/phone/signup', json={'phone': '96' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
            jar = {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())}
            await call('preflight', 'POST', f'/api/sets/{sid}/preflight', json={}, headers=jar)
            r = await call('start', 'POST', f'/api/sets/{sid}/start', json={'start_key': 'pool-' + uuid.uuid4().hex[:10], 'device_checked': True}, headers=jar)
            if r.status_code != 200:
                return
            j = r.json(); aid = j.get('data', j)['id']
            for part in range(3):
                await call('save', 'POST', f'/api/attempts/{aid}/answers/batch', json={'batch_id': str(uuid.uuid4()),
                           'answers': [item(q['id'], q['answer']) for q in questions[part * 20:(part + 1) * 20]]}, headers={**jar, **BH})
            await call('submit', 'POST', f'/api/attempts/{aid}/submit', json={'manual': True}, headers=jar)
            await call('result', 'GET', f'/api/attempts/{aid}/results', headers=jar)
        t0 = time.time()
        try:
            await asyncio.gather(*[one(i) for i in range(N)])
        finally:
            took = time.time() - t0
            stop.set(); await s
            pr.terminate(); pr.wait(10)
    return {'pool': size, 'seconds': round(took, 1), 'errors': len(bad), 'first_errors': bad[:2], 'peak_conns': max(peak) - base,
            'p50': {k: round(statistics.median(v), 1) for k, v in lat.items()}, 'p95': {k: round(sorted(v)[int(len(v) * .95) - 1], 1) for k, v in lat.items()}}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    t = time.time()
    sid = await day_paper(ist_day(t), {'opens_at': t - 3600, 'last_start_at': t + 4 * 3600, 'closes_at': t + 7 * 3600, 'archive_at': t + 8 * 3600}, 'POOL')
    for size in SIZES:
        OUT[size] = await run_size(size, sid)
        print('POOL', json.dumps(OUT[size]), flush=True)
    check('I: every pool size ran the journey with 0 errors', all(v['errors'] == 0 for v in OUT.values()), {k: v['errors'] for k, v in OUT.items()})
    check('I: a worker never opens more MongoDB connections than its pool (+ the monitor sockets)', all(v['peak_conns'] <= k + 4 for k, v in OUT.items()), {k: v['peak_conns'] for k, v in OUT.items()})


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    Path('/root/p2/p100_pool.json').write_text(json.dumps(OUT, indent=1))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
