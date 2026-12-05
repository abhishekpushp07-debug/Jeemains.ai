"""TEST-ONLY (5 Dec, JEE Guides) browser bridge: the real app on 127.0.0.1:$BRIDGE_PORT (default 8784) with a disposable DB holding
one owner and three TEST guides (two published, one draft), saved through the owner's own API. Cookies in $BRIDGE_OUT/bridge.json (0600).
The DB is dropped when it stops. Run: cd /app/backend && python tests/guides_bridge.py 900 &
"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, mkstaff  # noqa: E402
import uvicorn  # noqa: E402

OUT = os.environ.get('BRIDGE_OUT', '/tmp/uibridge_g1')
PORT = int(os.environ.get('BRIDGE_PORT', '8784'))
TEXTS = [
    ("slug: test-mock-score-leak\npractice: Free JEE Main mock tests | /jee-main/free-mock-tests\n# TEST Where your mock score leaks\n"
     "First paragraph with **bold words** and [PYQ papers](/jee-main/pyq).\n## Where marks go\n- Silly errors\n- Time sinks\n1. Sit the mock\n2. Review it\n"
     "Closing paragraph <script>alert(1)</script> stays text.\n", True),
    ("# TEST Two pass mock strategy\nPass one paragraph that explains the plan in a few words.\n## Pass two\nSecond pass paragraph.\n", True),
    ("slug: test-draft-guide\n# TEST Draft guide\nThis one is still a draft paragraph.\n", False),
]


async def main():
    path = OUT + '/bridge.json'
    try:
        assert not H.leftover_real_handles()
        os.makedirs(OUT, exist_ok=True)
        own, _ = await mkstaff('owner', 'g1')
        for text, publish in TEXTS:
            r = await own.post('/api/admin/guides', json={'text': text, 'publish': publish}); assert r.status_code == 200, r.text
        with open(path, 'w') as fh:
            json.dump({'owner': dict(own.cookies), 'anon': {}}, fh)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except asyncio.TimeoutError:
            pass
    finally:
        if H.TEST_DB.startswith('tejas_isolated_book170_') and H.TEST_DB != os.environ.get('DB_NAME'):  # only this run's own throwaway DB
            await H.tdbmod.client.drop_database(H.TEST_DB)
            print('dropped', H.TEST_DB, flush=True)
        Path(path).unlink(missing_ok=True)

asyncio.run(main())
