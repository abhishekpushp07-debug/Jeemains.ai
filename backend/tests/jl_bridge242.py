"""TEST-ONLY iteration 242 browser bridge (JLive Command tracking): the real app on 127.0.0.1:8785 bound to a disposable isolated DB
(storage in memory, no AI). The collector is MOCKED here (nothing is sent anywhere). Seeds one student 'riya' and writes
/tmp/uibridge242/bridge.json (owner, riya and an empty visitor cookie jar, 0600). Stop with SIGINT: drops only its own DB.
Run: cd /app/backend && python tests/jl_bridge242.py 900 &
"""
import asyncio, json, os, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from misfire_iso240 import H, reseed, staff, student, choice  # noqa: E402
from tejas import jl_track  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/tmp/uibridge242', 8785
os.environ['JLIVE_TRACKING_SECRET_KEY'] = 'TEST_sk_' + uuid.uuid4().hex


class Fake:
    status_code = 200

    def __init__(self, body):
        self._body = body

    def json(self):
        return self._body


async def fake_post(path, body, secret, timeout=2):
    if path == '/referral/code':
        return Fake({'code': 'AB12CD34', 'link': 'https://jeelive.ai/?ref=AB12CD34'})
    return Fake({'results': [{'event_id': e['event_id'], 'status': 'accepted'} for e in body['events']]})

jl_track.post = fake_post


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    choice.reset()
    await reseed()
    os.makedirs(OUT, exist_ok=True)
    owner, riya = await staff('owner'), await student('9811124211')
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(owner.cookies), 'riya': dict(riya.cookies), 'anon': {}}, f)
    os.chmod(path, 0o600)
    print('READY', H.TEST_DB, flush=True)
    server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
    try:
        await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
    except asyncio.TimeoutError:
        pass
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # this run's throw-away DB only
        Path(path).unlink(missing_ok=True)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
