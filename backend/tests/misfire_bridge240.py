"""TEST-ONLY iteration 240 browser bridge (Misfire Mock): the real app on 127.0.0.1:8784 bound to a disposable isolated DB
(storage in memory, no AI, no network). Seeds the chapter tests of tests/choice_iso229.py, lets the student 'riya' sit
Physics ch1/ch2, Chemistry ch1 and Maths ch1 (all wrong or left, so Misfire fills), and turns Misfire Mock On.
Writes /tmp/uibridge240/bridge.json (owner and riya cookies, 0600). Stop with SIGINT: drops only its own tejas_isolated_* DB.
Run: cd /app/backend && python tests/misfire_bridge240.py 1500 &
"""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from misfire_iso240 import H, reseed, staff, student, sit, synced, settings, choice  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/tmp/uibridge240', 8784


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    choice.reset()
    await reseed()
    os.makedirs(OUT, exist_ok=True)
    owner, riya = await staff('owner'), await student('9811124011')
    for sid in ('TEST_P1', 'TEST_P2', 'TEST_C1', 'TEST_M1'):
        await sit(riya, sid, {0: 'A'})
    d = await synced(riya)
    r = await settings(owner, misfire=True)
    assert r.status_code == 200, r.text
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(owner.cookies), 'riya': dict(riya.cookies)}, f)
    os.chmod(path, 0o600)
    print('READY', H.TEST_DB, d['open'], flush=True)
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
