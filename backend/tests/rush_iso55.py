"""TEST-ONLY Phase 55b (REQ-371, JRN-345): the measured rush on this preview machine — the real app served by uvicorn on 127.0.0.1:8808 over real
HTTP, bound to a disposable NEET DB (a TEST copy; the preview series is untouched). Set-up (not timed): 1,000 TEST students, one TEST series
paper whose day is open now. Measured: (1) the window-state reads (hub + days, signed out) p50 / p95; (2) 1,000 starts fired inside the first
minute (spread over 50 s, 60 at once at most) — every start must land (one series_live attempt per student, no 5xx, no lost start).
Writes /app/memory/neetlive/CAPACITY_P55.json. A capacity NOTE for Phase 91 — never a 10M claim.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/rush_iso55.py
"""
import asyncio, json, os, statistics, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import paper, RULES  # noqa: E402
from tejas import structure, series_const as SC  # noqa: E402
import httpx  # noqa: E402
import uvicorn  # noqa: E402

PORT, N, SPREAD, AT_ONCE = 8808, int(os.environ.get('RUSH_N', '1000')), 50.0, 60
BASE = f'http://127.0.0.1:{PORT}'
OUT = {'n': N}


def pct(xs, p):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(len(xs) * p))] * 1000, 1) if xs else None


async def signup(c, sem):
    async with sem:
        ph = '93' + str(uuid.uuid4().int)[:8]
        r = await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '8261', 'confirm_pin': '8261'})
        return dict(r.cookies) if r.status_code == 200 else None


async def one_start(jar, sid, delay, sem, lat, codes):
    await asyncio.sleep(delay)
    async with sem, httpx.AsyncClient(base_url=BASE, cookies=jar, timeout=60, headers={'Origin': os.environ['FRONTEND_URL']}) as c:
        t0 = time.perf_counter()
        try:
            await c.post(f'/api/sets/{sid}/preflight', json={})
            r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'rush-' + uuid.uuid4().hex[:10], 'device_checked': True})
            codes.append(r.status_code)
        except Exception as e:   # noqa: BLE001
            codes.append(type(e).__name__)
        lat.append(time.perf_counter() - t0)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own55r')
    sid = await mkset('AITS55r', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                      title='TEST All India NEET · Rush', questions=paper(), rules=dict(RULES), live_enabled=True)
    assert (await own.post(f'/api/admin/master/series/{SC.ID}/assign', json={'kind': 'set', 'id': sid, 'date': '2027-02-01'})).status_code == 200
    assert (await own.put(f'/api/admin/master/series/{SC.ID}', json={'shown': True})).status_code == 200
    n = time.time()
    w = {'opens_at': n - 60, 'last_start_at': n + 7200, 'closes_at': n + 7200 + 10800, 'archive_at': n + 90000}
    await H.TDB.tejas_sets.update_one({'id': sid}, {'$set': {'series_window': w, 'start_at': w['opens_at'], 'end_at': w['closes_at']}})
    server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
    task = asyncio.create_task(server.serve())
    while not server.started:
        await asyncio.sleep(0.1)
    try:
        t0 = time.perf_counter()
        async with httpx.AsyncClient(base_url=BASE, timeout=60, headers={'Origin': os.environ['FRONTEND_URL']}) as c:
            sem = asyncio.Semaphore(20)
            jars = [j for j in await asyncio.gather(*[signup(c, sem) for _ in range(N)]) if j]
        OUT['setup_s'] = round(time.perf_counter() - t0, 1)
        check(f'set-up: {N} TEST students signed up', len(jars) == N, len(jars))
        reads = []
        async with httpx.AsyncClient(base_url=BASE, timeout=30) as c:
            for i in range(300):
                path = '/api/series/all-india-neet' if i % 2 else '/api/series/all-india-neet/days'
                a = time.perf_counter(); r = await c.get(path); reads.append(time.perf_counter() - a)
                if i == 1:
                    OUT['days_cache_control'] = r.headers.get('cache-control')
        OUT['window_state_ms'] = {'p50': pct(reads, 0.5), 'p95': pct(reads, 0.95), 'n': len(reads)}
        check('JRN-345 window-state reads (hub + days, signed out): p95 measured', OUT['window_state_ms']['p95'] is not None, OUT['window_state_ms'])
        days = (await own.get('/api/series/all-india-neet/days'))
        body = days.text
        check('JRN-345 the days answer is public and the same for everyone (Cache-Control public, no personal data)',
              (days.headers.get('cache-control') or '').startswith('public') and not any(k in body for k in ('"phone"', '"email"', '"user_id"')), (days.headers.get('cache-control'), body[:120]))
        lat, codes, sem = [], [], asyncio.Semaphore(AT_ONCE)
        t1 = time.perf_counter()
        await asyncio.gather(*[one_start(j, sid, SPREAD * i / N, sem, lat, codes) for i, j in enumerate(jars)])
        took = time.perf_counter() - t1
        live = await H.TDB.tejas_attempts.count_documents({'set_id': sid, 'mode': 'series_live'})
        OUT['rush'] = {'seconds': round(took, 1), 'ok': codes.count(200), 'codes': {str(k): codes.count(k) for k in set(codes)}, 'attempts_in_db': live,
                       'start_ms': {'p50': pct(lat, 0.5), 'p95': pct(lat, 0.95), 'max': pct(lat, 1.0)}}
        check(f'JRN-345 the rush: {N} starts inside the first minute', took <= 60, OUT['rush'])
        check('JRN-345 no lost start: every student has exactly one series_live attempt, no 5xx', codes.count(200) == N and live == N, OUT['rush'])
    finally:
        server.should_exit = True
        await task
    Path('/app/memory/neetlive/CAPACITY_P55.json').write_text(json.dumps({**OUT, 'when': time.strftime('%Y-%m-%d %H:%M'), 'note':
        'TEST copy on this preview machine (one uvicorn worker, local MongoDB, real HTTP on 127.0.0.1). A capacity note for Phase 91, not a production or 10M claim.'}, indent=1))


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, 'OUT', OUT, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
