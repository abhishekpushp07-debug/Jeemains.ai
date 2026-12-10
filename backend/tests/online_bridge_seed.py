"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=online_bridge_seed BRIDGE_PHONES=3) in the bridge's disposable DB:
"Online classes" On; accounts: owner, teacher Mehta (Physics, Morning), student Riya (Morning).
Classes put straight in: Physics now (weekly), Physics tomorrow (same weekly class), Chemistry later today (one-off), Chemistry now (one-off,
for a YouTube Live). The video-title lookup (oEmbed) is replaced by a stub here, so the walk calls no outside site."""
import uuid
from datetime import timedelta

from tejas.institute import inst_courses as C, inst_store as S, inst_timetable as TT


async def _oembed(kind, url):
    return (401, None) if 'aBcDeFgHiJk' in url else (200, {'title': 'Rotation explained (TEST stub)', 'author_name': 'TEST'})


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.video': True}}, upsert=True)
    C.fetch_oembed = _oembed


async def after(clients, phones, F, H):
    own, t1, kid = clients[:3]
    for c, n in ((t1, 'TEST Mehta Sir'), (kid, 'TEST Riya Sharma')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Online Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe = f'/api/institutes/{iid}/setup', f'/api/institutes/{iid}/people'
    course = _data(await own.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = _data(await own.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    phy = _data(await own.post(su + '/subjects', json={'name': 'Physics'}))['item']
    chem = _data(await own.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    _data(await own.post(pe + '/staff', json={'phone': phones[1], 'role': 'teacher'}))
    await t1.get('/api/institutes/mine')
    t1_id = (await S.members.find_one({'institute_id': iid, 'role': 'teacher', 'status': 'active'}))['user_id']
    await own.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t1_id]})
    await own.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': chem['id'], 'teacher_ids': [t1_id]})
    _data(await kid.post('/api/institutes/join', json={'code': mb['code']}))
    kid_id = (await S.members.find_one({'institute_id': iid, 'role': 'student', 'status': 'active'}))['user_id']
    ist = TT.ist_now()
    m = ist.hour * 60 + ist.minute
    assert 10 <= m <= 1440 - 130, f'run outside 00:00-00:10 and 21:50-24:00 IST (now {m} min)'
    sid = str(uuid.uuid4())
    await TT.series.insert_one({'id': sid, 'institute_id': iid, 'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_id': t1_id, 'status': 'active', 'created_at': 0})
    ids = {}
    for key, d, start, end, subject, series in (('now', ist.date(), m - 5, m + 55, phy, sid), ('tom', ist.date() + timedelta(days=1), m, m + 60, phy, sid),
                                                ('later', ist.date(), m + 60, m + 120, chem, None), ('yt', ist.date(), m - 5, m + 55, chem, None)):
        ids[key] = str(uuid.uuid4())
        await TT.classes.insert_one({'id': ids[key], 'institute_id': iid, 'series_id': series, 'date': d.isoformat(), 'start': start, 'end': end, 'batch_id': mb['id'],
                                     'subject_id': subject['id'], 'teacher_id': t1_id, 'room_id': None, 'status': 'scheduled', 'edited': False, 'created_at': 0, 'by': t1_id})
    return {'iid': iid, 't1': t1_id, 'kid': kid_id, 'batch': mb['id'], 'phy': phy['id'], 'chem': chem['id'], 'c_now': ids['now'], 'c_tom': ids['tom'],
            'c_later': ids['later'], 'c_yt': ids['yt']}
