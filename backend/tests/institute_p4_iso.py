"""TEST-ONLY: Run Your Institute pocket 4 (timetable) in a disposable DB.
Run: cd /app/backend && python tests/institute_p4_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_timetable as TT  # noqa: E402


def ds(d):
    return d.isoformat()


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, _ = await user(); t, t_id, t_ph = await user(); t2, t2_id, t2_ph = await user(); s, s_id, _ = await user(); x, _, _ = await user()
    iid = body(await a.post('/api/institutes', json={'name': 'Time Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, tt = f'/api/institutes/{iid}/setup', f'/api/institutes/{iid}/people', f'/api/institutes/{iid}/timetable'
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    b1 = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    b2 = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    r1 = body(await a.post(su + '/rooms', json={'name': 'Room 1'}))['item']
    r2 = body(await a.post(su + '/rooms', json={'name': 'Room 2'}))['item']
    r3 = body(await a.post(su + '/rooms', json={'name': 'Old Room'}))['item']
    await a.patch(f'{su}/rooms/{r3["id"]}', json={'archived': True})
    for ph in (t_ph, t2_ph):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'})
    await t.get('/api/institutes/mine'); await t2.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': b2['id'], 'subject_id': chem['id'], 'teacher_ids': [t2_id]})
    check('student joins Morning', (await s.post('/api/institutes/join', json={'code': b1['code']})).status_code == 200)
    today = TT.ist_now().date()
    mon = today + timedelta(days=7 - today.weekday())  # next Monday, always ahead
    wed = mon + timedelta(days=2)
    base = {'batch_id': b1['id'], 'subject_id': phy['id'], 'teacher_id': t_id, 'room_id': r1['id'], 'start': '09:00', 'end': '10:30'}
    weekly = {**base, 'weekdays': [0, 2], 'from_date': ds(mon), 'until': ds(mon + timedelta(days=27))}
    # ---- add, with a dry run first
    r = body(await a.post(tt + '/series', json={**weekly, 'dry_run': True}))
    check('dry run: 8 classes, no clash, nothing saved', r['saved'] is False and r['classes'] == 8 and await TT.classes.count_documents({}) == 0, r)
    r = await a.post(tt + '/series', json=weekly)
    check('weekly Mon+Wed for 4 weeks: 8 classes', r.status_code == 200 and body(r)['classes'] == 8, r.text)
    check('two series (one per weekday)', await TT.series.count_documents({'institute_id': iid}) == 2)
    # ---- clashes come back with the fix, nothing saved
    n0 = await TT.classes.count_documents({})
    r = await a.post(tt + '/series', json={'batch_id': b2['id'], 'subject_id': chem['id'], 'teacher_id': t_id, 'room_id': r2['id'], 'start': '10:00',
                                           'end': '11:00', 'weekdays': [0], 'from_date': ds(mon), 'until': ds(mon + timedelta(days=27))})
    e = r.json()['error'] if r.status_code == 409 else {}
    check('teacher clash: 409, 4 Mondays', r.status_code == 409 and e.get('code') == 'timetable_clash' and e['clash_count'] == 4
          and e['clashes'][0]['what'] == ['teacher'], r.text[:400])
    check('fix: free teacher who teaches Chemistry comes first, busy teacher not offered',
          e and e['fixes']['teachers'][0]['id'] == t2_id and e['fixes']['teachers'][0]['teaches_subject'] and t_id not in [x['id'] for x in e['fixes']['teachers']], e.get('fixes'))
    check('fix: free rooms exclude the busy room and archived rooms', e and {x['name'] for x in e['fixes']['rooms']} == {'Room 2'}, e.get('fixes'))
    check('nothing saved after a clash', await TT.classes.count_documents({}) == n0)
    r = await a.post(tt + '/once', json={'batch_id': b2['id'], 'subject_id': chem['id'], 'teacher_id': t2_id, 'room_id': r1['id'], 'start': '09:30', 'end': '10:00', 'date': ds(mon)})
    check('room clash', r.status_code == 409 and r.json()['error']['clashes'][0]['what'] == ['room'], r.text[:300])
    r = await a.post(tt + '/once', json={'batch_id': b1['id'], 'subject_id': chem['id'], 'teacher_id': t2_id, 'room_id': r2['id'], 'start': '10:00', 'end': '11:00', 'date': ds(wed)})
    check('batch clash', r.status_code == 409 and r.json()['error']['clashes'][0]['what'] == ['batch'], r.text[:300])
    r = await a.post(tt + '/once', json={**base, 'start': '09:00', 'end': '10:30', 'date': ds(mon)})
    check('the very same class twice: all three clash', r.status_code == 409 and r.json()['error']['clashes'][0]['what'] == ['teacher', 'batch', 'room'], r.text[:300])
    r = await a.post(tt + '/series', json={'batch_id': b2['id'], 'subject_id': chem['id'], 'teacher_id': t_id, 'room_id': r1['id'], 'start': '10:30',
                                           'end': '11:30', 'weekdays': [0], 'from_date': ds(mon), 'until': ds(mon + timedelta(days=27))})
    check('back-to-back (10:30 after a class ending 10:30) is fine', r.status_code == 200 and body(r)['classes'] == 4, r.text[:300])
    # ---- who sees what
    wk = body(await a.get(tt + '/week', params={'start': ds(mon)}))
    check('owner week: 3 classes (Mon x2, Wed x1) with names', len(wk['classes']) == 3 and wk['can_manage']
          and {(c['date'], c['start'], c['batch']['name'], c['subject']['name'], c['room']['name']) for c in wk['classes']}
          == {(ds(mon), '09:00', 'Morning', 'Physics', 'Room 1'), (ds(mon), '10:30', 'Evening', 'Chemistry', 'Room 1'), (ds(wed), '09:00', 'Morning', 'Physics', 'Room 1')}, wk)
    sw = body(await s.get(tt + '/week', params={'start': ds(mon), 'batch': b2['id']}))
    check('student sees only his batch (even asking for another)', sw['classes'] == [] and not sw['can_manage'], sw)
    sw = body(await s.get(tt + '/week', params={'start': ds(mon)}))
    check('student sees his 2 Morning classes', [c['batch']['name'] for c in sw['classes']] == ['Morning', 'Morning'], sw)
    tw = body(await t2.get(tt + '/week', params={'start': ds(mon), 'teacher': t_id}))
    check('teacher reads the week (filter by teacher)', len(tw['classes']) == 3 and not tw['can_manage'], tw)
    check('teacher cannot add (403)', (await t.post(tt + '/once', json={**base, 'date': ds(mon + timedelta(days=5))})).status_code == 403)
    check('student cannot add (403)', (await s.post(tt + '/once', json={**base, 'date': ds(mon + timedelta(days=5))})).status_code == 403)
    check('outsider: 404', (await x.get(tt + '/week', params={'start': ds(mon)})).status_code == 404)
    # ---- validation
    check('end before start 422', (await a.post(tt + '/once', json={**base, 'start': '11:00', 'end': '10:00', 'date': ds(mon)})).status_code == 422)
    check('first day in the past 422', (await a.post(tt + '/series', json={**weekly, 'from_date': ds(today - timedelta(days=1))})).status_code == 422)
    check('a student as teacher 422', (await a.post(tt + '/once', json={**base, 'teacher_id': s_id, 'date': ds(mon + timedelta(days=5))})).status_code == 422)
    check('archived room 404', (await a.post(tt + '/once', json={**base, 'room_id': r3['id'], 'date': ds(mon + timedelta(days=5))})).status_code == 404)
    check('more than 400 days 422', (await a.post(tt + '/series', json={**weekly, 'until': ds(mon + timedelta(days=420))})).status_code == 422)
    # ---- edit only this class
    m1 = next(c for c in wk['classes'] if c['date'] == ds(mon) and c['start'] == '09:00')
    r = await a.patch(f'{tt}/classes/{m1["id"]}', json={'scope': 'one', 'start': '14:00', 'end': '15:00'})
    check('move one class to 14:00', r.status_code == 200 and body(r)['classes'] == 1, r.text[:300])
    wk = body(await a.get(tt + '/week', params={'start': ds(mon)}))
    m1v = next(c for c in wk['classes'] if c['id'] == m1['id'])
    check('it shows changed; Wednesday untouched', m1v['start'] == '14:00' and m1v['edited']
          and next(c for c in wk['classes'] if c['date'] == ds(wed))['start'] == '09:00', wk)
    ev = next(c for c in wk['classes'] if c['batch']['name'] == 'Evening')
    r = await a.patch(f'{tt}/classes/{ev["id"]}', json={'scope': 'one', 'start': '14:30', 'end': '15:30'})
    check('editing into a clash is refused (teacher+room at 14:00-15:00)', r.status_code == 409 and r.json()['error']['clash_count'] == 1, r.text[:300])
    # ---- this and future
    w2 = await TT.classes.find_one({'institute_id': iid, 'date': ds(wed + timedelta(days=7)), 'status': 'scheduled'})
    r = await a.patch(f'{tt}/classes/{w2["id"]}', json={'scope': 'future', 'teacher_id': t2_id, 'dry_run': True})
    check('future dry run: 3 Wednesdays, nothing saved', r.status_code == 200 and body(r)['saved'] is False and body(r)['classes'] == 3
          and (await TT.classes.find_one({'id': w2['id']}))['status'] == 'scheduled', r.text[:300])
    r = await a.patch(f'{tt}/classes/{w2["id"]}', json={'scope': 'future', 'teacher_id': t2_id})
    check('this and future: 3 Wednesdays changed', r.status_code == 200 and body(r)['classes'] == 3, r.text[:300])
    wed_rows = await TT.classes.find({'institute_id': iid, 'batch_id': b1['id'], 'status': 'scheduled', 'start': 540,
                                      'date': {'$in': [ds(wed + timedelta(days=7 * k)) for k in range(4)]}}).sort('date', 1).to_list(10)
    check('first Wednesday keeps the old teacher, later ones the new', [w['teacher_id'] for w in wed_rows] == [t_id, t2_id, t2_id, t2_id], [w['teacher_id'] for w in wed_rows])
    old = await TT.series.find_one({'id': w2['series_id']})
    check('old series now ends the day before; replaced classes kept as removed (history)',
          old['until'] == ds(wed + timedelta(days=6)) and await TT.classes.count_documents({'id': w2['id'], 'status': 'removed'}) == 1, old)
    # ---- cancel, restore, and a later series change keeps a cancelled day cancelled
    w3 = wed_rows[2]
    r = await a.post(f'{tt}/classes/{w3["id"]}/cancel', json={'reason': 'Teacher at a seminar'})
    check('cancel with a reason', r.status_code == 200, r.text[:200])
    sw = body(await s.get(tt + '/week', params={'start': ds(wed + timedelta(days=12))}))
    check('student sees it cancelled with the reason', [(c['state'], c['cancel_reason']) for c in sw['classes'] if c['id'] == w3['id']] == [('cancelled', 'Teacher at a seminar')], sw)
    check('cancel twice harmless', (await a.post(f'{tt}/classes/{w3["id"]}/cancel', json={'reason': 'again'})).status_code == 200
          and (await TT.classes.find_one({'id': w3['id']}))['cancel_reason'] == 'Teacher at a seminar')
    check('restore brings it back', (await a.post(f'{tt}/classes/{w3["id"]}/restore')).status_code == 200
          and (await TT.classes.find_one({'id': w3['id']}))['status'] == 'scheduled')
    await a.post(f'{tt}/classes/{w3["id"]}/cancel', json={'reason': 'Teacher at a seminar'})
    r = await a.patch(f'{tt}/classes/{wed_rows[1]["id"]}', json={'scope': 'series', 'room_id': r2['id']})
    check('whole series to Room 2: 2 classes (cancelled day skipped)', r.status_code == 200 and body(r)['classes'] == 2, r.text[:300])
    on_w3 = await TT.classes.find({'institute_id': iid, 'date': w3['date'], 'batch_id': b1['id'], 'status': {'$in': ['scheduled', 'cancelled']}}).to_list(5)
    check('cancelled day stays cancelled, no second class that day', [c['status'] for c in on_w3] == ['cancelled'], on_w3)
    # ---- holidays hide weekly classes, not one-off ones
    sun = mon + timedelta(days=6)
    r = await a.post(tt + '/once', json={**base, 'date': ds(wed), 'start': '16:00', 'end': '17:00'})
    check('extra class on Wednesday', r.status_code == 200, r.text[:200])
    extra = body(r)['id']
    hol = body(await a.post(su + '/holidays', json={'name': 'Festival', 'start': ds(wed)}))['holiday']
    wk = body(await a.get(tt + '/week', params={'start': ds(mon)}))
    states = {(c['start'], c['state']) for c in wk['classes'] if c['date'] == ds(wed)}
    check('holiday: weekly class shows holiday, the extra class stays', states == {('09:00', 'holiday'), ('16:00', 'scheduled')} and wk['holidays'][0]['name'] == 'Festival', states)
    r = await a.post(tt + '/once', json={**base, 'date': ds(wed), 'start': '09:00', 'end': '10:00'})
    check('a hidden (holiday) class does not block an extra class at that time', r.status_code == 200, r.text[:300])
    await a.delete(f'{su}/holidays/{hol["id"]}')
    wk = body(await a.get(tt + '/week', params={'start': ds(mon)}))
    check('holiday removed: the weekly class is back', ('09:00', 'scheduled') in {(c['start'], c['state']) for c in wk['classes'] if c['date'] == ds(wed)})
    r = await a.post(tt + '/once', json={**base, 'date': ds(sun), 'start': '08:00', 'end': '09:00'})
    check('Sunday extra class', r.status_code == 200)
    check('clash with an extra class', (await a.post(tt + '/once', json={**base, 'batch_id': b2['id'], 'date': ds(sun), 'start': '08:30', 'end': '09:30'})).status_code == 409)
    # ---- a class that has begun never changes
    past = TT._class(iid, {**base, 'start': 540, 'end': 600}, ds(today - timedelta(days=1)), a_id)
    await TT.classes.insert_one(dict(past))
    check('edit a past class 409', (await a.patch(f'{tt}/classes/{past["id"]}', json={'scope': 'one', 'start': '11:00', 'end': '12:00'})).status_code == 409)
    check('cancel a past class 409', (await a.post(f'{tt}/classes/{past["id"]}/cancel', json={'reason': 'late'})).status_code == 409)
    # ---- end a weekly class
    ev_sid = (await TT.classes.find_one({'id': ev['id']}))['series_id']
    r = await a.post(f'{tt}/series/{ev_sid}/end')
    check('end Evening weekly: its 4 classes taken off', r.status_code == 200 and '4 classes' in body(r)['message'], r.text[:200])
    wk = body(await a.get(tt + '/week', params={'start': ds(mon)}))
    check('week no longer shows Evening', 'Evening' not in {c['batch']['name'] for c in wk['classes']})
    check('end twice 404', (await a.post(f'{tt}/series/{ev_sid}/end')).status_code == 404)
    # ---- two saves at once can never both pass
    same = {'batch_id': b2['id'], 'subject_id': chem['id'], 'teacher_id': t2_id, 'room_id': r2['id'], 'start': '18:00', 'end': '19:00', 'date': ds(mon + timedelta(days=3))}
    rs = await asyncio.gather(*[a.post(tt + '/once', json=same) for _ in range(4)])
    check('four identical saves at once: exactly one saved', sorted(r.status_code for r in rs) == [200, 409, 409, 409], [r.status_code for r in rs])
    check('lock is free afterwards', (await a.post(tt + '/once', json={**same, 'start': '19:00', 'end': '20:00'})).status_code == 200)
    check('change history written', await TT.changes.count_documents({'institute_id': iid}) >= 8)
    check('nothing outside this institute', await TT.classes.count_documents({'institute_id': {'$ne': iid}}) == 0)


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
