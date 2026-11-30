"""TEST-ONLY iteration 302 (T1 adversarial): Matched "held" cards (address now holds another question). Probes the edges the main suite
(matched_held_iso301) does not: hold wins over a lock; review+new; version 'old' paper record; two paper records at one address;
an attached card with an owner-passed pair that becomes held; decide/pass-above/removed on held cards; stale lock issues after the
hold lifts; run_ask with a mix; 'changed' count; owner-only filters.
Throw-away isolated DB (dropped at the end); storage mocked; the AI is a script (no paid call, ever).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_held_adv_t1_302.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, err, paper, staff, student  # noqa: E402
from matched_intake_iso266 import CALLS, SCRIPT, auto, q  # noqa: E402
from matched_iso246 import SAME, settle  # noqa: E402
from matched_pairs_iso268 import CARDS, OTHER, TAGS, scripted  # noqa: E402
from matched_held_iso301 import M, SID, rec, get, link  # noqa: E402

from tejas import matched_ai as A  # noqa: E402
from tejas import matched_pairs as MP  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas import structure  # noqa: E402

INFO = []


def note(*a):
    INFO.append(' '.join(str(x) for x in a))
    print('INFO', *a)


async def seed():
    mine = [c for c in CARDS if c['mock'] == 1]
    await T.tejas_sets.insert_one({'id': SID, 'title': SID, 'exam': 'JEE Main', 'test_kind': 'series', 'questions': [
        {'id': f"{SID}-q{c['q']}", 'number': c['q'], 'type': 'mcq', 'subject': c['brief']['subject'], 'text': f"TEST AITS M1 Q{c['q']}", 'answer': 'B'} for c in mine]})
    extra = {2: {'version': 'new', 'state': 'linked', 'subject': 'Chemistry'},           # new version AND a subject lock: hold must win, one problem
             3: {'version': 'new', 'state': 'review'},                                    # both: 'changed' first
             4: {'version': 'old'},                                                       # owner called this paper copy old: it is the card's question
             5: {'state': 'review', 'problems': [{'code': 'words', 'say': 'TEST copies differ'}]}}
    docs = []
    for c in mine:
        if c['q'] == 26:   # two paper records at one address: the 'old' one first in natural order, then the 'new' one
            docs.append({**rec(c, version='old'), '_id': c['_id'] + '-rec-old', 'words_sha': 'oldsha26'})
            docs.append(rec(c, version='new'))
        else:
            docs.append(rec(c, **extra.get(c['q'], {})))
    m2 = next(c for c in CARDS if c['mock'] == 2)   # the same two records at mock 2 Q1, in the other order: 'new' first, then 'old'
    docs.append({**rec(m2, version='new'), 'mock': 2})
    docs.append({**rec(m2, version='old'), 'mock': 2, '_id': m2['_id'] + '-rec-old', 'words_sha': 'oldsha-m2'})
    await T.tejas_question_records.insert_many(docs)


async def main():
    A.call_model = scripted
    await structure.seed()
    await S.col('cards').insert_many(CARDS)
    await seed()
    own, kid = await staff('owner'), await student('9812300302')
    k = {n: R.card_key(1, n) for n in (1, 2, 3, 4, 5, 26, 51)}

    # A. the join's edges
    r = await own.post(M + '/join')
    j = r.json()
    note('A join counts', {x: j.get(x) for x in ('attached', 'waiting', 'review', 'held', 'changed', 'records')})
    l = {n: await link(k[n]) for n in k}
    check('A. new version + subject lock: held with ONE problem "changed" (no lock problem appended)', l[2]['state'] == 'held' and [p['code'] for p in l[2]['problems']] == ['changed'], l[2])
    check('A. new version + copies differ: held as "changed"', l[3]['state'] == 'held' and [p['code'] for p in l[3]['problems']] == ['changed'], l[3])
    check('A. version "old" on the only paper record: attached (the card is of that question)', l[4]['state'] == 'attached', l[4])
    check('A. copies differ only: held "differs"', l[5]['state'] == 'held' and [p['code'] for p in l[5]['problems']] == ['differs'], l[5])
    check('A. normal Q1 / Q51 attached', l[1]['state'] == 'attached' and l[51]['state'] == 'attached')
    note('A two paper records at Q26 (old first, new second) -> link', l[26].get('state'), l[26].get('record'))
    m2 = await link(R.card_key(2, 1))
    note('A two paper records at M02-Q01 (new first, old second) -> link', m2.get('state'), m2.get('record'))
    check('A. two paper records (new + old) at one address: the same outcome whatever order the records come in', l[26].get('state') == m2.get('state'), (l[26].get('state'), m2.get('state')))
    issues = {(i['card'], i['code']): i['state'] async for i in S.col('issues').find({'kind': 'lock'})}
    check('A. no "subject" lock issue raised for a held card', (k[2], 'subject') not in issues, issues)
    check('A. counts add up to the cards', sum(j[x] for x in ('attached', 'waiting', 'review', 'held')) == len(CARDS), j)
    check('A. version old paper record alone does not count as waiting', j['waiting'] == 0, j)
    s = (await get(own, '/summary'))['cards']
    check('A. summary held/waiting/attached match the join', (s.get('held'), s['waiting'], s['attached']) == (j['held'], j['waiting'], j['attached']), (s, j))
    note('A summary issues', (await get(own, '/summary'))['issues'])

    # B. pairs, then an attached card with an owner-passed pair is held
    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'),
                 q('TEST_N1', 5): ('Waves', 'Beats', 'Beat frequency', 'beats frequency tuning fork omega test'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor')})
    SCRIPT['pick'] = {q('TEST_N1', 3): 'AITS-M01-Q01', q('TEST_N1', 5): 'AITS-M01-Q05'}
    SCRIPT['verdict'] = {'AITS-M01-Q01': (SAME, True, 'DIRECT'), 'AITS-M01-Q05': (SAME, True, 'DIRECT')}
    await T.tejas_sets.insert_one(paper('TEST_N1', '2027-01-22', 1, 'nta', n=9))
    await auto(own)
    await settle()
    rows = {p['card']: p for p in (await get(own, '/mocks/1/pairs'))['pairs']}
    check('B. Q1 has its AI pair before the hold', rows.get(k[1], {}).get('pct') == 100, [(x, v['pct']) for x, v in rows.items()])
    real3 = rows[k[1]]['real'] if k[1] in rows else None
    r = await own.post(M + '/review/decide', json={'card': k[1], 'real': real3, 'status': 'CONFIRMED', 'expected_revision': rows.get(k[1], {}).get('revision')})
    check('B. owner passes Q1 pair', r.status_code == 200, err(r))
    before = await S.col('pairs').find_one({'card': k[1]})
    cnt0 = await get(own, '/count')
    await T.tejas_question_records.update_one({'_id': k[1] + '-rec'}, {'$set': {'version': 'new'}})
    r = await own.post(M + '/join')
    check('B. join after flip: changed == 1, Q1 held', r.status_code == 200 and r.json()['changed'] == 1 and (await link(k[1]))['state'] == 'held', err(r))
    d = await get(own, '/mocks/1/pairs')
    check('B. the passed pair of the now-held Q1 is not shown; the mock still counts Q1', k[1] not in {p['card'] for p in d['pairs']} and d['questions'] == 7, (d['questions'], [p['card'] for p in d['pairs']]))
    after = await S.col('pairs').find_one({'card': k[1]})
    check('B. its pair doc is kept unchanged (nothing deleted while held)', after and after.get('status') == before.get('status') == 'CONFIRMED' and after.get('revision') == before.get('revision'), (before, after))
    cnt1 = await get(own, '/count')
    m0, m1 = cnt0['mocks'][0], cnt1['mocks'][0]
    note('B count mock1 before/after', {x: m0.get(x) for x in m0 if not isinstance(m0[x], (list, dict))}, {x: m1.get(x) for x in m1 if not isinstance(m1[x], (list, dict))})
    rv = await get(own, '/review')
    check('B. review table lists no held card', not ({k[1], k[2], k[3], k[5]} & {i['card'] for i in rv['items']}), [i['card'] for i in rv['items']])
    rv = await get(own, '/mocks/1/pairs')
    check('B. in mock 1 no row uses the held card; real Q3 may only pair with a non-held card', all(p['card'] not in (k[1], k[2], k[3], k[5]) for p in rv['pairs']))

    # C. writes on held cards through the review screen's API
    r = await own.post(M + '/review/pass-above', json={'min': 20})
    check('C. pass-above touches no held card', r.status_code == 200 and not await S.col('pairs').find_one({'card': {'$in': [k[2], k[3], k[5]]}})
          and (await S.col('pairs').find_one({'card': k[1]}))['revision'] == before['revision'], err(r))
    real5 = (await S.col('reals').find_one({'paper': 'TEST_N1', 'number': 5}, {'_id': 1}))['_id']
    r = await own.post(M + '/review/decide', json={'card': k[5], 'real': real5, 'status': 'CONFIRMED'})
    made = await S.col('pairs').find_one({'card': k[5]})
    note('C decide CONFIRMED on held Q5 (no pair doc):', r.status_code, r.text[:200], 'pair doc made:', bool(made))
    check('C. "Pass" on a held card is refused like "Khud jodo" (no pair written for a held card)', r.status_code == 422 and not made, (r.status_code, r.text[:200]))
    r = await own.post(M + '/review/hand', json={'real': real5, 'aits_id': 'aits-m01-q05'})
    check('C. "Khud jodo" lowercase id of a held card: 422 with the differs reason', r.status_code == 422 and 'Aap dekhiye' in r.text, err(r))

    # D. run_ask with a mix
    rd = await S.col('reals').find_one({'_id': real5})
    await S.col('reals').update_one({'_id': real5}, {'$set': {'ask': [k[5], k[51]]}})
    await A.run_ask({**rd, 'ask': [k[5], k[51]]}, await S.col('papers').find_one({'_id': 'TEST_N1'}))
    rd = await S.col('reals').find_one({'_id': real5}, {'ask': 1, 'asked': 1})
    check('D. run_ask mix: held Q5 dropped from ask and not "asked"; normal Q51 asked', k[5] not in (rd.get('ask') or []) and k[5] not in (rd.get('asked') or [])
          and k[51] in (rd.get('asked') or []), rd)

    # E. the hold lifts: stale issue?
    await T.tejas_question_records.update_one({'_id': k[1] + '-rec'}, {'$unset': {'version': ''}})
    r = await own.post(M + '/join')
    check('E. Q1 attached again, its passed pair back', (await link(k[1]))['state'] == 'attached' and k[1] in {p['card'] for p in (await get(own, '/mocks/1/pairs'))['pairs']}, err(r))
    iss = await S.col('issues').find_one({'card': k[1], 'kind': 'lock', 'code': 'changed'})
    note('E. Q1 "changed" lock issue after the hold lifted:', iss and iss.get('state'))
    check('E. the "Sawaal badla" issue of a card no longer held is not left open for the owner', not iss or iss.get('state') not in ('needs_review', 'disputed'), iss and iss.get('state'))

    # Z. access
    check('Z. student cannot list held cards (403)', (await kid.get(M + '/cards', params={'state': 'held'})).status_code == 403)
    r = await own.get(M + '/cards', params={'state': 'nonsense'})
    note('Z. state=nonsense', r.status_code, r.json().get('total') if r.status_code == 200 else r.text[:100])
    c = await get(own, f'/cards/{k[2]}')
    check('Z. card detail of a held card carries link.state held and the reason', (c.get('link') or {}).get('state') == 'held' and 'badal gaya' in str(c.get('link')), str(c)[:300])
    check('Z. website records untouched by Matched', await T.tejas_question_records.count_documents({'version': 'new'}) == 4)
    check('Z. no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        if others:
            _, late = await asyncio.wait(others, timeout=10)
            for t in late:
                t.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
