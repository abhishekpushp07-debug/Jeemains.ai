"""TEST-ONLY iteration 264 browser bridge (2027 JEE Main Jan Attempt): the real app on 127.0.0.1:8787 bound to a disposable isolated DB
(storage in memory, no AI, no network). Seeds three built papers of the new type, all Off: 22 Jan Shift 1 memory-based and NTA, and
24 Jan Shift 2 memory-based. Writes /tmp/uibridge264/bridge.json (cookies of the owner and of the student 'riya'; 'anon' has none; 0600).
Stop with SIGINT: its finally drops only its own tejas_isolated_* database.
Run: cd /app/backend && python tests/attempt_bridge264.py 900 &
"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn
from attempt_iso264 import H, T, paper, staff, student

from tejas import structure

OUT, PORT = '/tmp/uibridge264', 8787


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    await structure.seed()
    await T.tejas_sets.insert_many([paper('TEST_M1', '2027-01-22', 1, 'memory', owner_unlive=True), paper('TEST_N1', '2027-01-22', 1, 'nta', n=4, owner_unlive=True),
                                    paper('TEST_M2', '2027-01-24', 2, 'memory', n=2, owner_unlive=True)])
    pyq = paper('TEST_PYQ', '2025-01-22', 1, 'memory', catalog_section_id='jee-main:pyq')  # one PYQ Papers paper, only so the walk can look at that page
    pyq.pop('attempt_origin')
    await T.tejas_sets.insert_one(pyq)
    await structure.visibility(force=True)
    os.makedirs(OUT, exist_ok=True)
    owner, riya = await staff('owner'), await student('9811122964')
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(owner.cookies), 'riya': dict(riya.cookies), 'anon': {}}, f)
    os.chmod(path, 0o600)
    print('READY', H.TEST_DB, flush=True)
    server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
    try:
        await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
    except TimeoutError:
        pass
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # this run's throw-away DB only
        Path(path).unlink(missing_ok=True)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(main())
