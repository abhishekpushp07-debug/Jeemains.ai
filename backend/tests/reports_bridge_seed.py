"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=reports_bridge_seed BRIDGE_PHONES=5) in the bridge's disposable DB:
reports, offline results, fees and parents On; accounts: owner, teacher (Physics, Morning), Riya and Aman (Morning), Riya's parent.
Attendance in the last week (Riya 4 present 1 absent, Aman 1 present 1 absent), one older absence for Riya, a published offline test."""
import uuid
from datetime import timedelta

from tejas.institute import inst_store as S, inst_timetable as TT, inst_today as TD


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.reports': True, 'parts.omr': True, 'parts.fees': True, 'parts.parents': True}}, upsert=True)


async def after(clients, phones, F, H):
    own, teach, kid, kid2, par = clients[:5]
    for c, n in ((kid, 'TEST Riya Sharma'), (kid2, 'TEST Aman Verma'), (teach, 'TEST Mehta Sir')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Report Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, of = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'offline'))
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    _data(await own.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))
    phy = _data(await own.post(su + '/subjects', json={'name': 'Physics'}))['item']
    _data(await own.post(pe + '/staff', json={'phone': phones[1], 'role': 'teacher'}))
    await teach.get('/api/institutes/mine')
    tid = (await S.members.find_one({'institute_id': iid, 'role': 'teacher', 'status': 'active'}))['user_id']
    _data(await own.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [tid]}))
    for c in (kid, kid2):
        _data(await c.post('/api/institutes/join', json={'code': mb['code']}))
    ids = {m['user_id']: m for m in await S.members.find({'institute_id': iid, 'role': 'student', 'status': 'active'}).to_list(5)}
    names = await S.names(list(ids), iid)
    sid = next(k for k, v in names.items() if v == 'TEST Riya Sharma')
    sid2 = next(k for k in ids if k != sid)
    for u, st, n, on in ((sid, 'present', 4, day(-3)), (sid, 'absent', 1, day(-2)), (sid, 'absent', 1, day(-50)), (sid2, 'present', 1, day(-3)), (sid2, 'absent', 1, day(-2))):
        for _ in range(n):
            await TD.attendance.insert_one({'class_id': uuid.uuid4().hex, 'user_id': u, 'status': st, 'institute_id': iid, 'batch_id': mb['id'], 'subject_id': phy['id'], 'date': on})
    ot = _data(await own.post(of, json={'title': 'Unit test 3', 'held_on': day(-5), 'batch_ids': [mb['id']],
                                        'subjects': [{'name': 'Physics', 'max': 100}, {'name': 'Chemistry', 'max': 100}]}))['item']
    _data(await own.put(f"{of}/{ot['id']}/marks", json={'rows': [{'user_id': sid, 'marks': [72, 65]}, {'user_id': sid2, 'absent': True}]}))
    _data(await own.post(f"{of}/{ot['id']}/publish", json={'on': True}))
    code = _data(await own.post(f'/api/institutes/{iid}/parents/students/{sid}/code'))['code']
    _data(await par.post('/api/institutes/parents/claim', json={'code': code}))
    return {'iid': iid, 'sid': sid, 'sid2': sid2, 'batch': mb['id']}
