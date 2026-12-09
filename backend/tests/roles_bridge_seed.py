"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=roles_bridge_seed BRIDGE_PHONES=5) in the bridge's disposable DB:
"More staff roles", follow-ups, fees and parents On; accounts: owner, teacher (Physics, Morning), student (Morning), counsellor, accounts."""
from tejas.institute import inst_store as S


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.roles': True, 'parts.followup': True, 'parts.fees': True, 'parts.parents': True}}, upsert=True)


async def after(clients, phones, F, H):
    own, teach, kid, couns, acc = clients[:5]
    for c, n in ((kid, 'TEST Riya Sharma'), (teach, 'TEST Mehta Sir'), (couns, 'TEST Neha Counsellor'), (acc, 'TEST Gupta Accounts')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Roles Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe = f'/api/institutes/{iid}/setup', f'/api/institutes/{iid}/people'
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    phy = _data(await own.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, role, c in ((phones[1], 'teacher', teach), (phones[3], 'counsellor', couns), (phones[4], 'accounts', acc)):
        _data(await own.post(pe + '/staff', json={'phone': ph, 'role': role}))
        await c.get('/api/institutes/mine')
    tid = (await S.members.find_one({'institute_id': iid, 'role': 'teacher', 'status': 'active'}))['user_id']
    _data(await own.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [tid]}))
    _data(await kid.post('/api/institutes/join', json={'code': mb['code']}))
    sid = (await S.members.find_one({'institute_id': iid, 'role': 'student', 'status': 'active'}))['user_id']
    return {'iid': iid, 'sid': sid, 'batch': mb['id']}
