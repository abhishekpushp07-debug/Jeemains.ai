"""TEST-ONLY iteration 244 browser bridge: the real app on 127.0.0.1:8786 bound to a disposable isolated DB with one JEE Main Physics
chapter book (chapters of 50, 16 and 75 questions, organiser scripted). Writes /tmp/uibridge244b/bridge.json (owner cookie + book id, 0600).
Stop with SIGINT: its finally drops only its own tejas_isolated_* database. Run: cd /app/backend && python tests/book_time_bridge244.py 600 &
"""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter_time_edge_245 import H, staff, upload, fake_result  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/tmp/uibridge244b', 8786


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    from tejas import structure
    await structure.seed()
    owner = await staff('owner')
    book, _ = await upload(owner, fake_result('JEE Main', 'Physics', [50, 16, 75]))
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(owner.cookies), 'book': book['id']}, f)
    os.chmod(path, 0o600)
    print('READY', H.TEST_DB, flush=True)
    server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
    try:
        await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 600)
    except asyncio.TimeoutError:
        pass
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # this run's throw-away DB only
        Path(path).unlink(missing_ok=True)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
