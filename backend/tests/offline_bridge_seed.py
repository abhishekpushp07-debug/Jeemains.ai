"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=offline_bridge_seed) in the bridge's disposable DB:
"Offline results and makeup tests" On; with the bridge's accounts (owner, teacher, student) an institute where the teacher teaches
Physics to Morning, the student is in Morning, and an online timed test whose start window already closed (the student missed it)."""
import time

from tejas.institute import inst_store as S

MCQ = {'subject': 'Physics', 'type': 'mcq', 'text': 'A ball is thrown up. Its speed at the top is', 'answer': 'B',
       'options': [{'text': 'maximum'}, {'text': 'zero'}, {'text': 'g'}, {'text': 'infinite'}], 'solution': 'At the top v = 0.'}
INT = {'subject': 'Physics', 'type': 'integer', 'text': 'How many seconds in a minute?', 'answer': '60', 'options': []}


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.omr': True}}, upsert=True)


async def after(clients, phones, F, H):
    own, teach, kid = clients[:3]
    await kid.put('/api/profile/display-name', json={'name': 'TEST Riya Sharma'})
    await teach.put('/api/profile/display-name', json={'name': 'TEST Mehta Sir'})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Offline Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, pa = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'papers'))
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    phy = _data(await own.post(su + '/subjects', json={'name': 'Physics'}))['item']
    _data(await own.post(pe + '/staff', json={'phone': phones[1], 'role': 'teacher'}))
    await teach.get('/api/institutes/mine')
    tid = (await S.members.find_one({'institute_id': iid, 'role': 'teacher', 'status': 'active'}))['user_id']
    _data(await own.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [tid]}))
    _data(await kid.post('/api/institutes/join', json={'code': mb['code']}))
    sid = (await S.members.find_one({'institute_id': iid, 'role': 'student', 'status': 'active'}))['user_id']
    pid = _data(await teach.post(pa, json={'title': 'Makeup paper', 'subject': 'Physics'}))['item']['id']
    _data(await teach.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1}))
    _data(await teach.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 2}))
    now = int(time.time())
    rid = _data(await teach.post(f'/api/institutes/{iid}/releases', json={'kind': 'test', 'title': 'Unit test online', 'batch_ids': [mb['id']], 'paper_id': pid,
                                                                          'start_at': now - 280, 'start_window': 1, 'minutes': 30, 'correct': 4, 'wrong': -1}))['item']['id']
    return {'iid': iid, 'sid': sid, 'batch': mb['id'], 'rid': rid}
