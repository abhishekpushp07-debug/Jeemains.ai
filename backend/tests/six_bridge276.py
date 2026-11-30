"""TEST-ONLY iteration 276 browser bridge (Phase 2, charan 6): the real app on 127.0.0.1:8796 bound to an isolated test DB seeded by
tests/levels_iso271.py build(), with Random sawaal, "Zyada ×2" and "pakki ginti" On. Storage in memory, no AI. The test DB is kept;
its name is written to /root/p2/kept_test_dbs.txt. Writes /root/p2/uibridge276/bridge.json (owner and student cookies, 0600).
Run: cd /app/backend && python tests/six_bridge276.py 900 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, build  # noqa: E402
from misfire_iso240 import settings  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge276', 8796


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        x = await build()
        r = await settings(x['own'], shuffle=True, shuffle_more=True, shuffle_exact=True, daily_limit=50)
        assert r.status_code == 200, r.text[:300]
        with open(path, 'w') as f:
            json.dump({'owner': dict(x['own'].cookies), 'student': dict(x['riya'].cookies), 'other': dict(x['arjun'].cookies)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} six_bridge276 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
