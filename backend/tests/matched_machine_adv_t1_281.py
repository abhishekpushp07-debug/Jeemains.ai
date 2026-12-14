"""TEST-ONLY iteration 281 (testing agent T1, adversarial): Matched machine (charan 10). Owner-only gates on every new route, /review/decide
revision conflicts, removed pairs never counted, pass-above filters, Khud jodo edges, bar/settings validation, extra check and second checker
spend rules, the daily allowance, count cache freshness, report.xlsx formula safety, nothing written outside Matched, students see nothing.
Throw-away isolated DB (dropped at the end); storage mocked; both AI models scripted (no paid call, ever).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_machine_adv_t1_281.py
"""
import asyncio
import io
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, client, err, paper, staff, student  # noqa: E402
from matched_intake_iso266 import CALLS, SCRIPT, SITE, auto, q, snap  # noqa: E402
from matched_iso246 import SAME, settle  # noqa: E402
from matched_pairs_iso268 import CARDS, CLOSE, OTHER, TAGS, scripted  # noqa: E402
from matched_machine_iso280 import NINETY, SECOND, SECOND_CALLS, TWO, by_card, decide, get, rid, second, setting  # noqa: E402

from openpyxl import load_workbook  # noqa: E402

from tejas import matched_ai as A  # noqa: E402
from tejas import matched_grade as G  # noqa: E402
from tejas import matched_pairs as MP  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas import structure  # noqa: E402

M = '/api/admin/matched'


async def main():
    A.call_model, A.call_second = scripted, second
    await structure.seed()
    await S.col('cards').insert_many([*CARDS, TWO])
    own, kid, anon = await staff('owner'), await student('9812300281'), client()
    await setting(own, aim=3, floor=2)
    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'), q('TEST_N1', 6): ('Ray Optics', 'Lenses', 'Lens maker formula', 'kappa lambda sigma theta'),
                 q('TEST_N1', 9): ('Electrostatics', 'Gauss law', 'Flux through a surface', 'gauss flux charge enclosed'),
                 q('TEST_N1', 12): ('Waves', 'Beats', 'Beat frequency', 'beats frequency tuning fork'),
                 q('TEST_N1', 1): ('Mole Concept', 'Stoichiometry', 'Limiting reagent', 'moles limiting reagent excess'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor')})
    SCRIPT['pick'].update({q('TEST_N1', 3): 'AITS-M01-Q01', q('TEST_N1', 1): 'AITS-M01-Q26', q('TEST_N1', 2): 'AITS-M01-Q51'})
    SCRIPT['verdict'].update({'AITS-M01-Q01': (SAME, True, 'DIRECT'), 'AITS-M01-Q26': (OTHER, False, 'NO'), 'AITS-M01-Q51': (CLOSE, False, 'NO'),
                              'AITS-M01-Q03': (NINETY, True, 'DIRECT'), 'AITS-M01-Q07': (OTHER, False, 'NO')})
    await T.tejas_sets.insert_one(paper('TEST_N1', '2027-01-22', 1, 'nta', n=12))
    await auto(own)
    await settle()
    site = await snap(SITE)
    q1, q2, q3, q6, q9, q12 = [await rid('TEST_N1', n) for n in (1, 2, 3, 6, 9, 12)]

    # 1. gates on every new route
    gets = ['/mocks/1/pairs', '/count', '/review', f'/pair?card=M01-Q01&real={q3}', '/rehearsal', '/report.xlsx']
    posts = [('/review/decide', {'card': 'M01-Q07', 'real': q9, 'status': 'CONFIRMED'}), ('/review/pass-above', {'min': 20}),
             ('/review/hand', {'real': q12, 'aits_id': 'AITS-M01-Q05'})]
    st = await S.settings()
    body = {**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on', 'ai_daily', 'bar', 'extra_on', 'second_on')}, 'bar': 20, 'expected_revision': st['revision']}
    for who, want in ((kid, 403), (anon, 401)):
        codes = [(await who.get(M + p)).status_code for p in gets] + [(await who.post(M + p, json=b)).status_code for p, b in posts] \
            + [(await who.put(M + '/settings', json=body)).status_code]
        check(f'1. every new route refuses {"a student" if want == 403 else "no sign-in"} ({want})', codes == [want] * len(codes), codes)
    check('1. nothing changed by the refused presses', (await S.settings())['revision'] == st['revision'] and await S.col('pairs').count_documents({'status': 'CONFIRMED'}) == 0)
    codes = [(await own.get(M + f'/mocks/{m}/pairs')).status_code for m in (0, 51)]
    check('1. mock 0 / 51 refused', all(c in (404, 422) for c in codes), codes)

    # 2. decide: conflicts and unknowns
    await get(own, '/review')   # warm the 10 s cache
    r1 = await decide(own, 'M01-Q07', q9, 'REMOVED')
    r2 = await decide(own, 'M01-Q07', q9, 'REMOVED')
    check('2. Hatao on a tags-only pair: 200; the same press again (double click, no revision) 409', r1.status_code == 200 and r2.status_code == 409, (err(r1), r2.status_code))
    v = await get(own, '/review')
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    check('2. cache: the review table right after Hatao has no (Q7, real Q9) (no stale numbers)', not any(x['card'] == 'M01-Q07' and x['real'] == q9 for x in v['items'])
          and not any(x['card'] == 'M01-Q07' and x['real'] == q9 for x in rows.values()), [(x['card'], x['pct']) for x in v['items']])
    c = await get(own, '/count')
    found = sum(s['found'] for s in c['shifts'])
    check('2. a REMOVED pair is not counted by its tags either (M01-Q07 not paired with real Q9 in the count)', rows.get('M01-Q07', {}).get('real') != q9, rows.get('M01-Q07'))
    doc = await S.col('pairs').find_one({'card': 'M01-Q07', 'real': q9})
    r3 = await decide(own, 'M01-Q07', q9, 'SUGGESTED', doc['revision'] + 5)
    check('2. a wrong (future) revision 409', r3.status_code == 409, r3.status_code)
    r4 = await decide(own, 'M01-Q07', q9, 'REMOVED', doc['revision'])
    check('2. same status with the right revision: allowed or refused cleanly (no 500)', r4.status_code in (200, 409, 422), (r4.status_code, r4.text[:200]))
    bad = [(await decide(own, 'M01-Q04', 'TEST-no-such-real-1', 'CONFIRMED')).status_code, (await decide(own, 'M09-Q01', q3, 'CONFIRMED')).status_code,
           (await decide(own, 'M01-Q01', q3, 'PASSED')).status_code, (await decide(own, 'M1-Q1', q3, 'CONFIRMED')).status_code,
           (await decide(own, 'M01-Q01', 'short', 'CONFIRMED')).status_code]
    check('2. unknown real 404, card not in Matched 404, bad status 422, bad card key 422, too-short real id 422', bad == [404, 404, 422, 422, 422], bad)
    r = await decide(own, 'M01-Q04', 'TEST-no-such-real-2', 'CONFIRMED', 1)
    check('2. unknown real WITH a revision: 404 (not a misleading 409 "kisi aur ne badli")', r.status_code == 404, (r.status_code, r.text[:200]))
    check('2. no record made for unknown pairs', await S.col('pairs').count_documents({'real': {'$regex': '^TEST-no-such'}}) == 0
          and await S.col('pairs').count_documents({'card': 'M09-Q01'}) == 0)

    # 3. pass-above: filters, removed stays removed
    before = {x['card']: x['status'] for x in (await get(own, '/review'))['items']}
    r = await own.post(M + '/review/pass-above', json={'min': 20, 'subject': 'Mathematics'})
    after = {x['card']: x['status'] for x in (await get(own, '/review'))['items']}
    changed = {k for k in after if after[k] != before.get(k)}
    check('3. pass-above Mathematics 20%+: only the Mathematics pair passed', r.status_code == 200 and r.json()['passed'] == 1 and changed == {'M01-Q51'}, (r.text[:200], changed))
    r = await own.post(M + '/review/pass-above', json={'min': 20, 'paper': 'TEST_XX'})
    check('3. pass-above for another shift: 0 passed', r.status_code == 200 and r.json()['passed'] == 0, r.text[:200])
    r = await own.post(M + '/review/pass-above', json={'min': 101})
    r_ = await own.post(M + '/review/pass-above', json={'min': 40, 'subject': 'Biology'})
    check('3. min 101 and an unknown subject refused 422', r.status_code == 422 and r_.status_code == 422, (r.status_code, r_.status_code))
    r = await own.post(M + '/review/pass-above', json={'min': 20, 'mock': 1})
    doc = await S.col('pairs').find_one({'card': 'M01-Q07', 'real': q9})
    rm = await get(own, '/review', status='removed')
    check('3. pass-above 20%+ mock 1: the removed pair stays REMOVED and listed as removed', r.status_code == 200 and doc['status'] == 'REMOVED'
          and any(x['card'] == 'M01-Q07' and x['real'] == q9 for x in rm['items']), (doc['status'], rm['items']))
    open_ = (await get(own, '/review', mock=1, status='open'))['total']
    check('3. nothing open is left in mock 1 after it', open_ == 0, open_)
    r2 = await own.post(M + '/review/pass-above', json={'min': 20, 'mock': 1})
    check('3. pressing it again passes 0', r2.status_code == 200 and r2.json()['passed'] == 0, r2.text[:200])

    # 4. Khud jodo
    await setting(own, ai_on=False)
    deep = len(CALLS['deep'])
    r = await own.post(M + '/review/hand', json={'real': q6, 'aits_id': ' aits-m01-q01 '})
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    check('4. Khud jodo (lower-case id with spaces): M01-Q01 now holds real Q6 by the owner, even though its AI pair with Q3 is 100%', r.status_code == 200
          and rows.get('M01-Q01', {}).get('real') == q6 and rows['M01-Q01']['by'] == 'owner' and rows['M01-Q01']['hand'] and rows['M01-Q01']['pct'] >= 20, (err(r), rows.get('M01-Q01')))
    r = await own.post(M + '/review/hand', json={'real': q6, 'aits_id': 'AITS-M01-Q01'})
    rec = await S.col('reals').find_one({'_id': q6})
    check('4. pressed twice: still one ask for the AI', r.status_code == 200 and rec.get('ask') == ['M01-Q01'], rec.get('ask'))
    bad = [(await own.post(M + '/review/hand', json=b)).status_code for b in (
        {'real': q1, 'aits_id': 'AITS-M01-Q01'}, {'real': q6, 'aits_id': 'AITS-M01-Q99'}, {'real': q6, 'aits_id': 'AITS-M05-Q01'},
        {'real': 'TEST-no-such-real-3', 'aits_id': 'AITS-M01-Q01'}, {'real': q6, 'aits_id': 'x'}, {'real': q6, 'aits_id': "AITS-M01-Q01'; drop"})]
    check('4. subject mismatch 422, Q99 422, card not in Matched 404, unknown real 404, too short 422, junk 422', bad == [422, 422, 404, 404, 422, 422], bad)
    await setting(own, ai_on=True)
    await settle()
    check('4. AI asked exactly once for the hand pair', len(CALLS['deep']) == deep + 1, len(CALLS['deep']) - deep)
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    check('4. after the AI checked it the hand pair still holds M01-Q01, passed', rows.get('M01-Q01', {}).get('real') == q6 and rows['M01-Q01']['status'] == 'CONFIRMED', rows.get('M01-Q01'))
    r = await decide(own, 'M01-Q01', q6, 'REMOVED', rows['M01-Q01']['revision'])
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    check('4. Hatao on the hand pair: it leaves the count at once', r.status_code == 200 and rows.get('M01-Q01', {}).get('real') != q6, (err(r), rows.get('M01-Q01')))

    # 5. bar and settings
    codes = [(await setting(own, bar=b)).status_code for b in (20, 100)]
    c = await get(own, '/count')
    check('5. bar 20 and 100 accepted; at 100 the bars are 100..20', codes == [200, 200] and c['bars'] == [100, 90, 80, 70, 60, 50, 40, 30, 20], (codes, c['bars']))
    codes = [(await setting(own, bar=b)).status_code for b in (19, 101, 'abc', 55.5, -1)]
    check('5. bar 19, 101, text, 55.5, -1 refused 422', codes == [422] * 5, codes)
    st = await S.settings()
    r = await own.put(M + '/settings', json={**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on', 'ai_daily')}, 'bar': 60, 'expected_revision': st['revision'] - 1})
    check('5. settings with a stale revision 409', r.status_code == 409, r.status_code)
    r = await own.put(M + '/settings', json={**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on', 'ai_daily')}, 'expected_revision': st['revision']})
    st2 = await S.settings()
    check('5. bar / switches left out: unchanged (bar 100, both switches Off)', r.status_code == 200 and st2['bar'] == 100 and st2['extra_on'] is False and st2['second_on'] is False, st2)
    await setting(own, bar=60)

    # 6. extra check spends AI only on open tags-only pairs of low mocks, never twice
    await setting(own, aim=45, floor=40)
    deep = len(CALLS['deep'])
    await settle()
    check('6. extra Off: no AI', len(CALLS['deep']) == deep)
    MP.forget()
    open_tags = {(x['card'], x['real']) for x in (await get(own, '/review'))['items'] if x['by'] == 'tags' and x['status'] == 'SUGGESTED' and not x['seen']}
    passed_tags = {(x['card'], x['real']) for x in (await get(own, '/review'))['items'] if x['by'] == 'tags' and x['status'] == 'CONFIRMED'}
    seen0 = {(p['card'], p['real']) async for p in S.col('pairs').find({'model1': {'$exists': True}}, {'card': 1, 'real': 1})}
    await setting(own, extra_on=True)
    await settle()
    seen1 = {(p['card'], p['real']) async for p in S.col('pairs').find({'model1': {'$exists': True}}, {'card': 1, 'real': 1})}
    new = seen1 - seen0
    check('6. extra On: every pair it checked was an open tags-only pair; none the owner had passed', new and new <= open_tags and not (new & passed_tags),
          (new, open_tags, passed_tags, len(CALLS['deep']) - deep))
    deep = len(CALLS['deep'])
    await settle()
    await settle()
    check('6. two more runs: nothing asked again', len(CALLS['deep']) == deep, len(CALLS['deep']) - deep)
    await setting(own, extra_on=False, aim=3, floor=2)

    # 7. the daily allowance stops the second checker and Khud jodo checks
    used = (await S.col('ai_daily').find_one({'_id': datetime.now(UTC).date().isoformat()}) or {}).get('used', 0)
    await setting(own, ai_daily=used, second_on=True)
    deep, n2 = len(CALLS['deep']), len(SECOND_CALLS)
    r = await own.post(M + '/review/hand', json={'real': q12, 'aits_id': 'AITS-M01-Q05'})
    await settle()
    note = (await S.col('settings').find_one({'_id': 'ai'}) or {}).get('note', '')
    rec = await S.col('reals').find_one({'_id': q12})
    check('7. allowance used up: no deep call, no second call; the ask waits; the screen says the day\'s limit', r.status_code == 200 and len(CALLS['deep']) == deep
          and len(SECOND_CALLS) == n2 and rec.get('ask') == ['M01-Q05'] and 'seema' in note, (len(CALLS['deep']) - deep, len(SECOND_CALLS) - n2, rec.get('ask'), note))

    # 8. second checker: only >= 60 by model 1, never removed, never twice; DISPUTED keeps the owner's status
    hi = [p async for p in S.col('pairs').find({'model1.score': {'$gte': 60}}, {'card': 1, 'real': 1, 'status': 1})]
    gone = next((p for p in hi if p['status'] != 'REMOVED' and p['card'] != 'M01-Q01'), None)
    if gone:
        g = await S.col('pairs').find_one({'_id': gone['_id']})
        await decide(own, g['card'], g['real'], 'REMOVED', g['revision'])
    SECOND.clear()
    SECOND['AITS-M01-Q05'] = OTHER
    status0 = {p['_id']: p['status'] async for p in S.col('pairs').find({}, {'status': 1})}
    await setting(own, ai_daily=20000)
    await settle()
    allp = [p async for p in S.col('pairs').find({}, {'card': 1, 'real': 1, 'status': 1, 'model1.score': 1, 'model2': 1, 'agree': 1})]
    wrong = [p['card'] for p in allp if p.get('model2') and ((p.get('model1') or {}).get('score') or 0) < 60]
    rem = [p['card'] for p in allp if p.get('model2') and status0.get(p['_id']) == 'REMOVED']
    check('8. second checker never saw a pair under 60 or a removed pair', not wrong and not rem, (wrong, rem))
    elig = [p for p in allp if ((p.get('model1') or {}).get('score') or 0) >= 60 and status0.get(p['_id']) != 'REMOVED']
    check('8. every pair at 60%+ (not removed) seen once', elig and all(p.get('model2') for p in elig), [(p['card'], bool(p.get('model2'))) for p in elig])
    d5 = next((p for p in allp if p['card'] == 'M01-Q05' and p['real'] == q12), {})
    issue = await S.col('issues').find_one({'card': 'M01-Q05', 'kind': 'ai'})
    check('8. Khud jodo pair checked after the allowance rose; DISPUTED by the second AI: issue made, still CONFIRMED (owner\'s word)',
          d5.get('agree') == 'DISPUTED' and d5.get('status') == 'CONFIRMED' and issue is not None, (d5, issue))
    n2 = len(SECOND_CALLS)
    await settle()
    check('8. next run: no second call again', len(SECOND_CALLS) == n2, len(SECOND_CALLS) - n2)
    await setting(own, second_on=False)

    # 10. a Khud jodo pair the AI then scores 0 (every field DIFFERENT): what does the owner see?
    SCRIPT['verdict']['AITS-M01-Q04'] = (dict.fromkeys(G.WEIGHTS, 'DIFFERENT'), False, 'NO')
    r = await own.post(M + '/review/hand', json={'real': q9, 'aits_id': 'AITS-M01-Q04'})
    await settle()
    p4 = await S.col('pairs').find_one({'card': 'M01-Q04', 'real': q9}, {'status': 1, 'model1.score': 1, 'hand': 1})
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    allrev = [(x['card'], x['real']) for st_ in ('', 'removed') for x in (await get(own, '/review', status=st_))['items']]
    check('10. a passed Khud jodo pair the AI scored 0 is still visible to the owner somewhere in Jaanch (not silently gone)',
          ('M01-Q04', q9) in allrev, (err(r), p4, rows.get('M01-Q04')))

    # 9. report.xlsx: formula-like text is never a formula
    await S.col('papers').update_many({}, {'$set': {'title': '=HYPERLINK("http://evil.test","x")'}})
    MP.forget()
    r = await own.get(M + '/report.xlsx')
    wb = load_workbook(io.BytesIO(r.content)) if r.status_code == 200 else None
    formulas = [(ws.title, c.coordinate, c.value) for ws in (wb.worksheets if wb else []) for row in ws.iter_rows() for c in row if c.data_type == 'f']
    titles = [x for x in (wb['Shifts'].iter_rows(min_row=2, values_only=True) if wb else [])]
    check('9. report.xlsx: no formula cells; the injected title is plain text', wb is not None and not formulas and titles and str(titles[0][1]).startswith("'="), (formulas, titles[:1]))
    check('9. report has Cache-Control no-store and attachment', r.headers.get('cache-control') == 'private, no-store' and 'attachment' in r.headers.get('content-disposition', ''))

    # Z
    check('Z. none of the reads / decisions wrote the website\'s papers, attempts or records', await snap(SITE) == site)
    for path in ('/api/attempt-papers/jan-2027', '/api/shift-papers'):
        r = await kid.get(path)
        txt = r.text
        check(f'Z. student {path}: answers and carries nothing of Matched', r.status_code == 200 and not any(k in txt for k in ('"pct"', 'model1', 'model2', '"agree"', 'AITS-M01', 'matched')),
              (r.status_code, txt[:200]))
    check('Z. no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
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
