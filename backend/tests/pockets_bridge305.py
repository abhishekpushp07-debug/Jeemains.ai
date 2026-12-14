"""TEST-ONLY iteration 305 browser bridge: the real app on 127.0.0.1:8805 bound to an isolated test DB with the 305 pockets' world
(levels_iso271's students and papers, three released AITS live days for riya / arjun / a third student, Class 11 / 12 on the Physics
chapter tests, a student to mark as a store review account). Storage in memory, no AI. The test DB is kept (/root/p2/kept_test_dbs.txt).
Writes /root/p2/uibridge305/bridge.json (owner and student cookies, 0600). Run: cd /app/backend && python tests/pockets_bridge305.py 1800 &
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn
from levels_iso271 import H, T, build, student
from pockets_iso305 import H_client, friend, uid

from tejas.class_stats import handle as handle_of
from tejas.live_series import SERIES_ID

OUT, PORT = '/root/p2/uibridge305', 8805
CLASSES = {'TEST_P1': 11, 'TEST_P2': 12}   # TEST_PO keeps the app list's class (11); students see these three Physics tests


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        x = await build()
        x['anon'] = H_client()
        await friend(x)
        await T.tejas_chapter_class.insert_many([{'_id': k, 'class_level': v, 'updated_at': time.time(), 'by': 'TEST'} for k, v in CLASSES.items()])
        rv = await student('9811130502')
        with open(path, 'w') as f:
            json.dump({'owner': dict(x['own'].cookies), 'student': dict(x['riya'].cookies), 'pyq_attempt': x['pyq'], 'set_attempt': x['aid'],
                       'cset_attempt': x['caid'], 'arjun_handle': handle_of(SERIES_ID, await uid(x['arjun'])), 'review_id': await uid(rv)}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 1800)
        except TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} pockets_bridge305 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
