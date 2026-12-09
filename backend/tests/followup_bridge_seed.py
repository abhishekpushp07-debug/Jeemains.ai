"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=followup_bridge_seed) in the bridge's disposable DB:
the "Follow-up queue" and "JeeLive's questions" switches On; then, with the bridge's accounts (owner, teacher, student), an institute
whose student was absent twice in a row, missed a DPP and keeps getting Kinematics wrong. JeeLive's bank holds one small Kinematics
chapter test so "Extra practice" has questions. The queue itself is made by the walk (the owner taps "Check now")."""
import time
import uuid
from datetime import timedelta

from tejas.db import attempts, sets
from tejas.institute import inst_bank as B, inst_people as PE, inst_store as S, inst_timetable as TT, inst_today as TD, inst_work as WK

MCQ = {'subject': 'Physics', 'type': 'mcq', 'text': 'A ball is thrown up. Its speed at the top is', 'answer': 'B',
       'options': [{'text': 'maximum'}, {'text': 'zero'}, {'text': 'g'}, {'text': 'infinite'}], 'solution': 'At the top v = 0.'}


def _day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.followup': True, 'parts.bank': True}}, upsert=True)
    qs = [{**q, 'id': str(uuid.uuid4()), 'approved': True} for q in F.paper() if q.get('subject') == 'Physics' and q.get('type') in ('mcq', 'integer')][:8]
    await sets.insert_one({'id': 'chap-kin-ui', 'title': 'Kinematics', 'status': 'published', 'test_kind': 'chapter', 'exam': 'JEE Main', 'questions': qs})
    cat = B._Cat()
    for n, q in enumerate(qs):
        cat.add('chapters', 'ch:kin-ui', 'Kinematics', 'Physics', q['type'], n + 1, 'chap-kin-ui', q['id'], order=1)

    async def catalog():
        return cat
    B.catalog = catalog   # the bridge serves from this same process


async def _mark(iid, sid, batch, subject, teacher, d, status, start):
    cid = str(uuid.uuid4())
    await TT.classes.insert_one({'id': cid, 'institute_id': iid, 'series_id': None, 'date': d, 'start': start, 'end': start + 50, 'batch_id': batch,
                                 'subject_id': subject, 'teacher_id': teacher, 'room_id': None, 'status': 'scheduled', 'edited': False,
                                 'created_at': time.time(), 'by': teacher, 'attendance_at': time.time()})
    await TD.attendance.insert_one({'class_id': cid, 'user_id': sid, 'status': status, 'at': time.time(), 'institute_id': iid, 'batch_id': batch,
                                    'subject_id': subject, 'date': d})


async def after(clients, phones, F, H):
    own, teach, kid = clients[:3]
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Follow Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe = f'/api/institutes/{iid}/setup', f'/api/institutes/{iid}/people'
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    phy = _data(await own.post(su + '/subjects', json={'name': 'Physics'}))['item']
    _data(await own.post(pe + '/staff', json={'phone': phones[1], 'role': 'teacher'}))
    await teach.get('/api/institutes/mine')
    t_id = (await S.members.find_one({'institute_id': iid, 'role': 'teacher', 'status': 'active'}))['user_id']
    _data(await own.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]}))
    _data(await kid.post('/api/institutes/join', json={'code': mb['code']}))
    sid = (await S.members.find_one({'institute_id': iid, 'role': 'student', 'status': 'active'}))['user_id']
    now = time.time()
    await PE.enrol.update_many({'institute_id': iid, 'user_id': sid}, {'$set': {'from_at': now - 40 * 86400}})   # joined last month
    for n, st, start in ((-3, 'present', 540), (-2, 'absent', 540), (-1, 'absent', 540)):
        await _mark(iid, sid, mb['id'], phy['id'], t_id, _day(n), st, start)
    pa = f'/api/institutes/{iid}/papers'
    pid = _data(await own.post(pa, json={'title': 'Kinematics DPP', 'subject': 'Physics'}))['item']['id']
    _data(await own.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1}))
    rid = _data(await teach.post(f'/api/institutes/{iid}/releases', json={'kind': 'dpp', 'title': 'Kinematics DPP 4', 'batch_ids': [mb['id']], 'paper_id': pid,
                                                                       'due_at': int(now) + 7200, 'solutions': 'after_submit'}))['item']['id']
    await WK.releases.update_one({'id': rid}, {'$set': {'due_at': int(now) - 5 * 3600}})   # it was due this morning
    q = [str(uuid.uuid4()) for _ in range(4)]
    for i, ago in enumerate((30, 24, 18, 12)):
        tid, at = str(uuid.uuid4()), now - ago * 86400
        await WK.releases.insert_one({'id': tid, 'institute_id': iid, 'kind': 'test', 'title': f'Weekly test {i + 1}', 'batch_ids': [mb['id']], 'status': 'active',
                                      'by': t_id, 'created_at': at - 3600, 'start_at': at - 3600, 'last_start_at': at - 3000, 'end_at': at,
                                      'questions': [{'id': x, 'subject': 'Physics', 'chapter': 'Kinematics', 'type': 'mcq', 'answer': 'A'} for x in q]})
        aid = str(uuid.uuid4())
        await attempts.insert_one({'id': aid, 'user_id': sid, 'start_key': uuid.uuid4().hex, 'institute_id': iid, 'institute_release_id': tid, 'institute_batch_id': mb['id'],
                                   'status': 'completed', 'grading_status': 'ready', 'mode': 'exam', 'submitted_at': at, 'summary': {'score': 12, 'maximum': 40}})
        await WK.ledgers.insert_one({'id': aid, 'rows': [{'id': x, 'outcome': 'correct' if (i == 0 and j == 0) else 'incorrect'} for j, x in enumerate(q)]})
    return {'iid': iid, 'sid': sid}
