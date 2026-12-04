"""TEST-ONLY iteration 320 (High Chance 900, Phase 3, pockets 2-10): chapter-wise server. The switch (Off / test account / all) on every
new door, the students' chapter list (open subjects only, no chapter-less questions), the review box (nothing written), the weightage
mock (whole paper and per subject, "Zyada x2"), "Khud chuno" across subjects (75 at most), new-first over ALL started mocks (Random keeps
200), a changed list -> clear 409 and fresh counts, the same request key / time rule / daily limit, a new mock opens, starts and submits
like any High chance mock, and today's Random and pick doors unchanged. Isolated test DB (kept), no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_cw320.py
"""
import asyncio
import math
import sys
import time
import uuid
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from book_publishing_iso170 import J as JOBS  # noqa: E402
from tejas import hc_cw as CW  # noqa: E402
from tejas import high_chance as HC  # noqa: E402
from tejas import structure  # noqa: E402

N = [0]
CODE = {'Physics': 'phy', 'Chemistry': 'chem', 'Mathematics': 'maths'}
DOOR = '/api/high-chance'


def q(subject, n, kind):
    base = {'id': f'TEST_q320_{subject[:3]}_{n}', 'number': n, 'subject': subject, 'section': subject, 'type': kind, 'render_mode': 'written',
            'text': f'TEST 320 {subject} question {n}: pick one.'}
    return {**base, 'options': ['a', 'b', 'c', 'd'], 'answer': 'A'} if kind == 'mcq' else {**base, 'answer': '5'}


def item(subject, chapter, kind='mcq'):
    N[0] += 1
    iid = f'hc-{CODE[subject]}-{N[0]:012x}'
    return {'_id': iid, 'id': iid, 'subject': subject, 'import_id': 'TEST_imp320', 'import_title': 'TEST 320', 'source_number': N[0], 'position': N[0],
            'removed': False, 'chapter': chapter, 'tag': '', 'score': None, 'level': None, 'question': q(subject, N[0], kind),
            'added_at': time.time(), 'added_by': 'TEST'}


async def results(c, aid):
    """The result once graded (the grading job is run here, as in choice_iso229)."""
    for _ in range(30):
        r = await c.get(f'/api/attempts/{aid}/results')
        if r.status_code == 200 and J(r).get('status') == 'completed' and (J(r).get('ledger_summary') or J(r).get('summary')):
            return r
        j = await DB.tejas_jobs.find_one({'status': 'queued', 'kind': {'$ne': 'book_step'}}, sort=[('created_at', 1)])
        if j:
            await JOBS.run_job(j['id'])
        await asyncio.sleep(0.2)
    return r


async def rev(own):
    return J(await own.get(ADMIN))['revision']


async def seed():
    rows = ([item('Physics', 'TEST Kinematics') for _ in range(8)] + [item('Physics', 'TEST Kinematics', 'integer') for _ in range(4)]
            + [item('Physics', 'TEST Optics') for _ in range(6)] + [item('Physics', 'TEST Rotation') for _ in range(2)]
            + [item('Physics', '') for _ in range(3)] + [item('Physics', 'Physics')]
            + [item('Chemistry', 'TEST Atomic') for _ in range(10)] + [item('Chemistry', 'TEST Bonding') for _ in range(5)]
            + [item('Mathematics', 'TEST Calculus') for _ in range(8)])
    await DB.tejas_hc_items.insert_many(rows)
    by = {}
    for r in rows:
        by.setdefault((r['subject'], r['chapter']), []).append(r['id'])
    return by


def ch(subject, name):
    return {'subject': subject, 'key': name.lower()}


def ask(chapters, **kw):
    return {'exam': 'jee-main', 'mode': kw.pop('mode', 'weightage'), 'chapters': chapters, **kw}


async def switch(own, state):
    return await own.put(f'{ADMIN}/chapterwise', json={'state': state, 'expected_revision': await rev(own)})


async def doors(stu):
    a = await stu.get(f'{DOOR}/chapters')
    b = await stu.post(f'{DOOR}/chapterwise/review', json=ask([ch('Physics', 'TEST Optics')], total=2))
    c = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask([ch('Physics', 'TEST Optics')], total=2), 'request_key': 'TESTcw320' + uuid.uuid4().hex[:8]})
    return a.status_code, b.status_code, c.status_code


async def gates(own, stu, phone):
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': True, 'Mathematics': False}, 'expected_revision': await rev(own)})
    check('setup: Physics and Chemistry open, Mathematics closed', r.status_code == 200, r.text[:150])
    o0 = await stu.get(f'{DOOR}/chapterwise/open')
    check('never saved by the owner: "Sab students" (owner\'s decision, 4 Dec), a plain student\'s "open" says true', J(o0) == {'open': True}, o0.text[:100])
    await switch(own, 'off')
    got = await doors(stu)
    o = await stu.get(f'{DOOR}/chapterwise/open')
    check('switch saved Off: "is it open" answers 200 {open: false} (a closed page makes no failed call)', o.status_code == 200 and J(o) == {'open': False}, o.text[:100])
    check('switch saved Off: the three new doors answer 403 "Chapter-wise abhi shuru nahi hua."', got == (403, 403, 403)
          and 'shuru nahi hua' in (await stu.get(f'{DOOR}/chapters')).text, got)
    await switch(own, 'test')
    check('switch "Sirf test account": a plain student still 403 everywhere', await doors(stu) == (403, 403, 403))
    p = await DB.tejas_phone_profiles.find_one({'phone': {'$regex': phone + '$'}})
    await DB.tejas_phone_profiles.update_one({'id': p['id']}, {'$set': {'test_account': True, 'test_pass': True}})
    a = await stu.get(f'{DOOR}/chapters')
    check("switch \"Sirf test account\": the owner's test account (Test account + Aage ke AITS) gets the chapter list, and \"open\" says true", a.status_code == 200
          and J(await stu.get(f'{DOOR}/chapterwise/open')) == {'open': True}, a.text[:200])
    await DB.tejas_phone_profiles.update_one({'id': p['id']}, {'$unset': {'test_account': '', 'test_pass': ''}})
    check('switch "Sirf test account": a plain student\'s "open" says false', J(await stu.get(f'{DOOR}/chapterwise/open')) == {'open': False})
    await switch(own, 'all')
    check('switch "Sab students": a plain student gets it, "open" says true', (await stu.get(f'{DOOR}/chapters')).status_code == 200
          and J(await stu.get(f'{DOOR}/chapterwise/open')) == {'open': True})
    check('the new doors need a sign-in (401)', (await client().get(f'{DOOR}/chapters')).status_code == 401
          and (await client().get(f'{DOOR}/chapterwise/open')).status_code == 401 and (await stu.get(f'{DOOR}/chapterwise/open?exam=neet')).status_code == 422)
    return p['id']


async def chapter_list(stu, by):
    d = J(await stu.get(f'{DOOR}/chapters'))
    subs = {s['name']: s for s in d.get('subjects', [])}
    phy = {c['name']: c for c in subs.get('Physics', {}).get('chapters', [])}
    check('chapter list: only open subjects (Physics, Chemistry; closed Mathematics not there)', list(subs) == ['Physics', 'Chemistry'], list(subs))
    check('chapter list: per chapter MCQ / numerical / total (Kinematics 8 + 4)', phy.get('TEST Kinematics', {}).get('mcq') == 8
          and phy['TEST Kinematics']['numerical'] == 4 and phy['TEST Kinematics']['total'] == 12 and phy.get('TEST Optics', {}).get('total') == 6, phy)
    check('chapter list: questions without a chapter (3 empty + 1 "Physics") are not chapters, only counted', set(phy) == {'TEST Kinematics', 'TEST Optics', 'TEST Rotation'}
          and subs['Physics']['without_chapter'] == 4, (list(phy), subs['Physics'].get('without_chapter')))
    check("chapter list: the owner's spellings are not shown to students; each chapter's question ids in list order; 75 and minutes per subject",
          all(set(c) == {'key', 'name', 'mcq', 'numerical', 'total', 'ids'} and len(c['ids']) == c['total'] for s in subs.values() for c in s['chapters'])
          and phy['TEST Kinematics']['ids'] == by[('Physics', 'TEST Kinematics')] and d.get('max_questions') == 75 and d.get('minutes_per_question', {}).get('Physics') == 2.4)


async def reviews(stu, uid):
    three = [ch('Physics', 'TEST Kinematics'), ch('Physics', 'TEST Optics'), ch('Physics', 'TEST Rotation')]
    before = (await DB.tejas_choice_papers.count_documents({}), await DB.tejas_choice_days.count_documents({}))
    r = await stu.post(f'{DOOR}/chapterwise/review', json=ask(three, total=10))
    d = J(r)
    got = {x['name']: x['n'] for x in d.get('rows', [])}
    check('review: 12/6/2 questions for 10 -> 6/3/1, marks 40, minutes 24, all new', r.status_code == 200 and got == {'TEST Kinematics': 6, 'TEST Optics': 3, 'TEST Rotation': 1}
          and d['count'] == 10 and d['maximum'] == 40 and d['minutes'] == 24 and all(x['new'] == x['n'] and x['again'] == 0 for x in d['rows']), r.text[:300])
    check('review: writes nothing (no paper, no daily count)', (await DB.tejas_choice_papers.count_documents({}), await DB.tejas_choice_days.count_documents({})) == before)
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(three, total=10, more=[ch('Physics', 'TEST Rotation')])))
    got = {x['name']: (x['n'], x['more']) for x in d.get('rows', [])}
    check('review "Zyada x2" on Rotation: 12/6/(2x2) for 10 -> 5/3/2, marked', got == {'TEST Kinematics': (5, False), 'TEST Optics': (3, False), 'TEST Rotation': (2, True)}, got)
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask([ch('Physics', 'TEST Kinematics'), ch('Chemistry', 'TEST Atomic'), ch('Chemistry', 'TEST Bonding')],
                                                               counts={'Physics': 4, 'Chemistry': 6})))
    got = {x['name']: x['n'] for x in d.get('rows', [])}
    check('review per subject: Physics 4 from its chapter, Chemistry 6 shared 10/5 -> 4/2; counts and minutes per subject',
          got == {'TEST Kinematics': 4, 'TEST Atomic': 4, 'TEST Bonding': 2} and d.get('counts') == {'Physics': 4, 'Chemistry': 6, 'Mathematics': 0}
          and d.get('minutes') == math.ceil(4 * 2.4 + 6 * 1.6), d)
    bad = [('a closed subject\'s chapter (422 "abhi nahi khule")', ask([ch('Mathematics', 'TEST Calculus')], total=2), 422, 'abhi nahi khule'),
           ('a subject count with none of its chapters ticked', ask([ch('Physics', 'TEST Optics')], counts={'Chemistry': 3}), 422, 'koi chapter nahi chuna'),
           ('more than 75', ask(three, total=76), 422, ''),
           ('more than the chapters have (says how many)', ask([ch('Physics', 'TEST Rotation')], total=3), 422, '(2)'),
           ('a chapter no longer in the list (409, fresh counts)', ask([ch('Physics', 'TEST Nowhere')], total=1), 409, 'ginti abhi badli'),
           ('both a total and per-subject counts', ask(three, total=3, counts={'Physics': 3}), 422, ''),
           ('neither a total nor counts', ask(three), 422, 'Kam se kam'),
           ('fewer asked than "Zyada" chapters', ask(three, total=2, more=three), 422, 'kam se kam 3'),
           ('an unknown field', {**ask(three, total=3), 'extra': 1}, 422, ''),
           ('weightage with chosen questions (each way takes only its own fields)', ask(three, total=3, question_ids=['hc-phy-000000000001']), 422, 'Khud chuno'),
           ('"Khud chuno" with a count or "Zyada"', ask(three, mode='chapter_pick', question_ids=['hc-phy-000000000001'], total=3), 422, 'Khud chuno'),
           ('another exam', {**ask(three, total=3), 'exam': 'neet'}, 422, '')]
    for name, body, code, words in bad:
        r = await stu.post(f'{DOOR}/chapterwise/review', json=body)
        check(f'review refused: {name}', r.status_code == code and words in r.text, (r.status_code, r.text[:200]))
    return three


async def make(stu, body, key=None, expected=True):
    key = key or 'TESTcw320' + uuid.uuid4().hex[:10]
    if expected:
        rv = J(await stu.post(f'{DOOR}/chapterwise/review', json=body))
        body = {**body, 'expected': [{k: x[k] for k in ('subject', 'key', 'n')} for x in rv['rows']]}
    return await stu.post(f'{DOOR}/chapterwise/papers', json={**body, 'request_key': key}), key


async def papers(stu, other, three, by, uid):
    day0 = await DB.tejas_choice_days.find_one({'_id': {'$regex': f'^{uid}:.*:hc$'}})
    r, key = await make(stu, ask(three, total=10))
    pid = J(r).get('set_id')
    p = await DB.tejas_choice_papers.find_one({'id': pid}) or {}
    per = Counter(next(k for k, v in by.items() if i['hc_id'] in v)[1] for i in p.get('items', []))
    check('weightage mock made: mode "weightage", 10 questions as reviewed (6/3/1), a High chance mock', r.status_code == 200 and p.get('mode') == 'weightage'
          and p.get('test_kind') == 'high_chance' and p.get('count') == 10 and per == {'TEST Kinematics': 6, 'TEST Optics': 3, 'TEST Rotation': 1}, (r.text[:200], per))
    check('weightage mock: same time rule (24 min), +4/-1/0, title says Chapter-wise, chapters and the ask kept on it',
          p['rules']['minutes'] == 24 and p['rules']['correct'] == 4 and p['rules']['wrong'] == -1 and 'Chapter-wise' in p['title']
          and [c['n'] for c in p['chapters']] == [6, 3, 1] and p['asked'] == {'total': 10} and p['more'] == [], (p.get('title'), p.get('chapters')))
    check('weightage mock: questions copied like any High chance mock (no AI solution, chapter as topic)', all('ai_solution' not in x and x['topic'].startswith('TEST')
          for x in p['questions']))
    day1 = await DB.tejas_choice_days.find_one({'_id': {'$regex': f'^{uid}:.*:hc$'}})
    check("the same daily safety count as High chance (':hc' +1)", (day1 or {}).get('count', 0) == (day0 or {}).get('count', 0) + 1, (day0, day1))
    r2, _ = await make(stu, ask(three, total=10), key=key, expected=False)
    check('same request key again: the same mock, nothing new', J(r2).get('set_id') == pid and await DB.tejas_choice_papers.count_documents({'user_id': uid}) == 1)
    r3 = await other.post(f'{DOOR}/chapterwise/papers', json={**ask(three, total=10), 'request_key': key})
    check("another student's same key: his own mock, not this one", r3.status_code == 200 and J(r3).get('set_id') != pid, r3.text[:150])
    r = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask(three, total=10), 'request_key': 'TESTcw320stale1',
                                                             'expected': [{'subject': 'Physics', 'key': 'test kinematics', 'n': 7}]})
    check('the counts he saw differ from now: 409 "Nayi ginti dekh kar dobara banao", nothing made', r.status_code == 409 and 'dobara banao' in r.text
          and not await DB.tejas_choice_papers.find_one({'request_key': 'TESTcw320stale1'}), r.text[:150])
    r = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask(three, total=3), 'request_key': 'bad key!'})
    check('a bad request key: 422, nothing made', r.status_code == 422)
    ms = await stu.get(f'/api/my/sets/{pid}')
    check('the new mock opens at /api/my/sets like any High chance mock, its way (weightage) said', ms.status_code == 200 and J(ms).get('test_kind') == 'high_chance'
          and J(ms).get('choice', {}).get('mode') == 'weightage', ms.text[:200])
    st = await stu.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('the new mock starts', st.status_code == 200 and len(J(st).get('questions', [])) == 10, st.text[:200])
    sub = await stu.post(f"/api/attempts/{J(st)['id']}/submit")
    res = await results(stu, J(st)['id'])
    check('and submits with a result (graded like any High chance mock)', sub.status_code in (200, 202) and res.status_code == 200
          and J(res).get('status') == 'completed', (sub.status_code, res.status_code, res.text[:200]))
    return pid


async def memory(stu, uid, by):
    kin = [ch('Physics', 'TEST Kinematics')]
    seen = await CW.seen_all(uid)
    was = {i for i in by[('Physics', 'TEST Kinematics')] if i in seen}
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(kin, total=6)))
    check('review after a started mock: new and again counted (6 of Kinematics seen, 6 new left)', len(was) == 6 and d['rows'][0]['new'] == 6 and d['rows'][0]['again'] == 0, (len(was), d['rows']))
    r, _ = await make(stu, ask(kin, total=6))
    b = await DB.tejas_choice_papers.find_one({'id': J(r)['set_id']})
    got = {i['hc_id'] for i in b['items']}
    check('new first: the next 6 are exactly the 6 he never had', got and not got & was and len(got) == 6, (len(got & was)))
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(kin, total=6)))
    check('made but not started: still new (a mock never started does not count)', d['rows'][0]['new'] == 6, d['rows'])
    await stu.post(f"/api/sets/{b['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(kin, total=6)))
    check('all 12 had: review says 0 new, 6 again', d['rows'][0]['new'] == 0 and d['rows'][0]['again'] == 6, d['rows'])
    r, _ = await make(stu, ask(kin, total=6))
    c = {i['hc_id'] for i in (await DB.tejas_choice_papers.find_one({'id': J(r)['set_id']}))['items']}
    check('then the oldest had first: the 6 of the first mock come back', c == was, (len(c & was)))
    opt = by[('Mathematics', 'TEST Calculus')]   # closed subject: in no real mock of his, so only the old history below has them
    t0 = time.time() - 10 ** 6
    docs = [{'_id': f'TEST_old320_{n}', 'id': f'TEST_old320_{n}', 'user_id': uid, 'test_kind': 'high_chance', 'exam_slug': 'jee-main', 'mode': 'random',
             'items': [{'hc_id': opt[0] if n == 0 else opt[1], 'token': 'x', 'subject': 'Physics', 'type': 'mcq'}], 'created_at': t0 + n} for n in range(205)]
    await DB.tejas_choice_papers.insert_many(docs)
    await DB.tejas_attempts.insert_many([{'id': f'TEST_att320_{n}', 'user_id': uid, 'set_id': f'TEST_old320_{n}', 'start_key': f'TEST_k320_{n}',
                                          'started_at': t0 + n, 'status': 'submitted', 'test_kind': 'high_chance'} for n in range(205)])
    all_seen, random_seen = await CW.seen_all(uid), await HC.seen_by(uid)
    check('chapter-wise remembers ALL started mocks (a question only in his 205th-newest mock still counts as had)', opt[0] in all_seen, len(all_seen))
    check('Random keeps its own memory of the last 200 mocks, unchanged', opt[0] not in random_seen and opt[1] in random_seen)


async def khud(stu, by):
    ticked = [ch('Physics', 'TEST Optics'), ch('Chemistry', 'TEST Bonding')]
    ids = by[('Physics', 'TEST Optics')][:3] + by[('Chemistry', 'TEST Bonding')][:2]
    body = ask(ticked, mode='chapter_pick', question_ids=ids)
    d = J(await stu.post(f'{DOOR}/chapterwise/review', json=body))
    check('"Khud chuno" review across subjects: Physics 3 + Chemistry 2 by chapter', {x['name']: x['n'] for x in d.get('rows', [])} == {'TEST Optics': 3, 'TEST Bonding': 2}
          and d.get('counts') == {'Physics': 3, 'Chemistry': 2, 'Mathematics': 0}, d)
    r, _ = await make(stu, body)
    p = await DB.tejas_choice_papers.find_one({'id': J(r).get('set_id')}) or {}
    check('"Khud chuno" mock: exactly the chosen 5, mode "chapter_pick", both subjects', r.status_code == 200 and p.get('mode') == 'chapter_pick'
          and {i['hc_id'] for i in p.get('items', [])} == set(ids) and p.get('counts') == {'Physics': 3, 'Chemistry': 2, 'Mathematics': 0}, r.text[:200])
    for name, b, code in (('a question from a chapter not ticked (409)', ask(ticked, mode='chapter_pick', question_ids=ids + by[('Physics', 'TEST Kinematics')][:1]), 409),
                          ('the same question twice (409)', ask(ticked, mode='chapter_pick', question_ids=ids + ids[:1]), 409),
                          ('a chapter-less question (409)', ask(ticked, mode='chapter_pick', question_ids=by[('Physics', '')][:1]), 409),
                          ('76 questions (422 "75 se zyada")', ask(ticked, mode='chapter_pick', question_ids=[f'hc-phy-{n:012x}' for n in range(76)]), 422),
                          ('none chosen (422)', ask(ticked, mode='chapter_pick', question_ids=[]), 422)):
        r = await stu.post(f'{DOOR}/chapterwise/review', json=b)
        check(f'"Khud chuno" refused: {name}', r.status_code == code, (r.status_code, r.text[:150]))


async def changes(own, stu, three, by):
    rot = by[('Physics', 'TEST Rotation')]
    rv = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(three, total=10)))
    for i in rot:
        await own.post(f'{ADMIN}/items/{i}/remove', json={'removed': True, 'expected_revision': await rev(own)})
    exp = [{k: x[k] for k in ('subject', 'key', 'n')} for x in rv['rows']]
    r = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask(three, total=10), 'expected': exp, 'request_key': 'TESTcw320gone1'})
    check('a ticked chapter left the list after the review: 409 clear words, nothing made', r.status_code == 409 and 'ginti abhi badli' in r.text
          and not await DB.tejas_choice_papers.find_one({'request_key': 'TESTcw320gone1'}), r.text[:150])
    d = J(await stu.get(f'{DOOR}/chapters'))
    phy = {c['name'] for s in d['subjects'] if s['name'] == 'Physics' for c in s['chapters']}
    check('fresh chapter list at once: Rotation gone', phy == {'TEST Kinematics', 'TEST Optics'}, phy)
    two = three[:2]
    rv = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(two, total=6)))
    opt = by[('Physics', 'TEST Optics')][5]
    await own.post(f'{ADMIN}/items/{opt}/remove', json={'removed': True, 'expected_revision': await rev(own)})
    exp = [{k: x[k] for k in ('subject', 'key', 'n')} for x in rv['rows']]
    rv2 = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(two, total=6)))
    r = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask(two, total=6), 'expected': exp, 'request_key': 'TESTcw320same1'})
    same = [x['n'] for x in rv['rows']] == [x['n'] for x in rv2['rows']]
    check('a question left but the parts he saw are the same: the mock is made (no needless 409)', same and r.status_code == 200 or not same and r.status_code == 409,
          (same, r.status_code))
    d = J(await stu.get(f'{DOOR}/chapters'))
    full = sum(c['total'] for s in d['subjects'] if s['name'] == 'Physics' for c in s['chapters'] if c['name'] in ('TEST Kinematics', 'TEST Optics'))
    rv = J(await stu.post(f'{DOOR}/chapterwise/review', json=ask(two, total=full)))
    kin = [i for i in by[('Physics', 'TEST Kinematics')] if i != opt][0]
    await own.post(f'{ADMIN}/items/{kin}/remove', json={'removed': True, 'expected_revision': await rev(own)})
    exp = [{k: x[k] for k in ('subject', 'key', 'n')} for x in rv.get('rows', [])]
    r = await stu.post(f'{DOOR}/chapterwise/papers', json={**ask(two, total=full), 'expected': exp, 'request_key': 'TESTcw320few1'})
    r2 = await stu.post(f'{DOOR}/chapterwise/review', json=ask(two, total=full))
    check('asked for every question, then the list shrank under the review: 409 "ginti badli" (fresh counts), not a dead-end 422; nothing made',
          r.status_code == 409 and 'ginti abhi badli' in r.text and not await DB.tejas_choice_papers.find_one({'request_key': 'TESTcw320few1'}), r.text[:150])
    check('the review without "expected" still says plainly that there are not that many (422)', r2.status_code == 422, r2.text[:150])



async def old_doors(stu, uid):
    r = await stu.post(f'{DOOR}/papers', json={'exam': 'jee-main', 'request_key': 'TESTold320r' + uuid.uuid4().hex[:6], 'mode': 'random',
                                             'counts': {'Physics': 3, 'Chemistry': 2, 'Mathematics': 0}})
    p = await DB.tejas_choice_papers.find_one({'id': J(r).get('set_id')}) or {}
    check("today's Random door unchanged: mode random, 5 questions, title without Chapter-wise, no chapter-wise fields", r.status_code == 200 and p.get('mode') == 'random'
          and p.get('count') == 5 and 'Chapter-wise' not in p.get('title', '') and 'chapters' not in p and 'asked' not in p, r.text[:200])
    ids = [i['id'] for i in J(await stu.get(f'{DOOR}/subjects/Physics/questions'))['items'][:2]]
    r = await stu.post(f'{DOOR}/papers', json={'exam': 'jee-main', 'request_key': 'TESTold320p' + uuid.uuid4().hex[:6], 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids})
    p = await DB.tejas_choice_papers.find_one({'id': J(r).get('set_id')}) or {}
    check("today's pick door unchanged: mode pick, the 2 chosen, title as before", r.status_code == 200 and p.get('mode') == 'pick' and p.get('count') == 2
          and p.get('title', '').startswith('High chance · Physics · 2 Q'), (r.text[:150], p.get('title')))
    r = await stu.post(f'{DOOR}/papers', json={'exam': 'jee-main', 'request_key': 'TESTold320w' + uuid.uuid4().hex[:6], 'mode': 'weightage', 'counts': {'Physics': 3}})
    check('the old door does not take the new ways (422, as any unknown way)', r.status_code == 422, r.status_code)
    check('the way of a mock: old ones read Random / Subject as they were; new ones Weightage / Khud chuno',
          [CW.method_of(x) for x in ({'mode': 'random'}, {'mode': 'pick'}, {'mode': 'weightage'}, {'mode': 'chapter_pick'}, {})]
          == ['Random', 'Subject', 'Weightage', 'Khud chuno', 'Random'])


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc320')
    stu, other, phone = client(), client(), '94' + str(uuid.uuid4().int)[:8]
    for c, ph in ((stu, phone), (other, '95' + str(uuid.uuid4().int)[:8])):
        r = await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '4826', 'confirm_pin': '4826'})
        check('student signup (isolated)', r.status_code == 200, r.text[:150])
    by = await seed()
    uid = await gates(own, stu, phone)
    await chapter_list(stu, by)
    three = await reviews(stu, uid)
    await papers(stu, other, three, by, uid)
    await memory(stu, uid, by)
    await khud(stu, by)
    await changes(own, stu, three, by)
    await old_doors(stu, uid)
    await switch(own, 'off')
    check('switch back Off: the three new doors close at once (403)', await doors(stu) == (403, 403, 403))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} hc_cw320 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
