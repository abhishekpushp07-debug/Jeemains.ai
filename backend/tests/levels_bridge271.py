"""TEST-ONLY iteration 271 browser bridge (Phase 1, charan 1e): the real app on 127.0.0.1:8791 bound to an isolated test DB seeded by
tests/levels_iso271.py build() (both level switches Off). Storage in memory, no AI. The test DB is kept (owner's rule); its name is written
to /root/p2/kept_test_dbs.txt. Writes /root/p2/uibridge271/bridge.json (owner and student cookies, 0600).
Run: cd /app/backend && python tests/levels_bridge271.py 900 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, QID, SET, build  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge271', 8791


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        x = await build()
        with open(path, 'w') as f:
            json.dump({'owner': dict(x['own'].cookies), 'student': dict(x['riya'].cookies), 'attempt': x['aid'], 'pyq': x['pyq'], 'misfire': x['maid'],
                       'q7': QID(f'{SET}-q7')}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, x['aid'], flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} levels_bridge271 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
