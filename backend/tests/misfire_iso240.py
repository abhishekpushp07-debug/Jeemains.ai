"""TEST-ONLY iteration 240: Misfire Mock (website side), pocket by pocket, on a throw-away isolated DB (dropped at the end).
Storage and AI mocked. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/misfire_iso240.py [pockets, e.g. 1 2]
"""
import asyncio, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, seed, staff, student, err, check, RESULTS, choice, drain, results, save  # noqa: E402
from tejas import misfire_mock as MM  # noqa: E402

MIN = {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}
BODY = {'expected_revision': 0, 'pick': False, 'random': False, 'max_questions': 75, 'max_per_subject': None, 'minutes_per_question': MIN, 'daily_limit': 5}
CTX = {}


def QID(old):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'TEST240:' + old))


async def reseed():
    """The Student Choice chapter tests with UUID question ids (answers are saved by UUID)."""
    await seed()
    async for s in T.tejas_sets.find({}, {'_id': 0, 'id': 1, 'questions': 1}):
        await T.tejas_sets.update_one({'id': s['id']}, {'$set': {'questions': [{**{k: v for k, v in q.items() if k != 'scoring'}, 'id': QID(q['id'])}
                                                                              for q in s['questions']]}})


async def settings(owner, **change):
    rev = (await owner.get('/api/admin/choice/jee-main')).json()['settings']['revision']
    return await owner.put('/api/admin/choice/jee-main', json={**BODY, 'expected_revision': rev, **change})


async def bank(c):
    return await c.get('/api/choice/bank', params={'exam': 'jee-main'})


async def pocket1(owner, riya):
    v = (await owner.get('/api/admin/choice/jee-main')).json()
    check('P1 defaults: misfire Off, its own limit 5', v['settings']['misfire'] is False and v['settings']['misfire_daily_limit'] == 5, v['settings'])
    check('P1 owner stats: misfire block, all 0', v['stats']['misfire'] == {'today': 0, 'total': 0, 'creators': 0, 'finished': 0}, v['stats'])
    check('P1 A: all Off -> 404 as before', (await bank(riya)).status_code == 404)
    for bad in ({'misfire_daily_limit': 0}, {'misfire_daily_limit': 51}):
        r = await settings(owner, misfire=True, **bad)
        check(f'P1 save: {bad} -> 422', r.status_code == 422, r.text[:200])
    r = await settings(owner, misfire='true')
    check('P1 save: misfire "true" (string) refused', r.status_code == 422, r.text[:200])
    r = await settings(owner, misfire=True)
    check('P1 save: misfire On alone', r.status_code == 200 and r.json()['settings']['misfire'] is True and r.json()['settings']['misfire_daily_limit'] == 5, r.text[:300])
    r = await bank(riya)
    check('P1 A: misfire only -> 200, pick/random false, misfire true', r.status_code == 200 and r.json() == {
        'pick': False, 'random': False, 'max_questions': 75, 'max_per_subject': None, 'minutes_per_question': MIN, 'misfire': True}, r.text)
    check('P1 B: still 404 (pick Off)', (await riya.get('/api/choice/chapters/TEST_P1/questions')).status_code == 404)
    r = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'random', 'count': 10})
    check('P1 C: random still closed', r.status_code == 409 and err(r) == choice.CLOSED, (r.status_code, err(r)))
    r = await settings(owner, pick=True)
    check('P1 save without misfire fields keeps misfire On', r.status_code == 200 and r.json()['settings']['misfire'] is True, r.text[:300])
    r = await settings(owner, pick=True, misfire=False, misfire_daily_limit=7)
    check('P1 save: misfire Off, limit 7', r.status_code == 200 and r.json()['settings']['misfire'] is False and r.json()['settings']['misfire_daily_limit'] == 7)
    r = await bank(riya)
    check('P1 A: pick On, misfire Off -> no misfire key (byte-same as before)', r.status_code == 200 and 'misfire' not in r.json() and r.json()['pick'] is True, r.text)
    r = await settings(owner, pick=False, misfire=False, misfire_daily_limit=5)
    check('P1 A: all Off again -> 404', (await bank(riya)).status_code == 404)
    check('P1 save: student refused', (await riya.put('/api/admin/choice/jee-main', json={**BODY, 'misfire': True})).status_code == 403)
    check('P1 audit rows', await T.tejas_audits.count_documents({'action': 'Student Choice settings saved'}) >= 4)


async def sit(c, set_id, answers=None):
    """Starts a paper, saves {question index: value}, submits and waits for its result. Returns (attempt id, result)."""
    r = await c.post(f'/api/sets/{set_id}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    assert r.status_code == 200, (set_id, r.status_code, r.text[:300])
    a = r.json()
    for i, v in (answers or {}).items():
        rr = await save(c, a['id'], a['questions'][i]['id'], v)
        assert rr.status_code == 200, rr.text[:300]
    r = await c.post(f"/api/attempts/{a['id']}/submit")
    assert r.status_code in (200, 202), r.text[:300]
    return a['id'], (await results(c, a['id'])).json()


async def synced(c):
    for _ in range(20):
        d = (await c.get('/api/my/misfire/summary')).json()
        if not d['waiting']:
            return d
        await drain()
    return d


def mk(c, key=None, **body):
    return c.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': key or str(uuid.uuid4()), 'mode': 'misfire', **body})


async def pocket2(owner, riya):
    # riya's papers: Physics ch1 (3 answered: 2 right, 1 wrong), Physics ch2 twice, Chemistry ch1, Maths ch1, Maths ch2 (deleted later),
    # a BITSAT Physics chapter, and a Student Choice paper holding two ch1 Physics questions again
    await settings(owner, pick=True)
    CTX['p1'] = (await sit(riya, 'TEST_P1', {0: 'B', 1: 'B', 2: 'A'}))[0]
    for sid in ('TEST_P2', 'TEST_P2', 'TEST_C1', 'TEST_M1', 'TEST_M2'):
        CTX.setdefault('sat', []).append((sid, (await sit(riya, sid))[0]))
    r = await riya.post('/api/sets/TEST_B1/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    CTX['bitsat'] = r.status_code == 200
    if CTX['bitsat']:
        await riya.post(f"/api/attempts/{r.json()['id']}/submit"); await results(riya, r.json()['id'])
    toks = [choice.token_of('TEST_P1', QID(f'TEST_P1-q{i}')) for i in (6, 7)]
    r = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'question_ids': toks})
    CTX['choice_set'] = r.json()['set_id']
    CTX['choice_attempt'] = (await sit(riya, CTX['choice_set']))[0]
    await settings(owner, pick=False)
    d = await synced(riya)
    check('P2 seed: Misfire list filled from the papers', d['open'] > 100 and not d['waiting'], d)
    m2 = next(a for s, a in CTX['sat'] if s == 'TEST_M2')
    await T.tejas_attempts.update_one({'id': m2}, {'$set': {'set_deleted': True}})

    groups = await MM.pool_of((await T.tejas_attempts.find_one({'id': CTX['p1']}))['user_id'])
    by = lambda s, ch=None: [g for g in groups if g['subject'] == s and (ch is None or ch in g['chapters'])]  # noqa: E731
    p2 = by('Physics', 'TEST Physics chapter 2')
    check('P2 pool: Physics ch2 seen twice -> 16 questions, 2 entries each', len(p2) == 16 and all(len(g['ids']) == 2 for g in p2), [len(g['ids']) for g in p2])
    dup = [g for g in groups if g['key'] in (('TEST_P1', QID('TEST_P1-q6')), ('TEST_P1', QID('TEST_P1-q7')))]
    check('P2 pool: a Student Choice copy is the same question as its chapter question', len(dup) == 2 and all(len(g['ids']) == 2 for g in dup), [g['ids'] for g in dup])
    check('P2 pool: right answers and dropped are not in it', not [g for g in groups if g['key'][1] in (QID('TEST_P1-q1'), QID('TEST_P1-q2'), QID('TEST_P1-q4'))])
    check('P2 pool: the wrong answer is in it', [g for g in groups if g['key'][1] == QID('TEST_P1-q3')])
    check('P2 pool: a deleted paper is left out', not by('Mathematics', 'TEST Mathematics chapter 2') and len(by('Mathematics')) == 32, len(by('Mathematics')))
    check('P2 pool: BITSAT questions join (Physics)', not CTX['bitsat'] or any(g['key'][0] == 'TEST_B1' for g in groups), CTX['bitsat'])
    CTX['pool'] = {s: len(by(s)) for s in ('Physics', 'Chemistry', 'Mathematics')}

    r = await mk(riya, counts={'Physics': 5})
    check('P2 C: switch Off -> 409 sentence', r.status_code == 409 and err(r) == MM.OFF, (r.status_code, err(r)))
    await settings(owner, misfire=True)
    for name, body in [('all zero', {'counts': {'Physics': 0, 'Chemistry': 0, 'Mathematics': 0}}), ('no counts', {}),
                       ('26', {'counts': {'Physics': 26}}), ('-1', {'counts': {'Physics': -1, 'Chemistry': 3}})]:
        r = await mk(riya, **body)
        check(f'P2 C: {name} -> 422 range sentence', r.status_code == 422 and err(r) == MM.RANGE, (r.status_code, err(r)))
    for name, body in [('string count', {'counts': {'Physics': '5'}}), ('unknown subject', {'counts': {'Biology': 5}}), ('bool', {'counts': {'Physics': True}})]:
        check(f'P2 C: {name} refused 422', (await mk(riya, **body)).status_code == 422)
    r = await mk(riya, counts={'Mathematics': 5}, chapters={'Mathematics': ['TEST Mathematics chapter 2']})
    check('P2 C: only a deleted paper\'s chapter -> 422 empty sentence', r.status_code == 422 and err(r) == MM.EMPTY, (r.status_code, err(r)))
    r = await mk(riya, counts={'Physics': 3}, chapters={'Physics': ['No such chapter']})
    check('P2 C: unknown chapter -> 422 empty sentence', r.status_code == 422 and err(r) == MM.EMPTY, (r.status_code, err(r)))
    check('P2 C: refused requests took no slot', not await T.tejas_choice_days.find_one({'_id': {'$regex': ':misfire$'}}))

    key = str(uuid.uuid4())
    body = {'counts': {'Physics': 5, 'Chemistry': 10, 'Mathematics': 0}, 'chapters': {'Physics': ['TEST Physics chapter 1']}}
    rs = await asyncio.gather(*[mk(riya, key, **body) for _ in range(4)])
    a = rs[0].json()
    check('P2 C: 4 racing same-key requests -> one mock', all(x.status_code == 200 and x.json() == a for x in rs), [x.text[:120] for x in rs])
    check('P2 C: exact answer', set(a) == {'set_id', 'title', 'number', 'asked', 'given', 'minutes'} and a['title'] == 'Misfire Mock #1' and a['number'] == 1 and
          a['asked'] == {'Physics': 5, 'Chemistry': 10, 'Mathematics': 0} and a['given'] == a['asked'] and a['minutes'] == 28 and
          choice.ID.fullmatch(a['set_id']), a)
    day = await T.tejas_choice_days.find_one({'_id': {'$regex': ':misfire$'}})
    check('P2 C: one Misfire slot for one key', day and day['count'] == 1 and day['keys'] == [key], day)
    r = await mk(riya, key, counts={'Physics': 6, 'Chemistry': 10}, chapters={'Physics': ['TEST Physics chapter 1']})
    check('P2 C: same key, other body -> 409 sentence', r.status_code == 409 and err(r) == MM.SAME, (r.status_code, err(r)))
    p = await T.tejas_choice_papers.find_one({'id': a['set_id']})
    items, qs = p['items'], p['questions']
    check('P2 paper: owner-only, JEE Main, misfire kind, +4/-1/0, 28 min, max 60', p['user_id'] and p['exam'] == 'JEE Main' and p['mode'] == 'misfire' and
          p['test_kind'] == 'misfire' and p['rules']['correct'] == 4 and p['rules']['wrong'] == -1 and p['rules']['minutes'] == 28 and p['maximum'] == 60, p['rules'])
    check('P2 paper: Physics only from ch1', all(i['chapter'] == 'TEST Physics chapter 1' for i in items if i['subject'] == 'Physics'), [i['chapter'] for i in items])
    order = [(i['subject'], i['type']) for i in items]
    check('P2 paper: P then C, MCQ before numerical', order == sorted(order, key=lambda x: (['Physics', 'Chemistry', 'Mathematics'].index(x[0]), x[1] != 'mcq')), order)
    check('P2 paper: numbered 1..15, own unique ids', [q['number'] for q in qs] == list(range(1, 16)) and len({q['id'] for q in qs}) == 15 and
          [q['id'] for q in qs] == [i['token'] for i in items], [q['number'] for q in qs])
    check('P2 paper: each copy keeps key, solution, source; per-question marks dropped', all(q.get('answer') and q.get('solution') == 'TEST_SECRET_SOLUTION' and
          q['source_set_id'] and q['source_question_id'] and 'scoring' not in q and q['section'] == q['subject'] for q in qs), qs[0])
    opened = await T.tejas_misfires.count_documents({'_id': {'$in': [m for i in items for m in i['misfire_ids']]}, 'status': 'open'})
    check('P2 paper: every question maps to his open entries', opened == sum(len(i['misfire_ids']) for i in items) and all(i['misfire_ids'] for i in items), opened)
    check('P2 paper: never in tejas_sets', not await T.tejas_sets.find_one({'id': a['set_id']}))

    r = await mk(riya, counts={'Physics': 25}, chapters={'Physics': ['TEST Physics chapter 2']})
    b = r.json()
    check('P2 C: asks 25, gets the 16 there are (maange 25, mile 16), #2', r.status_code == 200 and b['asked']['Physics'] == 25 and
          b['given'] == {'Physics': 16, 'Chemistry': 0, 'Mathematics': 0} and b['minutes'] == 39 and b['number'] == 2, b)
    pb = await T.tejas_choice_papers.find_one({'id': b['set_id']})
    check('P2 C: a question seen twice is in once, with both entries', len(pb['items']) == 16 and all(len(i['misfire_ids']) == 2 for i in pb['items']))
    r = await mk(riya, counts={'Physics': 25, 'Chemistry': 25, 'Mathematics': 25})
    c = r.json()
    check('P2 C: 25+25+25 -> 180 min, #3', r.status_code == 200 and c['given'] == {'Physics': 25, 'Chemistry': 25, 'Mathematics': 25} and c['minutes'] == 180 and
          c['number'] == 3, c)
    pc = await T.tejas_choice_papers.find_one({'id': c['set_id']})
    check('P2 C: 75 questions, max 300, no Maths from the deleted paper', pc['maximum'] == 300 and len(pc['questions']) == 75 and
          not [q for q in pc['questions'] if q['source_set_id'] == 'TEST_M2'])
    CTX.update(m1=a, m2=b, m3=c)
    for n in (4, 5):
        r = await mk(riya, counts={'Chemistry': 2})
        check(f'P2 C: mock #{n} of the day', r.status_code == 200 and r.json()['number'] == n, r.text[:200])
    r = await mk(riya, counts={'Chemistry': 2})
    check('P2 C: 6th of the day -> 429 sentence', r.status_code == 429 and err(r) == MM.DAILY, (r.status_code, err(r)))
    r = await mk(riya, key, **body)
    check('P2 C: an old key still answers after the limit', r.status_code == 200 and r.json() == a, r.text[:200])
    home = (await riya.get('/api/choice/home')).json()
    check('P2 Student Choice count untouched (1 paper)', home['made_today'] == 1, home['made_today'])
    stt = (await owner.get('/api/admin/choice/jee-main')).json()['stats']
    check('P2 owner stats: Choice 1, Misfire 5 by 1 student', stt['total'] == 1 and stt['misfire']['total'] == 5 and stt['misfire']['today'] == 5 and
          stt['misfire']['creators'] == 1, stt)
    await settings(owner, misfire=True, misfire_daily_limit=6)
    r = await mk(riya, counts={'Mathematics': 1})
    check('P2 C: owner raises the limit to 6 -> #6', r.status_code == 200 and r.json()['number'] == 6, r.text[:200])
    CTX['m6'] = r.json()
    await settings(owner, misfire=False)
    r = await mk(riya, key, **body)
    check('P2 C: switch Off, old key still answers', r.status_code == 200 and r.json() == a)
    r = await mk(riya, counts={'Physics': 1})
    check('P2 C: switch Off, new mock refused', r.status_code == 409 and err(r) == MM.OFF)
    r = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'random', 'count': 5})
    check('P2 Student Choice random still closed', r.status_code == 409 and err(r) == choice.CLOSED)
    await settings(owner, misfire=True, misfire_daily_limit=50)


def right(q):
    return 'B' if q['type'] == 'mcq' else '5'


def wrong(q):
    return 'A' if q['type'] == 'mcq' else '4'


async def pocket3(owner, riya):
    from tejas import dreams
    m1 = CTX['m1']
    arjun = await student('9811124002')
    CTX['arjun'] = arjun
    r = await riya.get(f"/api/my/sets/{m1['set_id']}")
    s = r.json()
    check('P3 my/sets: owner reads a Misfire Mock', r.status_code == 200 and s['test_kind'] == 'misfire' and s['title'] == 'Misfire Mock #1' and s['count'] == 15 and
          s['maximum'] == 60 and s['rules']['minutes'] == 28 and s['source'] == 'JEE Main · Misfire Mock' and s['exam'] == 'JEE Main' and
          s['misfire'] == {'number': 1, 'asked': m1['asked'], 'given': m1['given']}, s)
    check('P3 my/sets: another student 404', (await arjun.get(f"/api/my/sets/{m1['set_id']}")).status_code == 404)
    check('P3 start: another student 404', (await arjun.post(f"/api/sets/{m1['set_id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})).status_code == 404)
    check('P3 preflight: owner ok', (await riya.post(f"/api/sets/{m1['set_id']}/preflight", json={'test_response': 'ok'})).status_code == 200)
    r = await riya.post(f"/api/sets/{m1['set_id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    st = r.json()
    check('P3 start: test_kind misfire, 15 questions, 28 min clock, no key or solution', r.status_code == 200 and st['test_kind'] == 'misfire' and
          st['count'] == 15 and st['title'] == 'Misfire Mock #1' and st['deadline'] - st['started_at'] == 28 * 60 and
          'TEST_SECRET_SOLUTION' not in r.text and '"answer"' not in r.text, r.text[:300])
    p = await T.tejas_choice_papers.find_one({'id': m1['set_id']})
    check('P3 start: the paper\'s own copies, in its order', [q['id'] for q in st['questions']] == [i['token'] for i in p['items']] and
          [q['section'] for q in st['questions']] == [i['subject'] for i in p['items']])
    qs = p['questions']
    for i, q in enumerate(qs[:4]):
        rr = await save(riya, st['id'], q['id'], right(q) if i < 3 else wrong(q))
        assert rr.status_code == 200, rr.text[:200]
    r = await riya.post(f"/api/attempts/{st['id']}/submit")
    res = (await results(riya, st['id'])).json()
    check('P3 results: misfire kind, 3 right 1 wrong 11 skipped = 11 / 60', res.get('test_kind') == 'misfire' and res['summary']['score'] == 11 and
          res['summary']['maximum'] == 60 and res['summary']['correct'] == 3 and res['summary']['incorrect'] == 1 and res['summary']['skipped'] == 11, res.get('summary'))
    check('P3 results: solutions after submit', all(q.get('solution') == 'TEST_SECRET_SOLUTION' for q in res['questions']))
    CTX.update(att1=st['id'], m1_paper=p)
    r = await riya.get(f"/api/attempts/{st['id']}/cohort")
    check('P3 cohort: "Is test par Rank nahi banta."', r.status_code == 200 and r.json().get('reason') == 'Is test par Rank nahi banta.', r.text[:200])
    check('P3 cohort entries: none for the mock', not await T.tejas_cohort_entries.find_one({'attempt_id': st['id']}))
    names = await T.list_collection_names()
    check('P3 class: no entry for the mock', 'tejas_class_entries' not in names or not await T.tejas_class_entries.find_one({'attempt_id': st['id']}))
    r = await riya.get('/api/my/tests', params={'tab': 'completed'})
    item = next((x for x in r.json()['items'] if x['id'] == st['id']), {})
    check('P3 my tests: row with test_kind misfire, not comparable', item.get('test_kind') == 'misfire' and item.get('compare_eligible') is False and
          item.get('title') == 'Misfire Mock #1', item)
    full = await T.tejas_attempts.find_one({'id': st['id']}, {'_id': 0, 'questions': 0})
    check('P3 Dream: never a full mock, even at 75 / 300', not dreams.is_full('jee', {**full, 'count': 75, 'summary': {'maximum': 300}}))
    check('P3 Dream: website mocks list leaves it out', all(m.get('id') != st['id'] for m in await dreams.website_mocks(full['user_id'])))
    r = await riya.post('/api/my/tests/compare', json={'left': st['id'], 'right': CTX['p1']})
    check('P3 compare refused', r.status_code == 409, r.text[:200])
    r = await riya.get('/api/exam-navigation/jee-main/history')
    h = next((x for x in r.json().get('items', []) if x['id'] == st['id']), {})
    check('P3 exam history: listed as misfire', h.get('test_kind') == 'misfire', h)
    d = await synced(riya)
    check('P3 Misfire list: the mock adds no entry', not await T.tejas_misfires.find_one({'attempt_id': st['id']}))
    check('P3 chapter report: the mock adds no row', not await T.tejas_chapter_stats.find_one({'_id': st['id']}))
    ch = (await riya.get('/api/my/chapters')).json()
    check('P3 chapter report: papers = his 8 real papers only', ch['papers'] == 7 + (1 if CTX['bitsat'] else 0), ch['papers'])
    q = res['questions'][3]
    r = await riya.post(f"/api/attempts/{st['id']}/questions/{q['id']}/report-wrong", json={'category': 'key', 'context': 'results', 'note': 'TEST'})
    rep = await T.tejas_question_reports.find_one({'attempt_id': st['id']})
    check('P3 report: lands on the original question', r.status_code == 200 and rep and rep['set_id'] == qs[3]['source_set_id'] and
          rep['question_id'] == qs[3]['source_question_id'], (r.status_code, rep and rep.get('set_id')))
    check('P3 ai solutions read', (await riya.get(f"/api/attempts/{st['id']}/ai-solutions")).status_code == 200)
    # pictures: the old-look picture chapter, exactly as seen
    await sit(riya, 'TEST_PO')
    await synced(riya)
    r = await mk(riya, counts={'Physics': 3}, chapters={'Physics': ['TEST Physics chapter 3']})
    pic = r.json()
    check('P3 picture chapter mock: 3 given', r.status_code == 200 and pic['given']['Physics'] == 3, r.text[:200])
    r = await riya.post(f"/api/sets/{pic['set_id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    a = r.json()
    withpic = [q for q in a['questions'] if q.get('asset_count')]
    pr = await riya.get(f"/api/attempts/{a['id']}/questions/{withpic[0]['id']}/asset/question/0") if withpic else None
    check('P3 picture question: its picture loads in the mock', withpic and pr.status_code == 200 and pr.headers['content-type'].startswith('image/'),
          (len(withpic), pr is not None and pr.status_code))
    CTX['pic_attempt'] = a['id']


async def entries(ids):
    return {m['_id']: m async for m in T.tejas_misfires.find({'_id': {'$in': ids}})}


async def sit_mock(c, set_id, values):
    """A fresh attempt of a mock; values(i, q) -> answer or None. Returns (attempt id, result)."""
    r = await c.post(f'/api/sets/{set_id}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    a = r.json()
    p = await T.tejas_choice_papers.find_one({'id': set_id})
    for i, q in enumerate(p['questions']):
        v = values(i, q)
        if v:
            assert (await save(c, a['id'], q['id'], v)).status_code == 200
    await c.post(f"/api/attempts/{a['id']}/submit")
    return a['id'], (await results(c, a['id'])).json()


async def pocket4(owner, riya):
    p = CTX['m1_paper']
    ids = [m for i in p['items'] for m in i['misfire_ids']]
    res = (await results(riya, CTX['att1'])).json()
    check('P4 result: misfire {understood 3, total 15}', res.get('misfire') == {'understood': 3, 'total': 15}, res.get('misfire'))
    e = await entries(ids)
    first3 = [m for i in p['items'][:3] for m in i['misfire_ids']]
    rest = [m for i in p['items'][3:] for m in i['misfire_ids']]
    check('P4 right answers -> "Samajh gaya", marked by this attempt', all(e[m]['status'] == 'fixed' and e[m]['fixed_by'] == CTX['att1'] for m in first3), [e[m]['status'] for m in first3])
    check('P4 wrong and left stay exactly as they were (open, no try, answer hidden)', all(e[m]['status'] == 'open' and not e[m].get('tries') and
          'last_value' not in e[m] and 'last_correct' not in e[m] for m in rest), [(e[m]['status'], e[m].get('tries')) for m in rest])
    probe = e[rest[0]]
    shown = {}
    for page in range(1, 12):
        v = (await riya.get('/api/my/misfire', params={'status': 'open', 'subject': probe['subject'], 'chapter': probe['chapter'], 'page': page})).json()
        shown = next((x for x in v['items'] if x['id'] == rest[0]), {})
        if shown or page >= v['pages']:
            break
    check('P4 open list: answer still hidden', shown and 'answer' not in shown, shown.keys())
    again = (await results(riya, CTX['att1'])).json()
    check('P4 result read again: same card, counted once', again.get('misfire') == {'understood': 3, 'total': 15} and
          await T.tejas_misfire_mock_results.count_documents({'_id': CTX['att1']}) == 1)
    # a question listed twice: both entries move, counted once
    m2 = await T.tejas_choice_papers.find_one({'id': CTX['m2']['set_id']})
    a2, r2 = await sit_mock(riya, m2['id'], lambda i, q: right(q) if i < 2 else None)
    both = [m for i in m2['items'][:2] for m in i['misfire_ids']]
    e = await entries(both)
    check('P4 a question in the list twice: 2 right -> understood 2 / 16, all 4 entries fixed', r2.get('misfire') == {'understood': 2, 'total': 16} and
          len(both) == 4 and all(e[m]['status'] == 'fixed' for m in both), (r2.get('misfire'), [e[m]['status'] for m in both]))
    # a retry is practice only
    rr = await riya.post(f"/api/attempts/{CTX['att1']}/retry", json={'start_key': 'TEST' + uuid.uuid4().hex})
    rid = rr.json()['id']
    ra = await T.tejas_attempts.find_one({'id': rid})
    rq = await T.tejas_choice_papers.find_one({'id': p['id']})
    for q in rq['questions'][3:]:
        await save(riya, rid, q['id'], right(q))
    await riya.post(f'/api/attempts/{rid}/submit')
    rres = (await results(riya, rid)).json()
    e = await entries(rest)
    check('P4 retry: no misfire field, nothing moves', rr.status_code == 200 and ra['mode'] == 'retry' and 'misfire' not in rres and
          rres.get('summary', {}).get('correct') == 12 and all(e[m]['status'] == 'open' for m in rest), (rres.get('summary'), 'misfire' in rres))
    await synced(riya)
    check('P4 retry: no outcome row, no entry from it', not await T.tejas_misfire_mock_results.find_one({'_id': rid}) and
          not await T.tejas_misfires.find_one({'attempt_id': rid}))
    # he fixes one himself, then a fresh attempt gets all 15 right: only the 11 still open move
    mine = rest[0]
    q = next(x for x in rq['questions'] if mine in next(i['misfire_ids'] for i in rq['items'] if i['token'] == x['id']))
    tr = await riya.post(f'/api/my/misfire/{mine}/try', json={'value': right(q)})
    dn = await riya.post(f'/api/my/misfire/{mine}/done')
    check('P4 fixed by hand (try + Samajh gaya) still works', tr.status_code == 200 and tr.json()['correct'] is True and dn.status_code == 200, tr.text[:200])
    a3, r3 = await sit_mock(riya, p['id'], lambda i, q: right(q))
    check('P4 fresh attempt, all right: understood 11 / 15 (already fixed ones not counted)', r3.get('misfire') == {'understood': 11, 'total': 15}, r3.get('misfire'))
    e = await entries(ids)
    check('P4 hand-fixed entry keeps its own mark', not e[mine].get('fixed_by') and e[mine]['status'] == 'fixed')
    a4, r4 = await sit_mock(riya, p['id'], lambda i, q: wrong(q))
    e = await entries(ids)
    check('P4 all wrong later: understood 0, every fixed one stays fixed', r4.get('misfire') == {'understood': 0, 'total': 15} and
          all(e[m]['status'] == 'fixed' for m in ids), r4.get('misfire'))
    rp = await riya.post(f'/api/my/misfire/{first3[0]}/reopen')
    check('P4 a moved question can be reopened', rp.status_code == 200 and (await entries([first3[0]]))[first3[0]]['status'] == 'open')
    check('P4 the first result keeps its card after a reopen', (await results(riya, CTX['att1'])).json().get('misfire') == {'understood': 3, 'total': 15})
    # graded but its result never opened: settled when he opens Misfire
    m6 = await T.tejas_choice_papers.find_one({'id': CTX['m6']['set_id']})
    r = await riya.post(f"/api/sets/{m6['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    a6 = r.json()['id']
    await save(riya, a6, m6['questions'][0]['id'], right(m6['questions'][0]))
    await riya.post(f'/api/attempts/{a6}/submit')
    from choice_iso229 import drain
    for _ in range(10):
        await drain(); await asyncio.sleep(0.2)
        if await T.tejas_ledgers.find_one({'id': a6}):
            break
    before = await T.tejas_misfire_mock_results.find_one({'_id': a6})
    s = await synced(riya)
    e = await entries(m6['items'][0]['misfire_ids'])
    check('P4 result never opened: settled on opening Misfire', before is None and await T.tejas_misfire_mock_results.find_one({'_id': a6}) and
          all(x['status'] == 'fixed' for x in e.values()), (before, [x['status'] for x in e.values()]))
    check('P4 ... and its result shows the same card', (await results(riya, a6)).json().get('misfire') == {'understood': 1, 'total': 1})
    stt = (await owner.get('/api/admin/choice/jee-main')).json()['stats']['misfire']
    check('P4 owner stats: results counted (5 fresh attempts)', stt['finished'] == 5, stt)
    check('P4 Misfire list: still no entry from any mock', not await T.tejas_misfires.find_one({'attempt_id': {'$in': [CTX['att1'], a2, a3, a4, a6]}}))
    check('P4 chapter report: no row from any mock', not await T.tejas_chapter_stats.find_one({'_id': {'$in': [CTX['att1'], a2, a3, a4, a6]}}))
    CTX['a2'] = a2


async def pocket5(owner, riya):
    from choice_iso229 import client
    r = await riya.get('/api/my/misfire/mocks', params={'page': 1})
    d = r.json()
    items = d['items']
    check('P5 list: all 7 of his mocks, newest first, one page', r.status_code == 200 and d['total'] == 7 and d['page'] == 1 and d['pages'] == 1 and
          [x['number'] for x in items] == [7, 6, 5, 4, 3, 2, 1], [x.get('number') for x in items])
    check('P5 list: exact item shape', all(set(x) == {'set_id', 'title', 'number', 'created_at', 'asked', 'given', 'minutes', 'attempt'} for x in items), items[0])
    one = next(x for x in items if x['number'] == 1)
    att = one['attempt']
    check('P5 list: #1 shows its newest fresh attempt (not the retry)', one['title'] == 'Misfire Mock #1' and one['asked'] == CTX['m1']['asked'] and
          one['minutes'] == 28 and att and set(att) == {'id', 'status', 'resumable', 'started_at', 'submitted_at', 'summary'} and att['status'] == 'completed' and
          att['resumable'] is False and att['summary'] == {'score': -15, 'maximum': 60, 'correct': 0, 'incorrect': 15, 'skipped': 0}, att)
    check('P5 list: not started -> attempt null', all(x['attempt'] is None for x in items if x['number'] in (3, 4, 5)), [(x['number'], x['attempt']) for x in items])
    pic = next(x for x in items if x['number'] == 7)['attempt']
    check('P5 list: running mock -> active, resumable', pic and pic['status'] == 'active' and pic['resumable'] is True and pic['summary'] is None, pic)
    await T.tejas_attempts.update_one({'id': CTX['pic_attempt']}, {'$set': {'deadline': 1000}})
    pic = next(x for x in (await riya.get('/api/my/misfire/mocks')).json()['items'] if x['number'] == 7)['attempt']
    check('P5 list: time over -> expired, not resumable', pic['status'] == 'expired' and pic['resumable'] is False, pic)
    check('P5 list: page 2 is empty', (await riya.get('/api/my/misfire/mocks', params={'page': 2})).json()['items'] == [])
    r = await CTX['arjun'].get('/api/my/misfire/mocks')
    check('P5 list: another student sees none of them', r.status_code == 200 and r.json()['total'] == 0 and r.json()['items'] == [], r.text[:200])
    check('P5 list: no session 401', (await client().get('/api/my/misfire/mocks')).status_code == 401)
    h = (await riya.get('/api/my/misfire/mock-home')).json()
    subj = {s['name']: s for s in h.get('subjects', [])}
    check('P5 home: on, limit 50, 7 made today, own open questions by chapter', h.get('on') is True and h['daily_limit'] == 50 and h['made_today'] == 7 and
          h['top'] == 25 and set(subj) == {'Physics', 'Chemistry', 'Mathematics'} and subj['Mathematics']['open'] == 31 and
          all(c['name'] and c['count'] for s in subj.values() for c in s['chapters']), {k: (v['open'], len(v['chapters'])) for k, v in subj.items()})
    check('P5 home: chapter counts add up to the open questions', all(sum(c['count'] for c in s['chapters']) >= s['open'] for s in subj.values()))
    await settings(owner, misfire=False)
    check('P5 home: switch Off -> {on: false}', (await riya.get('/api/my/misfire/mock-home')).json() == {'on': False})
    r = await riya.get('/api/my/misfire/mocks')
    check('P5 list: switch Off, his mocks still listed', r.json()['total'] == 7)
    await settings(owner, misfire=True, misfire_daily_limit=50)


async def main(want):
    assert not H.leftover_real_handles()
    choice.reset()
    await reseed()
    owner, riya = await staff('owner'), await student('9811124001')
    CTX.update(owner=owner, riya=riya)
    if '1' in want:
        await pocket1(owner, riya)
    if '2' in want:
        await pocket2(owner, riya)
    if '3' in want:
        await pocket3(owner, riya)
    if '4' in want:
        await pocket4(owner, riya)
    if '5' in want:
        await pocket5(owner, riya)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    want = sys.argv[1:] or ['1', '2', '3', '4', '5']
    try:
        await main(want)
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
