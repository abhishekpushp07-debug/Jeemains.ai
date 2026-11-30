"""TEST-ONLY iteration 269: Student Choice "Random sawaal" (door C, mode "shuffle") and Chapter Weightage ("more" / "zyada"),
on a throw-away isolated DB (dropped at the end). Storage and AI mocked. Seeds and helpers of tests/choice_iso229.py.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/choice_shuffle_iso269.py
"""
import asyncio, random, sys, uuid
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, RESULTS, check, err, results, save, seed, staff, student  # noqa: E402
from tejas import choice, choice_shuffle as SH  # noqa: E402
from tejas.packs import hydrate  # noqa: E402

SUBJECTS = ('Physics', 'Chemistry', 'Mathematics')
OLD = {'pick': True, 'random': True, 'max_questions': 75, 'max_per_subject': None, 'minutes_per_question': {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}}
ALL = {'Physics': ['TEST_P1', 'TEST_P2'], 'Chemistry': ['TEST_C1'], 'Mathematics': ['TEST_M1', 'TEST_M2']}
FULL = {'Physics': ['TEST_P1', 'TEST_P2', 'TEST_PO'], 'Chemistry': ['TEST_C1', 'TEST_C2'], 'Mathematics': ['TEST_M1', 'TEST_M2']}
P2 = {'Physics': ['TEST_P2']}
P12 = {'Physics': ['TEST_P1', 'TEST_P2']}


async def settings(owner, **change):
    cur = (await owner.get('/api/admin/choice/jee-main')).json()['settings']
    return await owner.put('/api/admin/choice/jee-main', json={
        'expected_revision': cur['revision'], 'pick': cur['pick'], 'random': cur['random'], 'max_questions': cur['max_questions'],
        'max_per_subject': cur['max_per_subject'], 'minutes_per_question': cur['minutes'], 'daily_limit': cur['daily_limit'], **change})


def ask(c, counts, chapters=None, more=None, key=None, **extra):
    body = {'exam': 'jee-main', 'request_key': key or str(uuid.uuid4()), 'mode': 'shuffle', 'counts': dict(zip(SUBJECTS, counts))}
    if chapters is not None:
        body['chapters'] = chapters
    if more is not None:
        body['more'] = more
    return c.post('/api/choice/papers', json={**body, **extra})


async def paper(r):
    assert r.status_code == 200, (r.status_code, r.text[:300])
    return await T.tejas_choice_papers.find_one({'id': r.json()['set_id']})


def tokens(p):
    return {i['token'] for i in p['items']}


def by_chapter(p):
    return Counter(i['set_id'] for i in p['items'])


async def sit(c, sid):
    """Start the paper and hand it in at once: from now on it is a paper the student started."""
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:300]
    done = await c.post(f"/api/attempts/{r.json()['id']}/submit")
    assert done.status_code in (200, 202), done.text[:300]
    return r


async def bank_of(c):
    return await c.get('/api/choice/bank', params={'exam': 'jee-main'})


async def main():
    assert not H.leftover_real_handles()
    choice.reset()
    await seed()
    sets_before = await T.tejas_sets.count_documents({})
    owner, riya, b = await staff('owner'), await student('9811126901'), await student('9811126902')

    # ---------------- the rule of drawing (no database): the app's Part 10 (owner, 29 Nov 2026)
    rng = random.Random(269)
    check('rule: new ones first; too few, then the old ones had longest ago', set(SH.take(list('abcde'), 4, {'d': 5, 'e': 1}, rng)) == {'a', 'b', 'c', 'e'})
    check('rule: enough new ones: only new ones', set(SH.take(list('abcd'), 2, {'d': 1}, rng)) <= {'a', 'b', 'c'} and len(SH.take(list('abcd'), 2, {'d': 1}, rng)) == 2)
    check('rule: the weighted draw never takes one twice and takes all when asked all', sorted(SH.weighted(list('abcdef'), lambda t: 2 if t in 'ab' else 1, 6, rng)) == list('abcdef'))
    check('rule: nothing asked, nothing taken', SH.take(list('abc'), 0, {}, rng) == [])

    # ---------------- A. Off by default: nothing new anywhere
    r = await settings(owner, pick=True, random=True, daily_limit=50)
    check('A0: owner save without the new words: both stay Off', r.status_code == 200 and r.json()['settings']['shuffle'] is False and
          r.json()['settings']['shuffle_more'] is False, r.text[:300])
    a = (await bank_of(riya)).json()
    check('A1: door A is exactly the old answer', a == OLD, a)
    r = await ask(riya, (5, 5, 5), ALL)
    check('A2: door C "shuffle" -> 409 closed sentence', r.status_code == 409 and err(r) == choice.CLOSED, (r.status_code, err(r)))
    h = (await riya.get('/api/choice/home')).json()
    check('A3: the website page says shuffle false', h.get('shuffle') is False and h.get('shuffle_more') is False, {k: h.get(k) for k in ('shuffle', 'shuffle_more')})
    r = await settings(owner, shuffle_more=True)
    a = (await bank_of(riya)).json()
    check('A4: the "zyada" switch alone adds no word and opens no door', r.status_code == 200 and a == OLD and (await ask(riya, (5, 5, 5), ALL)).status_code == 409, a)
    check('A5: nothing made, no slot used', await T.tejas_choice_papers.count_documents({}) == 0 and (await riya.get('/api/choice/home')).json()['made_today'] == 0)
    check('A6: the switch takes only true / false', (await settings(owner, shuffle='yes')).status_code == 422 and (await settings(owner, shuffle=1)).status_code == 422)
    r = await riya.put('/api/admin/choice/jee-main', json={'expected_revision': 2, 'pick': True, 'random': True, 'max_questions': 75, 'max_per_subject': None,
                                                         'minutes_per_question': OLD['minutes_per_question'], 'daily_limit': 5, 'shuffle': True})
    check('A7: a student cannot turn it On', r.status_code == 403 and (await bank_of(riya)).json() == OLD, r.status_code)

    # ---------------- B. On alone
    r = await settings(owner, pick=False, random=False, shuffle=True, shuffle_more=False)
    a = (await bank_of(riya)).json()
    check('B1: Random sawaal alone opens door A with one new word', r.status_code == 200 and a == {**OLD, 'pick': False, 'random': False, 'shuffle': True}, a)
    r1 = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'random', 'count': 10})
    r2 = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'question_ids': [str(uuid.uuid4())]})
    check('B2: it opens neither the random mock nor picking', r1.status_code == 409 and r2.status_code == 409 and err(r1) == choice.CLOSED, (r1.status_code, r2.status_code))
    r = await settings(owner)
    check('B3: a save without the new words keeps them', r.status_code == 200 and r.json()['settings']['shuffle'] is True and r.json()['settings']['shuffle_more'] is False, r.text[:300])
    rows = [str(x) async for x in T.tejas_audits.find({'action': 'Student Choice settings saved'})]
    check('B4: the audit row names the switch', any('shuffle=True' in x for x in rows), rows[-1:] )
    h = (await riya.get('/api/choice/home')).json()
    check('B5: the website page says shuffle true, "zyada" false', h.get('shuffle') is True and h.get('shuffle_more') is False)

    # ---------------- C. every check again: the app is not trusted
    raw = {'exam': 'jee-main', 'mode': 'shuffle'}
    r = await riya.post('/api/choice/papers', json={**raw, 'request_key': str(uuid.uuid4()), 'chapters': ALL})
    check('C: no counts -> 422 sentence', r.status_code == 422 and err(r) == SH.NO_COUNT, (r.status_code, err(r)))
    cases = [('all zero', (0, 0, 0), ALL, SH.NO_COUNT), ('a negative count', (-1, 5, 0), ALL, SH.NO_COUNT),
             ('76 in all', (26, 25, 25), FULL, choice.TOO_MANY.format(n=75)),
             ('no chapters at all', (5, 0, 0), None, SH.NO_CHAPTER.format(s='Physics')),
             ('an empty list', (5, 0, 0), {'Physics': []}, SH.NO_CHAPTER.format(s='Physics')),
             ('a chapter of another subject', (0, 5, 0), {'Chemistry': ['TEST_P1']}, SH.NO_CHAPTER.format(s='Chemistry')),
             ('only chapters that are not live', (5, 0, 0), {'Physics': ['TEST_P9', 'TEST_P8', 'TEST_B1', 'TEST_PL', 'nope12345']}, SH.NO_CHAPTER.format(s='Physics')),
             ('Maths counted but not listed', (5, 0, 5), {'Physics': ['TEST_P1']}, SH.NO_CHAPTER.format(s='Maths')),
             ('more than the chapters hold', (17, 0, 0), P2, SH.FEW.format(s='Physics', n=16)),
             ('more than they hold, a dead id left out', (17, 0, 0), {'Physics': ['TEST_P2', 'TEST_P9', 'TEST_P2']}, SH.FEW.format(s='Physics', n=16))]
    for name, counts, chapters, msg in cases:
        r = await ask(riya, counts, chapters)
        check(f'C: {name} -> 422 sentence', r.status_code == 422 and err(r) == msg, (r.status_code, err(r)))
    for name, body in (('a count as 10.5', {'counts': {'Physics': 10.5}}), ('a count as "10"', {'counts': {'Physics': '10'}}), ('a count as true', {'counts': {'Physics': True}}),
                       ('counts as a number', {'counts': 10}), ('chapters as a list', {'counts': {'Physics': 5}, 'chapters': ['TEST_P1']}),
                       ('"more" as a list', {'counts': {'Physics': 5}, 'chapters': P2, 'more': ['TEST_P2']}),
                       ('an unknown subject', {'counts': {'Physics': 5, 'Biology': 5}, 'chapters': P2})):
        r = await riya.post('/api/choice/papers', json={**raw, 'request_key': str(uuid.uuid4()), **body})
        check(f'C: {name} -> 422', r.status_code == 422, r.status_code)
    await settings(owner, max_per_subject=5)
    r = await ask(riya, (6, 0, 0), ALL)
    check('C: over the owner\'s top for a subject -> its sentence', r.status_code == 422 and err(r) == SH.SUBJECT_TOP.format(s='Physics', n=5), (r.status_code, err(r)))
    await settings(owner, max_per_subject=None, max_questions=10)
    r = await ask(riya, (4, 4, 3), ALL)
    check('C: over the owner\'s top for a paper -> its sentence', r.status_code == 422 and err(r) == choice.TOO_MANY.format(n=10), (r.status_code, err(r)))
    await settings(owner, max_questions=75)
    check('C: no refused ask made a paper or used a slot', await T.tejas_choice_papers.count_documents({}) == 0 and
          (await riya.get('/api/choice/home')).json()['made_today'] == 0)

    # ---------------- D. the paper
    key = str(uuid.uuid4())
    r = await ask(riya, (10, 10, 10), ALL, key=key)
    check('D1: 10 + 10 + 10 -> set_id', r.status_code == 200 and choice.ID.fullmatch(r.json().get('set_id', '')) and set(r.json()) == {'set_id'}, r.text[:200])
    p = await paper(r)
    sid = p['id']
    check('D2: test_kind choice, mode shuffle, 72 minutes, +4/-1/0, max 120', p['test_kind'] == 'choice' and p['mode'] == 'shuffle' and p['rules']['minutes'] == 72 and
          p['rules']['correct'] == 4 and p['rules']['wrong'] == -1 and p['maximum'] == 120 and p['counts'] == {'Physics': 10, 'Chemistry': 10, 'Mathematics': 10} and
          p['title'].startswith('Student Choice · 30 Q'), (p['rules'], p['counts'], p['title']))
    check('D3: only the listed chapters, no question twice', set(by_chapter(p)) <= {'TEST_P1', 'TEST_P2', 'TEST_C1', 'TEST_M1', 'TEST_M2'} and len(tokens(p)) == 30, by_chapter(p))
    kinds = {s: [i['type'] for i in p['items'] if i['subject'] == s] for s in SUBJECTS}
    check('D4: order Physics, Chemistry, Maths; single-correct before numerical', [i['subject'] for i in p['items']] == ['Physics'] * 10 + ['Chemistry'] * 10 + ['Mathematics'] * 10 and
          all(v == sorted(v, key=lambda t: t != 'mcq') for v in kinds.values()), kinds)
    check('D5: not in tejas_sets', await T.tejas_sets.count_documents({}) == sets_before)
    r = await ask(riya, (10, 10, 10), ALL, key=key)
    check('D6: the same request_key -> the same paper, one slot', r.json().get('set_id') == sid and (await riya.get('/api/choice/home')).json()['made_today'] == 1, r.text[:200])
    r = await ask(riya, (1, 0, 0), P2, key=key)
    check('D7: the same key with other numbers -> still that paper', r.json().get('set_id') == sid, r.text[:200])
    keys = str(uuid.uuid4())
    rs = await asyncio.gather(*[ask(riya, (3, 3, 3), ALL, key=keys) for _ in range(6)])
    check('D8: six racing asks of one key -> one paper', len({x.json().get('set_id') for x in rs}) == 1 and all(x.status_code == 200 for x in rs) and
          await T.tejas_choice_papers.count_documents({'request_key': keys}) == 1, [x.status_code for x in rs])
    for counts, chapters, minutes in (((6, 0, 5), {'Physics': ['TEST_P1'], 'Mathematics': ['TEST_M1']}, 31), ((1, 0, 0), P2, 3), ((25, 25, 25), FULL, 180), ((5, 10, 0), ALL, 28)):
        q = await paper(await ask(riya, counts, chapters))
        check(f'D9: {counts} -> {minutes} minutes', q['rules']['minutes'] == minutes and q['counts'] == dict(zip(SUBJECTS, counts)) and q['count'] == sum(counts), q['rules'])
    q = await paper(await ask(riya, (16, 0, 0), {'Physics': ['nope12345', 'TEST_P2', 'TEST_C1', 'TEST_P2']}))
    check('D10: a wrong id is left out, an id twice counts once: the whole of the one good chapter', by_chapter(q) == {'TEST_P2': 16} and len(tokens(q)) == 16, by_chapter(q))
    r = await riya.get(f'/api/my/sets/{sid}')
    ms = r.json()
    check('D11: the paper\'s page: owner reads, test_kind choice', r.status_code == 200 and ms['test_kind'] == 'choice' and ms['count'] == 30 and ms['maximum'] == 120 and
          ms['rules']['minutes'] == 72 and ms['exam'] == 'JEE Main' and ms['choice'] == {'mode': 'shuffle', 'counts': {'Physics': 10, 'Chemistry': 10, 'Mathematics': 10}}, ms)
    check('D12: another student 404 (page and start)', (await b.get(f'/api/my/sets/{sid}')).status_code == 404 and
          (await b.post(f'/api/sets/{sid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})).status_code == 404)
    check('D13: preflight ok', (await riya.post(f'/api/sets/{sid}/preflight', json={'test_response': 'ok'})).status_code == 200)
    r = await riya.post(f'/api/sets/{sid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    st = r.json()
    check('D14: start: test_kind choice, 30 questions, no answers delivered', r.status_code == 200 and st['test_kind'] == 'choice' and st['count'] == 30 and
          'TEST_SECRET_SOLUTION' not in r.text and '"answer"' not in r.text, r.text[:300])
    qs = (await hydrate(await T.tejas_attempts.find_one({'id': st['id']}, {'_id': 0})))['questions']
    check('D15: frozen copy: own ids in the paper\'s order, source kept', [x['id'] for x in qs] == [i['token'] for i in p['items']] and
          [x['source_set_id'] for x in qs] == [i['set_id'] for i in p['items']] and [x['number'] for x in qs] == list(range(1, 31)), qs[0])
    for x in qs[:3]:
        rr = await save(riya, st['id'], x['id'], 'B' if x['type'] == 'mcq' else '5')
        assert rr.status_code == 200, rr.text
    r = await riya.post(f"/api/attempts/{st['id']}/submit")
    check('D16: hand in accepted', r.status_code in (200, 202), r.text[:200])
    res = (await results(riya, st['id'])).json()
    s = res.get('summary') or {}
    check('D17: result: test_kind choice, 3 right = 12 / 120', res.get('test_kind', 'choice') == 'choice' and s.get('score') == 12 and s.get('maximum') == 120, s)
    r = await riya.get(f"/api/attempts/{st['id']}/cohort")
    check('D18: no rank on this paper', r.status_code == 200 and r.json().get('reason') == 'Is test par Rank nahi banta.', r.text[:200])
    item = next((x for x in (await riya.get('/api/my/tests', params={'tab': 'completed'})).json()['items'] if x['id'] == st['id']), {})
    check('D19: My Tests: test_kind choice, not comparable', item.get('test_kind') == 'choice' and item.get('compare_eligible') is False, item)
    check('D20: analysis reads for the paper', (await riya.get(f"/api/attempts/{st['id']}/analysis")).status_code == 200)

    # ---------------- E. new questions first
    live = await choice.pool()
    all_p2 = {q['token'] for q in live['questions'].values() if q['set_id'] == 'TEST_P2'}
    p1 = await paper(await ask(b, (10, 0, 0), P2))
    check('E0: a first paper is all new', p1['shuffle']['fresh'] == 10 and tokens(p1) <= all_p2 and len(all_p2) == 16, p1['shuffle'])
    await sit(b, p1['id'])
    p2 = await paper(await ask(b, (10, 0, 0), P2))
    check('E1: the next paper takes every new question first, then old ones', (all_p2 - tokens(p1)) <= tokens(p2) and len(tokens(p2) & tokens(p1)) == 4 and
          p2['shuffle']['fresh'] == 6, (len(tokens(p2) & tokens(p1)), p2['shuffle']['fresh']))
    c = await student('9811126903')
    await paper(await ask(c, (10, 0, 0), P2))
    pb = await paper(await ask(c, (16, 0, 0), P2))
    check('E2: a paper made but never started does not count', pb['shuffle']['fresh'] == 16, pb['shuffle'])
    d = await student('9811126904')
    q1 = await paper(await ask(d, (8, 0, 0), P2))
    await sit(d, q1['id'])
    q2 = await paper(await ask(d, (8, 0, 0), P2))
    check('E3: the 8 new ones come before any old one', not tokens(q1) & tokens(q2) and q2['shuffle']['fresh'] == 8, len(tokens(q1) & tokens(q2)))
    await sit(d, q2['id'])
    q3 = await paper(await ask(d, (4, 0, 0), P2))
    check('E4: all had: the ones had longest ago come first', tokens(q3) <= tokens(q1) and q3['shuffle']['fresh'] == 0, (len(tokens(q3) & tokens(q1)), q3['shuffle']))
    q4 = await paper(await ask(d, (16, 0, 0), P2))
    check('E5: a paper is never refused because questions repeat', tokens(q4) == all_p2 and q4['shuffle']['fresh'] == 0)
    await settings(owner, pick=True, random=True)
    e = await student('9811126905')
    three = sorted(all_p2)[:3]
    r = await e.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'question_ids': three})
    await sit(e, r.json()['set_id'])
    q5 = await paper(await ask(e, (13, 0, 0), P2))
    check('E6: a started "Sawaal khud chuno" paper counts as already had', tokens(q5) == all_p2 - set(three) and q5['shuffle']['fresh'] == 13, len(tokens(q5) & set(three)))
    q6 = await paper(await ask(e, (5, 0, 0), {'Physics': ['TEST_P1']}))
    check('E7: what he had in one chapter says nothing about another', q6['shuffle']['fresh'] == 5 and by_chapter(q6) == {'TEST_P1': 5})

    # ---------------- F. Chapter Weightage ("zyada")
    q = await paper(await ask(c, (10, 0, 0), P12, more=P2))
    check('F0: "zyada" switch Off: the mark is not read', q['shuffle']['more'] == {}, q['shuffle'])
    r = await settings(owner, shuffle_more=True)
    a = (await bank_of(riya)).json()
    check('F1: door A: both new words', r.status_code == 200 and a == {**OLD, 'shuffle': True, 'shuffle_more': True}, a)
    h = (await riya.get('/api/choice/home')).json()
    check('F2: the website page says both true', h.get('shuffle') is True and h.get('shuffle_more') is True)
    q = await paper(await ask(c, (10, 0, 0), P12, more=P2))
    check('F3: one "zyada" chapter of two: 10 from the two, the count not promised (Zyada ×2)', sum(by_chapter(q).values()) == 10 and set(by_chapter(q)) <= {'TEST_P1', 'TEST_P2'}
          and q['shuffle']['more'] == P2, by_chapter(q))
    q = await paper(await ask(c, (10, 0, 0), P12, more={'Physics': ['TEST_P1']}))
    check('F4: the other one "zyada": still 10 from the two', sum(by_chapter(q).values()) == 10 and q['shuffle']['more'] == {'Physics': ['TEST_P1']}, by_chapter(q))
    q = await paper(await ask(c, (10, 0, 0), {'Physics': ['TEST_P1', 'TEST_P2', 'TEST_PO']}, more={'Physics': ['TEST_P2', 'TEST_PO']}))
    got = by_chapter(q)
    check('F5: two "zyada" chapters of three: 10 from the three', sum(got.values()) == 10 and set(got) <= {'TEST_P1', 'TEST_P2', 'TEST_PO'}, got)
    q = await paper(await ask(c, (0, 0, 30), {'Mathematics': ['TEST_M1', 'TEST_M2']}, more={'Mathematics': ['TEST_M2']}))
    check('F6: a "zyada" chapter short: 30 from the two, never more than it has', sum(by_chapter(q).values()) == 30 and by_chapter(q)['TEST_M2'] <= 10, by_chapter(q))
    q = await paper(await ask(c, (60, 0, 0), P12, more={'Physics': ['TEST_P1']}))
    check('F7: nearly all asked: 60 of 64, each chapter gives at most what it has', sum(by_chapter(q).values()) == 60 and by_chapter(q)['TEST_P1'] >= 44
          and by_chapter(q)['TEST_P2'] >= 12, by_chapter(q))
    q = await paper(await ask(c, (10, 0, 0), {'Physics': ['TEST_P1']}, more=P2))
    check('F8: a "zyada" id that is not ticked is left out', by_chapter(q) == {'TEST_P1': 10} and q['shuffle']['more'] == {}, (by_chapter(q), q['shuffle']))
    q = await paper(await ask(c, (10, 5, 0), {'Physics': ['TEST_P1', 'TEST_P2'], 'Chemistry': ['TEST_C1', 'TEST_C2']}, more={'Physics': ['TEST_P1', 'TEST_P2'], 'Mathematics': ['TEST_M1']}))
    check('F9: every ticked chapter "zyada" = plain random; a subject with no count is not read', q['count'] == 15 and q['counts'] == {'Physics': 10, 'Chemistry': 5, 'Mathematics': 0} and
          set(by_chapter(q)) <= {'TEST_P1', 'TEST_P2', 'TEST_C1', 'TEST_C2'} and 'Mathematics' not in q['shuffle']['more'], (q['counts'], q['shuffle']))
    q = await paper(await ask(c, (1, 0, 0), P12, more=P2))
    check('F10: one question asked: it comes from one of the two', sum(by_chapter(q).values()) == 1 and set(by_chapter(q)) <= {'TEST_P1', 'TEST_P2'}, by_chapter(q))
    q = await paper(await ask(d, (10, 0, 0), P12, more=P2))
    check('F11: "zyada" chapter all had: new first wins, all 10 are new ones of the other chapter', by_chapter(q) == {'TEST_P1': 10} and q['shuffle']['fresh'] == 10,
          (by_chapter(q), q['shuffle']['fresh']))
    check('F12: "pick" and "random" with a stray "more" still make their paper', (await c.post('/api/choice/papers', json={
        'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'random', 'count': 3, 'more': P2})).status_code == 200)

    # ---------------- G. beside the other ways, the owner's numbers, the daily limit, the switch Off again
    r = await c.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'random', 'count': 10})
    g = await paper(r)
    check('G1: the random mock is as before (4 + 3 + 3, 24 minutes, no note)', g['mode'] == 'random' and g['counts'] == {'Physics': 4, 'Chemistry': 3, 'Mathematics': 3} and
          g['rules']['minutes'] == 24 and 'shuffle' not in g, (g['counts'], g['rules']))
    stt = (await owner.get('/api/admin/choice/jee-main')).json()['stats']
    n = await T.tejas_choice_papers.count_documents({'mode': 'shuffle'})
    check('G2: owner numbers count Random sawaal papers', stt['shuffle'] == n and n > 0 and stt['total'] == await T.tejas_choice_papers.count_documents({}) and
          stt['pick'] == 1 and stt['random'] == 2, stt)
    await settings(owner, daily_limit=1)
    r = await ask(c, (1, 0, 0), P2)
    check('G3: the daily limit counts these papers -> 429 sentence', r.status_code == 429 and err(r) == choice.DAILY.format(n=1), (r.status_code, err(r)))
    await settings(owner, daily_limit=50)
    r = await settings(owner, shuffle=False)
    a = (await bank_of(riya)).json()
    check('G4: Random sawaal Off: door A is the old answer again ("zyada" goes with it)', r.status_code == 200 and a == OLD, a)
    r = await ask(riya, (5, 5, 5), ALL)
    check('G5: Off: door C 409, nothing made', r.status_code == 409 and err(r) == choice.CLOSED, (r.status_code, err(r)))
    r = await d.post(f"/api/sets/{q['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('G6: Off: a paper already made still opens', r.status_code == 200 and r.json()['count'] == 10, r.text[:200])
    check('G7: the catalogue never lists a made paper', sid not in (await riya.get('/api/my/sets')).text)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
