"""TEST-ONLY iteration 275 browser bridge (Phase 2, charan 5): the real app on 127.0.0.1:8795 bound to an isolated test DB seeded by
tests/chapter_iso275.py (levels_iso271's world, card words for TEST_C2, the chapter 9 test sat by riya) with "Tags students ko" On.
Storage in memory, no AI. The test DB is kept (owner's rule); its name is written to /root/p2/kept_test_dbs.txt.
Writes /root/p2/uibridge275/bridge.json (owner and student cookies, 0600). Run: cd /app/backend && python tests/chapter_bridge275.py 900 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter_iso275 import H, C9, QID, SET, analysis, build, flip, seed_aits, seed_c9, seed_rows, sit_n  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge275', 8795


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        x = await build()
        await analysis(x['riya'], x['aid'])
        await seed_rows()
        await seed_aits()
        await seed_c9()
        c9, _ = await sit_n(x['riya'], C9, {1: 'A', 2: 'B', 3: 'C'})
        r = await flip(x['own'], 'tags', True)
        assert r.status_code == 200, r.text[:300]
        with open(path, 'w') as f:
            json.dump({'owner': dict(x['own'].cookies), 'student': dict(x['riya'].cookies), 'attempt': x['aid'], 'c9': c9, 'q1': QID(f'{SET}-q1'), 'q9': QID(f'{SET}-q9')}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, x['aid'], flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} chapter_bridge275 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
