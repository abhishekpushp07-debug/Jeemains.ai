"""TEST-ONLY iteration 304 browser bridge: the real app on 127.0.0.1:8804 bound to an isolated test DB with tags_made_iso304's world
(levels_iso271's Student Choice paper and chapter test, card words, three published Matched shifts) and "Tags students ko" On.
Storage in memory, no AI. The test DB is kept; its name is written to /root/p2/kept_test_dbs.txt.
Writes /root/p2/uibridge304/bridge.json (owner and student cookies, 0600). Run: cd /app/backend && python tests/tags_bridge304.py 900 &
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn
from tags_made_iso304 import SET, H, T, build, flip, paper, q, seed_aits, seed_rows, seed_shifts

from tejas import choice

OUT, PORT = '/root/p2/uibridge304', 8804


async def main():
    assert not H.leftover_real_handles()
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    try:
        x = await build()
        await seed_rows()
        await seed_aits()
        await seed_shifts()
        r = await flip(x['own'], 'tags', True)
        assert r.status_code == 200, r.text[:300]
        p = await paper(x['cset'])
        num = {z['id']: z['number'] for z in p['questions']}
        t1, t7 = choice.token_of(SET, q(1)), choice.token_of(SET, q(7))
        set_num = {z['id']: z['number'] for z in (await T.tejas_sets.find_one({'id': SET}, {'_id': 0, 'questions': 1}))['questions']}
        with open(path, 'w') as f:
            json.dump({'owner': dict(x['own'].cookies), 'student': dict(x['riya'].cookies), 'cset_attempt': x['caid'], 'set_attempt': x['aid'],
                       't1': t1, 'n1': num[t1], 'n7': num[t7], 'set_n': [set_num[q(n)] for n in (1, 2, 7, 3)]}, f)
        os.chmod(path, 0o600)
        print('READY', H.TEST_DB, x['caid'], flush=True)
        server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
        try:
            await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
        except TimeoutError:
            pass
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} tags_bridge304 {int(time.time())}\n')
        Path(path).unlink(missing_ok=True)
        print('TEST DB KEPT:', H.TEST_DB, flush=True)

asyncio.run(main())
