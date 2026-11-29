"""TEST-ONLY iteration 273 browser bridge (charan 3): the real app on 127.0.0.1:8793 bound to an isolated test DB with
tests/levels_iso271.py build() and two TEST students (one for the desktop walk, one for the phone walk) who delete their accounts.
The test DB is kept (its name in /root/p2/kept_test_dbs.txt). Writes /root/p2/uibridge273/bridge.json (cookies, 0600).
Run: cd /app/backend && python tests/account_bridge273.py 900 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, build, H_client  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge273', 8793
PHONES = {'desk': '9811127321', 'mob': '9811127322'}


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        x = await build()
        info = {'owner': dict(x['own'].cookies), 'anon': {}, 'ids': {}, 'phones': PHONES}
        for size, phone in PHONES.items():
            c = H_client()
            r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})
            assert r.status_code == 200, r.text
            await c.put('/api/profile/display-name', json={'name': 'TEST Delete ' + size})
            info[size] = dict(c.cookies)
            info['ids'][size] = (await c.get('/api/auth/session')).json()['user']['id']
        with open(path, 'w') as f:
            json.dump(info, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} account_bridge273 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
