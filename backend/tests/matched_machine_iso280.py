"""TEST-ONLY iteration 280 (Phase 3, charan 10): Matched machine. Named pairs and match % for all 50 mocks, the bar and its lowering per
mock, "47 / 75 (63%)", each shift's coverage, the 242 cards where the two Excels name different chapters, the owner's review table (Pass,
Hatao, back, "X% se upar sab pass", "Khud jodo"), the pair side by side, the low-mock extra checks and the second checker (both behind
their switches, Off by default), memory-based pairs passed before NTA ("pehle se manzoor"), the rehearsal and the Excel report.
Throw-away isolated DB (dropped at the end); storage mocked; both AI models are scripts (no paid call, ever).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_machine_iso280.py
"""
import asyncio
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, client, err, paper, staff, student  # noqa: E402
from matched_intake_iso266 import CALLS, SCRIPT, SITE, auto, q, snap  # noqa: E402
from matched_iso246 import SAME, settle  # noqa: E402
from matched_pairs_iso268 import CARDS, CLOSE, OTHER, TAGS, card, scripted  # noqa: E402

from openpyxl import load_workbook  # noqa: E402

from tejas import matched_ai as A  # noqa: E402
from tejas import matched_grade as G  # noqa: E402
from tejas import matched_pairs as MP  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas import structure  # noqa: E402

M = '/api/admin/matched'
NINETY = {**dict.fromkeys(G.WEIGHTS, 'SAME'), 'method': 'CLOSE'}   # the server's score is 90
SECOND, SECOND_CALLS = {}, []


def second(system, text):
    """The second checker, scripted: SAME everywhere unless SECOND names another verdict for that AITS id."""
    d = json.loads(text)
    SECOND_CALLS.append(d['REAL']['stem'])
    out = [{'aits_id': c['aits_id'], 'verdicts': {f: {'v': x, 'why': 't2'} for f, x in SECOND.get(c['aits_id'], SAME).items()}, 'same_data': True,
            'transfer': {'answer': 'DIRECT', 'why': 't2'}, 'visual_checked': True, 'differences': ['t2']} for c in d['AITS']]
    return {'pairs': out}, {'model': 'TEST-second', 'prompt_hash': 'TEST'}


TWO = {**card(1, 7, 'Physics', 'Current Electricity', 'Ohm law', 'Resistance', 'resistor current voltage'),
       'family': {'family': 'Current Electricity', 'subject': 'Physics', 'rule': 'BOOK_LABEL_B', 'others': ['Electrostatics'], 'topic_a': 'Gauss law',
                  'subtopic_a': 'Flux through a surface'}}


async def get(c, path, **params):
    r = await c.get(M + path, params=params)
    assert r.status_code == 200, (path, r.status_code, r.text[:300])
    return r.json()


async def setting(c, **kw):
    st = await S.settings()
    body = {**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on', 'ai_daily', 'bar', 'extra_on', 'second_on')}, **kw, 'expected_revision': st['revision']}
    return await c.put(M + '/settings', json=body)


async def rid(pid, n):
    return (await S.col('reals').find_one({'paper': pid, 'number': n}, {'_id': 1}))['_id']


def by_card(rows):
    return {r['card']: r for r in rows}


async def decide(c, card_, real, status, expected=None):
    return await c.post(M + '/review/decide', json={'card': card_, 'real': real, 'status': status, 'expected_revision': expected})


def pure():
    check('rule: the bar goes down 10 at a time, never under 20 (60, 65, 20)', MP.bars(60) == [60, 50, 40, 30, 20] and MP.bars(65) == [65, 55, 45, 35, 25, 20]
          and MP.bars(20) == [20] and MP.bars(10) == [20])
    rows = [{'pct': p, 'by': 'ai'} for p in (70, 55, 45, 30)]
    v = MP.view(1, 75, rows, {'bar': 60, 'aim': 2, 'floor': 1})
    check('rule: a mock under the aim at 60 takes 50 (2 pairs, ausat 62); no pair\'s % changes', v['bar'] == 50 and v['lowered'] and v['matched'] == 2 and v['avg'] == 62
          and v['share'] == 3 and v['state'] == 'ok' and [r['pct'] for r in rows] == [70, 55, 45, 30], v)
    v = MP.view(1, 75, rows, {'bar': 60, 'aim': 10, 'floor': 5})
    check('rule: never reaching the aim it stops at 20: all 4 pairs, "kam"', v['bar'] == 20 and v['matched'] == 4 and v['state'] == 'short', v)
    v = MP.view(1, 75, rows, {'bar': 60, 'aim': 1, 'floor': 1})
    check('rule: the aim met at the owner\'s bar: the bar stays', v['bar'] == 60 and not v['lowered'] and v['matched'] == 1, v)
    got = MP.choose([(25, 'tags', 'c1', 'r1', 1), (20, 'owner', 'c1', 'r2', 2, True), (22, 'tags', 'c2', 'r2', 3)])
    check('rule: the owner\'s own pair ("Khud jodo") comes first, even under a tags pair of the same card', [(x[2], x[3]) for x in got] == [('c1', 'r2')], got)


async def main():
    A.call_model, A.call_second = scripted, second   # before any request: the app may start its worker by itself
    pure()
    await structure.seed()
    await S.col('cards').insert_many([*CARDS, TWO])
    own, kid, anon = await staff('owner'), await student('9812300280'), client()

    # A. settings: the bar, the two new switches Off
    st = await S.settings()
    check('A. settings: bar 60, extra check Off, second checker Off', st['bar'] == 60 and st['extra_on'] is False and st['second_on'] is False, st)
    bad = [(await setting(own, bar=b)).status_code for b in (19, 101)]
    check('A. a bar under 20 or above 100 is refused', bad == [422, 422], bad)
    r = await setting(kid, aim=3)
    check('A. a student cannot change settings', r.status_code == 403, r.status_code)
    r = await setting(own, aim=3, floor=2)
    check('A. aim 3, kam se kam 2 saved', r.status_code == 200 and (await S.settings())['aim'] == 3, err(r))

    # B. one NTA paper of 12 questions; the AI reads it once
    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'), q('TEST_N1', 6): ('Ray Optics', 'Lenses', 'Lens maker formula', 'kappa lambda sigma theta'),
                 q('TEST_N1', 9): ('Electrostatics', 'Gauss law', 'Flux through a surface', 'gauss flux charge enclosed'),
                 q('TEST_N1', 1): ('Mole Concept', 'Stoichiometry', 'Limiting reagent', 'moles limiting reagent excess'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor')})
    SCRIPT['pick'].update({q('TEST_N1', 3): 'AITS-M01-Q01', q('TEST_N1', 1): 'AITS-M01-Q26', q('TEST_N1', 2): 'AITS-M01-Q51'})
    SCRIPT['verdict'].update({'AITS-M01-Q01': (SAME, True, 'DIRECT'), 'AITS-M01-Q26': (OTHER, False, 'NO'), 'AITS-M01-Q51': (CLOSE, False, 'NO'),
                              'AITS-M01-Q03': (NINETY, True, 'DIRECT'), 'AITS-M01-Q07': (OTHER, False, 'NO')})
    await T.tejas_sets.insert_one(paper('TEST_N1', '2027-01-22', 1, 'nta', n=12))
    await auto(own)
    await settle()
    site = await snap(SITE)
    q1, q2, q3, q4, q6, q9, q12 = [await rid('TEST_N1', n) for n in (1, 2, 3, 4, 6, 9, 12)]
    d = await get(own, '/mocks/1/pairs')
    rows = by_card(d['pairs'])
    check('B. mock 1 by %: 100 (AI), 50 (tags), 40 (tags), 35 (tags), 20 (AI)', [(p['card'], p['number'], p['pct'], p['by']) for p in d['pairs']]
          == [('M01-Q01', 3, 100, 'ai'), ('M01-Q51', 2, 50, 'tags'), ('M01-Q07', 9, 40, 'tags'), ('M01-Q02', 6, 35, 'tags'), ('M01-Q26', 1, 20, 'ai')], d['pairs'])
    check('B. two Excels, two chapters: Q7 (B says Current Electricity) meets real Q9 by A\'s chapter, topic and subtopic (40%); Q4 (only the chapter) is left without',
          rows.get('M01-Q07', {}).get('name') == 'Mock 01 · Q7 ↔ 22 Jan 2027 · Shift 1 · Q9 · 40%' and 'M01-Q04' not in rows, rows.get('M01-Q07'))
    check('B. mock 1 at aim 3: 60 has 1, 50 has 2, 40 has 3, so its bar came down to 40: 3 / 8 (38%), ausat 63, aim pura',
          (d['bar'], d['lowered'], d['matched'], d['questions'], d['share'], d['avg'], d['state']) == (40, True, 3, 8, 38, 63, 'ok'), d)
    c = await get(own, '/count')
    m2, m9 = c['mocks'][1], c['mocks'][8]
    check('B. all 50 mocks: mock 2 never reaches the aim, so 20 (1 / 1, kam); an empty mock 0 / 0',
          len(c['mocks']) == 50 and (m2['bar'], m2['matched'], m2['share'], m2['avg'], m2['state']) == (20, 1, 100, 50, 'short') and (m9['matched'], m9['questions'], m9['avg']) == (0, 0, None), (m2, m9))
    check('B. the shift: "12 mein se 3 sawaal AITS mein mile" (real Q2, Q3, Q9 at their mocks\' bars)', [(s['set_id'], s['questions'], s['read'], s['found']) for s in c['shifts']]
          == [('TEST_N1', 12, 12, 3)] and c['papers'] == 1 and c['reals'] == 12, c['shifts'])
    check('B. 1 AITS question where the two Excels name different chapters; the Cards filter finds it',
          c['two_chapters'] == 1 and (await get(own, '/cards', flag='two_chapters'))['total'] == 1, c['two_chapters'])
    await setting(own, bar=65)
    d = await get(own, '/mocks/1/pairs')
    check('B. bar 65: 65 55 45 35 25 20; mock 1 stops at 35 (4 pairs); the pairs\' % the same', (await get(own, '/count'))['bars'] == [65, 55, 45, 35, 25, 20]
          and d['bar'] == 35 and d['matched'] == 4 and [p['pct'] for p in d['pairs']] == [100, 50, 40, 35, 20], (d['bar'], d['matched']))
    await setting(own, bar=60)
    gate = [(await kid.get(M + p)).status_code for p in ('/count', '/review', '/rehearsal', '/report.xlsx')] + [(await anon.get(M + '/count')).status_code]
    check('B. owner only: a student 403 on count, review, rehearsal, report; no sign-in 401', gate == [403, 403, 403, 403, 401], gate)

    # C. the review table and its filters
    v = await get(own, '/review')
    check('C. the table: 6 pairs of the count, highest first, each open', v['total'] == 6 and [r['pct'] for r in v['items']] == [100, 50, 50, 40, 35, 20]
          and all(r['status'] == 'SUGGESTED' for r in v['items']) and len(v['papers']) == 1, [(r['card'], r['pct']) for r in v['items']])
    f = [(await get(own, '/review', **p))['total'] for p in ({'mock': 2}, {'subject': 'Chemistry'}, {'lo': 40}, {'hi': 39}, {'paper': 'TEST_N1'}, {'paper': 'TEST_XX'})]
    check('C. filters: mock 2 (1), Chemistry (1), 40% or more (4), up to 39% (2), the shift (6), another shift (0)', f == [1, 1, 4, 2, 6, 0], f)
    u = await get(own, '/review', unpaired='true')
    check('C. real questions without a pair in any mock: 7 (Q4 Q5 Q7 Q8 Q10 Q11 Q12)', u['total'] == 7 and [x['number'] for x in u['items']] == [4, 5, 7, 8, 10, 11, 12], u['items'])

    # D. Pass, Hatao, back
    r = await decide(own, 'M01-Q07', q9, 'CONFIRMED')
    check('D. "Pass" on a pair found by tags only: its record is made, passed', r.status_code == 200 and r.json()['status'] == 'CONFIRMED'
          and (await S.col('pairs').find_one({'card': 'M01-Q07', 'real': q9}))['status'] == 'CONFIRMED', err(r))
    r = await decide(own, 'M01-Q07', q9, 'REMOVED')
    check('D. the same press from an old screen (no revision) is refused 409', r.status_code == 409, r.text[:200])
    r = await decide(own, 'M01-Q02', q6, 'REMOVED')
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    rm = await get(own, '/review', status='removed')
    check('D. "Hatao": the pair leaves the count (Q2 has no other free real question) and stands in the removed list', r.status_code == 200 and 'M01-Q02' not in rows
          and [(x['card'], x['status']) for x in rm['items']] == [('M01-Q02', 'REMOVED')], (err(r), list(rows), rm['items']))
    r = await decide(own, 'M01-Q02', q6, 'SUGGESTED', rm['items'][0]['revision'])
    check('D. "Wapas kholo": back at 35%', r.status_code == 200 and by_card((await get(own, '/mocks/1/pairs'))['pairs']).get('M01-Q02', {}).get('pct') == 35, err(r))
    p51 = await S.col('pairs').find_one({'card': 'M01-Q51', 'real': q2})
    r1, r2 = await decide(own, 'M01-Q51', q2, 'CONFIRMED', p51['revision']), await decide(own, 'M01-Q51', q2, 'CONFIRMED', p51['revision'])
    check('D. a pair the AI checked: passed with its revision; the stale revision again 409', r1.status_code == 200 and r2.status_code == 409, (err(r1), r2.status_code))
    check('D. a student cannot decide', (await decide(kid, 'M01-Q01', q3, 'CONFIRMED')).status_code == 403)
    r = await decide(own, 'M01-Q04', 'TEST-no-such-real', 'CONFIRMED')
    r2 = await decide(own, 'M01-Q04', 'TEST-no-such-real', 'CONFIRMED', 3)
    check('D. an unknown question is 404, with or without a revision', r.status_code == 404 and r2.status_code == 404, (r.text[:200], r2.status_code))

    # E. X% se upar sab pass
    r = await own.post(M + '/review/pass-above', json={'min': 40, 'mock': 1})
    r2 = await own.post(M + '/review/pass-above', json={'min': 20, 'subject': 'Chemistry'})
    check('E. 40% or more in mock 1: 1 open pair passed (Q1; Q51 and Q7 were passed); then Chemistry 20%+: Q26',
          r.status_code == 200 and r.json()['passed'] == 1 and r2.json()['passed'] == 1, (r.text[:200], r2.text[:200]))
    v = by_card((await get(own, '/review', mock=1))['items'])
    check('E. the table says it: Q1 Q51 Q7 Q26 passed, Q2 still open', [v[k]['status'] for k in ('M01-Q01', 'M01-Q51', 'M01-Q07', 'M01-Q26', 'M01-Q02')]
          == ['CONFIRMED'] * 4 + ['SUGGESTED'], {k: x['status'] for k, x in v.items()})
    check('E. under 20 is refused', (await own.post(M + '/review/pass-above', json={'min': 19})).status_code == 422)
    r = await own.post(M + '/review/pass-above', json={'min': 20, 'hi': 30})
    check('E. the filter\'s top is kept: 20% up to 30% passes nothing (Q2 at 35 and mock 2 Q1 at 50 stay open)', r.status_code == 200 and r.json()['passed'] == 0
          and by_card((await get(own, '/review', mock=1))['items'])['M01-Q02']['status'] == 'SUGGESTED', r.text[:200])

    # F. one pair side by side
    p = await get(own, '/pair', card='M01-Q01', real=q3)
    check('F. the pair: 7 fields, their points add up to the server\'s score (100), both questions, counted, passed',
          len(p['fields']) == 7 and sum(x['points'] for x in p['fields']) == p['score'] == 100 and p['pct'] == 100 and p['by'] == 'ai' and p['counted']
          and p['status'] == 'CONFIRMED' and p['real_q'].get('question', {}).get('text') == q('TEST_N1', 3) and p['aits_q'] is not None
          and [x['name'] for x in p['fields']][0] == 'Idea (concept)', {k: p.get(k) for k in ('pct', 'by', 'score', 'counted', 'status')})
    p = await get(own, '/pair', card='M01-Q07', real=q9)
    check('F. a pair found by tags only: no fields, 40% by tags', p['fields'] == [] and (p['pct'], p['by']) == (40, 'tags'), p)
    check('F. an unknown card 404', (await own.get(M + '/pair', params={'card': 'M09-Q01', 'real': q3})).status_code == 404)

    # G. Khud jodo (the AI held while the press is looked at)
    await setting(own, ai_on=False)
    deep = len(CALLS['deep'])
    r = await own.post(M + '/review/hand', json={'real': q12, 'aits_id': 'AITS-M01-Q03'})
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    check('G. "Khud jodo": real Q12 with AITS-M01-Q03, passed at once; until the AI checks it, at least 20% (by the owner)', r.status_code == 200
          and (rows.get('M01-Q03', {}).get('number'), rows['M01-Q03']['pct'], rows['M01-Q03']['by'], rows['M01-Q03']['status'], rows['M01-Q03']['hand']) == (12, 20, 'owner', 'CONFIRMED', True),
          (err(r), rows.get('M01-Q03')))
    check('G. the AI is asked to check it once', (await S.col('reals').find_one({'_id': q12}))['ask'] == ['M01-Q03'])
    bad = [(await own.post(M + '/review/hand', json={'real': x, 'aits_id': a})).status_code for x, a in ((q4, 'AITS-M01-Q03'), (q12, 'AITS-M99-Q01'), (q12, 'AITS-M03-Q01'), (q12, 'hello'))]
    check('G. a Chemistry question with a Physics AITS question 422, a wrong id 422, an AITS question not in Matched 404, nonsense 422', bad == [422, 422, 404, 422], bad)
    check('G. a student cannot', (await kid.post(M + '/review/hand', json={'real': q12, 'aits_id': 'AITS-M01-Q03'})).status_code == 403)
    await setting(own, ai_on=True)
    await settle()
    rows = by_card((await get(own, '/mocks/1/pairs'))['pairs'])
    rec = await S.col('reals').find_one({'_id': q12})
    check('G. the AI checked it (one deep call): 90% by the AI, still passed; asked once', len(CALLS['deep']) == deep + 1 and (rows['M01-Q03']['pct'], rows['M01-Q03']['by'], rows['M01-Q03']['status'])
          == (90, 'ai', 'CONFIRMED') and rec.get('ask') == [] and rec.get('asked') == ['M01-Q03'], (len(CALLS['deep']) - deep, rec.get('ask'), rec.get('asked'), rows.get('M01-Q03')))

    # H. the low mocks' extra check: Off by default, then On
    await setting(own, aim=45, floor=40)
    deep = len(CALLS['deep'])
    await settle()
    check('H. extra check Off: no AI call for the low mocks', len(CALLS['deep']) == deep)
    await setting(own, extra_on=True)
    await settle()
    rows, r2 = by_card((await get(own, '/mocks/1/pairs'))['pairs']), by_card((await get(own, '/mocks/2/pairs'))['pairs'])
    check('H. extra check On: the open tags-only pairs of the low mocks are checked once each (2 calls): Q2 100%, mock 2 Q1 100%; Q51 (checked) and Q7 (passed by the owner) not',
          len(CALLS['deep']) == deep + 2 and (rows.get('M01-Q07', {}).get('pct'), rows.get('M01-Q07', {}).get('by')) == (40, 'tags')
          and (rows.get('M01-Q02', {}).get('pct'), rows.get('M01-Q02', {}).get('by')) == (100, 'ai') and (r2.get('M02-Q01', {}).get('pct'), r2.get('M02-Q01', {}).get('by')) == (100, 'ai'),
          (len(CALLS['deep']) - deep, rows.get('M01-Q07'), rows.get('M01-Q02'), r2.get('M02-Q01')))
    deep = len(CALLS['deep'])
    await settle()
    check('H. the next run asks nothing again', len(CALLS['deep']) == deep, len(CALLS['deep']) - deep)

    # I. the second checker
    SECOND['AITS-M01-Q03'] = OTHER
    await setting(own, extra_on=False, second_on=True)
    await settle()
    pa = {x['card']: x async for x in S.col('pairs').find({'model1.score': {'$gte': 60}}, {'card': 1, 'real': 1, 'status': 1, 'agree': 1, 'model2.model': 1})}
    issue = await S.col('issues').find_one({'card': 'M01-Q03', 'kind': 'ai'})
    check('I. second checker: 3 calls (one a real question), every pair at 60%+ seen once', len(SECOND_CALLS) == 3 and all((x.get('model2') or {}).get('model') == 'TEST-second' for x in pa.values()), (SECOND_CALLS, pa))
    check('I. both agree: Confirmed; an open pair is passed (mock 2 Q1, mock 1 Q2)', (pa['M02-Q01']['agree'], pa['M02-Q01']['status'], pa['M01-Q02']['status'], pa['M01-Q01']['agree'])
          == ('CONFIRMED', 'CONFIRMED', 'CONFIRMED', 'CONFIRMED'), pa)
    check('I. different grades: DISPUTED, the owner gets an issue, the pair keeps the owner\'s word', pa['M01-Q03']['agree'] == 'DISPUTED' and pa['M01-Q03']['status'] == 'CONFIRMED'
          and issue and 'Do AI alag' in issue['say'], (pa['M01-Q03'], issue))
    n2 = len(SECOND_CALLS)
    await settle()
    p = await get(own, '/pair', card='M01-Q03', real=q12)
    check('I. nothing asked twice; the pair screen shows the second model\'s 7 fields', len(SECOND_CALLS) == n2 and p['second'] and len(p['second']['fields']) == 7 and p['agree'] == 'DISPUTED', p.get('second'))
    check('I. the review row says "dono AI sehmat"', by_card((await get(own, '/review', mock=2))['items'])['M02-Q01']['agree'] == 'CONFIRMED')
    check('I. looking and deciding never wrote the website\'s papers, attempts or records', await snap(SITE) == site)
    await setting(own, second_on=False)

    # J. NTA after memory-based: "pehle se manzoor"
    TAGS[q('TEST_M1', 3)] = TAGS[q('TEST_N3', 3)] = ('Waves', 'Beats', 'Beat frequency', 'beats frequency tuning fork')
    await T.tejas_sets.insert_one(paper('TEST_M1', '2027-01-23', 1, 'memory', n=3))
    await auto(own)
    await settle()
    m3 = await rid('TEST_M1', 3)
    r = await decide(own, 'M01-Q05', m3, 'CONFIRMED')
    check('J. memory-based 23 Jan: Q5 with its Q3 (50%), passed', r.status_code == 200 and by_card((await get(own, '/mocks/1/pairs'))['pairs'])['M01-Q05']['real'] == m3, err(r))
    await T.tejas_sets.insert_one(paper('TEST_N3', '2027-01-23', 1, 'nta', n=3))
    await auto(own)
    await settle()
    row = by_card((await get(own, '/review', mock=1))['items']).get('M01-Q05', {})
    check('J. NTA came: the shift counts by NTA, and Q5\'s new pair says "pehle se manzoor"', row.get('paper') == 'TEST_N3' and row.get('before') is True and row.get('status') == 'SUGGESTED', row)

    # K. rehearsal
    v = await get(own, '/rehearsal')
    check('K. rehearsal without the pack\'s file says so', v['state'] == 'no_file' and 'rehearsal_21jan2026' in v['say'], v)
    await S.col('reference').update_one({'_id': 'current'}, {'$set': {'rehearsal': [
        {'n': 3, 'subject': 'Physics', 'family': 'Ray Optics', 'summary': 'TEST', 'grade': 'B', 'card': 'M01-Q01'},
        {'n': 9, 'subject': 'Physics', 'family': 'Electrostatics', 'summary': 'TEST', 'grade': 'C2', 'card': 'M01-Q04'},
        {'n': 5, 'subject': 'Mathematics', 'family': 'x', 'summary': 'TEST', 'grade': 'B', 'card': ''}]}}, upsert=True)
    check('K. file there, paper not yet: says to add 21 Jan 2026 Shift 1', (await get(own, '/rehearsal'))['state'] == 'no_paper')
    old = paper('TEST_OLD', '2026-01-21', 1, 'memory', n=9, catalog_section_id='jee-main:pyq', pyq_year=2026)
    old.pop('attempt_origin')
    TAGS[q('TEST_OLD', 3)] = ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta')
    TAGS[q('TEST_OLD', 9)] = ('Electrostatics', 'Coulomb law', 'Force between charges', 'charge force coulomb')
    await T.tejas_sets.insert_one(old)
    r = await own.post(M + '/papers', json={'set_id': 'TEST_OLD', 'origin': 'memory'})
    await settle()
    v = await get(own, '/rehearsal')
    it = {i['n']: i for i in v.get('items') or []}
    check('K. ready: 3 hand grades, 9 questions read; the engine\'s % of each hand pair beside it',
          r.status_code == 200 and v['state'] == 'ready' and v['rows'] == 3 and v['read'] == 9 and it[3]['hand_pct'] == 49 and it[3]['hand_aits'] == 'AITS-M01-Q01'
          and it[9]['same'] and it[9]['kept'] and 40 <= (it[9]['hand_pct'] or 0) <= 50 and it[5]['hand_aits'] == '' and it[5]['hand_pct'] is None,
          (r.status_code, r.text[:200], {k: v.get(k) for k in ('state', 'say', 'rows', 'read')}, it))
    if v.get('state') != 'ready':
        return
    check('K. by hand grade: B 2, C2 1 (its average the one pair\'s %)', [(g['grade'], g['n']) for g in v['by_grade']] == [('B', 2), ('C2', 1)]
          and v['by_grade'][1]['avg'] == it[9]['hand_pct'], v['by_grade'])

    # L. the Excel report
    r = await own.get(M + '/report.xlsx')
    wb = load_workbook(io.BytesIO(r.content), read_only=True) if r.status_code == 200 else None
    total = (await get(own, '/review'))['total']
    shifts = len((await get(own, '/count'))['shifts'])
    rows = {n: list(wb[n].iter_rows(values_only=True)) for n in wb.sheetnames} if wb else {}
    check('L. Excel report: Mocks (50), Jodiyan (every pair of the count), Shifts', wb is not None and wb.sheetnames == ['Mocks', 'Jodiyan', 'Shifts'] and len(rows['Mocks']) == 51
          and len(rows['Jodiyan']) == total + 1 and len(rows['Shifts']) == shifts + 1 and 'spreadsheetml' in r.headers.get('content-type', ''), (r.status_code, {k: len(v) for k, v in rows.items()}, total, shifts))

    # Z
    r = await kid.get('/api/attempt-papers/jan-2027')
    check('Z. students see nothing of Matched', r.status_code == 200 and not any(k in json.dumps(r.json()) for k in ('"pct"', '"pairs"', 'model1')), r.text[:200])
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
