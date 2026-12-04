"""TEST-ONLY pocket 1C.5 (4 Dec) browser bridge: the real app on 127.0.0.1:8807 bound to an isolated test DB with bank327's Yaad
fixtures, one published shift (TEST_abh, 3 questions) and one finished Abhyaas run of it. Stand-in AI (bank327's), no real AI, memory
storage. The test DB is kept. Writes /root/p2/uibridge1c5/bridge.json (owner cookies, 0600).
Run via tests/runners/abh_ui1c5.sh
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from abhyaas1c4 import X2, X3  # noqa: E402
from book_publishing_iso170 import H, mkstaff  # noqa: E402
from tejas import abhyaas as AB  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402
import uvicorn  # noqa: E402

OUT, PORT = '/root/p2/uibridge1c5', 8807
ADM = '/api/admin/matched'


async def build():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    own, _ = await mkstaff('owner', 'ui1c5')
    await B.fixtures()
    await H.TDB.tejas_sets.insert_one({'id': 'TEST_abh', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'pyq', 'published_at': B.BEFORE,
                                       'title': 'JEE Main PYQ \u00b7 04 Apr 2026 \u00b7 Shift 1',
                                       'questions': [B.q('x1', 1, B.PROJ, ['2 s', '4 s', '6 s', '8 s'], 'B'), B.q('x2', 2, X2, ['15 cm', '30 cm', '45 cm', '60 cm'], 'B'),
                                                     B.q('x3', 3, X3, ['1', '2', '3', '4'], 'B')]})
    await own.post(ADM + '/yaad/sync')
    r = B.J(await own.post(ADM + '/abhyaas/TEST_abh/start'))
    for _ in range(200):
        if (await H.TDB.tejas_abhyaas_runs.find_one({'_id': r['run']}))['status'] == 'done' and not AB._state['running']:
            break
        await asyncio.sleep(0.05)
    return own


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        own = await build()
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
            kept.write(f'{H.TEST_DB} abh_bridge1c5 {int(time.time())}\n')


if __name__ == '__main__':
    asyncio.run(main())
