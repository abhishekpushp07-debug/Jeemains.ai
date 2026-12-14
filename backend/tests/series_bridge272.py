"""TEST-ONLY iteration 272 browser bridge (charan 2): the real app on 127.0.0.1:8792 bound to an isolated test DB with
tests/levels_iso271.py build() and the All India live attempts of tests/series_board_iso272.py (two days out, one not).
The test DB is kept (its name in /root/p2/kept_test_dbs.txt). Writes /root/p2/uibridge272/bridge.json (owner and student cookies, 0600).
Run: cd /app/backend && python tests/series_bridge272.py 900 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, build, H_client  # noqa: E402
from series_board_iso272 import DAYS, live, uid  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge272', 8792


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        x = await build()
        c3 = H_client()
        assert (await c3.post('/api/auth/phone/signup', json={'phone': '9811127301', 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
        A, B, C = await uid(x['riya']), await uid(x['arjun']), await uid(c3)
        t2 = time.time() - 7200
        for u, s in ((A, 100), (B, 120), (C, 100)):
            await live(u, DAYS[0], s, t2 - 86400)
        for u, s, dt in ((A, 50, 100), (B, 30, 50), (C, 40, 200)):
            await live(u, DAYS[1], s, t2 + dt)
        await x['riya'].put('/api/profile/display-name', json={'name': 'Riya Sharma'})
        with open(path, 'w') as f:
            sa = await H.TDB.tejas_attempts.find_one({'user_id': A, 'mode': 'series_live'}, {'_id': 0, 'id': 1})
            json.dump({'owner': dict(x['own'].cookies), 'student': dict(x['riya'].cookies), 'arjun': B, 'attempt': x['aid'], 'series_attempt': sa['id']}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} series_bridge272 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
