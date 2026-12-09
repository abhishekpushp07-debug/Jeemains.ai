"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=homework_bridge_seed) in the bridge's disposable DB:
"Homework uploads" On; then, with the bridge's accounts (owner, teacher, student), an institute where the teacher teaches Physics to
Morning and the student is in Morning. The homework itself is given, handed in and checked by the walk."""
from tejas.institute import inst_store as S


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.homework': True}}, upsert=True)


async def after(clients, phones, F, H):
    own, teach, kid = clients[:3]
    await kid.put('/api/profile/display-name', json={'name': 'TEST Riya Sharma'})
    await teach.put('/api/profile/display-name', json={'name': 'TEST Mehta Sir'})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Homework Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe = f'/api/institutes/{iid}/setup', f'/api/institutes/{iid}/people'
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    phy = _data(await own.post(su + '/subjects', json={'name': 'Physics'}))['item']
    _data(await own.post(pe + '/staff', json={'phone': phones[1], 'role': 'teacher'}))
    await teach.get('/api/institutes/mine')
    tid = (await S.members.find_one({'institute_id': iid, 'role': 'teacher', 'status': 'active'}))['user_id']
    _data(await own.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [tid]}))
    _data(await kid.post('/api/institutes/join', json={'code': mb['code']}))
    sid = (await S.members.find_one({'institute_id': iid, 'role': 'student', 'status': 'active'}))['user_id']
    return {'iid': iid, 'sid': sid, 'batch': mb['id']}
