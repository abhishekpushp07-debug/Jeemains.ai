"""TEST-ONLY iteration 266 browser bridge (Pocket 4): the real app on 127.0.0.1:8788 bound to a disposable isolated DB; the AI is a
script (no paid call). Seeds four AITS cards and the website's Jod of Mock 01, three built papers of the 2027 Jan Attempt (22 Jan
Shift 1 memory-based and NTA, both Live; 24 Jan Shift 2 memory-based, Off, whose Q2 stops at the shortlist until "Dobara") and one old
PYQ paper. Nothing is taken into Matched here: the page does that by itself. Writes /tmp/uibridge266/bridge.json (owner cookie, 0600).
Stop with SIGINT: its finally drops only its own tejas_isolated_* database.
Run: cd /app/backend && python tests/matched_intake_bridge266.py 900 &
"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn
from attempt_iso264 import H, T, paper, staff
from matched_intake_iso266 import SCRIPT, fake, q, seed_cards, seed_jod

from tejas import matched_ai as A
from tejas import structure

OUT, PORT = '/tmp/uibridge266', 8788


async def main():
    assert not H.leftover_real_handles()
    A.call_model = fake   # no paid call, ever
    await H.tdbmod.indexes()
    await structure.seed()
    await seed_cards()
    await seed_jod('TEST-run-ui')
    old = paper('TEST_OLD', '2026-01-21', 1, 'memory', n=2, catalog_section_id='jee-main:pyq', pyq_year=2026)
    old.pop('attempt_origin')
    await T.tejas_sets.insert_many([paper('TEST_M1', '2027-01-22', 1, 'memory', n=4), paper('TEST_N1', '2027-01-22', 1, 'nta', n=4),
                                    paper('TEST_M2', '2027-01-24', 2, 'memory', owner_unlive=True), old])
    await structure.visibility(force=True)
    SCRIPT['fail'] = {('short', q('TEST_M2', 2)): 2}
    SCRIPT['pick'] = {q('TEST_N1', 1): 'AITS-M01-Q26', q('TEST_M2', 3): 'AITS-M01-Q01'}
    os.makedirs(OUT, exist_ok=True)
    owner = await staff('owner')
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(owner.cookies)}, f)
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
