"""TEST-ONLY iteration 302 (T1) copy of the 280 bridge + two held cards (M01-Q02 new version, M01-Q05 copies differ). Original: iteration 280 browser bridge (charan 10, Matched machine): the real app on 127.0.0.1:8799 bound to a disposable isolated DB;
both AI models are scripts (no paid call). Seeds the AITS cards of tests/matched_machine_iso280.py, one 2027 Jan Attempt NTA paper of 12
questions (read and checked), the old PYQ paper 21 Jan 2026 Shift 1 by hand with the pack's 3 hand grades (rehearsal), aim 3 / floor 2,
and one run of the second checker (switched Off again). Writes /tmp/uibridge280/bridge.json (owner cookie, 0600).
Stop with SIGINT: its finally drops only its own tejas_isolated_* database.
Run: cd /app/backend && python tests/matched_machine_bridge280.py 900 &
"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn
from attempt_iso264 import H, T, paper, staff
from matched_intake_iso266 import SCRIPT, auto, q
from matched_iso246 import SAME, settle
from matched_machine_iso280 import NINETY, TWO, second
from matched_pairs_iso268 import CARDS, CLOSE, OTHER, TAGS, scripted
from matched_held_iso301 import seed_records

from tejas import matched_ai as A
from tejas import matched_pairs as MP
from tejas import matched_store as S
from tejas import structure

OUT, PORT = '/tmp/uibridge302', 8800


async def turn(**kw):
    await S.save_settings(kw, (await S.settings())['revision'], 'TEST')


async def main():
    assert not H.leftover_real_handles()
    A.call_model, A.call_second = scripted, second   # no paid call, ever
    await H.tdbmod.indexes()
    await structure.seed()
    await S.col('cards').insert_many([*CARDS, TWO])
    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'), q('TEST_N1', 6): ('Ray Optics', 'Lenses', 'Lens maker formula', 'kappa lambda sigma theta'),
                 q('TEST_N1', 9): ('Electrostatics', 'Gauss law', 'Flux through a surface', 'gauss flux charge enclosed'),
                 q('TEST_N1', 1): ('Mole Concept', 'Stoichiometry', 'Limiting reagent', 'moles limiting reagent excess'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor'),
                 q('TEST_OLD', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'),
                 q('TEST_OLD', 9): ('Electrostatics', 'Coulomb law', 'Force between charges', 'charge force coulomb')})
    SCRIPT['pick'].update({q('TEST_N1', 3): 'AITS-M01-Q01', q('TEST_N1', 1): 'AITS-M01-Q26', q('TEST_N1', 2): 'AITS-M01-Q51'})
    SCRIPT['verdict'].update({'AITS-M01-Q01': (SAME, True, 'DIRECT'), 'AITS-M01-Q26': (OTHER, False, 'NO'), 'AITS-M01-Q51': (CLOSE, False, 'NO'),
                              'AITS-M01-Q03': (NINETY, True, 'DIRECT')})
    old = paper('TEST_OLD', '2027-01-21', 1, 'memory', n=9, catalog_section_id='jee-main:pyq', pyq_year=2027)   # a 2027 PYQ by hand (5 Dec: 2025 / 2026 are database only)
    old.pop('attempt_origin')
    await T.tejas_sets.insert_many([paper('TEST_N1', '2027-01-22', 1, 'nta', n=12), old])
    await structure.visibility(force=True)
    await turn(aim=3, floor=2)
    owner = await staff('owner')
    await seed_records()
    rj = await owner.post('/api/admin/matched/join')
    assert rj.status_code == 200 and rj.json()['held'] == 2, rj.text
    await auto(owner)
    await settle()
    r = await owner.post('/api/admin/matched/papers', json={'set_id': 'TEST_OLD', 'origin': 'memory'})
    assert r.status_code == 200, r.text
    await settle()
    await S.col('reference').update_one({'_id': 'current'}, {'$set': {'rehearsal': [
        {'n': 3, 'subject': 'Physics', 'family': 'Ray Optics', 'summary': 'TEST thin lens', 'grade': 'B', 'card': 'M01-Q01'},
        {'n': 9, 'subject': 'Physics', 'family': 'Electrostatics', 'summary': 'TEST coulomb', 'grade': 'C2', 'card': 'M01-Q04'},
        {'n': 5, 'subject': 'Mathematics', 'family': 'TEST', 'summary': 'TEST no pair', 'grade': 'B', 'card': ''}]}}, upsert=True)
    await turn(second_on=True)
    await settle()
    await turn(second_on=False)
    MP.forget()
    os.makedirs(OUT, exist_ok=True)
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
