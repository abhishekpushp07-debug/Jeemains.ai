"""TEST-ONLY iteration 301: Matched holds a card whose address holds another question now. Where the owner called the AITS paper's
question a new version ("Inhe purana version maano") or the copies at the address differ (record in review), the card is joined to
nothing and paired with nothing: not by tags, not by the AI's shortlist, not by "Khud jodo", not by the second checker; the owner sees why.
When the address is one question again the card comes back with its pairs. Level aur Tags is not part of this pocket.
Throw-away isolated DB (dropped at the end); storage mocked; the AI is a script (no paid call, ever).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_held_iso301.py
"""
import asyncio
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, err, paper, staff, student  # noqa: E402
from matched_intake_iso266 import CALLS, SCRIPT, auto, q  # noqa: E402
from matched_iso246 import SAME, settle  # noqa: E402
from matched_pairs_iso268 import CARDS, OTHER, TAGS, scripted  # noqa: E402

from tejas import matched_ai as A  # noqa: E402
from tejas import matched_engine as E  # noqa: E402
from tejas import matched_pairs as MP  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas import structure  # noqa: E402

M = '/api/admin/matched'
SID = 'TEST_AITS_M01'


def rec(c, **extra):
    b, qid = c['brief'], f"{SID}-q{c['q']}"
    return {'_id': c['_id'] + '-rec', 'exam_slug': 'jee-main', 'series': 'AITS Mock', 'mock': c['mock'], 'q': c['q'], 'address': f"AITS Mock 01 / Q{c['q']}",
            'type': 'mcq', 'answer': b['printed_answer'], 'subject': b['subject'], 'text': f"TEST AITS M1 Q{c['q']} words",
            'words_sha': hashlib.sha1(f"w1-{c['q']}".encode()).hexdigest(), 'has_paper': True, 'state': 'paper',
            'places': [{'side': 'paper', 'set_id': SID, 'qid': qid}], **extra}


async def seed_records():
    """Mock 01 on the website: Q2 is a new version (the owner's decision), Q5's copies differ (review), the rest are one question each."""
    mine = [c for c in CARDS if c['mock'] == 1]
    await T.tejas_sets.insert_one({'id': SID, 'title': SID, 'exam': 'JEE Main', 'test_kind': 'series', 'questions': [
        {'id': f"{SID}-q{c['q']}", 'number': c['q'], 'type': 'mcq', 'subject': c['brief']['subject'], 'text': f"TEST AITS M1 Q{c['q']}", 'answer': 'B'} for c in mine]})
    extra = {2: {'version': 'new', 'state': 'linked'}, 5: {'state': 'review', 'problems': [{'code': 'words', 'say': 'TEST copies differ'}]}}
    await T.tejas_question_records.insert_many([rec(c, **extra.get(c['q'], {})) for c in mine])


async def get(c, path, **params):
    r = await c.get(M + path, params=params)
    assert r.status_code == 200, (path, r.status_code, r.text[:300])
    return r.json()


async def link(key):
    return (await S.col('cards').find_one({'_id': key}, {'link': 1}))['link']


async def main():
    A.call_model = scripted   # before any request: the app may start its worker by itself
    await structure.seed()
    await S.col('cards').insert_many(CARDS)
    await seed_records()
    own, kid = await staff('owner'), await student('9812300301')
    q2, q5 = R.card_key(1, 2), R.card_key(1, 5)

    # A. the join holds the two cards and says why
    r = await own.post(M + '/join')
    j = r.json()
    check('A. join: 5 attached, 2 held (sawaal badla / copies alag), 1 waiting (mock 2 not on the website), none on a lock',
          r.status_code == 200 and (j['attached'], j['held'], j['waiting'], j['review']) == (5, 2, 1, 0), err(r))
    l2, l5 = await link(q2), await link(q5)
    check('A. the new-version address: held, with the owner\'s words; the record is named but nothing is read from it',
          l2['state'] == 'held' and [p['code'] for p in l2['problems']] == ['changed'] and 'badal gaya' in l2['problems'][0]['say'] and l2['record'] == q2 + '-rec', l2)
    check('A. the address whose copies differ: held until the owner decides in Jod', l5['state'] == 'held' and [p['code'] for p in l5['problems']] == ['differs']
          and 'Aap dekhiye' in l5['problems'][0]['say'], l5)
    check('A. a normal address is attached as before', (await link(R.card_key(1, 1)))['state'] == 'attached')
    issues = {(i['card'], i['code']) async for i in S.col('issues').find({'kind': 'lock'}, {'card': 1, 'code': 1})}
    check('A. each held card has an issue for the owner', {(q2, 'changed'), (q5, 'differs')} <= issues, issues)
    s = await get(own, '/summary')
    check('A. summary: 2 "Sawaal badla, card ruka", waiting does not count them', (s['cards'].get('held'), s['cards']['waiting'], s['cards']['attached']) == (2, 1, 5), s['cards'])
    held = await get(own, '/cards', state='held')
    waiting = await get(own, '/cards', state='waiting')
    check('A. Cards filter: "held" lists the 2, "waiting" only the 1', sorted(i['key'] for i in held['items']) == [q2, q5] and [i['key'] for i in waiting['items']] == [R.card_key(2, 1)],
          (held['total'], waiting['total']))
    r = await own.post(M + '/join')
    check('A. a second join changes no link and keeps the 2 held', r.status_code == 200 and r.json()['changed'] == 0 and r.json()['held'] == 2, err(r))

    # B. one NTA paper: the held cards pair with nothing
    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'), q('TEST_N1', 6): ('Ray Optics', 'Lenses', 'Lens maker formula', 'kappa lambda sigma theta'),
                 q('TEST_N1', 9): ('Electrostatics', 'Gauss law', 'Flux through a surface', 'gauss flux charge enclosed'),
                 q('TEST_N1', 1): ('Mole Concept', 'Stoichiometry', 'Limiting reagent', 'moles limiting reagent excess'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor'),
                 q('TEST_N1', 5): ('Waves', 'Beats', 'Beat frequency', 'beats frequency tuning fork omega test')})
    SCRIPT['pick'] = {q('TEST_N1', 3): 'AITS-M01-Q01', q('TEST_N1', 1): 'AITS-M01-Q26', q('TEST_N1', 6): 'AITS-M01-Q02', q('TEST_N1', 5): 'AITS-M01-Q05'}
    SCRIPT['verdict'] = {'AITS-M01-Q01': (SAME, True, 'DIRECT'), 'AITS-M01-Q26': (OTHER, False, 'NO'), 'AITS-M01-Q02': (SAME, True, 'DIRECT'), 'AITS-M01-Q05': (SAME, True, 'DIRECT')}
    await T.tejas_sets.insert_one(paper('TEST_N1', '2027-01-22', 1, 'nta', n=9))
    await auto(own)
    await settle()
    d = await get(own, '/mocks/1/pairs')
    rows = {p['card']: p for p in d['pairs']}
    check('B. the held cards have no pair: not Q2 (by tags it had real Q6 at 35%), not Q5 (its own words were real Q5\'s)', q2 not in rows and q5 not in rows, list(rows))
    check('B. the other pairs stand: Q1 ↔ Q3 100% (AI), Q26 ↔ Q1 20% (AI), Q51 ↔ Q2 by tags', rows.get(R.card_key(1, 1), {}).get('pct') == 100
          and rows.get(R.card_key(1, 26), {}).get('pct') == 20 and rows.get(R.card_key(1, 51), {}).get('by') == 'tags', [(k, v['pct'], v['by']) for k, v in rows.items()])
    check('B. the mock still has its 7 questions (a held card is a question with no pair)', d['questions'] == 7, d['questions'])
    docs = [p async for p in S.col('pairs').find({'card': {'$in': [q2, q5]}})]
    check('B. the AI\'s shortlist never saw a held card: no pair doc for Q2 or Q5 though the script named them', docs == [], docs)
    check('B. the AI never read a held card', 'AITS-M01-Q02' not in CALLS['aits'] and 'AITS-M01-Q05' not in CALLS['aits'] and 'AITS-M01-Q01' in CALLS['aits'], CALLS['aits'])
    held_reals = {r['card'] for x in (await MP.everything())[1].values() for r in x['rows']}
    check('B. nothing a student could be shown carries a held card', not ({q2, q5} & held_reals), held_reals)

    # C. "Khud jodo" on a held card is refused; nothing written
    real6 = (await S.col('reals').find_one({'paper': 'TEST_N1', 'number': 6}, {'_id': 1}))['_id']
    r = await own.post(M + '/review/hand', json={'real': real6, 'aits_id': 'AITS-M01-Q02'})
    check('C. "Khud jodo" with a held card: refused with the reason, no pair', r.status_code == 422 and 'badal gaya' in r.text
          and not await S.col('pairs').find_one({'card': q2}), err(r))
    r = await own.post(M + '/review/hand', json={'real': real6, 'aits_id': 'AITS-M01-Q03'})
    check('C. "Khud jodo" with a card that is not held still works', r.status_code == 200, err(r))

    # D. the AI's later steps leave held cards alone
    rd = await S.col('reals').find_one({'_id': real6})
    before = len(CALLS['deep'])
    await S.col('reals').update_one({'_id': real6}, {'$set': {'ask': [q2]}})
    await A.run_ask({**rd, 'ask': [q2]}, await S.col('papers').find_one({'_id': 'TEST_N1'}))
    rd = await S.col('reals').find_one({'_id': real6}, {'ask': 1, 'asked': 1})
    check('D. an asked deep check of only a held card makes no AI call, and the card is not marked asked', len(CALLS['deep']) == before and q2 not in (rd.get('ask') or [])
          and q2 not in (rd.get('asked') or []), (len(CALLS['deep']) - before, rd))
    await S.col('pairs').insert_one({'_id': 'TEST_pair_held', 'paper': 'TEST_N1', 'card': q2, 'real': real6, 'mock': 1, 'q': 2, 'status': 'SUGGESTED', 'updated_at': 0,
                                     'model1': {'score': 90, 'grade': 'B', 'verdicts': {'concept': 'SAME'}}})
    x = await A._second_next()
    check('D. the second checker never takes a held card\'s pair (even the oldest one at 90%)', not x or all(p['card'] != q2 for p in x[2]), x and x[2])
    lad = await E.ladder(fresh=True)
    check('D. the older count still answers with the mock\'s cards (7 and 1)', lad['mocks'][0]['cards'] == 7 and lad['mocks'][1]['cards'] == 1, lad['mocks'][:2])

    # E. the address is one question again: the card comes back
    await T.tejas_question_records.update_one({'_id': q2 + '-rec'}, {'$set': {'state': 'paper'}, '$unset': {'version': ''}})
    r = await own.post(M + '/join')
    check('E. after the owner\'s decision is taken back, Q2 is attached again; Q5 still held', r.status_code == 200 and (await link(q2))['state'] == 'attached'
          and (await link(q5))['state'] == 'held' and r.json()['held'] == 1, err(r))
    MP.forget()
    cands = [(c[0], c[1], c[3]) for c in (await MP.compute([1]))[1][1]['cands'] if c[2] == q2]
    check('E. its pairs come back (nothing was lost while it was held): the 90% doc with real Q6 is a candidate again',
          (90, 'ai', real6) in cands and await S.col('pairs').find_one({'_id': 'TEST_pair_held'}), cands)

    # Z. owner only; nothing else touched
    check('Z. a student cannot press join (403)', (await kid.post(M + '/join')).status_code == 403)
    check('Z. the website\'s records are not written by Matched', await T.tejas_question_records.count_documents({}) == 7
          and await T.tejas_question_records.count_documents({'version': 'new'}) == 0 and await T.tejas_question_records.count_documents({'state': 'review'}) == 1)
    check('Z. no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        if others:   # whatever the app started by itself (the AI worker) ends before its database goes
            _, late = await asyncio.wait(others, timeout=10)
            for t in late:
                t.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
