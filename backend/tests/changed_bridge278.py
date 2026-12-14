"""TEST-ONLY iteration 278 browser bridge (Phase 2, charan 8): the real app on 127.0.0.1:8798 bound to an isolated test DB with the
"Badle hue sawaal" Drafts of tests/changed150_iso278.py (AITS paper Mock 01-49, the old chapter-wise test, Organic Mix 1 / 2 / 3), Matched's
old cards, and "Jod banao" pressed once. Storage in memory, no AI. The test DB is kept; its name is written to /root/p2/kept_test_dbs.txt.
Writes /root/p2/uibridge278/bridge.json (owner cookies, 0600) and sheet.xlsx (the owner's 150-row sheet).
Run: cd /app/backend && python tests/changed_bridge278.py 1200 &
"""
import asyncio, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from changed150_iso278 import H, A, CHANGED, LINKS, choice, no_ai, reseed, seed, sheet, staff  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge278', 8798


async def build():
    A.call_model = no_ai
    choice.reset()
    await reseed()
    await seed()
    own = await staff('owner')
    r = await own.post(LINKS + '/run')
    assert r.status_code == 200 and r.json()['badle']['offers_total'] == 150, r.text[:300]
    return own


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        own = await build()
        Path(OUT + '/sheet.xlsx').write_bytes(sheet(CHANGED))
        with open(path, 'w') as f:
            json.dump({'owner': dict(own.cookies)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} changed_bridge278 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
