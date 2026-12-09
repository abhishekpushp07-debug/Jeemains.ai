"""TEST-ONLY: Run Your Institute stage 2 pocket 5 (parent access) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_s2_parents_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p8_iso import MCQ, take  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import db as TD  # noqa: E402
from tejas.institute import inst_parents as PR, inst_store as S  # noqa: E402


async def part(own, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': 'parents', 'on': on})
    S._settings.update(at=-1e9)
    return r


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, _ = await user()
    (t, t_id, t_ph), (s1, s1_id, _), (s2, s2_id, _), (p1, p1_id, _), (p2, _, _), (p3, _, _), (x, _, _) = [await user() for _ in range(7)]
    await s1.put('/api/profile/display-name', json={'name': 'TEST Riya'}); await s2.put('/api/profile/display-name', json={'name': 'TEST Other Kid'})
    await p1.put('/api/profile/display-name', json={'name': 'TEST Mother'}); await p2.put('/api/profile/display-name', json={'name': 'TEST Father'})
    iid = body(await a.post('/api/institutes', json={'name': 'Parent Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, pa, rel, pr = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'papers', 'releases', 'parents'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    await a.post(pe + '/staff', json={'phone': t_ph, 'role': 'teacher'}); await t.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await s1.post('/api/institutes/join', json={'code': mb['code']}); await s2.post('/api/institutes/join', json={'code': mb['code']})
    # ---- the switch
    check('parent access Off: code making refused (404)', (await a.post(f'{pr}/students/{s1_id}/code')).status_code == 404)
    check('parent access Off: claiming refused (404)', (await p1.post('/api/institutes/parents/claim', json={'code': 'ABCDEFGH'})).status_code == 404)
    check('parent access Off: children list refused (404)', (await p1.get('/api/institutes/parents/children')).status_code == 404)
    r = await part(own, True)
    check('Super Admin turns parent access On', r.status_code == 200 and body(r)['settings']['parts']['parents'] is True)
    # ---- who makes codes
    check('teacher cannot make a parent code (403)', (await t.post(f'{pr}/students/{s1_id}/code')).status_code == 403)
    check('student cannot make a parent code (403)', (await s1.post(f'{pr}/students/{s1_id}/code')).status_code == 403)
    check('outsider sees nothing (404)', (await x.post(f'{pr}/students/{s1_id}/code')).status_code == 404)
    check('a teacher is not a student: no code (404)', (await a.post(f'{pr}/students/{t_id}/code')).status_code == 404)
    r = await a.post(f'{pr}/students/{s1_id}/code')
    c1 = body(r)['code']
    check('owner makes a code: 8 letters, 7 days', r.status_code == 200 and len(c1) == 8 and abs(body(r)['expires_at'] - time.time() - 7 * 86400) < 60, r.text[:200])
    stored = await PR.codes.find_one({'student_id': s1_id, 'status': 'active'})
    check('the code is kept only as a hash', stored and c1 not in json.dumps(stored, default=str), stored and stored.get('hash', '')[:8])
    g = body(await a.get(f'{pr}/students/{s1_id}'))
    check('owner sees a live code and no parents yet', g['code_expires_at'] and g['parents'] == [] and g['can_add'], g)
    c2 = body(await a.post(f'{pr}/students/{s1_id}/code'))['code']
    check('a new code cancels the old one (422)', (await p1.post('/api/institutes/parents/claim', json={'code': c1})).status_code == 422)
    r = await s1.post('/api/institutes/parents/claim', json={'code': c2})
    check('the child cannot use his own code (422), the code still works after', r.status_code == 422 and 'parent' in r.text
          and await PR.codes.count_documents({'student_id': s1_id, 'status': 'active'}) == 1, r.text[:200])
    r = await p1.post('/api/institutes/parents/claim', json={'code': f'{c2[:4].lower()}-{c2[4:].lower()}'})
    check('mother links with the code (lower case and a dash are fine)', r.status_code == 200 and body(r)['student_id'] == s1_id and 'TEST Riya' in body(r)['message'], r.text[:200])
    check('the code works only once (422)', (await p2.post('/api/institutes/parents/claim', json={'code': c2})).status_code == 422)
    c3 = body(await a.post(f'{pr}/students/{s1_id}/code'))['code']
    r = await p1.post('/api/institutes/parents/claim', json={'code': c3})
    check('already linked: refused (409), code kept for someone else', r.status_code == 409 and await PR.codes.count_documents({'student_id': s1_id, 'status': 'active'}) == 1)
    r = await p2.post('/api/institutes/parents/claim', json={'code': c3})
    check('father links: 2 parents', r.status_code == 200, r.text[:200])
    r = await a.post(f'{pr}/students/{s1_id}/code')
    check('a third parent: no code while 2 are linked (409)', r.status_code == 409 and not body(await a.get(f'{pr}/students/{s1_id}'))['can_add'], r.text[:200])
    for i in range(PR.TRIES_HOUR):
        await p3.post('/api/institutes/parents/claim', json={'code': f'WRONG{i:03d}'})
    check('10 wrong codes in an hour: the 11th try is refused (429)', (await p3.post('/api/institutes/parents/claim', json={'code': 'ABCDEFGH'})).status_code == 429)
    # ---- the child's day, work and notices
    pid = body(await a.post(pa, json={'title': 'Kinematics DPP', 'subject': 'Physics'}))['item']['id']
    await a.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1})
    r = await a.post(rel, json={'kind': 'dpp', 'title': 'Kinematics DPP', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': int(time.time()) + 7200,
                                'solutions': 'after_submit'})
    rid = body(r)['item']['id']
    await take(s1, rid, ['B']); await take(s2, rid, ['B'])
    await asyncio.sleep(1.5)
    await a.post(f'/api/institutes/{iid}/notices', json={'audience': 'batches', 'batch_ids': [mb['id']], 'title': 'Morning test on Friday', 'body': 'Bring a pencil.'})
    await a.post(f'/api/institutes/{iid}/notices', json={'audience': 'teachers', 'title': 'Staff meeting', 'body': 'Teachers only.'})
    await a.post(f'/api/institutes/{iid}/notices', json={'audience': 'batches', 'batch_ids': [eb['id']], 'title': 'Evening only', 'body': 'Not for Morning.'})
    unread_before = body(await s1.get(f'/api/institutes/{iid}/today'))['notices']['unread']
    kids = body(await p1.get('/api/institutes/parents/children'))['items']
    check("mother's children: Riya at Parent Classes", [(k['child']['name'], k['institute']['name']) for k in kids] == [('TEST Riya', 'Parent Classes')], kids)
    check('an unlinked parent has no children', body(await p3.get('/api/institutes/parents/children'))['items'] == [])
    r = await p1.get(f'{pr}/children/{s1_id}')
    v = body(r)
    check('mother opens Riya: today, attendance, results, notices', r.status_code == 200 and v['child']['name'] == 'TEST Riya' and {'today', 'attendance', 'results', 'notices'} <= set(v), r.text[:300])
    res = v['results']
    check("Riya's DPP result with her own rank only", len(res) == 1 and res[0]['score']['score'] == 4 and res[0]['rank'] == {'rank': 1, 'of': 2}, res)
    check('no other student shows anywhere', 'TEST Other Kid' not in r.text and s2_id not in r.text)
    check("notices: Morning's only (not teachers', not Evening's)", [n['title'] for n in v['notices']] == ['Morning test on Friday'], [n['title'] for n in v['notices']])
    check("reading as a parent does not mark the child's notices read", body(await s1.get(f'/api/institutes/{iid}/today'))['notices']['unread'] == unread_before)
    check('the father sees the same child', (await p2.get(f'{pr}/children/{s1_id}')).status_code == 200)
    check('a parent cannot open another child (404)', (await p1.get(f'{pr}/children/{s2_id}')).status_code == 404)
    check('an unlinked account cannot open the child (404)', (await p3.get(f'{pr}/children/{s1_id}')).status_code == 404)
    check('a parent is not a member: institute closed to him (404)', (await p1.get(f'/api/institutes/{iid}')).status_code == 404
          and (await p1.get(f'/api/institutes/{iid}/work')).status_code == 404)
    check("a parent cannot read the people list or the child's parents page (404)", (await p1.get(f'{pe}?kind=students')).status_code == 404
          and (await p1.get(f'{pr}/students/{s1_id}')).status_code == 404)
    m = body(await s1.get(f'{pr}/mine'))
    check('Riya sees both parents linked', sorted(p['name'] for p in m['parents']) == ['TEST Father', 'TEST Mother'], m)
    check("Riya's Today lists her parents", sorted(body(await s1.get(f'/api/institutes/{iid}/today')).get('parents') or []) == ['TEST Father', 'TEST Mother'])
    check('another student has no parents', body(await s2.get(f'{pr}/mine'))['parents'] == [])
    # ---- removing
    links_ = body(await a.get(f'{pr}/students/{s1_id}'))['parents']
    father = next(p for p in links_ if p['name'] == 'TEST Father')
    check('a teacher cannot remove a parent (403)', (await t.post(f"{pr}/links/{father['id']}/remove")).status_code == 403)
    check('another parent cannot remove a link that is not his (404)', (await p3.post(f"{pr}/links/{father['id']}/remove")).status_code == 404)
    r = await a.post(f"{pr}/links/{father['id']}/remove")
    check('owner removes the father: he loses access at once (404)', r.status_code == 200 and (await p2.get(f'{pr}/children/{s1_id}')).status_code == 404)
    check('the link is kept as removed, not deleted', await PR.links.count_documents({'id': father['id'], 'status': 'removed'}) == 1)
    check('now one place is free: a new code can be made', (await a.post(f'{pr}/students/{s1_id}/code')).status_code == 200)
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'TEST pause'})
    check('institute paused by JeeLive: parent told so (423)', (await p1.get(f'{pr}/children/{s1_id}')).status_code == 423)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    await part(own, False)
    check('switch Off: the parent page closes (404)', (await p1.get(f'{pr}/children/{s1_id}')).status_code == 404)
    await part(own, True)
    r = await a.post(f'{pe}/members/{s1_id}/remove')
    check('Riya leaves the institute: her parent loses the page and the list', r.status_code == 200 and (await p1.get(f'{pr}/children/{s1_id}')).status_code == 404
          and body(await p1.get('/api/institutes/parents/children'))['items'] == [], r.text[:200])
    r = await s2.get(f'/api/institutes/{iid}/today')
    check("other students' Today has no parents line", 'parents' not in body(r) or body(r)['parents'] == [])
    mother = await PR.links.find_one({'parent_id': p1_id, 'status': 'active'})
    r = await p1.post(f"{pr}/links/{mother['id']}/remove")
    check('the mother can remove her own link', r.status_code == 200 and await PR.links.count_documents({'parent_id': p1_id, 'status': 'active'}) == 0, r.text[:200])
    check('audit keeps the parent events', await S.logbook.count_documents({'institute_id': iid, 'what': {'$regex': '^Parent'}}) >= 4)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
