"""TEST-ONLY browser bridge (6 Dec 2026): sign-out landing + the homepage sign-in pop-up. The real app on 127.0.0.1:$BRIDGE_PORT bound to
a disposable test DB: the iteration-195 paper (so the homepage has its cards), two TEST students with a known number + PIN, and a TEST
owner with a known email + password. Writes $BRIDGE_OUT/bridge.json (0600). Stopping it (SIGINT or its lifetime) drops only its own DB.
Run: cd /app/backend && BRIDGE_OUT=/tmp/uibridge_so BRIDGE_PORT=8790 python tests/signin_bridge.py 900 &
"""
import asyncio, json, os, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H, client  # noqa: E402
import bcrypt  # noqa: E402
import uvicorn  # noqa: E402

OUT = os.environ['BRIDGE_OUT']
if os.environ.get('BRIDGE_NET_LOG'):  # NeetLive Phase 10: backend outbound recorder (every name looked up / address connected, this process)
    import socket
    _gai, _conn, _log = socket.getaddrinfo, socket.socket.connect, open(os.environ['BRIDGE_NET_LOG'], 'a', buffering=1)

    def _rec_gai(host, *a, **k):
        _log.write(f'dns {host}\n'); return _gai(host, *a, **k)

    def _rec_conn(self, addr):
        _log.write(f'connect {addr}\n'); return _conn(self, addr)
    socket.getaddrinfo, socket.socket.connect = _rec_gai, _rec_conn
PORT = int(os.environ['BRIDGE_PORT'])
PIN = '8261'


async def main():
    path = OUT + '/bridge.json'
    try:
        assert not H.leftover_real_handles()
        os.makedirs(OUT, exist_ok=True)
        await F.build(others=1)
        phones = []
        for n in range(2):
            phone = '95' + str(uuid.uuid4().int)[:8]
            c = client()
            r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': PIN, 'confirm_pin': PIN})
            assert r.status_code == 200, r.text
            await c.put('/api/profile/display-name', json={'name': 'TEST Walk ' + str(n + 1)})
            phones.append(phone)
        email = f'qa-so-owner-{uuid.uuid4().hex[:6]}@example.com'
        pw = 'QaSo!' + uuid.uuid4().hex[:10]
        await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'TEST Owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                           'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
        r = await client().post('/api/auth/login', json={'email': email, 'password': pw})
        assert r.status_code == 200, r.text
        with open(path, 'w') as fh:
            json.dump({'phones': phones, 'pin': PIN, 'owner': {'email': email, 'password': pw}}, fh)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_'), H.TEST_DB  # only ever its own disposable test DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        Path(path).unlink(missing_ok=True)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
