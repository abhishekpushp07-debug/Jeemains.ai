"""TEST-ONLY: Run Your Institute pocket 6 (attendance and Today screens) in a disposable DB.
Run: cd /app/backend && python tests/institute_p6_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_timetable as TT, inst_today as TD  # noqa: E402


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, _ = await user()
    (t, t_id, t_ph), (t2, t2_id, t2_ph) = [await user() for _ in range(2)]
    st = [await user() for _ in range(4)]
    x, _, _ = await user()
    iid = body(await a.post('/api/institutes', json={'name': 'Mark Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, at = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'attendance'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    for ph, c in ((t_ph, t), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    for i, (c, _, _) in enumerate(st):
        await c.post('/api/institutes/join', json={'code': (mb if i < 3 else eb)['code']})
    (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _), (s4, s4_id, _) = st
    today = TT.ist_now().date()

    async def put_class(days_ago, start, subject=phy, teacher=t_id, batch=mb, status='scheduled', series=None):
        c = TT._class(iid, {'batch_id': batch['id'], 'subject_id': subject['id'], 'teacher_id': teacher, 'room_id': None, 'start': start, 'end': start + 60},
                      (today - timedelta(days=days_ago)).isoformat(), a_id, series)
        c['status'] = status
        await TT.classes.insert_one(dict(c))
        return c
    c1 = await put_class(1, 600)
    c2 = await put_class(1, 720, subject=chem, teacher=t2_id)
    # ---- the sheet
    r = await t.get(f'{at}/classes/{c1["id"]}')
    sh = body(r)
    check('teacher opens his class: 3 students, nothing marked, can mark', r.status_code == 200 and len(sh['students']) == 3
          and all(s['mark'] is None for s in sh['students']) and sh['can_mark'] and not sh['saved'], r.text[:300])
    check('another teacher (not of this class or batch) 403', (await t2.get(f'{at}/classes/{c1["id"]}')).status_code == 403)
    check('a student cannot open the sheet (403)', (await s1.get(f'{at}/classes/{c1["id"]}')).status_code == 403)
    check('outsider 404', (await x.get(f'{at}/classes/{c1["id"]}')).status_code == 404)
    marks = {s1_id: 'present', s2_id: 'absent', s3_id: 'late'}
    r = await t.put(f'{at}/classes/{c1["id"]}', json={'marks': marks, 'topic': 'Kinematics'})
    check('teacher saves: 1 present, 1 absent, 1 late', r.status_code == 200 and body(r)['count'] == {'present': 1, 'absent': 1, 'late': 1, 'excused': 0}, r.text[:300])
    d = await TT.classes.find_one({'id': c1['id']})
    check('class shows marked with its topic', d.get('attendance_at') and d['topic'] == 'Kinematics')
    check('a student of another batch cannot be marked (422)', (await t.put(f'{at}/classes/{c1["id"]}', json={'marks': {s4_id: 'present'}})).status_code == 422)
    check('empty sheet 422', (await t.put(f'{at}/classes/{c1["id"]}', json={'marks': {}})).status_code == 422)
    check('bad mark 422', (await t.put(f'{at}/classes/{c1["id"]}', json={'marks': {s1_id: 'maybe'}})).status_code == 422)
    r = await t.put(f'{at}/classes/{c1["id"]}', json={'marks': {**marks, s2_id: 'excused'}, 'topic': 'Kinematics'})
    check('correction saved, still one record each', r.status_code == 200 and await TD.attendance.count_documents({'class_id': c1['id']}) == 3)
    sh = body(await t.get(f'{at}/classes/{c1["id"]}'))
    check('sheet shows the saved marks', {s['id']: s['mark'] for s in sh['students']} == {**marks, s2_id: 'excused'} and sh['saved'] and sh['topic'] == 'Kinematics', sh)
    # ---- percent
    check('s1 100%, s3 late counts as attended, s2 only excused: no percent', body(await s1.get(at + '/me'))['overall'] == 100
          and body(await s3.get(at + '/me'))['overall'] == 100 and body(await s2.get(at + '/me'))['overall'] is None)
    r = await a.put(f'{at}/classes/{c2["id"]}', json={'marks': {s1_id: 'absent', s2_id: 'present', s3_id: 'present'}})
    check('owner marks the Chemistry class', r.status_code == 200, r.text[:200])
    me = body(await s1.get(at + '/me'))
    check('s1: 50% overall, Physics 100, Chemistry 0', me['overall'] == 50 and {i['subject']: i['percent'] for i in me['items']} == {'Physics': 100, 'Chemistry': 0}, me)
    ba = body(await a.get(f'{at}/batches/{mb["id"]}'))
    row = next(i for i in ba['items'] if i['id'] == s1_id)
    check('batch view: s1 50% with subject split, 2 classes marked', row['percent'] == 50 and row['subjects'] == {'Physics': 100, 'Chemistry': 0} and ba['classes_marked'] == 2, ba)
    check('batch view: lowest first', ba['items'][0]['id'] == s1_id, [i['percent'] for i in ba['items']])
    check('assigned teacher reads the batch view', (await t.get(f'{at}/batches/{mb["id"]}')).status_code == 200)
    check('unassigned teacher cannot (403)', (await t2.get(f'{at}/batches/{mb["id"]}')).status_code == 403)
    check('student cannot (403)', (await s1.get(f'{at}/batches/{mb["id"]}')).status_code == 403)
    # ---- the marking window
    c3 = await put_class(3, 600)
    check('teacher, 3 days later: closed (409)', (await t.put(f'{at}/classes/{c3["id"]}', json={'marks': marks})).status_code == 409)
    check('manager corrects it (200)', (await a.put(f'{at}/classes/{c3["id"]}', json={'marks': marks})).status_code == 200)
    c4 = await put_class(40, 600)
    check('40 days back: closed even for the owner (409)', (await a.put(f'{at}/classes/{c4["id"]}', json={'marks': marks})).status_code == 409)
    c5 = await put_class(-1, 600)
    r = await t.put(f'{at}/classes/{c5["id"]}', json={'marks': marks})
    check('tomorrow: opens 15 minutes before (409)', r.status_code == 409 and '15 minutes' in r.text, r.text[:200])
    check('sheet says why it cannot be marked', body(await t.get(f'{at}/classes/{c5["id"]}'))['can_mark'] is False)
    c6 = await put_class(1, 900, status='cancelled')
    check('cancelled class: no attendance (409)', (await t.put(f'{at}/classes/{c6["id"]}', json={'marks': marks})).status_code == 409)
    c7 = await put_class(1, 1000, series='TEST-series')
    await a.post(su + '/holidays', json={'name': 'Festival', 'start': (today - timedelta(days=1)).isoformat()})
    check('holiday class: no attendance (409)', (await t.put(f'{at}/classes/{c7["id"]}', json={'marks': marks})).status_code == 409)
    # ---- a student who moves keeps his record
    await a.put(f'{pe}/members/{s3_id}/batches', json={'batch_ids': [eb['id']]})
    sh = body(await t.get(f'{at}/classes/{c1["id"]}'))
    s3row = next(s for s in sh['students'] if s['id'] == s3_id)
    check('moved student still in the old class sheet, marked late, not in batch now', s3row['mark'] == 'late' and not s3row['in_batch'], s3row)
    check('his percent stays', body(await s3.get(at + '/me'))['overall'] == 100)
    # ---- Today
    y = (today - timedelta(days=1)).isoformat()
    td = body(await s1.get(f'/api/institutes/{iid}/today', params={'day': y}))
    check('student Today: his classes of that day, marked, with his attendance', [c['subject']['name'] for c in td['classes'] if c['state'] == 'scheduled'][:2] == ['Physics', 'Chemistry']
          and td['attendance']['overall'] is not None and 'away' not in td, td)
    check('student Today: no classes of another batch', all(c['batch']['name'] == 'Morning' for c in td['classes']))
    tt = body(await t.get(f'/api/institutes/{iid}/today', params={'day': y}))
    check('teacher Today: only his classes, and a week ahead', all(c['teacher']['id'] == t_id for c in tt['classes']) and len(tt['week']) == 6 and 'setup' not in tt, tt)
    await TT.classes.update_one({'id': c1['id']}, {'$unset': {'attendance_at': ''}})
    tt = body(await t.get(f'/api/institutes/{iid}/today', params={'day': y}))
    check('teacher Today: unmarked class listed', c1['id'] in [c['id'] for c in tt['unmarked']], tt['unmarked'])
    await t2.post(f'/api/institutes/{iid}/cover/leaves', json={'from_date': today.isoformat()})
    ot = body(await a.get(f'/api/institutes/{iid}/today'))
    check('staff Today: teacher away today listed, setup counts', [w['id'] for w in ot['away']] == [t2_id] and ot['setup']['batches'] == 2
          and ot['setup']['students'] == 4 and 'uncovered' in ot, ot)
    taken, free = await put_class(-1, 600), await put_class(-1, 720)   # tomorrow; attendance saved early on the first
    await TD.attendance.insert_one({'class_id': taken['id'], 'user_id': s1_id, 'status': 'present', 'at': taken['date'], 'by': t_id, 'institute_id': iid,
                                    'batch_id': taken['batch_id'], 'subject_id': taken['subject_id'], 'date': taken['date']})
    r = await t.post(f'/api/institutes/{iid}/cover/leaves', json={'class_id': taken['id']})
    check('leave for a class with attendance saved: refused (409)', r.status_code == 409 and 'already saved' in r.text, r.text[:200])
    r = await t.post(f'/api/institutes/{iid}/cover/leaves', json={'from_date': (today + timedelta(days=1)).isoformat()})
    check('day leave: the class with attendance stays, only the other needs cover', r.status_code == 200
          and taken['id'] not in [c['id'] for c in body(r)['affected']] and free['id'] in [c['id'] for c in body(r)['affected']]
          and not (await TT.classes.find_one({'id': taken['id']})).get('uncovered'),
          ([(c['id'][:6], c['start']) for c in body(r)['affected']], taken['id'][:6], free['id'][:6]))

    await a.post(f'/api/institutes/{iid}/notices', json={'audience': 'all', 'title': 'Holiday on Friday'})
    check('student Today: 1 new notice', body(await s1.get(f'/api/institutes/{iid}/today'))['notices']['unread'] >= 1)
    await s1.get(f'/api/institutes/{iid}/notices')
    check('after opening notices: 0 new', body(await s1.get(f'/api/institutes/{iid}/today'))['notices']['unread'] == 0)
    check('outsider Today 404', (await x.get(f'/api/institutes/{iid}/today')).status_code == 404)
    check('nothing outside this institute', await TD.attendance.count_documents({'institute_id': {'$ne': iid}}) == 0)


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
