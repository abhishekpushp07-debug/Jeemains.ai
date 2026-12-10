"""TEST-ONLY 10 Dec 2026, plan Phase 1 pockets 5-6: a chapter's watch list with "Remind", and this week's unopened lectures on the parent's
page and the student's Today. Disposable DB (only this run's test DB is dropped at the end; MONGO_URL/DB_NAME untouched).
Run: cd /app/backend && python tests/institute_ph3_watch_iso.py"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import now  # noqa: E402
from tejas.institute import inst_notices as NO, inst_online as OL, inst_store as S, inst_watch as WL  # noqa: E402

YT = 'dQw4w9WgXcQ'


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


async def main():
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (mg, mg_id, mg_ph), (t, t_id, t_ph), (t2, t2_id, t2_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _) = [await user() for _ in range(6)]
    for c, n in ((s1, 'TEST Riya'), (s2, 'TEST Aman'), (s3, 'TEST Kabir'), (t, 'TEST Mehta Sir')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Watch Academy', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, ol = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'online'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for c, ph, role in ((mg, mg_ph, 'manager'), (t, t_ph, 'teacher'), (t2, t2_ph, 'teacher')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role})
        await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await a.put(su + '/assignments', json={'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_ids': [t2_id]})
    for c in (s1, s2):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    await s3.post('/api/institutes/join', json={'code': eb['code']})
    await part(own, 'video', True)
    add = [(t, 'Rotation, part 1', f'https://youtu.be/{YT}', [mb['id']], 'Rotational Motion'),
           (t, 'Rotation, part 2', 'https://vimeo.com/111111111', [mb['id']], 'rotational motion'),
           (t2, 'Evening rotation', 'https://vimeo.com/111111115', [eb['id']], 'Rotational Motion'),
           (t, 'Kinematics 1', 'https://vimeo.com/111111112', [mb['id']], 'Kinematics'),
           (t, 'Old optics', 'https://vimeo.com/111111113', [mb['id']], 'Optics')]
    L = []
    for c, title, url, bids, chap in add:
        r = await c.post(ol + '/lectures', json={'title': title, 'url': url, 'batch_ids': bids, 'chapter': chap, 'subject_id': phy['id']})
        assert r.status_code == 200, r.text
        L.append(body(r)['item']['id'])
    l1, l2, l3, l4, l5 = L
    await OL.lectures.update_one({'id': l5}, {'$set': {'created_at': now() - 10 * 86400}})
    await s1.post(f'{ol}/lectures/{l1}/watched', json={'watched': True})
    await s1.post(f'{ol}/lectures/{l2}/watched', json={'watched': True})
    await s2.post(f'{ol}/lectures/{l1}/progress', json={'at': 125, 'length': 600})
    W = f"{ol}/course/chapter/students?subject={phy['id']}&chapter=Rotational%20Motion"
    R = ol + '/course/chapter/remind'
    rm = {'subject': phy['id'], 'chapter': 'Rotational Motion'}

    # ---- the list
    v = body(await t.get(W))
    who = [(s['name'], s['watched'], s['total'], s['state']) for s in v['students']]
    check("teacher (Morning): only his batch's students, least watched first, with watched / total and the state",
          who == [('TEST Aman', 0, 2, 'partial'), ('TEST Riya', 2, 2, 'done')] and v['counts'] == {'students': 2, 'done': 1, 'partial': 1, 'not_started': 0}, v)
    check("where Aman paused: lecture and second", v['students'][0]['paused'] == {'lecture_id': l1, 'title': 'Rotation, part 1', 'at': 125, 'length': 600}
          and v['students'][0]['batches'] == ['Morning'] and v['can_remind'] == 1, v['students'][0])
    v = body(await mg.get(W))
    check('manager: the whole institute (Evening too), Kabir not started on his one lecture', [s['name'] for s in v['students']] == ['TEST Aman', 'TEST Kabir', 'TEST Riya']
          and next(s for s in v['students'] if s['name'] == 'TEST Kabir')[('state')] == 'not_started' and v['can_remind'] == 2, v['students'])
    v = body(await t2.get(W))
    check("the Evening teacher: only Kabir", [s['name'] for s in v['students']] == ['TEST Kabir'], v['students'])
    v = body(await mg.get(W + '&only=incomplete'))
    check('"Not finished": Riya (done) left out, the counts stay whole', [s['name'] for s in v['students']] == ['TEST Aman', 'TEST Kabir'] and v['counts']['students'] == 3)
    check('a student cannot read anyone\'s progress (403), not even his own chapter\'s list', (await s1.get(W)).status_code == 403
          and (await s1.post(R, json=rm)).status_code == 403)
    check('a chapter with no lectures for him: 404; a bad subject value: 422', (await t.get(f"{ol}/course/chapter/students?subject={phy['id']}&chapter=Nope")).status_code == 404
          and (await t.get(f'{ol}/course/chapter/students?subject=physics&chapter=x')).status_code == 422)
    check("the Evening teacher cannot see Morning's chapter (404)", (await t2.get(f"{ol}/course/chapter/students?subject={phy['id']}&chapter=Kinematics")).status_code == 404)

    # ---- Remind
    r = await t.post(R, json=rm)
    check('teacher reminds: only Aman (Riya is done, Kabir is not his)', r.status_code == 200 and body(r)['sent'] == 1, r.text[:300])
    n = await NO.notices.find_one({'institute_id': iid, 'kind': 'reminder'}, {'_id': 0})
    check('an in-app notice to Aman alone', n and n['user_ids'] == [s2_id] and 'Rotational Motion' in n['title'], n)
    mine = lambda c: c.get(f'/api/institutes/{iid}/notices')  # noqa: E731
    check("Aman sees it in Notices; Riya and Kabir do not", any(x['kind'] == 'reminder' for x in body(await mine(s2))['items'])
          and not any(x['kind'] == 'reminder' for x in body(await mine(s1))['items']) and not any(x['kind'] == 'reminder' for x in body(await mine(s3))['items']))
    r = await t.post(R, json=rm)
    check('the same teacher again today: 409, nothing sent', r.status_code == 409 and 'tomorrow' in r.text and await NO.notices.count_documents({'kind': 'reminder'}) == 1)
    v = body(await t.get(W))
    check('the list says so: nobody left to remind today, Aman marked reminded', v['can_remind'] == 0 and v['students'][0]['reminded_today'] is True)
    r = await mg.post(R, json=rm)
    check('manager the same day: only Kabir (Aman already reminded about this chapter today)', r.status_code == 200 and body(r)['sent'] == 1
          and (await NO.notices.find_one({'kind': 'reminder', 'by': mg_id}))['user_ids'] == [s3_id])
    check('manager again: 409', (await mg.post(R, json=rm)).status_code == 409)
    kin = {'subject': phy['id'], 'chapter': 'Kinematics'}
    got = await asyncio.gather(t.post(R, json=kin), mg.post(R, json=kin))
    check('two at the same moment: each student reminded once (one notice for both)', sorted(x.status_code for x in got) == [200, 409]
          and await NO.notices.count_documents({'kind': 'reminder', 'title': {'$regex': 'Kinematics'}}) == 1, [x.text[:120] for x in got])
    day = WL._day
    WL._day = lambda: '2999-01-01'
    r = await t.post(R, json=rm)
    WL._day = day
    check('the next day: he can remind Aman again', r.status_code == 200 and body(r)['sent'] == 1)
    await s2.post(f'{ol}/lectures/{l1}/watched', json={'watched': True})
    await s2.post(f'{ol}/lectures/{l2}/watched', json={'watched': True})
    r = await t.post(R, json=rm)
    check('everyone done: 409', r.status_code == 409 and 'watched all' in r.text, r.text[:200])

    # ---- the parent's page and the student's Today (pocket 6)
    ch = (await OL._child_hook(iid, s2_id))['lectures']['week']
    check("parent: this week's 3 Morning lectures (the 10-day-old one left out), 2 watched, Kinematics 1 not opened, by name",
          ch['given'] == 3 and ch['watched'] == 2 and ch['unopened'] == 1 and [x['title'] for x in ch['list']] == ['Kinematics 1']
          and ch['list'][0]['subject'] == 'Physics' and ch['list'][0]['chapter'] == 'Kinematics', ch)
    td = body(await s2.get(f'/api/institutes/{iid}/today'))['online']
    check("Aman's Today: 1 of this week's 3 not opened", td['new_lectures'] == 1 and td['week_lectures'] == 3, td)
    ch3 = (await OL._child_hook(iid, s3_id))['lectures']['week']
    check("Kabir's parent: only Evening's lecture, unopened", ch3['given'] == 1 and [x['title'] for x in ch3['list']] == ['Evening rotation'], ch3)
    check('the log keeps every reminder', await S.logbook.count_documents({'institute_id': iid, 'what': 'lecture reminder'}) == 4)
    await part(own, 'video', False)
    check('switched Off: list and remind refused (404)', (await mg.get(W)).status_code == 404 and (await mg.post(R, json=rm)).status_code == 404)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


asyncio.run(run())
