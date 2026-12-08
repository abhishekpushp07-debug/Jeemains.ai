"""TEST-ONLY 8 Dec 2026, Matched engine pocket 5: the paper's cards come only after the PDF engine (reads what it published, never
changes it). Throw-away isolated DB (dropped at the end); no model call. Proves: a Draft (an unfinished paper) gives no paper card; a Live
paper's every question is one card with Memory / NTA, date and shift; changing one question queues only that one again (the others keep
their reading); a memory-based paper never joins the database cards, an NTA paper does once it is published; nothing of the paper changes.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/paper_cards_iso1208.py
"""
import asyncio
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, paper, staff  # noqa: E402

from tejas import astra  # noqa: E402
from tejas import matched_intake as I  # noqa: E402
from tejas import structure  # noqa: E402

REAL = []
astra._call = lambda *a, **k: REAL.append(1) or (_ for _ in ()).throw(RuntimeError('TEST: no model call allowed'))


async def snap(sid):
    d = await T.tejas_sets.find_one({'id': sid}, {'_id': 0})
    return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()


async def main():
    await structure.seed()
    own = await staff('owner')
    await T.tejas_sets.insert_many([paper('TEST_D1', '2027-01-22', 1, 'memory', status='draft'), paper('TEST_M1', '2027-01-22', 1, 'memory', n=4),
                                    paper('TEST_N1', '2027-01-23', 2, 'nta', n=3)])
    await structure.visibility(force=True)
    before = {s: await snap(s) for s in ('TEST_D1', 'TEST_M1', 'TEST_N1')}
    got = await I.sync()
    check('intake runs', got and got.get('papers') == 2, got)
    check('unfinished: a Draft paper gives no paper card', not await T.tejas_matched_papers.find_one({'_id': 'TEST_D1'})
          and not await T.tejas_matched_reals.count_documents({'paper': 'TEST_D1'}))
    m = await T.tejas_matched_papers.find_one({'_id': 'TEST_M1'}) or {}
    n = await T.tejas_matched_papers.find_one({'_id': 'TEST_N1'}) or {}
    check('paper facts: Memory / NTA, date and shift kept', (m.get('origin'), m.get('date'), m.get('shift'), n.get('origin'), n.get('date'), n.get('shift')) ==
          ('memory', '2027-01-22', 1, 'nta', '2027-01-23', 2), (m, n))
    reals = [r async for r in T.tejas_matched_reals.find({'paper': 'TEST_M1'}).sort('number', 1)]
    check('every question one card, queued for its one reading', len(reals) == 4 and all(r['stage'] == 'queued' and r['ckey'] for r in reals), [r['stage'] for r in reals])
    await T.tejas_matched_reals.update_many({'paper': 'TEST_M1'}, {'$set': {'stage': 'read', 'read': {'at': 1.0, 'stem': 'TEST'}}})
    await T.tejas_sets.update_one({'id': 'TEST_M1', 'questions.id': 'TEST_M1-q2'}, {'$set': {'questions.$.text': 'TEST TEST_M1 question 2 corrected', 'revision': 2}})
    await I.sync()
    rows = [r async for r in T.tejas_matched_reals.find({'paper': 'TEST_M1'})]
    by = {}
    for r in rows:
        by.setdefault(r['qid'], []).append(r['stage'])
    check('one question changed: only that one is read again (old reading set aside), the other 3 keep theirs',
          sorted(by['TEST_M1-q2']) == ['gone', 'queued'] and all(by[f'TEST_M1-q{i}'] == ['read'] for i in (1, 3, 4)), by)
    await own.post('/api/admin/matched/yaad/cards/build', json={})
    secs = {c['locations'][0]['set_id'] async for c in T.tejas_yaad_cards.find({}, {'locations.set_id': 1}) if c.get('locations')}
    check('database: the NTA paper joins once published; the memory-based paper never does', 'TEST_N1' in secs and 'TEST_M1' not in secs and 'TEST_D1' not in secs, secs)
    check('the PDF engine\'s papers unchanged by all of it (except the owner\'s own correction)', before['TEST_D1'] == await snap('TEST_D1')
          and before['TEST_N1'] == await snap('TEST_N1'))
    check('no model call', not REAL)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
