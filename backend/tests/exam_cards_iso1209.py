"""TEST-ONLY 9 Dec 2026, Matched Phase 3: NEET UG and BITSAT packs with their own database, and "Ek sawaal, do bhasha" (card join).
Isolated test DB, synthetic tests, no AI call. Proves: both packs load with their subjects, question types and chapter list; a BITSAT card
comes only from BITSAT's published live tests (no TEST, no Library, no memory paper, nothing outside the pack) into its own store, never
into the JEE cards; a rebuild gives the same cards and a test gone keeps its card (no places, never deleted); a non-JEE paper never sees an
old JEE card; joining a Hindi copy moves its places onto one card and stays through "Card banao"; refusals; "Alag karo" undoes it; owner only.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/exam_cards_iso1209.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402

DB = H.TDB
T0 = 1_790_000_000.0


def q(qid, subject, text, answer='B', kind='mcq', **extra):
    return {'id': qid, 'number': 1, 'subject': subject, 'type': kind, 'text': text, 'options': {'A': 'one', 'B': 'two', 'C': 'three', 'D': 'four'},
            'answer': answer, 'topic': 'Kinematics', **extra}


def test(sid, exam, title, questions, kind='mock', **extra):
    return {'id': sid, 'exam': exam, 'title': title, 'status': 'published', 'test_kind': kind, 'published_at': T0, 'questions': questions, **extra}


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    from tejas import exam_pack as EP, exam_cards as X, yaad_sync as YS, yaad_cards as Y, bank_match as BM, card_join as J

    neet, bit, jee = EP.load('neet-ug'), EP.load('bitsat'), EP.load('jee-main')
    check('1. packs listed: JEE Main, NEET UG, BITSAT', set(EP.ids()) >= {'jee-main', 'neet-ug', 'bitsat'}, EP.ids())
    check('2. NEET subjects Physics, Chemistry, Botany, Zoology', neet.subjects == ('Physics', 'Chemistry', 'Botany', 'Zoology'), neet.subjects)
    check('3. BITSAT has English Proficiency and Logical Reasoning too', bit.subjects == ('Physics', 'Chemistry', 'Mathematics', 'English Proficiency', 'Logical Reasoning'))
    check('4. both are MCQ-only packs', list(neet.formats) == ['mcq'] and list(bit.formats) == ['mcq'] and neet.formats['mcq'] == 'ABCD')
    for p in (neet, bit):
        fams = p.chapters['families']
        per = {s: [f['family'] for f in fams if f['subject'] == s] for s in p.subjects}
        check(f'5. {p.name}: every subject has chapters, none outside the pack, none twice', all(per.values()) and all(f['subject'] in p.subjects for f in fams)
              and all(len(v) == len(set(v)) for v in per.values()), {s: len(v) for s, v in per.items()})
        check(f'6. {p.name}: level rules and grading read as JEE Main today', p.bands == jee.bands and p.ladder == jee.ladder and p.inputs == jee.inputs)

    same = 'A ball is thrown up with speed u; find the greatest height it reaches.'
    hindi = 'Ek gend ko u veg se upar phenka jata hai; adhiktam oonchai gyat kijiye.'
    book = test('TEST_b6', 'BITSAT', 'Equilibrium', [q('b6q1', 'Chemistry', 'A chapter-book question on Le Chatelier.', 'C')], chapter_book_id='TEST_book')
    book.pop('test_kind')
    await DB.tejas_sets.insert_many([
        test('TEST_b1', 'BITSAT', 'BITSAT Full Mock 01', [q('b1q1', 'Physics', same), q('b1q2', 'English Proficiency', 'Pick the synonym of brisk.', 'A'),
                                                          q('b1q3', 'Physics', 'Numerical one', '4', 'integer'), q('b1q4', 'Biology', 'Not a BITSAT subject')]),
        test('TEST_b2', 'BITSAT', 'BITSAT Full Mock 02', [q('b2q1', 'Physics', same)]),
        test('TEST_b3', 'BITSAT', 'TEST draft mock', [q('b3q1', 'Physics', 'hidden test')]),
        test('TEST_b4', 'BITSAT', 'Old mock', [q('b4q1', 'Physics', 'library test')], archived=True),
        test('TEST_b5', 'BITSAT', 'Memory mock', [q('b5q1', 'Physics', 'memory test')], attempt_origin='memory'),
        test('TEST_j1', 'JEE Main', 'JEE Mock 01', [q('j1q1', 'Physics', same)]),
        book, test('TEST_b7', 'BITSAT', 'BITSAT Full Mock 03 Hindi', [q('b7q1', 'Physics', hindi)]),
    ])
    jee_before = await DB.tejas_yaad_cards.count_documents({})
    row = await X.build('bitsat')
    cs = [c async for c in DB.tejas_exam_cards.find({'exam': 'bitsat'})]
    check('7. BITSAT: one card per question across both mocks (4 cards)', row['database']['cards'] == 4 and len(cs) == 4, row['database'])
    phys = next((c for c in cs if c['subject'] == 'Physics' and c['text'] == same), {})
    check('8. the shared question has both mock places', sorted(x['set_id'] for x in phys.get('locations', [])) == ['TEST_b1', 'TEST_b2'], phys.get('locations'))
    check('9. no TEST, Library or memory test; numerical and subjects outside the pack left out, each counted once', row['skipped'] == {'subject': 1, 'type': 1}
          and not any(x['set_id'] in ('TEST_b3', 'TEST_b4', 'TEST_b5') for c in cs for x in c['locations']), row['skipped'])
    chem = next((c for c in cs if c['subject'] == 'Chemistry'), {})
    check('9b. a chapter-book test with no kind comes in as Chapter-wise', chem.get('sections') == ['Chapter-wise'], chem.get('sections'))
    check('10. reading waits (no AI) and the section is the pack\'s', phys.get('read') == {'state': 'waiting'} and phys.get('sections') == ['Mocks'])
    check('11. the JEE cards are not touched', await DB.tejas_yaad_cards.count_documents({}) == jee_before)
    check('12. the same text in JEE and BITSAT is two different cards', phys['_id'] != Y.yaad_id(q('x', 'Physics', same), 'Physics') and phys['_id'].startswith('Y') and len(phys['_id']) == 21)
    again = await X.build('bitsat')
    check('13. a rebuild gives the same cards', again['database'] == row['database'] and {c['_id'] async for c in DB.tejas_exam_cards.find({})} == {c['_id'] for c in cs})
    await DB.tejas_sets.update_one({'id': 'TEST_b1'}, {'$set': {'archived': True}})
    await X.build('bitsat')
    eng = await DB.tejas_exam_cards.find_one({'subject': 'English Proficiency'})
    check('14. a test gone: its only card keeps, with no place (never deleted)', eng and eng['gone'] is True and eng['locations'] == [], eng and eng.get('gone'))
    try:
        await X.build('jee-main')
        check('15. JEE Main is refused here (it has Matched › Yaad)', False)
    except ValueError:
        check('15. JEE Main is refused here (it has Matched › Yaad)', True)

    await DB.tejas_yaad_cards.insert_one({'_id': 'Y' + '0' * 20, 'subject': 'Physics', 'locations': [{'set_id': 'old', 'visible_from': T0}], 'words': [], 'numbers': []})
    paper = {'_id': 'TEST_paper', 'date': '2027-01-22'}
    check('16. a JEE paper still sees an old card with no exam written', len(await BM.pool('Physics', paper)) == 1)
    check('17. a BITSAT or NEET paper never does', await BM.pool('Physics', {**paper, 'exam': 'bitsat'}) == [] and await BM.pool('Physics', {**paper, 'exam': 'neet-ug'}) == [])
    await DB.tejas_yaad_cards.delete_one({'_id': 'Y' + '0' * 20})

    hindi_jee = 'Ek gend ko u veg se upar phenka jata hai; adhiktam oonchai gyat karo.'
    await DB.tejas_sets.insert_many([test('TEST_j2', 'JEE Main', 'JEE Mock 02 Hindi', [q('j2q1', 'Physics', hindi_jee)]),
                                     test('TEST_j3', 'JEE Main', 'JEE Mock 03', [q('j3q1', 'Physics', 'Different answer question', 'C'),
                                                                                 q('j3q2', 'Chemistry', 'A chemistry one')])])
    await YS.sync()
    a, b = Y.yaad_id(q('', 'Physics', same), 'Physics'), Y.yaad_id(q('', 'Physics', hindi_jee), 'Physics')
    c_ans, c_chem = Y.yaad_id(q('', 'Physics', 'Different answer question', 'C'), 'Physics'), Y.yaad_id(q('', 'Chemistry', 'A chemistry one'), 'Chemistry')
    check('18. before the join: English and Hindi copies are two cards', bool(await DB.tejas_yaad_cards.find_one({'_id': a})) and bool(await DB.tejas_yaad_cards.find_one({'_id': b})))

    own, _ = await mkstaff('owner', 'ex1209')
    stu, anon = client(), client()
    await stu.post('/api/auth/phone/signup', json={'phone': '9512345631', 'pin': '4826', 'confirm_pin': '4826'})
    for who, cl, code in (('student', stu, 403), ('visitor', anon, 401)):
        rs = [await cl.get('/api/admin/matched/exams'), await cl.post('/api/admin/matched/exams/bitsat/cards', json={}),
              await cl.get(f'/api/admin/matched/yaad/cards/{a}/joins'), await cl.post(f'/api/admin/matched/yaad/cards/{a}/join', json={'other': b, 'kind': 'language'})]
        check(f'19. {who} cannot use exams or joins', all(r.status_code == code for r in rs), [r.status_code for r in rs])
    r = await own.get('/api/admin/matched/exams')
    d = {x['id']: x for x in r.json().get('exams', [])} if r.status_code == 200 else {}
    check('20. owner: exams screen shows each pack with its own database', r.status_code == 200 and d.get('bitsat', {}).get('database', {}).get('cards') == 3
          and d.get('neet-ug', {}).get('database', {}).get('cards') == 0 and d.get('jee-main', {}).get('own_store') is False
          and len(d.get('neet-ug', {}).get('chapters', {}).get('Botany', [])) > 10, {k: v.get('database') for k, v in d.items()})
    r = await own.post('/api/admin/matched/exams/unknown-exam/cards', json={})
    check('21. an unknown exam is 404, JEE Main 409', r.status_code == 404 and (await own.post('/api/admin/matched/exams/jee-main/cards', json={})).status_code == 409)

    base = f'/api/admin/matched/yaad/cards/{a}'
    for name, body, code in (('itself', {'other': a, 'kind': 'same'}, 409), ('another answer', {'other': c_ans, 'kind': 'language'}, 409),
                             ('another subject', {'other': c_chem, 'kind': 'language'}, 409), ('a bad kind', {'other': b, 'kind': 'x'}, 422),
                             ('an unknown field', {'other': b, 'kind': 'same', 'x': 1}, 422), ('a missing card', {'other': 'Y' + 'f' * 20, 'kind': 'same'}, 404)):
        r = await own.post(base + '/join', json=body)
        check(f'22. join refused: {name}', r.status_code == code, (r.status_code, r.text[:160]))
    await DB.tejas_bank_pairs.insert_one({'_id': 'TEST_pair', 'card': b, 'real': 'r1'})
    r = await own.post(base + '/join', json={'other': b, 'kind': 'language'})
    check('23. join refused: that card already has matches', r.status_code == 409, r.text[:160])
    await DB.tejas_bank_pairs.delete_one({'_id': 'TEST_pair'})
    r = await own.post(base + '/join', json={'other': b, 'kind': 'language'})
    ca, cb = await DB.tejas_yaad_cards.find_one({'_id': a}), await DB.tejas_yaad_cards.find_one({'_id': b})
    check('24. joined: the Hindi copy\'s place is on the English card', r.status_code == 200 and sorted(x['set_id'] for x in ca['locations']) == ['TEST_j1', 'TEST_j2'], r.text[:200])
    check('25. the copy keeps its text and reading, no places, never deleted', cb and cb['gone'] is True and cb['locations'] == [] and cb['text'] == hindi_jee)
    check('26. the join screen lists the copy', [x['id'] for x in r.json().get('copies', [])] == [b] and r.json()['copies'][0]['name'] == 'Doosri bhasha')
    v = (await own.get(f'/api/admin/matched/yaad/cards/{b}/joins')).json()
    check('27. the copy says where it lives', (v.get('into') or {}).get('id') == a, v)
    await YS.sync()
    ca = await DB.tejas_yaad_cards.find_one({'_id': a})
    check('28. "Card banao" again keeps the join', len(ca['locations']) == 2 and (await DB.tejas_yaad_cards.find_one({'_id': b}))['gone'] is True)
    r = await own.post(base + '/join', json={'other': b, 'kind': 'same'})
    check('29. the same copy cannot be joined twice', r.status_code == 409, r.status_code)
    r = await own.post(f'/api/admin/matched/yaad/cards/{b}/join', json={'other': c_ans, 'kind': 'same'})
    check('30. a joined copy cannot take copies itself', r.status_code == 409, r.status_code)
    try:
        await J.JOINS.update_one({'_id': b, 'undone': True}, {'$set': {'into': 'Yx'}}, upsert=True)
        check('31. a second active join of one card is refused by the database', False)
    except Exception as e:  # noqa: BLE001
        check('31. a second active join of one card is refused by the database', type(e).__name__ == 'DuplicateKeyError', type(e).__name__)
    r = await own.post(base + '/unjoin', json={'other': b})
    ca, cb = await DB.tejas_yaad_cards.find_one({'_id': a}), await DB.tejas_yaad_cards.find_one({'_id': b})
    check('32. "Alag karo": both cards have their own places again', r.status_code == 200 and [x['set_id'] for x in ca['locations']] == ['TEST_j1']
          and cb['gone'] is False and [x['set_id'] for x in cb['locations']] == ['TEST_j2'], r.text[:200])
    check('33. a second "Alag karo" is 404', (await own.post(base + '/unjoin', json={'other': b})).status_code == 404)
    r = await own.post(base + '/join', json={'other': b, 'kind': 'same'})
    check('34. it can be joined again after undo', r.status_code == 200 and len((await DB.tejas_yaad_cards.find_one({'_id': a}))['locations']) == 2, r.text[:160])
    n = {k: await DB.tejas_audits.count_documents({'action': k}) for k in ('Matched card joined', 'Matched card unjoined', 'Matched exam cards built')}
    check('35. every join, undo and exam build is audited', n == {'Matched card joined': 2, 'Matched card unjoined': 1, 'Matched exam cards built': 0}, n)

    bp = phys['_id']
    bh = next(c['_id'] for c in cs if c['text'] == hindi)
    r = await own.get(f'/api/admin/matched/exams/bitsat/cards?q=gend')
    check('36. BITSAT card list finds the Hindi copy by a word', r.status_code == 200 and [x['id'] for x in r.json()['rows']] == [bh], r.text[:200])
    r = await own.get(f'/api/admin/matched/exams/bitsat/cards?q={bp}')
    check('37. ... and a card by its id; JEE Main has no list here', [x['id'] for x in r.json()['rows']] == [bp]
          and (await own.get('/api/admin/matched/exams/jee-main/cards')).status_code == 404)
    r = await own.get(f'/api/admin/matched/yaad/cards/{bh}/brief')
    check('38. brief of a BITSAT card (to look at before "Jodo")', r.status_code == 200 and r.json()['exam'] == 'bitsat' and r.json()['text'] == hindi, r.text[:200])
    r = await own.post(f'/api/admin/matched/yaad/cards/{a}/join', json={'other': bh, 'kind': 'language'})
    check('39. a BITSAT card cannot join a JEE card', r.status_code == 409 and 'exam' in r.text, r.text[:160])
    r = await own.post(f'/api/admin/matched/yaad/cards/{bp}/join', json={'other': bh, 'kind': 'language'})
    p1 = await DB.tejas_exam_cards.find_one({'_id': bp})
    check('40. BITSAT: the Hindi copy joins, its place moves', r.status_code == 200 and sorted(x['set_id'] for x in p1['locations']) == ['TEST_b2', 'TEST_b7'], r.text[:200])
    await X.build('bitsat')
    p1, h1 = await DB.tejas_exam_cards.find_one({'_id': bp}), await DB.tejas_exam_cards.find_one({'_id': bh})
    check('41. a BITSAT rebuild keeps the join', len(p1['locations']) == 2 and h1['gone'] is True and h1['text'] == hindi)
    check('42. the JEE cards were never written by BITSAT joins', await DB.tejas_yaad_cards.count_documents({'_id': {'$in': [bp, bh]}}) == 0)
    r = await own.post(f'/api/admin/matched/yaad/cards/{bp}/unjoin', json={'other': bh})
    h1 = await DB.tejas_exam_cards.find_one({'_id': bh})
    check('43. BITSAT "Alag karo" gives the copy its place back', r.status_code == 200 and h1['gone'] is False and [x['set_id'] for x in h1['locations']] == ['TEST_b7'], r.text[:200])

    ok = sum(1 for x in RESULTS if x[1])
    print(f'TOTAL {len(RESULTS)} PASS {ok} FAIL {len(RESULTS) - ok}')

asyncio.run(main())
