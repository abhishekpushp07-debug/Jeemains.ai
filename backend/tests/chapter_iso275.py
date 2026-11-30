"""TEST-ONLY iteration 275 (Phase 2, charan 5): one chapter one name (no number), the tags door, Class 11 / 12.
Builds on levels_iso271's world in an isolated test DB (kept after the run, its name written to /root/p2/kept_test_dbs.txt). Storage in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/chapter_iso275.py
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, T, QID, RESULTS, check, build, sit_n, analysis, flip, frozen, same, sha, MOCK, FIRST, SET, PYQ, API
from choice_iso229 import qset, client
from misfire_iso240 import synced, mk

from tejas import chapter_name as CN
from tejas import matched_rubric as R
from tejas import matched_store as S
from tejas import question_tags as QT

C9, OUT, SERIES = 'TEST_C9', '/root/p2/chapter275', 'TEST-series-275'
CH2, CH9 = 'TEST Chemistry chapter 2', 'TEST Chemistry chapter 9'
TAG_KEYS = {'topic', 'subtopic', 'concept', 'type', 'skill', 'source'}
DOOR_KEYS = {'updated_at', 'questions', 'question_id', 'tags', 'notes', 'title', 'text'} | TAG_KEYS
STAMP = int(time.time())


def keys_of(x):
    if isinstance(x, dict):
        return set(x) | set().union(*[keys_of(v) for k, v in x.items() if k != 'tags'] or [set()]) | (set(x['tags']) if isinstance(x.get('tags'), dict) else set())
    return set().union(*[keys_of(v) for v in x] or [set()]) if isinstance(x, list) else set()


async def seed_rows():
    """Source A rows for the TEST_C2 cards (Q1-Q9; Q9's card says another subject) and one owner edit (Q2's topic)."""
    rows = []
    for n in range(1, 10):
        q = FIRST + n - 1
        rows.append({'_id': f'TEST-row-A-{q}', 'values': {
            'subject': 'Physics' if n == 9 else 'Chemistry', 'format': 'mcq', 'printed_answer': 'B',
            'path1_topic': 'TEST Topic Alpha' if n <= 4 else 'TEST Topic Beta', 'path1_subtopic': f'TEST sub {n}',
            'decisive_concept': f'TEST concept written much longer than forty letters {n}', 'style': 'TEST style',
            'concept_depth': 70, 'reasoning_load': 40, 'execution_load': 30, 'recall_demand': 20, 'interpretation': 30, 'trap_risk': 10,
            'traps': f'TEST trap {n}', 'shortcut': 'unknown', 'decisive_step': f'TEST step $x^{n}$'}})
        await S.col('cards').update_one({'_id': R.card_key(MOCK, q)}, {'$set': {'sources.A.row': f'TEST-row-A-{q}', 'updated_at': STAMP + n}})
    await S.col('rows').insert_many(rows)
    await S.col('cards').update_one({'_id': R.card_key(MOCK, FIRST + 1)}, {'$set': {'overrides.path1_topic': {'state': 'set', 'value': 'TEST Owner topic'}}})


async def seed_aits():
    """Q1's AITS paper: a day long over (its source shows). Q3's: a day still to come (its source never shows)."""
    await T.tejas_series.insert_one({'_id': SERIES, 'exam_slug': 'jee-main', 'title': 'TEST All India 275'})
    base = {'exam': 'JEE Main', 'status': 'published', 'audience': 'all', 'series_id': SERIES, 'version': 1, 'revision': 1, 'created_at': time.time()}
    one = lambda i: [{'id': i, 'number': 1, 'type': 'mcq', 'subject': 'Chemistry', 'answer': 'B'}]   # noqa: E731
    await T.tejas_sets.insert_many([{**base, 'id': 'TEST_A9', 'title': 'TEST AITS old day', 'series_date': '2024-01-05', 'questions': one('TEST-A9-q1')},
                                    {**base, 'id': 'TEST_A8', 'title': 'TEST AITS day to come', 'series_date': '2099-01-05', 'questions': one('TEST-A8-q3')}])
    for q, sid, qid in ((FIRST, 'TEST_A9', 'TEST-A9-q1'), (FIRST + 2, 'TEST_A8', 'TEST-A8-q3')):
        await T.tejas_question_records.update_one({'_id': f'TEST-rec-{MOCK}-{q}'}, {'$push': {'places': {'side': 'paper', 'set_id': sid, 'qid': qid, 'number': 1}}})


async def seed_c9():
    """A chapter test with its number in its title and in one question's chapter, and two questions carrying no chapter."""
    s = qset(C9, 'Chemistry', 9, 4, 1)
    for q in s['questions']:
        q['id'] = QID(q['id'])
        q.pop('scoring', None)   # as reseed() leaves the other chapter tests
    s['questions'][0]['topic'] = s['questions'][1]['topic'] = ''
    s['questions'][2]['topic'] = '09 ' + CH9
    await T.tejas_sets.insert_one(s)


def chapters_of(an):
    return [(s['name'], c['name']) for s in an['performance']['subjects'] for c in s.get('chapters') or []]


async def one_name(x):
    riya = x['riya']
    c9_before = sha(await T.tejas_sets.find_one({'id': C9}, {'_id': 0}))
    aid, res = await sit_n(riya, C9, {1: 'A', 2: 'B', 3: 'C'})
    x['c9_aid'] = aid
    check('name: the result gives every question of "09 ... chapter 9" one chapter name, no number (two carried none, one had the number)',
          {q.get('topic') for q in res['questions']} == {CH9}, [q.get('topic') for q in res['questions']])
    _, an = await analysis(riya, aid, ready=False)
    check('name: the analysis has one chapter row under that name, and knows its paper (set_id)', an and chapters_of(an) == [('Chemistry', CH9)]
          and an['performance']['has_chapters'] is True and an.get('set_id') == C9, an and (chapters_of(an), an.get('set_id')))
    check('name: Qs by Qs topics carry no number', an and {q.get('topic') for q in an['questions']} == {CH9}, an and [q.get('topic') for q in an['questions']])
    _, a2 = await analysis(riya, x['aid'])
    check('name: TEST_C2\'s analysis unchanged in its chapter (topic had no number), set_id given', a2 and chapters_of(a2) == [('Chemistry', CH2)] and a2['set_id'] == SET, a2 and chapters_of(a2))

    await synced(riya)
    r = await riya.get('/api/my/misfire', params={'chapter': CH9})
    d = r.json()
    check('Misfire: the 4 wrong / left questions of chapter 9 are under its one name', r.status_code == 200 and d['total'] == 4 and {m['chapter'] for m in d['items']} == {CH9},
          (d.get('total'), [(m['number'], m['outcome'], m['chapter']) for m in d.get('items', [])]))
    mine = [m['_id'] async for m in T.tejas_misfires.find({'attempt_id': x['aid']}, {'_id': 1}).sort('_id', 1)]
    await T.tejas_misfires.update_many({'_id': {'$in': mine[:2]}}, {'$set': {'chapter': '02 ' + CH2}})   # TEST: as a row kept from before the one-name rule
    await T.tejas_chapter_stats.update_one({'_id': x['aid']}, {'$set': {'rows.$[].chapter': '02 ' + CH2}})
    d = (await riya.get('/api/my/misfire')).json()
    names = [c['name'] for c in d['chapters']]
    plain = (await riya.get('/api/my/misfire', params={'chapter': CH2})).json()
    numbered = (await riya.get('/api/my/misfire', params={'chapter': '02 ' + CH2})).json()
    count = {c['name']: c['count'] for c in d['chapters']}.get(CH2)
    check('Misfire: an old row "02 ..." and a new one are one chapter in the list, no name starts with a number', len(names) == len(set(names))
          and not any(n[:1].isdigit() for n in names) and CH2 in names and CH9 in names, names)
    check('Misfire: the filter finds the old and the new rows by either name, the same count as the list', plain['total'] == numbered['total'] == count and count >= 3
          and {m['chapter'] for m in plain['items']} == {CH2}, (plain['total'], numbered['total'], count))
    rep = (await riya.get('/api/my/chapters')).json()
    rows = [(g['subject'], g['chapter']) for g in rep['chapters']]
    check('chapter report: one row per chapter, the old numbered rows folded into it', len(rows) == len(set(rows)) and ('Chemistry', CH2) in rows and ('Chemistry', CH9) in rows
          and not any(c[:1].isdigit() for _, c in rows), rows)
    home = (await riya.get('/api/my/misfire/mock-home')).json()
    chem = [c['name'] for s in home['subjects'] if s['name'] == 'Chemistry' for c in s['chapters']]
    check('Misfire Mock: the chapter list has one name per chapter, no number', chem and len(chem) == len(set(chem)) and not any(c[:1].isdigit() for c in chem) and CH9 in chem, chem)
    r = await mk(riya, counts={'Physics': 0, 'Chemistry': 2, 'Mathematics': 0}, chapters={'Chemistry': ['09 ' + CH9]})
    made = await T.tejas_choice_papers.find_one({'id': r.json().get('set_id')}, {'_id': 0, 'questions.topic': 1}) if r.status_code == 200 else None
    check('Misfire Mock: asked with "09 ..." it still picks chapter 9, and its questions say the one name', r.status_code == 200 and made
          and [q.get('topic') for q in made['questions']] == [CH9, CH9], (r.status_code, r.text[:200], made))
    check('name: the test itself was not written', sha(await T.tejas_sets.find_one({'id': C9}, {'_id': 0})) == c9_before)


async def door(x):
    own, riya, anon = x['own'], x['riya'], client()
    url = f'/api/question-tags/{SET}'
    r = await anon.get(url)
    check('tags door: Off as it starts, so 404 (no sign-in needed to ask)', r.status_code == 404 and 'tags abhi nahi' in r.text, r.text[:200])
    _, before = await analysis(riya, x['aid'])
    r = await flip(own, 'tags', True)
    v = r.json()
    check('tags switch: On is written with who and when, one audit row', r.status_code == 200 and v['tags']['on'] is True and v['tags']['by'].startswith('QA229 owner')
          and await T.tejas_audits.count_documents({'action': 'Level switch: Tags students ko ON'}) == 1, r.text[:300])
    check('tags switch: the levels stay as they were (no home switch moved)', {h['key']: h.get('on') for h in v['homes'] if h.get('switch')} == {'aits': False, 'chapters': False, 'high_chance': False, 'shift': False})
    _, after = await analysis(riya, x['aid'])
    check('tags switch: the analysis is the same as before', same(after) == same(before))
    r = await anon.get(url)
    d = r.json() if r.status_code == 200 else {}
    by = {q['question_id']: q for q in d.get('questions', [])}
    want = {QID(f'{SET}-q{n}') for n in range(1, 9)}
    s, home = await QT.paper_of(SET)
    from tejas import levels as LVL
    ids = [q['id'] for q in s['questions']]
    recs = [r async for r in T.tejas_question_records.find({'qids': {'$in': ids}})]
    cards = [c async for c in S.col('cards').find({'_id': {'$in': [LVL.card_key(r) for r in recs]}})]
    dbg = (len(ids), len(recs), len(cards), [LVL.verdict(r, next((c for c in cards if c['_id'] == LVL.card_key(r)), None))[:2] for r in recs][:9],
           [c.get('sources') for c in cards][:3], await S.col('rows').count_documents({}))
    check('tags door: On, anyone gets the 8 questions whose card is joined (Q9 another subject, Q10-Q13 not joined: none)', r.status_code == 200 and set(by) == want,
          (r.status_code, home, dbg))
    q1, q2, q3 = (by.get(QID(f'{SET}-q{n}'), {}) for n in (1, 2, 3))
    t1 = q1.get('tags', {})
    check('tags door: Q1 topic, sub-topic, type, skill (heaviest rating) and the source of a day whose result is out',
          t1.get('topic') == 'TEST Topic Alpha' and t1.get('subtopic') == 'TEST sub 1' and t1.get('type') == 'TEST style' and t1.get('skill') == 'Concept'
          and t1.get('source') == f'AITS Mock {MOCK:02d} · Q {FIRST}', t1)
    check('tags door: a concept is cut at a word to at most 40 letters', 0 < len(t1.get('concept', '')) <= 40 and t1['concept'].startswith('TEST concept') and not t1['concept'].endswith(' '), t1.get('concept'))
    check('tags door: notes Trap and Nirnayak kadam; "unknown" shortcut left out', q1.get('notes') == [{'title': 'Trap', 'text': 'TEST trap 1'}, {'title': 'Nirnayak kadam', 'text': 'TEST step $x^1$'}], q1.get('notes'))
    check('tags door: the owner\'s edit wins (Q2 topic)', q2.get('tags', {}).get('topic') == 'TEST Owner topic', q2)
    check('tags door: a day still to come never shows as a source (Q3)', q3.get('tags') and 'source' not in q3['tags'], q3)
    check('tags door: words only, no level, score or rating in it', keys_of(d) <= DOOR_KEYS and all(set(q['tags']) <= TAG_KEYS for q in d['questions'])
          and not any(w in r.text for w in ('"level"', '"difficulty"', '"score"', 'concept_depth')), keys_of(d) - DOOR_KEYS)
    newest = max([int(c.get('updated_at') or 0) async for c in S.col('cards').find({'_id': {'$in': [R.card_key(MOCK, FIRST + n - 1) for n in range(1, 9)]}}, {'updated_at': 1})] or [0])
    check('tags door: updated_at is the newest card shown', d.get('updated_at') == newest and newest >= STAMP, (d.get('updated_at'), newest))
    codes = {k: (await anon.get(f'/api/question-tags/{k}')).status_code for k in (PYQ, 'TEST_A8', 'TEST_A9', 'TEST_B1', 'TEST_none')}
    check('tags door: 404 for a PYQ paper, an All India day not out, a day with no card, BITSAT and an unknown paper (student-made papers: tags_made_iso304)', set(codes.values()) == {404}, codes)
    check('tags door: a bad id is refused', (await anon.get('/api/question-tags/..%2Fx')).status_code in (404, 422))
    r = await flip(own, 'tags', False)
    check('tags switch: Off again, the door is 404 at once', r.status_code == 200 and (await anon.get(url)).status_code == 404 and r.json()['tags']['on'] is False)
    QT._cache.clear()
    await flip(own, 'tags', True)
    r = await riya.get(url)
    check('tags door: a signed-in student gets the same', r.status_code == 200 and {q['question_id'] for q in r.json()['questions']} == want)
    await flip(own, 'tags', False)


async def classes(x):
    own, riya, anon = x['own'], x['riya'], client()
    url = '/api/admin/levels/jee-main/classes'
    r = await own.get(url)
    items = {i['id']: i for i in r.json().get('items', [])} if r.status_code == 200 else {}
    check('class: the owner\'s list has each Live JEE Main chapter-wise test with its class by the app\'s list', r.status_code == 200
          and {k: items[k]['class_level'] for k in ('TEST_C2', C9, 'TEST_P1', 'TEST_M2') if k in items} == {'TEST_C2': 11, C9: 12, 'TEST_P1': 11, 'TEST_M2': 11}
          and items[C9]['title'] == CH9 and not items[C9]['changed'], r.text[:300])
    check('class: no BITSAT, archived, Student Choice, Misfire Mock or All India paper in it', not ({'TEST_B1', 'TEST_P9', x['cset'], x['mset'], 'TEST_A9'} & set(items)), sorted(items))
    check('class: a student is refused, a stranger must sign in', (await riya.get(url)).status_code == 403 and (await anon.get(url)).status_code == 401)
    before = sha(await T.tejas_sets.find_one({'id': C9}, {'_id': 0}))
    r = await own.put(f'{url}/{C9}', json={'class_level': 11})
    items = {i['id']: i for i in (await own.get(url)).json()['items']}
    check('class: the owner changes chapter 9 to Class 11, it shows as changed, one audit row', r.status_code == 200 and r.json()['class_level'] == 11 and items[C9]['class_level'] == 11
          and items[C9]['changed'] and await T.tejas_audits.count_documents({'action': 'Chapter class: 11', 'resource': C9}) == 1, r.text[:200])
    cat = await riya.get('/api/exam-navigation/jee-main/catalogue', params={'kind': 'chapters', 'per_page': 100})
    rows = {i['id']: i.get('class_level', 'ABSENT') for i in cat.json().get('items', [])} if cat.status_code == 200 else {}
    check('class: the chapter list (website and app) gives class_level: the owner\'s choice, else the app\'s list', cat.status_code == 200 and rows.get(C9) == 11 and rows.get('TEST_C2') == 11, (cat.status_code, rows))
    bad = [(await own.put(f'{url}/{C9}', json=b)).status_code for b in ({'class_level': 13}, {'class_level': '12'}, {})]
    check('class: 13, "12" as words, or nothing is refused', bad == [422, 422, 422], bad)
    check('class: a test that is not chapter-wise is not found', (await own.put(f'{url}/TEST_B1', json={'class_level': 12})).status_code == 404
          and (await riya.put(f'{url}/{C9}', json={'class_level': 12})).status_code == 403)
    r = await own.put(f'{url}/{C9}', json={'class_level': None})
    check('class: it can be left empty', r.status_code == 200 and r.json()['class_level'] is None and {i['id']: i for i in (await own.get(url)).json()['items']}[C9]['class_level'] is None)
    await own.put(f'{url}/{C9}', json={'class_level': 12})
    check('class: the test itself is never written', sha(await T.tejas_sets.find_one({'id': C9}, {'_id': 0})) == before)


async def main():
    os.makedirs(OUT, exist_ok=True)
    assert not H.leftover_real_handles()
    check('name: the number goes, the words stay', [CN.plain(v) for v in ('08 Redox Reactions', '1. Units and Measurements', '12 Parabola', '3D Geometry', 'Redox Reactions', '', None)]
          == ['Redox Reactions', 'Units and Measurements', 'Parabola', '3D Geometry', 'Redox Reactions', '', ''])
    check('name: "Previous-year paper" is never a chapter', not CN.is_chapter('Previous-year paper') and not CN.is_chapter('') and CN.is_chapter('Redox Reactions'))
    check('class: the app\'s list', [CN.class_of(s, n) for s, n in (('Physics', 15), ('Physics', 16), ('Chemistry', 8), ('Chemistry', 9), ('Chemistry', 15), ('Chemistry', 18),
                                                                       ('Chemistry', 24), ('Mathematics', 17), ('Mathematics', 18), ('Mathematics', 28), ('Physics', None))]
          == [11, 12, 11, 12, 11, 12, None, 11, 12, None, None])
    x = await build()
    await analysis(x['riya'], x['aid'])   # the class is counted first (it marks the attempt class_indexed), as in levels_iso271
    f0 = await frozen(SET, x['aid'])
    docs0 = [await T.tejas_sets.find_one({'id': SET}), await T.tejas_attempts.find_one({'id': x['aid']}), await T.tejas_ledgers.find_one({'id': x['aid']})]
    await seed_rows()
    await seed_aits()
    await seed_c9()
    await one_name(x)
    await door(x)
    await classes(x)
    docs1 = [await T.tejas_sets.find_one({'id': SET}), await T.tejas_attempts.find_one({'id': x['aid']}), await T.tejas_ledgers.find_one({'id': x['aid']})]
    diff = [(i, k, str(a.get(k))[:120], str(b.get(k))[:120]) for i, (a, b) in enumerate(zip(docs0, docs1)) if a and b for k in set(a) | set(b) if a.get(k) != b.get(k)]
    check('nothing was written into TEST_C2, its frozen paper, the answers or the marks', await frozen(SET, x['aid']) == f0, diff)
    check('no real DB handle touched', not H.leftover_real_handles())
    Path(OUT + '/results.json').write_text(json.dumps(RESULTS, default=str)[:200000])


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} chapter_iso275 {int(time.time())}\n')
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
