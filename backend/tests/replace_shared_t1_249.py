"""TEST-ONLY (T1 iteration 249): the replacement record is named by book + picture bytes (not by mock).
P1) Same owner picture chosen while Draft in Mock 1 AND Mock 2 -> Mock 1 Live -> undo on Mock 1 (machine_back points that record at Mock 1's
    machine picture) -> does Mock 2's Draft replacement (and later its Live paper) still show the OWNER picture?
P2) Same owner picture for Q2 and Q3 solution in one Draft mock -> Live -> undo Q2: what happens?
Isolated DB, storage + AI mocked (harness). Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/replace_shared_t1_249.py
"""
import asyncio, hashlib, json, os
import book_publishing_iso170 as T  # noqa: F401
from book_publishing_iso170 import H, check, mkstaff, upload, complete, drain, RESULTS, OUT
from book_publishing_ext170 import pdf, WS_INSTR
from book_publishing_ext170 import view
from solution_reread_iso300 import J, M
from replace_iso300 import png, send, problems, by_number, replace
from tejas import structure


def mock_pages(n, tag):
    instr = [x.format(n=3) for x in WS_INSTR]
    return [[f'Mock Test {n}'] + instr,
            ['Physics', f'Q1. {tag} question 1: choose the right value.', '(A) one', '(B) two', '(C) three', '(D) four',
             f'Q2. {tag} question 2: choose the right value.', '(A) one', '(B) two', '(C) three', '(D) four',
             f'Q3. {tag} question 3: choose the right value.', '(A) one', '(B) two', '(C) three', '(D) four'],
            ['Answer Key', 'Q1. (B)', 'Q2. (B)', 'Q3. (C)'],
            ['Detailed Solutions', 'Question 1', f'{tag}: using the given data the value is two.', '1. Write the data', '2. Solve it', 'Answer: (B)'],
            ['Solution 2', f'{tag}: by definition the value is two.', '1. Recall the unit', '2. Match it', 'Answer: (B)'],
            ['Question 3', f'{tag}: by definition the value is two.', '1. Recall the unit', '2. Match it', 'Answer: (C)']]


def sha(b):
    return hashlib.sha256(b).hexdigest() if b is not None else None


async def live_sol_sha(set_id, number):
    s = await H.TDB.tejas_sets.find_one({'id': set_id}); ref = {q['number']: q for q in s['questions']}[number]['s_refs'][0]
    f = await H.TDB.tejas_files.find_one({'id': ref['file_id']})
    return ref['file_id'], sha(H.STORE.get(f['path'])) if f else None


async def go_live(own, bid, mid, label):
    await own.post(M + '/status', json={'items': [{'kind': 'book_mock', 'id': mid}], 'to': 'live'}); await drain()
    v = await view(own, bid); return next(m for m in v['mocks'] if m['label'] == label)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own249s')
    slug = J(await own.post('/api/admin/catalog/exams', json={'name': 'SHRD', 'short': 'SH', 'subjects': ['Physics', 'Chemistry'], 'color': 'rose'})).get('slug')
    sec = J(await own.post(f'/api/admin/catalog/exams/{slug}/sections', json={'name': 'Mock Tests', 'description': '', 'layout': 'list', 'kind': 'mocks'})).get('id')
    await structure.exams.update_one({'_id': slug}, {'$set': {'shown': True}})
    raw = pdf([['Contents', 'Synthetic book two mocks.']] + mock_pages(1, 'ONE') + mock_pages(2, 'TWO'))
    b = await upload(own, raw, 'TEST_QA249 Shared', section_id=sec); _, v = await complete(own, b['id']); bid = b['id']
    labels = [m['label'] for m in v['mocks']]
    print('INFO mocks:', labels)
    check('book has Mock 1 and Mock 2', 'Mock 1' in labels and 'Mock 2' in labels, labels)
    m1 = next(m for m in v['mocks'] if m['label'] == 'Mock 1')['id']; m2 = next(m for m in v['mocks'] if m['label'] == 'Mock 2')['id']
    pic = png('OWNER SHARED', (700, 400))
    _, a1 = await send(own, bid, m1, pic, 'shared.png'); _, a2 = await send(own, bid, m2, pic, 'shared.png')
    p1 = await problems(own, bid, m1); p2 = await problems(own, bid, m2)
    # P2 setup: Mock 1 Q2 + Q3 solution with the same picture; P1 setup: Mock 2 Q2 solution with the same picture
    r = await replace(own, bid, m1, p1['revision'], by_number(p1, 2)['id'], 'solution:0', a1['id'], save=True); check('M1 Q2 draft replace', r.status_code == 200, r.text[:150])
    ONLY_P1 = os.environ.get('ONLY_P1') == '1'
    if not ONLY_P1:
        p1 = await problems(own, bid, m1)
        r = await replace(own, bid, m1, p1['revision'], by_number(p1, 3)['id'], 'solution:0', a1['id'], save=True); check('M1 Q3 draft replace', r.status_code == 200, r.text[:150])
    r = await replace(own, bid, m2, p2['revision'], by_number(p2, 2)['id'], 'solution:0', a2['id'], save=True); check('M2 Q2 draft replace', r.status_code == 200, r.text[:150])
    d1 = await H.TDB.tejas_book_mocks.find_one({'_id': m1}); d2 = await H.TDB.tejas_book_mocks.find_one({'_id': m2})
    e = lambda d, t='solution:0', n=None: [x[t] for x in d['replaced'].values() if t in x]
    print('INFO record ids M1:', [x['file_id'] for x in e(d1)], 'M2:', [x['file_id'] for x in e(d2)])
    q2_2 = by_number(await problems(own, bid, m2), 2)
    owner_sha = sha((await own.get(f"/api/admin/books/{bid}/mocks/{m2}/questions/{q2_2['id']}/replaced/solution:0")).content)
    lm1 = await go_live(own, bid, m1, 'Mock 1'); check('Mock 1 Live', lm1['state'] == 'published', lm1['state'])
    # P2: undo M1 Q2 (Q3 of the same Live paper shares the record)
    p1 = await problems(own, bid, m1); q12 = by_number(p1, 2)
    r = await own.post(f'/api/admin/books/{bid}/mocks/{m1}/replace/undo', json={'revision': p1['revision'], 'question_id': q12['id'], 'target': 'solution:0'})
    print('INFO P2 undo M1 Q2 while Q3 shares the record:', r.status_code, r.text[:250])
    _, s2 = await live_sol_sha(lm1['set_id'], 2); _, s3 = await live_sol_sha(lm1['set_id'], 3)
    if not ONLY_P1:
        check('P2 Q3 (not undone) still shows the owner picture on the Live paper', s3 == owner_sha, (s3, owner_sha))
    check('P2/P1 undo either works for Q2 (machine back) or is refused 409 with nothing changed', (r.status_code == 200 and s2 != owner_sha) or (r.status_code == 409 and s2 == owner_sha), (r.status_code, s2 == owner_sha))
    # P1 needs an undo on Mock 1 that goes through machine_back: undo Q3 too if Q2 was refused, else Q3 now
    if not ONLY_P1:
        p1 = await problems(own, bid, m1)
        r = await own.post(f'/api/admin/books/{bid}/mocks/{m1}/replace/undo', json={'revision': p1['revision'], 'question_id': by_number(p1, 3)['id'], 'target': 'solution:0'})
        print('INFO undo M1 Q3:', r.status_code, r.text[:200])
    after = sha((await own.get(f"/api/admin/books/{bid}/mocks/{m2}/questions/{q2_2['id']}/replaced/solution:0")).content)
    check('P1 Mock 2 Draft replacement still shows the OWNER picture after Mock 1 undo', after == owner_sha, (after, owner_sha))
    lm2 = await go_live(own, bid, m2, 'Mock 2'); check('Mock 2 Live', lm2['state'] == 'published', lm2['state'])
    _, l22 = await live_sol_sha(lm2['set_id'], 2)
    check('P1 Mock 2 Live paper shows the OWNER picture for Q2 solution', l22 == owner_sha, (l22, owner_sha))


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
        json.dump(RESULTS, open(OUT / 'results249s_t1.json', 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(run())
