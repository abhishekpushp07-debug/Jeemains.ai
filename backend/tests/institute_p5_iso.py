"""TEST-ONLY: Run Your Institute pocket 5 (leave, substitute, swap, reschedule, uncovered) and notices, in a disposable DB.
Run: cd /app/backend && python tests/institute_p5_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_cover as CV, inst_timetable as TT  # noqa: E402


def ds(d):
    return d.isoformat()


async def find(iid, **q):
    return await TT.classes.find_one({'institute_id': iid, 'status': 'scheduled', **q})


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, _ = await user()
    tea = [await user() for _ in range(4)]
    (t, t_id, _), (t2, t2_id, _), (t3, t3_id, _), (t4, t4_id, _) = tea
    s, s_id, _ = await user(); s2, _, _ = await user(); x, _, _ = await user()
    iid = body(await a.post('/api/institutes', json={'name': 'Cover Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, tt, cv, no = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'timetable', 'cover', 'notices'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    r1, r2, r3 = [body(await a.post(su + '/rooms', json={'name': n}))['item'] for n in ('Room 1', 'Room 2', 'Room 3')]
    for c, _, ph in tea:
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await a.put(su + '/assignments', json={'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_ids': [t2_id, t4_id]})
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': chem['id'], 'teacher_ids': [t3_id]})
    await s.post('/api/institutes/join', json={'code': mb['code']}); await s2.post('/api/institutes/join', json={'code': eb['code']})
    today = TT.ist_now().date()
    mon = today + timedelta(days=7 - today.weekday())
    until = ds(mon + timedelta(days=27))

    async def weekly(batch, subject, teacher, room, days, start, end):
        r = await a.post(tt + '/series', json={'batch_id': batch, 'subject_id': subject, 'teacher_id': teacher, 'room_id': room, 'weekdays': days,
                                               'start': start, 'end': end, 'from_date': ds(mon), 'until': until})
        assert r.status_code == 200, r.text
    await weekly(mb['id'], phy['id'], t_id, r1['id'], [0, 1], '09:00', '10:00')
    await weekly(mb['id'], chem['id'], t3_id, r1['id'], [0], '11:00', '12:00')
    await weekly(eb['id'], phy['id'], t2_id, r2['id'], [1], '17:00', '18:00')
    r = await a.post(tt + '/once', json={'batch_id': eb['id'], 'subject_id': phy['id'], 'teacher_id': t2_id, 'room_id': r2['id'], 'date': ds(mon), 'start': '09:00', 'end': '10:00'})
    check('timetable ready', r.status_code == 200, r.text[:200])
    # ---- leave
    r = await t.post(cv + '/leaves', json={'from_date': ds(mon), 'to_date': ds(mon + timedelta(days=1)), 'reason': 'Family function'})
    check('teacher marks own leave Mon-Tue: 2 classes listed at once', r.status_code == 200 and len(body(r)['affected']) == 2
          and '2 classes need cover' in body(r)['message'] and all(c['uncovered'] for c in body(r)['affected']), r.text[:300])
    check('teacher cannot mark leave for another (403)', (await t.post(cv + '/leaves', json={'teacher_id': t2_id, 'from_date': ds(mon)})).status_code == 403)
    check('student cannot mark leave (403)', (await s.post(cv + '/leaves', json={'from_date': ds(mon)})).status_code == 403)
    check('leave in the past 422', (await t.post(cv + '/leaves', json={'from_date': ds(today - timedelta(days=1))})).status_code == 422)
    check('leave over 60 days 422', (await a.post(cv + '/leaves', json={'teacher_id': t_id, 'from_date': ds(mon), 'to_date': ds(mon + timedelta(days=61))})).status_code == 422)
    chem1 = await find(iid, subject_id=chem['id'], date=ds(mon))
    check('one-class leave on a class not his: 404', (await t.post(cv + '/leaves', json={'class_id': chem1['id']})).status_code == 404)
    an = body(await a.get(no))['items']
    check('owner told: "... on leave: 2 classes need cover"', any('on leave: 2 classes need cover' in n['title'] for n in an), [n['title'] for n in an])
    check('students are not told about the leave itself', not any('on leave' in n['title'] for n in body(await s.get(no))['items']))
    unc = body(await a.get(cv + '/uncovered'))['items']
    check('uncovered list: 2 classes', len(unc) == 2 and all(c['uncovered'] for c in unc), unc)
    check('teacher cannot read the uncovered list (403)', (await t.get(cv + '/uncovered')).status_code == 403)
    check('outsider 404', (await x.get(cv + '/uncovered')).status_code == 404)
    lv = body(await t.get(cv + '/leaves'))
    check('teacher sees his own leave with 2 open', [(i['teacher']['id'], i['uncovered']) for i in lv['items']] == [(t_id, 2)], lv)
    check('another teacher does not see it', body(await t2.get(cv + '/leaves'))['items'] == [])
    # ---- substitute
    mon9 = await find(iid, batch_id=mb['id'], date=ds(mon), start=540)
    subs = body(await a.get(f'{cv}/classes/{mon9["id"]}/substitutes'))['items']
    ids = [i['id'] for i in subs]
    check('substitutes: free same-subject teacher first; busy, absent and current left out',
          ids[0] == t4_id and subs[0]['teaches_subject'] and t2_id not in ids and t_id not in ids and t3_id in ids, subs)
    r = await a.post(f'{cv}/classes/{mon9["id"]}/substitute', json={'teacher_id': t2_id})
    check('busy teacher as substitute: clash 409', r.status_code == 409 and r.json()['error']['code'] == 'timetable_clash', r.text[:200])
    check('absent teacher as substitute: 409', (await a.post(f'{cv}/classes/{mon9["id"]}/substitute', json={'teacher_id': t_id})).status_code == 409)
    check('a student as substitute: 422', (await a.post(f'{cv}/classes/{mon9["id"]}/substitute', json={'teacher_id': s_id})).status_code == 422)
    r = await a.post(f'{cv}/classes/{mon9["id"]}/substitute', json={'teacher_id': t4_id})
    check('substitute saved', r.status_code == 200, r.text[:200])
    d = await TT.classes.find_one({'id': mon9['id']})
    check('class now with the substitute, for the absent teacher, covered', d['teacher_id'] == t4_id and d['substitute_for'] == t_id and not d.get('uncovered'), d)
    check('uncovered list: 1 left', len(body(await a.get(cv + '/uncovered'))['items']) == 1)
    sn = body(await s.get(no))['items']
    check('Morning student told: "... takes it", Evening student not', any('takes it' in n['title'] and 'Morning' in n['title'] for n in sn)
          and not any('takes it' in n['title'] for n in body(await s2.get(no))['items']), [n['title'] for n in sn])
    check('substitute teacher told too', any('takes it' in n['title'] for n in body(await t4.get(no))['items']))
    wk = body(await s.get(tt + '/week', params={'start': ds(mon)}))
    v = next(c for c in wk['classes'] if c['id'] == mon9['id'])
    check('student week: marked substitute, instead of the absent teacher', v['substitute'] and v['instead_of'] and v['teacher']['id'] == t4_id, v)
    # ---- reschedule with the free-slot finder
    tue9 = await find(iid, batch_id=mb['id'], date=ds(mon + timedelta(days=1)), start=540)
    sl = body(await a.get(f'{cv}/classes/{tue9["id"]}/slots', params={'start': ds(mon)}))
    days = {i['date'] for i in sl['items']}
    check('free slots skip the teacher\'s leave days', sl['items'] and ds(mon) not in days and ds(mon + timedelta(days=1)) not in days, sorted(days)[:3])
    check('free slots keep its room when free', all(i['room'] and i['room']['id'] == r1['id'] for i in sl['items'][:5]), sl['items'][:3])
    wed = ds(mon + timedelta(days=2))
    check('reschedule onto a leave day 409', (await a.post(f'{cv}/classes/{tue9["id"]}/reschedule', json={'date': ds(mon), 'start': '14:00'})).status_code == 409)
    r = await a.post(f'{cv}/classes/{tue9["id"]}/reschedule', json={'date': wed, 'start': '09:00'})
    check('reschedule to Wednesday 9:00', r.status_code == 200, r.text[:200])
    d = await TT.classes.find_one({'id': tue9['id']})
    check('moved, back with its own teacher, original day kept', d['date'] == wed and d['teacher_id'] == t_id and not d.get('uncovered') and d['orig_date'] == ds(mon + timedelta(days=1)), d)
    r = await a.post(f'{cv}/classes/{tue9["id"]}/reschedule', json={'date': ds(mon + timedelta(days=7)), 'start': '09:30'})
    check('reschedule into a clash 409', r.status_code == 409 and r.json()['error']['code'] == 'timetable_clash', r.text[:200])
    check('uncovered list empty', body(await a.get(cv + '/uncovered'))['items'] == [])
    check('leave shows 0 open now', body(await t.get(cv + '/leaves'))['items'][0]['uncovered'] == 0)
    # ---- swap times with another class of the batch (one-class leave)
    chem2 = await find(iid, subject_id=chem['id'], date=ds(mon + timedelta(days=7)))
    r = await t3.post(cv + '/leaves', json={'class_id': chem2['id'], 'reason': 'Doctor'})
    check('one-class leave: 1 class', r.status_code == 200 and len(body(r)['affected']) == 1, r.text[:200])
    sw = body(await a.get(f'{cv}/classes/{chem2["id"]}/swaps'))
    tue2 = await find(iid, batch_id=mb['id'], date=ds(mon + timedelta(days=8)), start=540)
    check('time swap offers the Morning Physics of next Tuesday', tue2['id'] in [c['id'] for c in sw['time']], [(c['date'], c['subject']['name']) for c in sw['time']])
    r = await a.post(f'{cv}/classes/{chem2["id"]}/swap', json={'other_id': tue2['id'], 'kind': 'time'})
    check('time swap saved', r.status_code == 200, r.text[:200])
    c1, c2 = await TT.classes.find_one({'id': chem2['id']}), await TT.classes.find_one({'id': tue2['id']})
    check('Chemistry now Tuesday 9:00, Physics Monday 11:00, both with own teachers, cover done',
          (c1['date'], c1['start'], c1['teacher_id']) == (tue2['date'], 540, t3_id) and (c2['date'], c2['start'], c2['teacher_id']) == (chem2['date'], 660, t_id)
          and not c1.get('uncovered'), (c1, c2))
    ev2 = await find(iid, batch_id=eb['id'], date=ds(mon + timedelta(days=8)), start=1020)
    check('swap times with a class of another batch: 422', (await a.post(f'{cv}/classes/{chem2["id"]}/swap', json={'other_id': ev2['id'], 'kind': 'time'})).status_code == 422)
    # ---- swap teachers with a same-subject class
    mon3 = await find(iid, batch_id=mb['id'], date=ds(mon + timedelta(days=14)), start=540)
    await t.post(cv + '/leaves', json={'class_id': mon3['id']})
    sw = body(await a.get(f'{cv}/classes/{mon3["id"]}/swaps'))
    ev3 = await find(iid, batch_id=eb['id'], date=ds(mon + timedelta(days=15)), start=1020)
    check('teacher swap offers the Evening Physics of Tuesday', ev3['id'] in [c['id'] for c in sw['teacher']], [(c['date'], c['batch']['name']) for c in sw['teacher']])
    r = await a.post(f'{cv}/classes/{mon3["id"]}/swap', json={'other_id': ev3['id'], 'kind': 'teacher'})
    check('teacher swap saved', r.status_code == 200, r.text[:200])
    c1, c2 = await TT.classes.find_one({'id': mon3['id']}), await TT.classes.find_one({'id': ev3['id']})
    check('Morning class with the Evening teacher and back', (c1['teacher_id'], c1.get('substitute_for'), c2['teacher_id'], c2.get('substitute_for')) == (t2_id, t_id, t_id, t2_id), (c1, c2))
    # ---- withdraw
    r = body(await t.post(cv + '/leaves', json={'from_date': ds(mon + timedelta(days=21)), 'to_date': ds(mon + timedelta(days=22))}))
    check('third leave: 2 classes', len(r['affected']) == 2)
    check('another teacher cannot withdraw it (404)', (await t2.post(f'{cv}/leaves/{r["id"]}/withdraw')).status_code == 404)
    w = await t.post(f'{cv}/leaves/{r["id"]}/withdraw')
    check('withdrawn: 2 classes back with the teacher', w.status_code == 200 and '2 classes back' in body(w)['message'], w.text[:200])
    check('nothing uncovered after withdraw', body(await a.get(cv + '/uncovered'))['items'] == [])
    # ---- a series change leaves the classes handled one by one as they are
    mon_series = (await TT.classes.find_one({'id': mon9['id']}))['series_id']
    other = await find(iid, series_id=mon_series, date=ds(mon + timedelta(days=21)))
    r = await a.patch(f'{tt}/classes/{other["id"]}', json={'scope': 'series', 'room_id': r3['id']})
    check('series change: handled classes stay, said in the message', r.status_code == 200 and body(r)['kept'] >= 2 and 'stay as they are' in body(r)['message'], r.text[:300])
    d = await TT.classes.find_one({'id': mon9['id']})
    check('substituted class keeps its substitute and room', (d['teacher_id'], d['room_id'], d['status']) == (t4_id, r1['id'], 'scheduled'), d)
    check('teacher-swapped class keeps its teacher', (await TT.classes.find_one({'id': mon3['id']}))['teacher_id'] == t2_id)
    check('no second class on a handled day', await TT.classes.count_documents({'institute_id': iid, 'batch_id': mb['id'], 'date': ds(mon), 'start': 540, 'status': 'scheduled'}) == 1)
    # ---- notices by hand
    check('owner posts to everyone', (await a.post(no, json={'audience': 'all', 'title': 'Fees due Friday', 'body': 'Please pay at the desk.'})).status_code == 200)
    check('teacher posts to his own batch', (await t.post(no, json={'audience': 'batches', 'batch_ids': [mb['id']], 'title': 'Bring the formula sheet'})).status_code == 200)
    check('teacher to everyone 403', (await t.post(no, json={'audience': 'all', 'title': 'Hello all'})).status_code == 403)
    check('teacher to a batch he does not teach 403', (await t.post(no, json={'audience': 'batches', 'batch_ids': [eb['id']], 'title': 'Hello'})).status_code == 403)
    check('student cannot post 403', (await s.post(no, json={'audience': 'all', 'title': 'Hi'})).status_code == 403)
    check('batches audience needs a batch 422', (await a.post(no, json={'audience': 'batches', 'title': 'Hi'})).status_code == 422)
    sn = body(await s.get(no))
    titles = [n['title'] for n in sn['items']]
    check('Morning student sees both, marked new', 'Fees due Friday' in titles and 'Bring the formula sheet' in titles and all(n['new'] for n in sn['items'][:2]) and not sn['can_post'], titles)
    check('opened once: no longer new', not any(n['new'] for n in body(await s.get(no))['items']))
    check('Evening student does not see the Morning notice', 'Bring the formula sheet' not in [n['title'] for n in body(await s2.get(no))['items']])
    mine = next(n for n in body(await t.get(no))['items'] if n['title'] == 'Bring the formula sheet')
    check('author removes his notice', (await t.post(f'{no}/{mine["id"]}/remove')).status_code == 200
          and 'Bring the formula sheet' not in [n['title'] for n in body(await s.get(no))['items']])
    check('outsider reads no notices (404)', (await x.get(no)).status_code == 404)
    check('change log has substitute, swaps and reschedule', {c['what'] for c in await TT.changes.find({'institute_id': iid}).to_list(200)}
          >= {'leave marked', 'substitute', 'swap time', 'swap teacher', 'rescheduled', 'leave withdrawn'})
    check('nothing outside this institute', await CV.leaves.count_documents({'institute_id': {'$ne': iid}}) == 0)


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
