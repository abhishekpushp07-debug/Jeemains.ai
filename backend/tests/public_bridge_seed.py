"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=public_bridge_seed BRIDGE_PHONES=4) in the bridge's disposable DB:
"Public page and enquiries" and "More staff roles" On; accounts: owner, counsellor, teacher, a visitor phone (not a member).
The page is published at /coaching/test-public-classes-kota with 2 courses; one enquiry is already waiting."""
from tejas.institute import inst_store as S

SLUG = 'test-public-classes-kota'


def _data(r):
    assert r.status_code == 200, r.text[:300]
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.public': True, 'parts.roles': True}}, upsert=True)


async def after(clients, phones, F, H):
    own, couns, teach, visitor = clients[:4]
    for c, n in ((couns, 'TEST Neha Counsellor'), (teach, 'TEST Mehta Sir')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = _data(await own.post('/api/institutes', json={'name': 'TEST_Public Classes', 'city': 'Kota', 'exams': ['JEE Main', 'JEE Advanced']}))['id']
    su, pe = f'/api/institutes/{iid}/setup', f'/api/institutes/{iid}/people'
    c1 = _data(await own.post(su + '/courses', json={'name': 'JEE 2027 Two-year'}))['item']
    c2 = _data(await own.post(su + '/courses', json={'name': 'Crash course'}))['item']
    for ph, role, c in ((phones[1], 'counsellor', couns), (phones[2], 'teacher', teach)):
        _data(await own.post(pe + '/staff', json={'phone': ph, 'role': role}))
        await c.get('/api/institutes/mine')
    _data(await own.put(f'/api/institutes/{iid}/public', json={
        'slug': SLUG, 'published': True, 'about': 'Small batches for JEE in Kota since 2015.\n\nEvery doubt answered the same day.',
        'highlights': ['Batches of 30 students', 'Weekly tests with analysis'], 'course_ids': [c1['id'], c2['id']], 'phone': '9829012345',
        'email': 'admissions@example.com', 'address': 'Near Talwandi Circle, Kota', 'timings': 'Mon-Sat, 9 am - 7 pm', 'revision': 0}))
    _data(await visitor.post(f'/api/public/coaching/{SLUG}/enquiries', json={'name': 'TEST Aarav Jain', 'phone': '9811100001', 'class_level': '12',
                                                                            'course_id': c2['id'], 'message': 'Do you have weekend batches?'}))
    eid = (await __import__('tejas.institute.inst_public', fromlist=['enquiries']).enquiries.find_one({'institute_id': iid}))['id']
    return {'iid': iid, 'slug': SLUG, 'eid': eid, 'course': c1['id']}
