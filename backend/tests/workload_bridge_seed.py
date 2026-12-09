"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=workload_bridge_seed BRIDGE_PHONES=4) in the bridge's disposable DB:
"Teacher workload and calendar export" On; accounts: owner, teacher Mehta, teacher Rao, student Riya (Morning).
Classes this week put straight in: Mehta 2 held + 1 ahead, Rao 1 held taken for Mehta."""
import uuid
from datetime import timedelta

from tejas.institute import inst_store as S, inst_timetable as TT


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.workload': True}}, upsert=True)


async def after(clients, phones, F, H):
    own, t1, t2, kid = clients[:4]
    for c, n in ((t1, 'TEST Mehta Sir'), (t2, 'TEST Rao Madam'), (kid, 'TEST Riya Sharma')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Workload Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe = f'/api/institutes/{iid}/setup', f'/api/institutes/{iid}/people'
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    phy = _data(await own.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, c in ((phones[1], t1), (phones[2], t2)):
        _data(await own.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}))
        await c.get('/api/institutes/mine')
    ids = {m['user_id'] for m in await S.members.find({'institute_id': iid, 'role': 'teacher', 'status': 'active'}).to_list(5)}
    names = await S.names(list(ids), iid)
    t1_id = next(k for k, v in names.items() if v == 'TEST Mehta Sir')
    t2_id = next(k for k in ids if k != t1_id)
    _data(await kid.post('/api/institutes/join', json={'code': mb['code']}))
    for d, start, teacher, extra in ((day(-2), 540, t1_id, {'attendance_at': 1}), (day(-2), 660, t1_id, {}), (day(-1), 540, t2_id, {'substitute_for': t1_id, 'attendance_at': 1}),
                                     (day(3), 540, t1_id, {})):
        await TT.classes.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'series_id': None, 'date': d, 'start': start, 'end': start + 60, 'batch_id': mb['id'],
                                     'subject_id': phy['id'], 'teacher_id': teacher, 'room_id': None, 'status': 'scheduled', 'edited': False, 'created_at': 0, 'by': teacher, **extra})
    return {'iid': iid, 't1': t1_id, 't2': t2_id}
