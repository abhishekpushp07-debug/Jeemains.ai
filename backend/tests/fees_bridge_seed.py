"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=fees_bridge_seed, BRIDGE_PHONES=4) in the bridge's disposable DB:
"Fees and receipts" and "Parent access" On; then, with the bridge's accounts (owner, teacher, student, parent), an institute whose
student is on a Rs. 50,000 plan (Admission Rs. 10,000 overdue) and whose parent is linked. Payments, receipts and reminders are made by the walk."""
from datetime import timedelta

from tejas.institute import inst_store as S, inst_timetable as TT


def _day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.fees': True, 'parts.parents': True}}, upsert=True)


async def after(clients, phones, F, H):
    own, teach, kid, mum = clients[:4]
    await kid.put('/api/profile/display-name', json={'name': 'TEST Riya Sharma'})
    await own.put('/api/profile/display-name', json={'name': 'TEST Ravi Desk'})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Fee Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, fe = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'fees'))
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    _data(await own.post(pe + '/staff', json={'phone': phones[1], 'role': 'teacher'}))
    await teach.get('/api/institutes/mine')
    _data(await kid.post('/api/institutes/join', json={'code': mb['code']}))
    sid = (await S.members.find_one({'institute_id': iid, 'role': 'student', 'status': 'active'}))['user_id']
    plan = _data(await own.post(fe + '/plans', json={'name': 'JEE 2027 Morning', 'scope': 'batch', 'scope_id': mb['id'], 'instalments': [
        {'label': 'Admission', 'due_on': _day(-30), 'amount': 10000}, {'label': 'Term 1', 'due_on': _day(10), 'amount': 20000},
        {'label': 'Term 2', 'due_on': _day(60), 'amount': 20000}]}))['item']
    _data(await own.post(f'{fe}/students/{sid}/accounts', json={'plan_id': plan['id']}))
    code = _data(await own.post(f'/api/institutes/{iid}/parents/students/{sid}/code'))['code']
    _data(await mum.post('/api/institutes/parents/claim', json={'code': code}))
    return {'iid': iid, 'sid': sid, 'batch': mb['id']}
