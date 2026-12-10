"""TEST-ONLY (T1 adversarial): lecture courses edge cases (move groups, edit after move, cross-institute, concurrency, throttle-free progress).
Run: cd /app/backend && bash /root/p2/solo.sh timeout 285 python -u tests/institute_ph3_courses_adv_t1.py  (disposable tejas_isolated_* DB; no outside call)."""
import asyncio, sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_courses as C, inst_online as OL, inst_setup as T, inst_store as S  # noqa: E402


async def fake_oembed(kind, url):
    return 200, {'title': '<b>Hi</b>', 'author_name': 'x'}


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


async def main():
    assert not H.leftover_real_handles()
    await institute.indexes()
    C.fetch_oembed = fake_oembed
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    b, _, _ = await user()
    (t, t_id, t_ph), (t3, t3_id, t3_ph), (s1, s1_id, _), (s2, s2_id, _), (sb, sb_id, _) = [await user() for _ in range(5)]
    iid = body(await a.post('/api/institutes', json={'name': 'Adv Academy', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    iid2 = body(await b.post('/api/institutes', json={'name': 'Other Academy', 'city': 'Delhi', 'exams': ['JEE Main']}))['id']
    su, pe, ol = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'online'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Empty', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    for c, ph in ((t, t_ph), (t3, t3_ph)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id, t3_id]})
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': chem['id'], 'teacher_ids': [t_id]})
    for c in (s1, s2):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    # second institute student
    c2 = body(await b.post(f'/api/institutes/{iid2}/setup/courses', json={'name': 'X'}))['item']
    b2 = body(await b.post(f'/api/institutes/{iid2}/setup/batches', json={'name': 'B', 'course_id': c2['id']}))['item']
    await sb.post('/api/institutes/join', json={'code': b2['code']})
    await part(own, 'video', True)
    lb = ol + '/lectures'

    async def add(c, title, n, chap, sub=None, bids=None):
        r = await c.post(lb, json={'title': title, 'url': f'https://vimeo.com/3333333{n:02d}', 'batch_ids': bids or [mb['id']], 'chapter': chap,
                                   **({'subject_id': sub} if sub else {})})
        assert r.status_code == 200, r.text
        lid = body(r)['item']['id']
        await OL.lectures.update_one({'id': lid}, {'$set': {'created_at': 1_700_000_000 + n * 100}})
        return lid
    q = lambda sub, chap: f"{ol}/course/chapter?subject={sub}&chapter={quote(chap)}"  # noqa: E731
    mv = lambda c, lid, way: c.post(f'{lb}/{lid}/move', json={'dir': way})  # noqa: E731
    ids = lambda r: [i['id'] for i in body(r)['items']]  # noqa: E731

    # 1. a teacher who teaches the batch but did not add the lecture cannot move it
    a1 = await add(t, 'A1', 1, 'Alpha', phy['id'])
    a2 = await add(t, 'A2', 2, 'Alpha', phy['id'])
    a3 = await add(t, 'A3', 3, 'Alpha', phy['id'])
    r = await mv(t3, a2, 'up')
    check('co-teacher (not the adder) cannot move (403)', r.status_code == 403, r.status_code)
    # 2. moving then editing the chapter: the moved lecture's old pos follows it into the new chapter
    b1 = await add(t, 'B1', 4, 'Beta', phy['id'])
    b2_ = await add(t, 'B2', 5, 'Beta', phy['id'])
    r = await mv(t, a3, 'up')
    check('A3 up -> A1, A3, A2', ids(await s1.get(q(phy['id'], 'Alpha'))) == [a1, a3, a2])
    r = await t.patch(f'{lb}/{a2}', json={'chapter': 'Beta'})
    check('edit A2 chapter to Beta: 200', r.status_code == 200, r.text[:200])
    got = ids(await s1.get(q(phy['id'], 'Beta')))
    check('EDGE: A2 moved into Beta lands at the end of Beta (B1, B2, A2)', got == [b1, b2_, a2], got)
    # 3. 'Other lectures' that mixes a removed subject and no subject: move works over what the chapter view shows
    o1 = await add(t, 'O1', 6, '', chem['id'])
    o2 = await add(a, 'O2', 7, '')
    await T.subjects.update_one({'id': chem['id']}, {'$set': {'status': 'removed'}})
    got = ids(await a.get(q('none', '')))
    check('none/Other lectures shows O1 (removed subject) and O2 (no subject)', got == [o1, o2], got)
    r = await mv(a, o2, 'up')
    got = ids(await a.get(q('none', '')))
    check('EDGE: owner moves O2 up inside mixed "Other lectures" -> O2, O1', r.status_code == 200 and got == [o2, o1], (r.status_code, r.text[:150], got))
    await T.subjects.update_one({'id': chem['id']}, {'$set': {'status': 'active'}})
    # 4. cross-institute: another institute's student / owner
    pg = lambda lid: f'{lb}/{lid}/progress'  # noqa: E731
    r = await sb.post(pg(a1), json={'at': 10, 'length': 60})
    check('another institute\'s student: progress refused (403/404)', r.status_code in (403, 404), r.status_code)
    r = await sb.get(ol + '/course')
    check('another institute\'s student: course refused (403/404)', r.status_code in (403, 404), r.status_code)
    r = await b.get(f"{ol}/video-info?url={quote('https://youtu.be/dQw4w9WgXcQ', safe='')}")
    check('another institute\'s owner: video-info refused (403/404)', r.status_code in (403, 404), r.status_code)
    r = await b.post(f'{lb}/{a1}/move', json={'dir': 'down'})
    check('another institute\'s owner: move refused (403/404)', r.status_code in (403, 404), r.status_code)
    r = await sb.get(f'/api/institutes/{iid2}/online/lectures/{a1}/progress')
    check('lecture id under the wrong institute path is not found (404/405)', r.status_code in (404, 405))
    r = await sb.post(f'/api/institutes/{iid2}/online/lectures/{a1}/progress', json={'at': 1, 'length': 10})
    check('own institute path + foreign lecture id: 404 (or 404 because video Off there)', r.status_code == 404, r.status_code)
    # 5. progress validation & concurrency
    check('float seconds (player currentTime) are refused 422 -> client must round', (await s1.post(pg(a1), json={'at': 12.5, 'length': 600})).status_code == 422)
    check('negative at refused (422)', (await s1.post(pg(a1), json={'at': -1, 'length': 600})).status_code == 422)
    check('string body refused (422)', (await s1.post(pg(a1), json={'at': 'x', 'length': 600})).status_code == 422)
    rs = await asyncio.gather(*[s2.post(pg(a3), json={'at': 40 + i, 'length': 600}) for i in range(12)])
    check('12 parallel first pings: all 200', all(r.status_code == 200 for r in rs), [r.status_code for r in rs])
    check('...and exactly one view row', await OL.views.count_documents({'lecture_id': a3, 'user_id': s2_id}) == 1)
    # 6. unmark watched then 'continue'
    await s1.post(pg(a1), json={'at': 590, 'length': 600})
    r = await s1.post(f'{lb}/{a1}/watched', json={'watched': False})
    check('unmark watched: 200', r.status_code == 200, r.text[:150])
    v = body(await s1.get(f"{ol}/course?subject={phy['id']}"))
    check('after un-marking, the lecture is back in Continue watching', a1 in [x['id'] for x in v['continue']], v['continue'])
    # 7. continue is capped at 4 and ordered newest first
    extra = [await add(t, f'C{i}', 20 + i, 'Gamma', phy['id']) for i in range(6)]
    for lid in extra:
        await s2.post(pg(lid), json={'at': 100, 'length': 1000})
        await asyncio.sleep(0.01)
    v = body(await s2.get(ol + '/course'))
    check('continue capped at 4', len(v['continue']) == 4, len(v['continue']))
    # 8. staff watched_pct for a lecture of a batch with no students -> None, no crash
    e1 = await add(a, 'E1', 40, 'Delta', phy['id'], [eb['id']])
    v = body(await a.get(f"{ol}/course?subject={phy['id']}"))
    d = {c['key']: c for c in v['chapters']}
    check('empty batch chapter: watched_pct None', d['delta']['watched_pct'] is None, d.get('delta'))
    # 9. chapter query parameter boundaries
    check('81-char chapter param refused (422)', (await s1.get(q(phy['id'], 'x' * 81))).status_code == 422)
    check('subject missing refused (422)', (await s1.get(ol + '/course/chapter?chapter=Alpha')).status_code == 422)
    check('unknown subject id -> 404', (await s1.get(q('00000000-0000-0000-0000-000000000000', 'Alpha'))).status_code == 404)
    check('course with subject=none (no-subject lecture exists) picks none', body(await s1.get(ol + '/course?subject=none'))['subject'] == 'none')
    # 10. video-info: variants, title sanitised as text
    for u_ in ('https://m.youtube.com/watch?v=dQw4w9WgXcQ', 'https://www.youtube.com/shorts/dQw4w9WgXcQ', 'https://youtube.com/embed/dQw4w9WgXcQ'):
        r = await t.get(f"{ol}/video-info?url={quote(u_, safe='')}")
        check(f'video-info accepts {u_}', r.status_code == 200 and body(r)['label'] == 'YouTube', (r.status_code, r.text[:120]))
    r = await t.get(f"{ol}/video-info?url={quote('http://youtu.be/dQw4w9WgXcQ', safe='')}")
    check('video-info http:// youtu.be (200 normalised or 422)', r.status_code in (200, 422), r.status_code)
    r = await t.get(f"{ol}/video-info?url={quote('https://youtube.com.evil.com/watch?v=dQw4w9WgXcQ', safe='')}")
    check('look-alike host refused (422)', r.status_code == 422, r.status_code)
    # 11. move log + student in removed enrolment
    check('move logs exist', await S.logbook.count_documents({'institute_id': iid, 'what': 'lecture moved'}) >= 1)
    await P_enrol_off(iid, s1_id)
    check('a student who left the batch: progress 404', (await s1.post(pg(a1), json={'at': 1, 'length': 10})).status_code in (403, 404))


async def P_enrol_off(iid, sid):
    from tejas.institute import inst_people as PE
    await PE.enrol.update_many({'institute_id': iid, 'user_id': sid}, {'$set': {'status': 'left'}})
    try:
        from tejas.institute import inst_work as W
        if hasattr(W, '_cache'):
            W._cache.clear()
    except Exception:  # noqa: BLE001
        pass


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


asyncio.run(run())
