"""TEST-ONLY iteration 244 browser bridge: the real app on 127.0.0.1:8785 bound to a disposable isolated DB with the chapter tests of
tests/choice_iso229.py, the ratio time applied. Writes /tmp/uibridge244/bridge.json (cookie of the student 'riya', 0600).
Stop with SIGINT: its finally drops only its own tejas_isolated_* database. Run: cd /app/backend && python tests/chapter_time_bridge244.py 900 &
"""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, seed, student  # noqa: E402
import uvicorn  # noqa: E402
from tejas.chapter_time import apply_ratio  # noqa: E402

OUT, PORT = '/tmp/uibridge244', 8785


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    await seed()
    await apply_ratio()
    os.makedirs(OUT, exist_ok=True)
    riya = await student('9811124411')
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'riya': dict(riya.cookies)}, f)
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
