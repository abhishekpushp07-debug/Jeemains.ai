"""TEST-ONLY 9 Dec 2026, Matched Phase 2 pocket C: "Sirf mera hal dikhao" (one solution). Isolated test DB, synthetic PYQ paper and readings,
no AI call. Proves: Off (default) = everything exactly as before; the owner screen lists where both solutions show today (count + examples);
owner only (student 403, visitor 401); On hides the AI's solution only where the question has its own (written or picture; an answer-key-only
book never counts as own), on the result page list, the live Solution button content and the PYQ Google pages (its own written solution and
picture stay); the AI's solution is never deleted; Off again restores it; every switch is audited.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/one_solution_iso1209.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402

DB = H.TDB
PAPER = 'TEST_PYQ1209'
TITLE = 'JEE Main PYQ · 22 Jan 2025 · Shift 1'
OWN_TEXT = 'Apna hal: along the incline $a=g(\\sin\\theta-\\mu\\cos\\theta)$.'


def read():
    return {'stem': 'A block of mass $m$ slides on a rough incline of angle $\\theta$. Find its acceleration.',
            'options': ['$g\\sin\\theta$', '$g\\cos\\theta$', '$g(\\sin\\theta-\\mu\\cos\\theta)$', '$0$'], 'visual': {'type': 'None', 'description': ''},
            'key_agrees': True, 'problems': [],
            'solution': {'concept': 'Newton second law', 'steps': [{'title': 'Forces', 'work': 'Along the incline: $mg\\sin\\theta-\\mu mg\\cos\\theta=ma$.'}],
                         'answer': 'C', 'insight': 'Resolve along the incline.', 'shortcut': None, 'seconds': 60},
            'paths': [{'family': 'Laws of Motion', 'topic': 'Friction', 'subtopic_family': 'Incline', 'is_new': False}]}


def q(n, **extra):
    return {'id': f'q{n}', 'number': n, 'type': 'mcq', 'subject': 'Physics', 'answer': 'C', 'disposition': 'standard',
            'ai_solution': {'solution': f'AI steps for {n}', 'state': 'ready'}, **extra}


QUESTIONS = [q(1, solution=OWN_TEXT, solution_kind='written'), q(2), q(3, s_refs=[{'file_id': 'TEST_none', 'page': 1}]),
             q(4, solution='A', solution_kind='answer_key_only')]


async def paper(anon):
    r = await anon.get('/api/public/pyq/jee-main-2025-22-jan-shift-1')
    if r.status_code != 200:
        lst = (await anon.get('/api/public/pyq')).json()
        slug = (lst.get('papers') or [{}])[0].get('slug')
        r = await anon.get('/api/public/pyq/' + str(slug))
    return r, {x['n']: x for x in (r.json().get('questions') or [])} if r.status_code == 200 else {}


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    from tejas import mock_solutions, one_solution, solution_live
    await DB.tejas_sets.insert_one({'id': PAPER, 'title': TITLE, 'exam': 'JEE Main', 'test_kind': 'pyq', 'status': 'published', 'questions': QUESTIONS})
    await DB.tejas_matched_reals.insert_many([{'paper': PAPER, 'qid': f'q{n}', 'stage': 'read', 'read': read()} for n in (1, 2, 3, 4)])
    own, _ = await mkstaff('owner', 'one1209')
    stu, anon = client(), client()
    await stu.post('/api/auth/phone/signup', json={'phone': '9512345619', 'pin': '4826', 'confirm_pin': '4826'})
    r = await own.put('/api/admin/seo', json={'google_pages': True, 'pyq': True})
    check('SEO PYQ pages on for the test paper', r.status_code == 200, r.text[:200])

    check('own(): written solution counts', one_solution.own(QUESTIONS[0]))
    check('own(): solution picture counts', one_solution.own(QUESTIONS[2]))
    check('own(): nothing of its own -> no', not one_solution.own(QUESTIONS[1]))
    check('own(): answer-key-only book never counts', not one_solution.own(QUESTIONS[3]))
    check('own(): the solution picture text counts (same rule as the manual solver)', one_solution.own({'solution_accessible_text': 'Picture text'}))

    r = await own.get('/api/admin/one-solution')
    d = r.json() if r.status_code == 200 else {}
    places = {p['key']: p for p in d.get('places', [])}
    check('owner screen: Off at first', r.status_code == 200 and d.get('on') is False, r.text[:300])
    check('audit: result page place counts the 2 questions with both (written + picture)', places.get('results', {}).get('both') == 2, places)
    check('audit: PYQ pages place counts the same 2', places.get('pyq_pages', {}).get('both') == 2, places)
    check('audit: examples name the paper and question', {x['number'] for x in places.get('results', {}).get('examples', [])} == {1, 3}, places)
    for who, c, code in (('student', stu, 403), ('visitor', anon, 401)):
        g, p = await c.get('/api/admin/one-solution'), await c.put('/api/admin/one-solution', json={'on': True})
        check(f'{who} cannot read or flip the switch', g.status_code == code and p.status_code == code, (g.status_code, p.status_code))
    r = await own.put('/api/admin/one-solution', json={'on': 'yes please'})
    check('switch takes only true/false', r.status_code == 422, r.status_code)

    r, qs = await paper(anon)
    check('Off: PYQ page keeps the AI steps on every question', r.status_code == 200 and all(qs[n]['solution']['steps'] for n in (1, 2, 3, 4)), r.text[:300])
    check('Off: live Solution content keeps the AI solution', solution_live.content({'id': 'a'}, QUESTIONS[0], await one_solution.on())['ai_solution'] is not None)

    real_owned = mock_solutions.owned
    async def fake_owned(id, u):
        return {'id': id, 'user_id': u['id'], 'status': 'completed', 'set_id': PAPER, 'questions': [dict(x) for x in QUESTIONS], '_database_now': 0}
    mock_solutions.owned = fake_owned
    try:
        listed = await mock_solutions.attempt_solutions('TEST_a1209', {'id': 'TEST_u'})
        check('Off: result page lists every question', {x.question_id for x in listed.items} == {'q1', 'q2', 'q3', 'q4'}, [x.question_id for x in listed.items])

        r = await own.put('/api/admin/one-solution', json={'on': True})
        check('owner turns it On', r.status_code == 200 and r.json().get('on') is True and 'delete nahi' in r.json().get('message', ''), r.text[:200])
        listed = await mock_solutions.attempt_solutions('TEST_a1209', {'id': 'TEST_u'})
        check('On: result page leaves out the AI solution where the question has its own', {x.question_id for x in listed.items} == {'q2', 'q4'}, [x.question_id for x in listed.items])
        hide = await one_solution.on()
        check('On: live Solution content drops the AI solution of an own-solution question', solution_live.content({'id': 'a'}, QUESTIONS[0], hide)['ai_solution'] is None)
        check('On: its written solution stays', solution_live.content({'id': 'a'}, QUESTIONS[0], hide)['solution'] == OWN_TEXT)
        check('On: a question without its own keeps the AI solution', solution_live.content({'id': 'a'}, QUESTIONS[1], hide)['ai_solution'] is not None)
        check('On: answer-key-only book keeps the AI solution', solution_live.content({'id': 'a'}, QUESTIONS[3], hide)['ai_solution'] is not None)
        r, qs = await paper(anon)
        check('On: PYQ page drops the AI steps of the written-solution question and shows its own', qs[1]['solution']['steps'] == [] and qs[1]['solution']['own'] == OWN_TEXT, qs.get(1))
        check('On: PYQ page keeps the solution picture of the picture question', qs[3]['solution']['steps'] == [] and qs[3]['pictures']['s'] is True, qs.get(3))
        check('On: PYQ page keeps AI steps where there is no own solution', bool(qs[2]['solution']['steps']) and bool(qs[4]['solution']['steps']), (qs.get(2), qs.get(4)))
        doc = await DB.tejas_sets.find_one({'id': PAPER})
        check('the AI solutions are never deleted', all((x.get('ai_solution') or {}).get('solution') for x in doc['questions']))
        rd = await DB.tejas_matched_reals.count_documents({'paper': PAPER, 'read.solution.steps.0': {'$exists': True}})
        check('the AI readings are never deleted', rd == 4, rd)

        r = await own.put('/api/admin/one-solution', json={'on': False})
        listed = await mock_solutions.attempt_solutions('TEST_a1209', {'id': 'TEST_u'})
        check('Off again: everything as before', r.status_code == 200 and len(listed.items) == 4, [x.question_id for x in listed.items])
        r, qs = await paper(anon)
        check('Off again: PYQ page shows the AI steps again', all(qs[n]['solution']['steps'] for n in (1, 2, 3, 4)), qs.get(1))
    finally:
        mock_solutions.owned = real_owned
    n = await DB.tejas_audits.count_documents({'action': 'One solution switch'})
    check('every flip is audited', n == 2, n)
    flag = await DB.tejas_site_flags.find_one({'_id': 'one_solution'})
    check('switch stored with who and when', flag and flag.get('on') is False and flag.get('by') and flag.get('at'), flag)

    ok = sum(1 for x in RESULTS if x[1])
    print(f'TOTAL {len(RESULTS)} PASS {ok} FAIL {len(RESULTS) - ok}')

asyncio.run(main())
