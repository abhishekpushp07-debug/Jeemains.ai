"""TEST-ONLY browser bridge for Run Your Institute pocket 1: the real app on 127.0.0.1:$BRIDGE_PORT bound to a disposable test DB, with the
iteration-195 paper (so Home has its cards), the institute switch set to "all", three TEST students (number + PIN) and a TEST owner login.
Writes $BRIDGE_OUT/bridge.json (0600). Stopping it (SIGINT or its lifetime) drops only its own DB.
Run: cd /app/backend && bash tests/runners/institute_ui.sh ui_institute_p1"""
import asyncio, json, os, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as F  # noqa: E402
from book_publishing_iso170 import H, client  # noqa: E402
import bcrypt  # noqa: E402
import uvicorn  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_store as S  # noqa: E402

OUT = os.environ['BRIDGE_OUT']
PORT = int(os.environ['BRIDGE_PORT'])
PIN = '8261'


async def main():
    path = OUT + '/bridge.json'
    try:
        assert not H.leftover_real_handles(), H.leftover_real_handles()  # refuse to serve if any handle still points at the real database
        os.makedirs(OUT, exist_ok=True)
        await F.build(others=1)
        await institute.indexes()   # every institute index, as server start-up builds them
        await S.flags.update_one({'_id': S.FLAG}, {'$set': {'mode': 'all'}}, upsert=True)
        extra = __import__(os.environ['BRIDGE_EXTRA']) if os.environ.get('BRIDGE_EXTRA') else None
        if extra:   # a walk's own extra fixtures, in this same disposable DB
            await extra.seed(F, H)
        phones, clients = [], []
        for n in range(int(os.environ.get('BRIDGE_PHONES', '3'))):
            phone = '95' + str(uuid.uuid4().int)[:8]
            c = client()
            r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': PIN, 'confirm_pin': PIN})
            assert r.status_code == 200, r.text
            await c.put('/api/profile/display-name', json={'name': 'TEST Coach ' + str(n + 1)})
            phones.append(phone); clients.append(c)
        more = await extra.after(clients, phones, F, H) if extra and hasattr(extra, 'after') else {}   # fixtures that need the signed-in accounts
        email = f'qa-inst-owner-{uuid.uuid4().hex[:6]}@example.com'
        pw = 'QaInst!' + uuid.uuid4().hex[:10]
        await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'TEST Owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                           'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
        with open(path, 'w') as fh:
            json.dump({'phones': phones, 'pin': PIN, 'owner': {'email': email, 'password': pw}, **more}, fh)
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
