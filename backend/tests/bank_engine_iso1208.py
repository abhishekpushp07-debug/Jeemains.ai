"""TEST-ONLY 8 Dec 2026, Matched engine pocket 6: a real paper's questions against the whole database, owner-only. Throw-away isolated
DB (dropped at the end); both checkers are scripts (no paid call). Proves: a card of another exam is never a candidate; nor is a card
students could not see before the shift, nor the paper itself; a memory-based paper never gets "Same question" (an NTA one can); two
checkers who differ give the lower grade; the same input twice gives the same grade with no new call; when the database grows only the new
card is checked (each pair once); once the database reading is in use, this worker never reads cards itself.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/bank_engine_iso1208.py
"""
import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check  # noqa: E402

from tejas import astra  # noqa: E402
from tejas import bank_match as BM  # noqa: E402
from tejas import matched_grade as G  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

REAL, CALLS = [], []
astra._call = lambda *a, **k: REAL.append(1) or (_ for _ in ()).throw(RuntimeError('TEST: no real model call allowed'))
FP = {'F1': 'thin lens image distance', 'F2': 'object before a convex lens', 'F3': 'NUMBERS', 'F4': 'image position', 'F5': 'VALUE',
      'F6': 'lens formula sign convention', 'F7': 'apply the lens formula', 'F8': 'one over f', 'F9': 'none', 'F10': 'STANDARD'}
PATHS = [{'family': 'TEST Ray Optics', 'topic': 'Lenses', 'subtopic_family': 'Thin lens'}]
WORDS = sorted(G.words('convex lens focal length object distance image distance thin lens formula'))
DIFFER = {'card': None}


def deep_item(k, close=False):
    v = {f: {'v': 'SAME', 'why': 'TEST'} for f in G.WEIGHTS}
    if close:
        v['concept'] = {'v': 'CLOSE', 'why': 'TEST'}
    return {'card_id': k, 'verdicts': v, 'same_data': True, 'transfer': 'DIRECT', 'visual_checked': True, 'differences': []}


def opus(system, text):
    d = json.loads(text)
    if system == BM.SHORTLIST:
        ids = [line.split(' | ')[0] for line in d['cards']]
        CALLS.append(('shortlist', tuple(sorted(ids))))
        return {'picks': [{'card_id': k, 'why': 'TEST'} for k in ids], 'none_reason': None}, {'model': 'TEST-opus'}
    ids = [c['card_id'] for c in d['DATABASE']]
    CALLS.append(('deep1', tuple(sorted(ids))))
    return {'pairs': [deep_item(k) for k in ids]}, {'model': 'TEST-opus'}


def second(system, text, images):
    ids = [c['card_id'] for c in json.loads(text)['DATABASE']]
    CALLS.append(('deep2', tuple(sorted(ids))))
    return {'pairs': [deep_item(k, close=k == DIFFER['card']) for k in ids]}, {'model': 'TEST-astra'}


YR.CALLS['opus'], YR.CALLS['second'] = opus, second
BEFORE = time.mktime((2027, 1, 1, 0, 0, 0, 0, 0, 0))
AFTER = time.mktime((2027, 1, 25, 0, 0, 0, 0, 0, 0))


def ycard(cid, exam='jee-main', seen=BEFORE, set_id='TEST_PYQ', words=WORDS):
    return {'_id': cid, 'subject': 'Physics', 'type': 'mcq', 'text': f'QA {cid} convex lens', 'options': ['1', '2', '3', '4'], 'answer': ['B'], 'exam': exam,
            'words': words, 'numbers': ['20', '30'], 'gone': False, 'sections': ['PYQ'], 'order': 0, 'visible_from': seen,
            'locations': [{'section': 'PYQ', 'set_id': set_id, 'question_id': cid + '-q', 'title': 'QA', 'number': 1, 'visible_from': seen, 'label': 'QA'}],
            'read': {'state': 'done', 'fingerprint': FP, 'words': WORDS, 'paths': PATHS, 'alt_families': []}}


def real(rid, paper):
    return {'_id': rid, 'paper': paper, 'set_id': paper, 'qid': rid + '-q', 'number': 1, 'subject': 'Physics', 'format': 'mcq', 'answer': 'B', 'stage': 'read',
            'read': {'at': 1.0, 'stem': 'A convex lens of focal length 20 cm, object at 30 cm', 'options': ['1', '2', '3', '4'], 'visual': {}, 'fingerprint': FP,
                     'paths': PATHS, 'alt_families': [], 'words': WORDS, 'solution': {'answer': 'B'}}}


async def pairs_of(paper):
    return {p['card']: p async for p in T.tejas_bank_pairs.find({'paper': paper})}


async def main():
    await T.tejas_matched_settings.update_one({'_id': 'settings'}, {'$set': {'ai_on': False}}, upsert=True)
    await T.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True, 'reader': 'db'}}, upsert=True)
    await T.tejas_yaad_cards.insert_many([ycard('YTEST00000000000000001'), ycard('YTEST00000000000000002'), ycard('YTEST0000000000000NEET', exam='neet'),
                                          ycard('YTEST0000000000000LATE', seen=AFTER), ycard('YTEST0000000000000SELF', set_id='TEST_M1'),
                                          {**ycard('YTEST000000000000UNRD'), 'read': {'state': 'unread'}}])
    await T.tejas_matched_papers.insert_many([{'_id': 'TEST_M1', 'origin': 'memory', 'date': '2027-01-22', 'shift': 1, 'on': True, 'title': 'QA M1', 'questions': 1},
                                              {'_id': 'TEST_N1', 'origin': 'nta', 'date': '2027-01-23', 'shift': 1, 'on': True, 'title': 'QA N1', 'questions': 1}])
    await T.tejas_matched_reals.insert_many([real('TEST_M1-r1', 'TEST_M1'), real('TEST_N1-r1', 'TEST_N1')])
    DIFFER['card'] = 'YTEST00000000000000002'
    await BM.drain()
    m, n = await pairs_of('TEST_M1'), await pairs_of('TEST_N1')
    cands = {c['card'] for b in [b async for b in T.tejas_bank_reals.find({})] for c in b.get('candidates') or []}
    own = {c['card'] for c in (await T.tejas_bank_reals.find_one({'paper': 'TEST_M1'}) or {}).get('candidates') or []}
    check('exam wall: the card of another exam is never a candidate', 'YTEST0000000000000NEET' not in cands and 'YTEST0000000000000NEET' not in m, cands)
    check('before the shift only: a card seen after the shift and the paper\'s own question are never candidates', 'YTEST0000000000000LATE' not in cands
          and 'YTEST0000000000000SELF' not in own and own, (cands, own))
    check('memory-based paper: never "Same question" (all-same pair stays at Twin)', m.get('YTEST00000000000000001', {}).get('grade') == 'B', {k: v.get('grade') for k, v in m.items()})
    check('NTA paper: an all-same pair is "Same question"', n.get('YTEST00000000000000001', {}).get('grade') == 'A', {k: v.get('grade') for k, v in n.items()})
    p2 = n.get('YTEST00000000000000002', {})
    check('two checkers differ: the lower grade stands, both verdicts kept', p2.get('grade') == G.combine(p2['model1']['grade'], p2['model2']['grade'])[0]
          and G.GRADES.index(p2['grade']) >= G.GRADES.index(p2['model2']['grade']) and p2['model1']['grade'] == 'A' and p2['grade'] != 'A', p2.get('grade'))
    check('audit trail on the pair: both checkers, rule version', p2.get('model1', {}).get('model') == 'TEST-opus' and p2.get('model2', {}).get('model') == 'TEST-astra'
          and p2.get('rule_version') == G.RULE, {k: p2.get(k) for k in ('rule_version',)})
    same = all(G.grade(p['model1']['verdicts'], p['model1']['same_data'], p['model1']['transfer'], memory_based=paper == 'TEST_M1')[1] == p['model1']['grade']
               for paper, ps in (('TEST_M1', m), ('TEST_N1', n)) for p in ps.values())
    check('same input, same grade: every stored verdict grades to the very same grade again', same)
    check('the unread card came by its words; the worker read no card itself (database reading in use)',
          (await T.tejas_yaad_cards.find_one({'_id': 'YTEST000000000000UNRD'}))['read']['state'] == 'unread' and not any(c[0] == 'read' for c in CALLS))
    n_calls, stamp = len(CALLS), {k: v['updated_at'] for k, v in m.items()}
    await BM.drain()
    check('again on the same input: no call at all, every grade as it was', len(CALLS) == n_calls and {k: v['updated_at'] for k, v in (await pairs_of('TEST_M1')).items()} == stamp)
    await T.tejas_yaad_cards.insert_one(ycard('YTEST00000000000000003'))
    await BM.drain()
    new = CALLS[n_calls:]
    check('the database grows: only the new card is shortlisted and checked (each pair once)', new and all(c[1] == ('YTEST00000000000000003',) for c in new)
          and {k: v['updated_at'] for k, v in (await pairs_of('TEST_M1')).items() if k != 'YTEST00000000000000003'} == stamp, new)
    check('no real model call', not REAL)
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
