"""TEST-ONLY T1 iteration 321 browser bridge: the real app on 127.0.0.1:8797 bound to an isolated test DB with High chance lists
Physics 80 (20 chapters of 4, from the import topic) and Chemistry 8 (2 chapters), both open, Maths closed, daily limit 50, chapter-wise
switch 'all'. Storage in memory, no AI. The test DB is kept (name in /root/p2/kept_test_dbs.txt). Same cookies file as hc_bridge277.
Run only via tests/runners/hc_ui_cw_t1_321.sh (through solo.sh).
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from high_chance_iso277 import H, ADMIN, A, HC, choice, excel, no_ai, opened, page, ready, staff, structure, student, upload  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge277', 8797


async def build():
    A.call_model = no_ai
    choice.reset(); HC.forget()
    await structure.seed()
    own, riya, other = await staff('owner'), await student('9811132101'), await student('9811132102')
    for subject, n, ints, tag in (('Physics', 80, 4, 't1phy'), ('Chemistry', 8, 2, 't1chem')):
        r = await upload(own, subject, {'questions': (f'TEST_hc_{tag}.xlsx', await excel(own, subject, n, ints, tag), 'application/octet-stream')}, 'xlsx')
        assert r.status_code == 202, r.text[:300]
        v = await ready(own, r.json()['id'])
        assert v.get('status') == 'ready' and v.get('count') == n, v
        r = await own.post(f'{ADMIN}/{subject}/add', json={'import_id': v['id'], 'expected_revision': (await page(own))['revision']})
        assert r.status_code == 200, r.text[:300]
    r = await opened(own, P=True, C=True, limit=50)
    assert r.status_code == 200, r.text[:300]
    r = await own.put(f'{ADMIN}/chapterwise', json={'state': 'all', 'expected_revision': (await page(own))['revision']})
    assert r.status_code == 200, r.text[:300]
    return own, riya, other


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        own, riya, other = await build()
        with open(path, 'w') as f:
            json.dump({'owner': dict(own.cookies), 'student': dict(riya.cookies), 'other': dict(other.cookies)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} hc_bridge_t1_321 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
