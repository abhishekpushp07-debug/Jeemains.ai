"""TEST-ONLY iteration 271 (Phase 1, pockets 3 and 4): "Level aur Tags" and the card's level in the analysis.
The real app in an isolated test DB (kept after the run, its name written to /root/p2/kept_test_dbs.txt; removed only on the owner's word); storage in memory; no AI (a model call fails the run).
Seeds the Student Choice chapter tests, the website's Jod records of TEST_C2 (chapter-wise only: before any AITS paper) and Matched cards:
  Q1-Q7 scores 20, 37, 38, 50, 51, 59, 60; Q8 only Source B's score (72); Q9 card says another subject; Q10 another printed key;
  Q11 card says MCQ, the question is numerical; Q12 a card with no score; Q13 no printed address; TEST_C1 Q1 no card, Q2 copies differ.
A class of 11 sits TEST_C2; riya also sits a PYQ paper, a Student Choice paper and a Misfire Mock (chapter + PYQ questions).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/levels_iso271.py
"""
import asyncio
import hashlib
import json
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from misfire_iso240 import H, T, QID, RESULTS, check, choice, drain, mk, reseed, results, save, settings, staff, student, synced

from tejas import levels as LV
from tejas import matched_ai as A
from tejas import matched_rubric as R
from tejas import matched_store as S

API, OUT = '/api/admin/levels/jee-main', '/root/p2/levels271'
SET, PYQ, MOCK, FIRST = 'TEST_C2', 'TEST_Y1', 3, 26
SCORES = {1: 20, 2: 37, 3: 38, 4: 50, 5: 51, 6: 59, 7: 60}
EXP = {1: 'easy', 2: 'easy', 3: 'medium', 4: 'medium', 5: 'hard', 6: 'hard', 7: 'extremely_hard', 8: 'extremely_hard', **dict.fromkeys(range(9, 14), 'medium')}
JOINED = set(range(1, 9))
FOLD = {'easy': 'easy', 'medium': 'moderate', 'hard': 'tough', 'extremely_hard': 'tough'}
ORDER = ['easy', 'medium', 'hard', 'extremely_hard']
OLD = {'easy', 'moderate', 'tough', 'unrated'}
APP = {'easy': 'easy', 'medium': 'medium', 'hard': 'hard', 'extremely_hard': 'extreme'}
APP_FOLD = {'easy': 'easy', 'medium': 'moderate', 'hard': 'tough', 'extreme': 'tough'}
KEY = {n: 'B' if n <= 10 else '5' for n in range(1, 14)}
RIYA = {1: 'B', 2: 'A', 3: 'B', 5: 'B', 7: 'B', 8: 'A', 9: 'B'}
OTHERS = [{**{n: KEY[n] for n in range(1, k + 1)}, k + 1: 'A' if k + 1 <= 10 else '4'} for k in range(1, 10)]
CLASS = [RIYA, KEY, *OTHERS]
PYQ_TAGS = ('Hard', 'Moderate', '')
PYQ_BAND = {'Hard': 'hard', 'Moderate': 'medium', '': None}


def no_ai(*a, **k):
    raise AssertionError('TEST: a model call was attempted')


def sha(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()


def same(d):
    """An analysis or a result without what moves by itself: the server's clock, when the class (or a result's figures) was last counted, an age in days."""
    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k not in ('server_now', 'computed_at', 'age_days')}
        return [strip(v) for v in x] if isinstance(x, list) else x
    return strip(json.loads(json.dumps(d)))


def acc(band, scripts):
    c = sum(s.get(n) == KEY[n] for s in scripts for n in EXP if EXP[n] == band)
    w = sum(bool(s.get(n)) and s[n] != KEY[n] for s in scripts for n in EXP if EXP[n] == band)
    return round(100 * c / (c + w), 1) if c + w else None


def rec(q, sid, n, kind, answer, subject, state='chapter'):
    qid = QID(f'{sid}-q{n}')
    return {'_id': f'TEST-rec-{MOCK}-{q}', 'exam_slug': 'jee-main', 'series': 'AITS Mock', 'mock': MOCK, 'q': q, 'address': f'AITS Mock {MOCK:02d} / Q{q}', 'type': kind,
            'answer': answer, 'subject': subject, 'text': f'TEST words {q}', 'words_sha': hashlib.sha1(f'w{q}'.encode()).hexdigest(), 'has_paper': False, 'has_chapter': True,
            'state': state, 'qids': [qid], 'seen': [qid], 'places': [{'side': 'chapter', 'set_id': sid, 'qid': qid, 'number': n}]}


def card(q, subject, fmt, key, score=None, b=None):
    return {'_id': R.card_key(MOCK, q), 'mock': MOCK, 'q': q, 'aits_id': R.aits_id(MOCK, q), 'revision': 0, 'flags': [], 'link': {'state': 'waiting'},
            'brief': {'subject': subject, 'format': fmt, 'printed_answer': key, 'difficulty': score, 'band': R.band(score), 'level': R.level(score)},
            'difficulty': {'value': score, 'imported_b': b}}


async def seed_levels():
    recs = [rec(FIRST + n - 1, SET, n, 'mcq' if n <= 10 else 'integer', KEY[n], 'Chemistry') for n in range(1, 13)]   # Q13 prints no address
    cards = [card(FIRST + n - 1, 'Chemistry', 'mcq', 'B', s) for n, s in SCORES.items()]
    cards += [card(FIRST + 7, 'Chemistry', 'mcq', 'B', None, 72), card(FIRST + 8, 'Physics', 'mcq', 'B', 45), card(FIRST + 9, 'Chemistry', 'mcq', 'C', 45),
              card(FIRST + 10, 'Chemistry', 'mcq', 'B', 45), card(FIRST + 11, 'Chemistry', 'numerical', '5', None), card(61, 'Chemistry', 'mcq', 'B', 70)]
    recs += [rec(60, 'TEST_C1', 1, 'mcq', 'B', 'Chemistry'), rec(61, 'TEST_C1', 2, 'mcq', 'B', 'Chemistry', state='review')]
    await T.tejas_question_records.insert_many(recs)
    await S.col('cards').insert_many(cards)
    t = time.time()
    qs = [{'id': QID(f'{PYQ}-q{i + 1}'), 'number': i + 1, 'type': 'mcq', 'subject': 'Physics', 'section': 'Physics Section A', 'topic': 'TEST PYQ topic',
           'text': f'TEST PYQ question {i + 1}', 'options': {'A': '1', 'B': '2', 'C': '3', 'D': '4'}, 'answer': 'B', 'solution': 'TEST', 'difficulty': d} for i, d in enumerate(PYQ_TAGS)]
    await T.tejas_sets.insert_one({'id': PYQ, 'title': 'TEST 21 Jan 2026 · Shift 1', 'exam': 'JEE Main', 'year': '2026', 'status': 'published', 'audience': 'all', 'version': 1, 'revision': 1,
                                   'rules': {'minutes': 60, 'correct': 4, 'wrong': -1, 'skipped': 0, 'numeric_rule': '', 'navigation': 'free', 'numeric_policy': 'integer_exact',
                                             'solution_release': 'after_submit'},
                                   'test_kind': 'pyq', 'master_pyq': True, 'full_length': True, 'pyq_year': 2026, 'pyq_date': '2026-01-21', 'pyq_shift': 1, 'catalog_section_id': 'jee-main:pyq',
                                   'live_enabled': True, 'start_at': t - 3600, 'rights_report': True, 'attribution': '', 'source': 'TEST', 'created_at': t, 'questions': qs})


async def sit_n(c, sid, by_number=None):
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    assert r.status_code == 200, (sid, r.status_code, r.text[:300])
    a = r.json()
    for q in a['questions']:
        v = (by_number or {}).get(q['number'])
        if v:
            rr = await save(c, a['id'], q['id'], v)
            assert rr.status_code == 200, rr.text[:300]
    r = await c.post(f"/api/attempts/{a['id']}/submit")
    assert r.status_code in (200, 202), r.text[:300]
    return a['id'], (await results(c, a['id'])).json()


async def analysis(c, aid, query='', ready=True):
    r = d = None
    for _ in range(80):
        r = await c.get(f'/api/attempts/{aid}/analysis' + query)
        d = r.json() if r.status_code == 200 else None
        if d and (not ready or d['class']['state'] == 'ready'):
            break
        await drain()
        await asyncio.sleep(0.3)
    return r, d


async def flip(c, home, on, rev=None, owner=None):
    if rev is None:
        rev = (await (owner or c).get(API)).json()['revision']
    return await c.put(API + '/switch', json={'home': home, 'on': on, 'expected_revision': rev})


async def frozen(sid, aid):
    a = await T.tejas_attempts.find_one({'id': aid})
    return sha([await T.tejas_sets.find_one({'id': sid}), a, await T.tejas_ledgers.find_one({'id': aid}),
                await T.tejas_packs.find_one({'_id': a.get('pack_id')}) or await T.tejas_packs.find_one({'id': a.get('pack_id')})])


async def build():
    """Everything the checks and the browser bridge stand on. No switch is touched here: both start Off."""
    A.call_model = no_ai
    choice.reset()
    await reseed()
    await seed_levels()
    own, rev, riya, arjun = await staff('owner'), await staff('reviewer'), await student('9811127101'), await student('9811127102')
    aid, _ = await sit_n(riya, SET, RIYA)
    arjun_aid, _ = await sit_n(arjun, SET, KEY)
    for k, script in enumerate(OTHERS):
        await sit_n(await student(f'98111272{k:02d}'), SET, script)
    pyq, _ = await sit_n(riya, PYQ)
    r = await settings(own, pick=True)
    assert r.status_code == 200, r.text[:300]
    picks = [(SET, 1), (SET, 7), (SET, 9), ('TEST_P1', 1)]
    r = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick',
                                                    'question_ids': [choice.token_of(s, QID(f'{s}-q{n}')) for s, n in picks]})
    assert r.status_code in (200, 201), r.text[:300]
    cset = r.json()['set_id']
    caid, _ = await sit_n(riya, cset)
    r = await settings(own, pick=True, misfire=True)
    assert r.status_code == 200, r.text[:300]
    await synced(riya)
    r = await mk(riya, counts={'Physics': 3, 'Chemistry': 5, 'Mathematics': 0}, chapters={'Physics': ['TEST PYQ topic'], 'Chemistry': ['TEST Chemistry chapter 2']})
    assert r.status_code == 200, r.text[:300]
    mset = r.json()['set_id']
    maid, _ = await sit_n(riya, mset)
    return {'own': own, 'rev': rev, 'riya': riya, 'arjun': arjun, 'arjun_aid': arjun_aid, 'aid': aid, 'pyq': pyq, 'cset': cset, 'caid': caid, 'mset': mset, 'maid': maid, 'picks': picks}


def bands_of(an):
    return {q['id']: q.get('band', 'ABSENT') for q in an['questions']}


async def owner_page(x):
    own, rev, riya, anon = x['own'], x['rev'], x['riya'], H_client()
    r = await own.get(API)
    v = r.json()
    homes = {h['key']: h for h in v['homes']}
    check('page: one row for each home, in order; AITS, Chapter-wise and High chance (charan 7) carry a switch', r.status_code == 200
          and [h['key'] for h in v['homes']] == ['aits', 'chapters', 'high_chance', 'choice', 'shift', 'pyq']
          and [h['switch'] for h in v['homes']] == [True, True, True, False, True, False] and homes['high_chance']['on'] is False
          and v['exam'] == {'slug': 'jee-main', 'name': 'JEE Main'}, r.text[:300])
    check('page: both switches start Off, nobody has pressed them, revision 0, no log', homes['aits']['on'] is False and homes['chapters']['on'] is False and not homes['aits']['at']
          and not homes['chapters']['at'] and v['revision'] == 0 and v['log'] == [] and not await T.tejas_level_settings.count_documents({}), (v['revision'], v['log']))
    check('page: Student Choice / Misfire follow Chapter-wise; PYQ and BITSAT have no switch; 2027 Jan Attempt waits for Phase 2',
          homes['choice']['line'].startswith('Level Chapter-wise ke switch ke saath chalta hai') and 'students ke result se' in homes['choice']['line']
          and homes['pyq']['source'] == 'Students ke result se' and homes['shift']['on'] is False and homes['shift']['name'] == '2027 Jan Attempt', homes['choice'])
    c = homes['chapters']
    reasons = {x['code']: x['n'] for x in c['reasons']}
    check('page, Chapter-wise: 8 Live tests, 209 questions; 8 get the card\'s level, 201 show Medium, each with its reason', (c['tests'], c['questions'], c['card'], c['medium']) == (8, 209, 8, 201)
          and reasons == {'no_address': 195, 'subject': 1, 'answer': 1, 'format': 1, 'pending': 1, 'no_card': 1, 'differs': 1} and c['jod'] == {'chapter': 14, 'card': 8}, (c, reasons))
    a = homes['aits']
    check('page, AITS: no paper in the Jod yet, 0 of 50 mocks on the website', (a['questions'], a['card'], a['medium'], a['mocks_site'], a['mocks_total']) == (0, 0, 0, 0, 50), a)
    lv = v['levels']
    check('page: the four levels with their score ranges', lv['order'] == ORDER and lv['ranges'] == {'easy': [0, 37], 'medium': [38, 50], 'hard': [51, 59], 'extremely_hard': [60, 100]}
          and lv['names']['extremely_hard'] == 'Extremely hard', lv)
    check('page: the strip on top: Excel, Jod, chapter names (the old switch stays on the Jod screen)', set(v['strip']) == {'excel', 'jod', 'names'} and v['strip']['jod']['made'] is False
          and v['strip']['jod']['section'] == 'jee-main:aits' and v['strip']['names']['on'] is False, v['strip'])
    for code in ('subject', 'answer', 'format', 'pending', 'no_card', 'differs'):
        r = await own.get(API + '/medium', params={'home': 'chapters', 'reason': code})
        d = r.json()
        check(f'owner\'s list: the one "Medium" question with the reason "{code}" is named with its test, number and words', r.status_code == 200 and d['total'] == 1 and len(d['items']) == 1
              and d['items'][0]['code'] == code and d['items'][0]['say'] and ' · Q' in d['items'][0]['where'], r.text[:300])
    r = await own.get(API + '/medium', params={'home': 'chapters', 'page': 2})
    d = r.json()
    check('owner\'s list: 201 questions, 50 a page; a wrong home is refused', d['total'] == 201 and len(d['items']) == 50 and d['page_size'] == 50
          and (await own.get(API + '/medium', params={'home': 'pyq'})).status_code == 422 and (await own.get(API + '/medium')).status_code == 422, (d['total'], len(d['items'])))
    body = {'home': 'chapters', 'on': True, 'expected_revision': 0}
    codes = [[(await c.get(API)).status_code, (await c.get(API + '/medium', params={'home': 'chapters'})).status_code, (await c.put(API + '/switch', json=body)).status_code] for c in (anon, riya, rev)]
    check('only the owner: no sign-in 401; a student and a reviewer 403 (page, list and switch); nothing was switched', codes == [[401] * 3, [403] * 3, [403] * 3]
          and not await T.tejas_level_settings.count_documents({}), codes)
    bad = [(await own.put(API + '/switch', json=b)).status_code for b in ({'home': 'pyq', 'on': True, 'expected_revision': 0}, {'home': 'chapters', 'on': 'yes', 'expected_revision': 0},
                                                                         {'home': 'chapters', 'on': 1, 'expected_revision': 0}, {'home': 'chapters', 'on': True},
                                                                         {'home': 'chapters', 'on': True, 'expected_revision': 0, 'extra': 1}, {'home': 'chapters', 'on': True, 'expected_revision': -1})]
    other = [(await own.get('/api/admin/levels/bitsat')).status_code, (await own.put('/api/admin/levels/bitsat/switch', json=body)).status_code,
             (await own.get('/api/admin/levels/bitsat/medium', params={'home': 'chapters'})).status_code]
    check('a body that is not exactly {home, on, expected_revision} is 422; another exam is 404; nothing was switched', bad == [422] * 6 and other == [404] * 3
          and not await T.tejas_level_settings.count_documents({}), (bad, other))


async def chhooti(x):
    """Edges (pocket 1b): a BITSAT test, a 2027 Jan Attempt / PYQ paper and a shift paper follow no switch even with both On; an All India (AITS) paper
    follows only the AITS switch and takes the card of its paper-side record."""
    own = x['own']
    await T.tejas_series.insert_one({'_id': 'TEST-series-271', 'exam_slug': 'jee-main', 'title': 'TEST All India'})
    pq = QID('TEST_A1-q1')
    await T.tejas_question_records.insert_one({**rec(70, 'TEST_A1', 1, 'mcq', 'B', 'Chemistry'), '_id': f'TEST-rec-{MOCK}-70', 'has_paper': True, 'has_chapter': False,
                                               'places': [{'side': 'paper', 'set_id': 'TEST_A1', 'qid': pq, 'number': 1}]})
    await S.col('cards').insert_one(card(70, 'Chemistry', 'mcq', 'B', 55))
    await T.tejas_operations.update_one({'_id': 'question-link:jee-main'}, {'$set': {'run': 'TEST-run-4'}}, upsert=True)
    LV.forget()
    LV._series.clear()
    aits = {'id': 'TEST-aits-attempt', 'series_id': 'TEST-series-271', 'exam': 'JEE Main', 'test_kind': 'series'}
    others = [{'exam': 'BITSAT', 'test_kind': 'chapter', 'set_id': SET}, {'exam': 'BITSAT', 'test_kind': 'choice'}, {'exam': 'JEE Main', 'test_kind': 'pyq', 'set_id': PYQ},
              {'exam': 'JEE Main', 'test_kind': 'shift'}, {'exam': 'JEE Main', 'test_kind': 'high_chance'}, {'exam': 'JEE Main', 'test_kind': 'matched'}]
    off = await LV.for_questions(aits, [{'id': pq}])
    await flip(own, 'aits', True)
    await flip(own, 'chapters', True)
    marks = [await LV.mark_for(o) for o in others]
    homes = [await LV.homes_of(o) for o in others]
    got = await LV.for_questions(aits, [{'id': pq}, {'id': QID('TEST_A1-q2')}])
    check('both On: BITSAT, a PYQ paper and Matched follow no switch; a shift paper (charan 9) and High chance only their own (Off): no mark, analysis as today',
          marks == [''] * 6 and homes == [(), (), (), ('shift',), ('high_chance',), ()], (marks, homes))
    check('AITS paper: Off gives nothing; On, its question takes its paper-side card (Hard) and a question with no record is Medium',
          off == {} and got == {pq: ('hard', 'card'), QID('TEST_A1-q2'): ('medium', 'default')} and await LV.homes_of(aits) == ('aits',) and await LV.mark_for(aits), (off, got))
    await flip(own, 'aits', False)
    check('AITS Off again, Chapter-wise On: the AITS paper shows nothing new', await LV.for_questions(aits, [{'id': pq}]) == {} and await LV.mark_for(aits) == '')
    await flip(own, 'chapters', False)


def H_client():
    from choice_iso229 import client
    return client()


async def main():
    os.makedirs(OUT, exist_ok=True)
    assert not H.leftover_real_handles()
    brief = {'subject': 'Chemistry', 'format': 'mcq', 'printed_answer': 'B', 'difficulty': 60, 'level': 'extremely_hard'}
    r0, c0 = {'state': 'chapter', 'type': 'mcq', 'answer': 'B', 'subject': 'Chemistry'}, {'brief': brief}
    V = lambda r, c: LV.verdict(r, c)[:2]   # noqa: E731
    check('rule: 0-37 Easy, 38-50 Medium, 51-59 Hard, 60-100 Extremely hard (60 is Extremely hard)',
          [R.level(v) for v in (0, 37, 38, 50, 51, 59, 60, 100)] == ['easy', 'easy', 'medium', 'medium', 'hard', 'hard', 'extremely_hard', 'extremely_hard'])
    check('locks: a card joins only when subject, MCQ / numerical and the printed key all say the same; every other case has its reason',
          V(r0, c0) == ('extremely_hard', '') and V({**r0, 'answer': 'b'}, c0)[0] == 'extremely_hard' and V(None, c0) == (None, 'no_address') and V({**r0, 'state': 'gone'}, c0) == (None, 'no_address')
          and V({**r0, 'state': 'review'}, c0) == (None, 'differs') and V(r0, None) == (None, 'no_card') and V(r0, {'brief': {**brief, 'level': None, 'difficulty': None}}) == (None, 'pending')
          and V(r0, {'brief': {**brief, 'subject': 'Physics'}}) == (None, 'subject') and V({**r0, 'subject': ''}, c0) == (None, 'subject') and V({**r0, 'type': 'integer'}, c0) == (None, 'format')
          and V({**r0, 'answer': 'C'}, c0) == (None, 'answer') and V({**r0, 'type': 'integer', 'answer': '5.0'}, {'brief': {**brief, 'format': 'numerical', 'printed_answer': '5'}})[0] == 'extremely_hard')
    x = await build()
    own, riya, aid = x['own'], x['riya'], x['aid']
    num = {QID(f'{SET}-q{n}'): n for n in range(1, 14)}

    # ---------------- Off: what it always was
    r, a0 = await analysis(riya, aid)
    check('Off: the chapter test\'s analysis opens with the class of 11', r.status_code == 200 and a0 and a0['class']['state'] == 'ready' and a0['class']['n'] == 11 and a0['overview']['score'] == 18, r.text[:300])
    check('Off: three names from the paper\'s own tag; no four-level field anywhere', 'bands' not in a0['difficulty'] and 'bands' not in a0['copy'] and all('band' not in q for q in a0['questions'])
          and {q['difficulty'] for q in a0['questions']} == {'moderate'} and a0['difficulty']['sources'] == {'paper': 13} and '"band' not in r.text, a0['difficulty']['sources'])
    check('Off: no app level field (questions[].level) and the old words Easy / Moderate / Tough', all('level' not in q for q in a0['questions'])
          and a0['copy']['levels'] == {'easy': 'Easy', 'moderate': 'Moderate', 'tough': 'Tough', 'unrated': 'Not rated'}, a0['copy']['levels'])
    _, cmp0 = await analysis(riya, aid, '?mode=comparative&compare=topper')
    check('Off: Compare has no by_band and no by_level', cmp0['compare']['available'] and 'by_band' not in cmp0['compare'] and 'by_level' not in cmp0['compare'] and [d['level'] for d in cmp0['compare']['by_difficulty']] == ['moderate'], cmp0['compare'].get('by_difficulty'))
    _, p0 = await analysis(riya, x['pyq'])
    _, ch0 = await analysis(riya, x['caid'], ready=False)
    _, m0 = await analysis(riya, x['maid'], ready=False)
    res0 = (await riya.get(f'/api/attempts/{aid}/results')).json()
    f0, site0 = await frozen(SET, aid), sha([d async for d in T.tejas_question_records.find({}).sort('_id', 1)] + [d async for d in S.col('cards').find({}).sort('_id', 1)])
    pdf = await riya.get(f'/api/attempts/{aid}/analysis/report.pdf')
    Path(OUT + '/off.pdf').write_bytes(pdf.content)
    import fitz
    off_text = ' '.join(p.get_text() for p in fitz.open(stream=pdf.content, filetype='pdf'))
    check('Off: the report PDF has the three-name table', pdf.status_code == 200 and 'Extremely hard' not in off_text and 'sawaal ke card se' not in off_text and 'Moderate' in off_text
          and 'Difficulty: Easy, Moderate, Tough aur Easy ka leak' in off_text, pdf.status_code)

    await owner_page(x)

    # ---------------- Chapter-wise On
    r = await flip(own, 'chapters', True, 0)
    v = r.json()
    ch = {h['key']: h for h in v.get('homes', [])}.get('chapters', {})
    check('switch: Chapter-wise On is written with who and when; the revision moves to 1; the log has it', r.status_code == 200 and ch.get('on') is True and ch.get('by', '').startswith('QA229 owner')
          and abs(ch.get('at', 0) - time.time()) < 60 and v['revision'] == 1 and [(p['home'], p['on'], p['by_name'][:11]) for p in v['log']] == [('chapters', True, 'QA229 owner')], r.text[:300])
    check('switch: one audit row saying only the level\'s name changes', await T.tejas_audits.count_documents({'action': 'Level switch: Chapter-wise ON', 'resource': 'levels:jee-main'}) == 1)
    check('switch: an old page (revision 0) is told 409 and changes nothing', (await flip(own, 'aits', True, 0)).status_code == 409 and (await own.get(API)).json()['revision'] == 1)
    r = await flip(own, 'chapters', True, 1)
    check('switch: a press that changes nothing writes nothing', r.status_code == 200 and r.json()['revision'] == 1 and await T.tejas_audits.count_documents({'action': {'$regex': '^Level switch'}}) == 1)
    r, on = await analysis(riya, aid)
    b = on['difficulty'].get('bands') or {}
    got = {num[q['id']]: q.get('band') for q in on['questions']}
    check('On: every question of the chapter test carries its card\'s level; a question no card is joined to is Medium', got == EXP, got)
    check('On: the four-level table: Easy 2, Medium 7, Hard 2, Extremely hard 2, with right / wrong / left', b.get('order') == ORDER and b['all'] == {
        'easy': {'count': 2, 'correct': 1, 'incorrect': 1, 'skipped': 0, 'attempted': 2, 'accuracy': 50.0}, 'medium': {'count': 7, 'correct': 2, 'incorrect': 0, 'skipped': 5, 'attempted': 2, 'accuracy': 100.0},
        'hard': {'count': 2, 'correct': 1, 'incorrect': 0, 'skipped': 1, 'attempted': 1, 'accuracy': 100.0}, 'extremely_hard': {'count': 2, 'correct': 1, 'incorrect': 1, 'skipped': 0, 'attempted': 2, 'accuracy': 50.0}}
        and [(s['name'], {k: s['levels'][k]['count'] for k in ORDER}) for s in b['by_subject']] == [('Chemistry', {'easy': 2, 'medium': 7, 'hard': 2, 'extremely_hard': 2})], b.get('all'))
    old = on['difficulty']['all']
    check('On: the old three names are still there for old phones: Easy 2, Moderate 7, Tough 4 (Hard + Extremely hard), Not rated 0',
          {k: old[k]['count'] for k in old} == {'easy': 2, 'moderate': 7, 'tough': 4, 'unrated': 0} and (old['tough']['correct'], old['tough']['incorrect'], old['tough']['skipped']) == (2, 1, 1)
          and {num[q['id']]: q['difficulty'] for q in on['questions']} == {n: FOLD[l] for n, l in EXP.items()}, {k: old[k]['count'] for k in old})
    check('On (owner, 29 Nov): on a card-level paper the old keys are named Easy / Medium / Hard (no Moderate, no Tough); the keys themselves are the same four',
          on['copy']['levels'] == {'easy': 'Easy', 'moderate': 'Medium', 'tough': 'Hard', 'unrated': 'Not rated'} and set(on['copy']['levels']) == OLD, on['copy']['levels'])
    check('On: "N sawaal: sawaal ke card se" counts only the 8 joined questions; nothing says which questions are Medium for want of a card; nothing waits for students',
          on['difficulty']['sources'] == {'card': 8} and {q['difficulty_source'] for q in on['questions']} == {'card'} and on['difficulty']['unlock'] is None
          and on['copy']['level_sources']['card'] == 'card se' and on['copy']['bands'] == {'easy': 'Easy', 'medium': 'Medium', 'hard': 'Hard', 'extremely_hard': 'Extremely hard'}, on['difficulty']['sources'])
    leak = [k for k in ('"default"', 'no_card', 'no_address', 'pending', 'AITS Mock', 'difficulty_score', 'imported_b', 'printed_answer', 'Subject alag') if k in r.text]
    check('On: no score of a card, no reason and no address is sent to the student', not leak, leak)
    check('On: Leak is the Easy question he got wrong; "Hard aur Extremely hard jo aapne nikale" is Q5 and Q7', sorted(num[i] for i in on['difficulty']['leak']['wrong']) == [2]
          and on['difficulty']['leak']['skipped'] == [] and on['difficulty']['leak']['marks'] == 5 and sorted(num[i] for i in on['difficulty']['tough_solved']) == [5, 7], on['difficulty']['leak'])
    keep = lambda an: (an['overview']['score'], an['overview'].get('rank'), an['overview'].get('percentile'), [(q['id'], q['outcome'], q['marks'], q['response'], q['tag']) for q in an['questions']],  # noqa: E731
                       an['analysis_version'], an['rules_version'])
    check('On: the score, rank, percentile and every right / wrong / marks / tag are what they were; the versions did not move', keep(on) == keep(a0), (on['overview']['score'], on['overview'].get('rank')))
    r = await riya.get(f'/api/attempts/{aid}/analysis/questions', params={'filter': 'wrong'})
    check('On: the filtered question list carries the level too', r.status_code == 200 and sorted((num[q['id']], q['band']) for q in r.json()['items']) == [(2, 'easy'), (8, 'extremely_hard')]
          and sorted((num[q['id']], q.get('level')) for q in r.json()['items']) == [(2, 'easy'), (8, 'extreme')], r.text[:200])
    got = {num[q['id']]: q.get('level', 'ABSENT') for q in on['questions']}
    check('On, app field: every question carries questions[].level (easy / medium / hard / extreme), and each one folds to its old key',
          got == {n: APP[l] for n, l in EXP.items()} and all(APP_FOLD[q['level']] == q['difficulty'] for q in on['questions']), got)
    from tejas.analysis import next_three
    pot = {'steps': [{'key': 'careless', 'marks': 0, 'questions': []}, {'key': 'guard', 'marks': 5, 'questions': ['x1']}, {'key': 'reinvest', 'marks': 0, 'minutes': 0, 'questions': []}]}
    lk, sm = {'marks': 0, 'wrong': [], 'skipped': []}, {'penalties': 0, 'incorrect': 0}
    n3 = lambda carded: next_three([], pot, lk, [], sm, True, carded)[0]['detail']   # noqa: E731
    check('"Agle 3 kaam": the risk line says "Hard aur Extremely hard" on a card-level paper and "Tough" on any other', n3(True).startswith('1 Hard aur Extremely hard sawaal galat hue')
          and n3(False).startswith('1 Tough sawaal galat hue') and next_three([], pot, lk, [], sm, True)[0]['detail'] == n3(False), (n3(True), n3(False)))
    await T.tejas_attempts.update_one({'id': x['arjun_aid']}, {'$unset': {'test_kind': ''}})   # TEST: an attempt from before attempts carried their kind (arjun's, not riya's)
    _, ar = await analysis(x['arjun'], x['arjun_aid'])
    check('an old attempt with no test_kind: its test says it is chapter-wise, so it shows the card levels too', {num[q['id']]: q.get('level') for q in ar['questions']} == {n: APP[l] for n, l in EXP.items()}
          and ar['difficulty']['sources'] == {'card': 8}, ar['difficulty'].get('sources'))
    doc = await T.tejas_analysis.find_one({'_id': aid + ':original'})
    exp = doc['expires_at'] if doc['expires_at'].tzinfo else doc['expires_at'].replace(tzinfo=timezone.utc)
    days = (exp - datetime.now(timezone.utc)).total_seconds() / 86400
    check('On: the saved analysis is kept under the switch\'s mark, for 14 days', any(str(m).startswith('lvl:') for m in doc['mark']) and 13.98 < days <= 14.0, (doc['mark'], days))
    for target, scripts in (('topper', [KEY]), ('average', CLASS)):
        r, c = await analysis(riya, aid, '?mode=comparative&compare=' + target)
        c = c['compare']
        want = [{'band': k, 'you': acc(k, [RIYA]), 'them': acc(k, scripts)} for k in ORDER]
        fold = {'easy': ['easy'], 'moderate': ['medium'], 'tough': ['hard', 'extremely_hard']}
        legacy = {d['level']: d['them'] for d in c.get('by_difficulty', [])}
        tough = [s for s in scripts]
        tc = sum(s.get(n) == KEY[n] for s in tough for n in EXP if FOLD[EXP[n]] == 'tough')
        tw = sum(bool(s.get(n)) and s[n] != KEY[n] for s in tough for n in EXP if FOLD[EXP[n]] == 'tough')
        check(f'On, Compare with {target}: "Difficulty par Accuracy" by the four levels, counted again on the card\'s levels; the old three-name list beside it',
              c['available'] and c.get('by_band') == want and set(legacy) == set(fold) and legacy['easy'] == acc('easy', scripts) and legacy['moderate'] == acc('medium', scripts)
              and legacy['tough'] == round(100 * tc / (tc + tw), 1) and set(c['profile']['difficulty']) == OLD and '"entry"' not in r.text, (c.get('by_band'), want, legacy))
        check(f'On, Compare with {target}: the app\'s compare.by_level is by_band under the app\'s four names', c.get('by_level') == [{'level': APP[w['band']], 'you': w['you'], 'them': w['them']} for w in want], c.get('by_level'))
    pdf = await riya.get(f'/api/attempts/{aid}/analysis/report.pdf')
    Path(OUT + '/on.pdf').write_bytes(pdf.content)
    text = ' '.join(p.get_text() for p in fitz.open(stream=pdf.content, filetype='pdf'))
    check('On: the report PDF has the four-level table, "8 sawaal: sawaal ke card se" and "Hard aur Extremely hard sawaal jo aapne nikale"', pdf.status_code == 200 and 'Extremely hard' in text
          and '8 sawaal: sawaal ke card se' in text and 'Hard aur Extremely hard sawaal jo aapne nikale' in text and 'Difficulty: Easy, Medium, Hard, Extremely hard aur Easy ka leak' in text
          and 'Difficulty: Easy, Moderate, Tough' not in text and 'Not rated' not in text.split('6. Difficulty')[1].split('7. Question Journey')[0], pdf.status_code)
    res1 = (await riya.get(f'/api/attempts/{aid}/results')).json()
    parts = (same(res1) == same(res0), await frozen(SET, aid) == f0,
             sha([d async for d in T.tejas_question_records.find({}).sort('_id', 1)] + [d async for d in S.col('cards').find({}).sort('_id', 1)]) == site0)
    check('On: the result page is the same; nothing is written into the test, the frozen paper, the answers or the marks; the Jod and the cards are only read',
          all(parts), (parts, [k for k in same(res0) if same(res1).get(k) != same(res0).get(k)]))

    # ---------------- Student Choice and Misfire Mock: the question's home decides
    _, ch1 = await analysis(riya, x['caid'], ready=False)
    tok = {choice.token_of(s, QID(f'{s}-q{n}')): (s, n) for s, n in x['picks']}
    got = {tok[q['id']]: (q.get('band'), q['difficulty'], q['difficulty_source']) for q in ch1['questions']}
    check('Student Choice paper: each copy shows its chapter question\'s level (Easy, Extremely hard), and Medium where no card is joined',
          got == {(SET, 1): ('easy', 'easy', 'card'), (SET, 7): ('extremely_hard', 'tough', 'card'), (SET, 9): ('medium', 'moderate', 'card'), ('TEST_P1', 1): ('medium', 'moderate', 'card')}
          and ch1['difficulty']['sources'] == {'card': 2} and ch1['difficulty']['bands']['order'] == ORDER, got)
    paper = await T.tejas_choice_papers.find_one({'id': x['mset']})
    src = {q['id']: (q['source_set_id'], q['source_question_id']) for q in paper['questions']}
    tags = {QID(f'{PYQ}-q{i + 1}'): d for i, d in enumerate(PYQ_TAGS)}
    want = {i: (EXP[num[q]], 'card') if s == SET else (PYQ_BAND[tags[q]], 'none' if not tags[q] else 'paper') for i, (s, q) in src.items()}
    _, m1 = await analysis(riya, x['maid'], ready=False)
    got = {q['id']: (q.get('band', 'ABSENT'), q['difficulty_source']) for q in m1['questions']}
    joined = sum(1 for s, q in src.values() if s == SET and num[q] in JOINED)
    check('Misfire Mock: a chapter question shows its card\'s level; a PYQ question keeps its students\'-result level (Tough = Hard, Moderate = Medium, Not rated on its own row)',
          len(src) == 8 and sum(s == PYQ for s, _ in src.values()) == 3 and got == want and m1['difficulty']['bands']['order'] == [*ORDER, 'unrated'] and m1['copy']['bands']['unrated'] == 'Not rated'
          and m1['difficulty']['sources'] == {**({'card': joined} if joined else {}), 'paper': 2, 'none': 1} and m1['difficulty']['bands']['all']['unrated']['count'] == 1
          and sum(g['count'] for g in m1['difficulty']['bands']['all'].values()) == 8, (got, want, m1['difficulty']['sources']))
    lv = {q['id']: q.get('level', 'ABSENT') for q in m1['questions']}
    check('Misfire Mock, app field: a level on every rated question (a PYQ Tough is hard, Moderate is medium); the one not rated has none; Medium / Hard words',
          lv == {i: APP[b] if b else 'ABSENT' for i, (b, _) in want.items()} and m1['copy']['levels']['tough'] == 'Hard', lv)
    _, p1 = await analysis(riya, x['pyq'])
    check('PYQ paper: nothing changed (students\' results, three names)', same(p1) == same(p0) and 'bands' not in p1['difficulty'], p1['difficulty'].get('sources'))

    # ---------------- a card or the Jod changes: an old result shows it on its next read
    await S.col('cards').update_one({'_id': R.card_key(MOCK, FIRST)}, {'$set': {'brief.difficulty': 55, 'brief.level': 'hard', 'brief.band': 'Hard'}})
    await S.bump()
    _, an = await analysis(riya, aid)
    check('a card\'s score changes (Q1: 20 to 55): the old result shows Hard on its next read; its Leak follows', {num[q['id']]: q['band'] for q in an['questions']}[1] == 'hard'
          and an['difficulty']['bands']['all']['easy']['count'] == 1 and an['difficulty']['bands']['all']['hard']['count'] == 3, an['difficulty']['bands']['all'])
    await S.col('cards').update_one({'_id': R.card_key(MOCK, FIRST)}, {'$set': {'brief.difficulty': 20, 'brief.level': 'easy', 'brief.band': 'Easy'}})
    await S.bump()
    await T.tejas_question_records.update_one({'_id': f'TEST-rec-{MOCK}-{FIRST + 4}'}, {'$set': {'state': 'review'}})   # TEST: as "Jod banao" leaves a pair whose copies differ
    await T.tejas_operations.update_one({'_id': 'question-link:jee-main'}, {'$set': {'run': 'TEST-run-2'}}, upsert=True)
    LV.forget()
    _, an = await analysis(riya, aid)
    r = await own.get(API + '/medium', params={'home': 'chapters', 'reason': 'differs'})
    check('the Jod finds the copies at Q5\'s address differ: the card leaves the question (Hard to Medium), the count of card questions falls to 7, the owner\'s list names it',
          {num[q['id']]: q['band'] for q in an['questions']}[5] == 'medium' and an['difficulty']['sources'] == {'card': 7} and r.json()['total'] == 2, (an['difficulty']['sources'], r.json()['total']))
    await T.tejas_question_records.update_one({'_id': f'TEST-rec-{MOCK}-{FIRST + 4}'}, {'$set': {'state': 'chapter'}})
    await T.tejas_operations.update_one({'_id': 'question-link:jee-main'}, {'$set': {'run': 'TEST-run-3'}})
    LV.forget()
    _, an = await analysis(riya, aid)
    check('put right and joined again: the analysis is the On one again', same(an) == same(on), an['difficulty']['sources'])

    # ---------------- Off again; AITS alone; both
    r = await flip(own, 'chapters', False)
    _, off = await analysis(riya, aid)
    _, ch2 = await analysis(riya, x['caid'], ready=False)
    _, m2 = await analysis(riya, x['maid'], ready=False)
    _, cmp2 = await analysis(riya, aid, '?mode=comparative&compare=topper')
    check('Off again: the chapter test, the Student Choice paper, the Misfire Mock and Compare are exactly what they were', r.status_code == 200 and same(off) == same(a0) and same(ch2) == same(ch0)
          and same(m2) == same(m0) and same(cmp2) == same(cmp0), [k for k in a0 if same(off).get(k) != same(a0).get(k)])
    pdf = await riya.get(f'/api/attempts/{aid}/analysis/report.pdf')
    text = ' '.join(p.get_text() for p in fitz.open(stream=pdf.content, filetype='pdf'))
    check('Off again: the report PDF is the three-name one', pdf.status_code == 200 and 'Extremely hard' not in text and text == off_text)
    r = await flip(own, 'aits', True)
    _, an = await analysis(riya, aid)
    _, ch3 = await analysis(riya, x['caid'], ready=False)
    _, m3 = await analysis(riya, x['maid'], ready=False)
    homes = {h['key']: h for h in r.json()['homes']}
    check('AITS On alone: a chapter test, a Student Choice paper and a Misfire Mock of chapter questions do not change', r.status_code == 200 and homes['aits']['on'] is True and homes['chapters']['on'] is False
          and same(an) == same(a0) and same(ch3) == same(ch0) and same(m3) == same(m0), '')
    await flip(own, 'chapters', True)
    _, an = await analysis(riya, aid)
    _, p2 = await analysis(riya, x['pyq'])
    check('both On: the chapter test shows card levels again; the PYQ paper still does not change', same(an) == same(on) and same(p2) == same(p0), an['difficulty'].get('sources'))
    await flip(own, 'aits', False)
    r = await flip(own, 'chapters', False)
    v = r.json()
    _, an = await analysis(riya, aid)
    n = await T.tejas_audits.count_documents({'action': {'$regex': '^Level switch'}, 'resource': 'levels:jee-main'})
    check('both Off at the end: all as before; 6 presses, each on the record with who and when, newest first', same(an) == same(a0) and v['revision'] == 6 and n == 6
          and [(p['home'], p['on']) for p in v['log']] == [('chapters', False), ('aits', False), ('chapters', True), ('aits', True), ('chapters', False), ('chapters', True)]
          and all(p['by_name'] and p['at'] for p in v['log']), (v['revision'], n, v['log']))
    await chhooti(x)
    check('nothing was written into the test, the frozen paper, the answers or the marks by any of this', await frozen(SET, aid) == f0)
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    """Owner's rule (29 Nov 2026): this suite does not drop its test DB. Its name is written down; it is removed only on his word."""
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} levels_iso271 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
