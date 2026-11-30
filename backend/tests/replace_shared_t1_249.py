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
    if not ONLY_P1:
        ids = [x['file_id'] for x in e(d1)] + [x['file_id'] for x in e(d2)]
        check('P2 per-slot records: M1 Q2, M1 Q3, M2 Q2 all have different record ids', len(set(ids)) == 3, ids)
    lm1 = await go_live(own, bid, m1, 'Mock 1'); check('Mock 1 Live', lm1['state'] == 'published', lm1['state'])
    async def machine_sha(mid, set_id, number):
        d = await H.TDB.tejas_book_mocks.find_one({'_id': mid})
        # the entry for this question: the one whose record the Live ref uses
        s = await H.TDB.tejas_sets.find_one({'id': set_id}); ref = {x['number']: x for x in s['questions']}[number]['s_refs'][0]
        ent = next((x['solution:0'] for x in d['replaced'].values() if 'solution:0' in x and x['solution:0']['file_id'] == ref['file_id']), None)
        f = await H.TDB.tejas_files.find_one({'id': (ent or {}).get('machine', '')})
        return sha(H.STORE.get(f['path'])) if f else None
    mach2 = await machine_sha(m1, lm1['set_id'], 2)
    mach3 = await machine_sha(m1, lm1['set_id'], 3) if not ONLY_P1 else None
    if not ONLY_P1:
        print('INFO machine sha Q2/Q3:', (mach2 or '')[:12], (mach3 or '')[:12])
        check('P2 machine pictures remembered for M1 Q2 and Q3 (and differ)', mach2 and mach3 and mach2 != mach3 and owner_sha not in (mach2, mach3), (mach2, mach3))
    # P2: undo M1 Q2 (Q3 of the same Live paper uses the same picture, own record)
    p1 = await problems(own, bid, m1); q12 = by_number(p1, 2)
    r = await own.post(f'/api/admin/books/{bid}/mocks/{m1}/replace/undo', json={'revision': p1['revision'], 'question_id': q12['id'], 'target': 'solution:0'})
    print('INFO P2 undo M1 Q2 while Q3 has the same picture:', r.status_code, r.text[:250])
    _, s2 = await live_sol_sha(lm1['set_id'], 2); _, s3 = await live_sol_sha(lm1['set_id'], 3)
    if not ONLY_P1:
        check('P2 Q3 (not undone) still shows the owner picture on the Live paper', s3 == owner_sha, (s3, owner_sha))
        check('P2 undo M1 Q2 succeeds (200) and Q2 gets ITS OWN machine picture back', r.status_code == 200 and s2 == mach2, (r.status_code, s2 == mach2))
    else:
        check('P2/P1 undo either works for Q2 (machine back) or is refused 409 with nothing changed', (r.status_code == 200 and s2 != owner_sha) or (r.status_code == 409 and s2 == owner_sha), (r.status_code, s2 == owner_sha))
    if not ONLY_P1:
        p1 = await problems(own, bid, m1)
        r = await own.post(f'/api/admin/books/{bid}/mocks/{m1}/replace/undo', json={'revision': p1['revision'], 'question_id': by_number(p1, 3)['id'], 'target': 'solution:0'})
        print('INFO undo M1 Q3:', r.status_code, r.text[:200])
        _, s2b = await live_sol_sha(lm1['set_id'], 2); _, s3b = await live_sol_sha(lm1['set_id'], 3)
        check('P2 undo M1 Q3 succeeds (200) and Q3 gets ITS OWN machine picture back', r.status_code == 200 and s3b == mach3, (r.status_code, s3b == mach3))
        check('P2 Q2 still its machine picture after Q3 undo', s2b == mach2, s2b == mach2)
        d1b = await H.TDB.tejas_book_mocks.find_one({'_id': m1})
        check('P2 Mock 1 has no replaced solution:0 entries left (badges gone)', not any('solution:0' in x for x in (d1b.get('replaced') or {}).values()), d1b.get('replaced'))
    after = sha((await own.get(f"/api/admin/books/{bid}/mocks/{m2}/questions/{q2_2['id']}/replaced/solution:0")).content)
    check('P1 Mock 2 Draft replacement still shows the OWNER picture after Mock 1 undo', after == owner_sha, (after, owner_sha))
    lm2 = await go_live(own, bid, m2, 'Mock 2'); check('Mock 2 Live', lm2['state'] == 'published', lm2['state'])
    _, l22 = await live_sol_sha(lm2['set_id'], 2)
    check('P1 Mock 2 Live paper shows the OWNER picture for Q2 solution', l22 == owner_sha, (l22, owner_sha))
    if ONLY_P1:
        return
    # P3: Live Mock 2: the same NEW picture switched in place on Q2 (Draft-time record) and Q3 (machine record) -> undo each independently
    m2mach2 = await machine_sha(m2, lm2['set_id'], 2); _, m2mach3 = await live_sol_sha(lm2['set_id'], 3)
    pic2 = png('OWNER LIVE TWO', (700, 400))
    _, b2 = await send(own, bid, m2, pic2, 'live2.png')
    # MINOR retest: a part PUT after the source is ready -> 409, nothing stored
    import hashlib as _h
    pr = await own.put(f"/api/admin/books/{bid}/mocks/{m2}/replace/sources/{b2['id']}/parts/0", params={'sha256': _h.sha256(pic2).hexdigest()}, content=pic2, headers={'content-type': 'application/octet-stream'})
    left = await H.TDB.tejas_book_replace_parts.count_documents({'source_id': b2['id']})
    check('MINOR part PUT after ready -> 409 and no part stored', pr.status_code == 409 and left == 0, (pr.status_code, left))
    p2 = await problems(own, bid, m2)
    r = await replace(own, bid, m2, p2['revision'], by_number(p2, 2)['id'], 'solution:0', b2['id'], save=True); check('P3 Live M2 Q2 replace 200', r.status_code == 200, r.text[:200])
    p2 = await problems(own, bid, m2)
    r = await replace(own, bid, m2, p2['revision'], by_number(p2, 3)['id'], 'solution:0', b2['id'], save=True); check('P3 Live M2 Q3 replace (same picture) 200', r.status_code == 200, r.text[:200])
    _, a22 = await live_sol_sha(lm2['set_id'], 2); _, a23 = await live_sol_sha(lm2['set_id'], 3)
    d2b = await H.TDB.tejas_book_mocks.find_one({'_id': m2})
    fids = [x['solution:0']['file_id'] for x in d2b['replaced'].values() if 'solution:0' in x]
    shas = {(await H.TDB.tejas_files.find_one({'id': f}))['sha256'] for f in fids}
    new_sha = a22
    check('P3 Live paper: Q2 and Q3 both show the new picture (their own saved records)', {a22, a23} <= shas and a22 not in (owner_sha, m2mach2) and a23 != m2mach3, (a22, a23, shas))
    check('P3 Q2/Q3 replacement records are separate', len(set(fids)) == 2, fids)
    p2 = await problems(own, bid, m2)
    r = await own.post(f'/api/admin/books/{bid}/mocks/{m2}/replace/undo', json={'revision': p2['revision'], 'question_id': by_number(p2, 3)['id'], 'target': 'solution:0'})
    _, c22 = await live_sol_sha(lm2['set_id'], 2); _, c23 = await live_sol_sha(lm2['set_id'], 3)
    check('P3 undo Live M2 Q3 -> 200, Q3 back to its machine picture, Q2 keeps the new one', r.status_code == 200 and c23 == m2mach3 and c22 == new_sha, (r.status_code, c23 == m2mach3, c22 == new_sha))
    p2 = await problems(own, bid, m2)
    r = await own.post(f'/api/admin/books/{bid}/mocks/{m2}/replace/undo', json={'revision': p2['revision'], 'question_id': by_number(p2, 2)['id'], 'target': 'solution:0'})
    _, e22 = await live_sol_sha(lm2['set_id'], 2); _, e23 = await live_sol_sha(lm2['set_id'], 3)
    check('P3 undo Live M2 Q2 -> 200, Q2 back to ITS machine picture (not the Draft owner picture), Q3 unchanged', r.status_code == 200 and e22 == m2mach2 and e23 == m2mach3, (r.status_code, e22 == m2mach2, e22 == owner_sha, e23 == m2mach3))
    # Mock 1 untouched by all of this
    _, z2 = await live_sol_sha(lm1['set_id'], 2); _, z3 = await live_sol_sha(lm1['set_id'], 3)
    check('P3 Mock 1 Live paper unchanged by Mock 2 work', z2 == mach2 and z3 == mach3, (z2 == mach2, z3 == mach3))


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
