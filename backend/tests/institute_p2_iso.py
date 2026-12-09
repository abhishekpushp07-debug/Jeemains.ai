"""TEST-ONLY: Run Your Institute pocket 2 (academic setup) in a disposable DB.
Run: cd /app/backend && python tests/institute_p2_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, re, sys, time, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_setup as T, inst_store as S  # noqa: E402


async def member(iid, user_id, role):
    await S.members.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'user_id': user_id, 'role': role, 'status': 'active', 'added_at': time.time()})


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    a, a_id = await P.phone_user('a'); b, b_id = await P.phone_user('b'); c, c_id = await P.phone_user('c'); d, d_id = await P.phone_user('d')
    await P.mode(own, 'all')
    iid = body(await a.post('/api/institutes', json={'name': 'Setup Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    other = body(await c.post('/api/institutes', json={'name': 'Other Classes', 'city': 'Pune', 'exams': ['NEET UG']}))['id']
    base = f'/api/institutes/{iid}/setup'
    s = body(await a.get(base))
    check('empty setup, owner can manage, owner listed as staff', s['can_manage'] and s['courses'] == [] and [x['role'] for x in s['staff']] == ['owner'], s)
    # ---- courses and batches
    r = await a.post(base + '/courses', json={'name': ' JEE 2027  Two-Year '}); course = body(r)['item']
    check('course added (spaces tidied)', r.status_code == 200 and course['name'] == 'JEE 2027 Two-Year', r.text)
    check('same course name refused (409)', (await a.post(base + '/courses', json={'name': 'jee 2027 two-year'})).status_code == 409)
    check('course with course_id refused', (await a.post(base + '/courses', json={'name': 'X', 'course_id': course['id']})).status_code == 422)
    check('course with capacity refused', (await a.post(base + '/courses', json={'name': 'X', 'capacity': 3})).status_code == 422)
    check('unknown kind refused', (await a.post(base + '/teachers', json={'name': 'X'})).status_code in (404, 422))
    check('batch without course refused', (await a.post(base + '/batches', json={'name': 'Morning A'})).status_code == 422)
    r = await a.post(base + '/batches', json={'name': 'Morning A', 'course_id': course['id']}); b1 = body(r)['item']
    check('batch added with a 7-letter join code', r.status_code == 200 and re.fullmatch(r'[A-HJKMNP-Z2-9]{7}', b1.get('code') or ''), r.text)
    c2 = body(await a.post(base + '/courses', json={'name': 'NEET 2027'}))['item']
    r = await a.post(base + '/batches', json={'name': 'Morning A', 'course_id': c2['id']}); b2 = body(r)['item']
    check('same batch name in another course is fine', r.status_code == 200 and b2['code'] != b1['code'], r.text)
    check('same batch name in the same course refused', (await a.post(base + '/batches', json={'name': 'morning a', 'course_id': course['id']})).status_code == 409)
    r = await a.post(f'{base}/batches/{b1["id"]}/code'); code = body(r).get('code')
    check('new join code replaces the old one', r.status_code == 200 and code != b1['code'] and (await T.batches.find_one({'id': b1['id']}))['code'] == code, r.text)
    # concurrent adds of one name: exactly one lands
    rs = await asyncio.gather(*[a.post(base + '/subjects', json={'name': 'Physics'}) for _ in range(6)])
    check('six same-name adds at once: one subject', sorted(x.status_code for x in rs) == [200] + [409] * 5 and await T.subjects.count_documents({'institute_id': iid}) == 1, [x.status_code for x in rs])
    phys = body(next(x for x in rs if x.status_code == 200))['item']
    chem = body(await a.post(base + '/subjects', json={'name': 'Chemistry'}))['item']
    # ---- rooms
    r = await a.post(base + '/rooms', json={'name': 'Room 101', 'capacity': 60}); room = body(r)['item']
    check('room with capacity', r.status_code == 200 and room['capacity'] == 60, r.text)
    r = await a.patch(f'{base}/rooms/{room["id"]}', json={'capacity': 0}); check('capacity 0 clears it', body(r)['item']['capacity'] is None, r.text)
    check('capacity on a subject refused', (await a.patch(f'{base}/subjects/{phys["id"]}', json={'capacity': 4})).status_code == 422)
    # ---- rename, archive, restore
    r = await a.patch(f'{base}/batches/{b1["id"]}', json={'name': 'Morning B'}); check('rename batch', body(r)['item']['name'] == 'Morning B', r.text)
    await a.post(base + '/batches', json={'name': 'Evening', 'course_id': course['id']})
    check('rename onto an existing name refused', (await a.patch(f'{base}/batches/{b1["id"]}', json={'name': 'evening'})).status_code == 409)
    check('archive a course that has batches refused', (await a.patch(f'{base}/courses/{c2["id"]}', json={'archived': True})).status_code == 409)
    check('archive its batch', (await a.patch(f'{base}/batches/{b2["id"]}', json={'archived': True})).status_code == 200)
    check('then archive the course', (await a.patch(f'{base}/courses/{c2["id"]}', json={'archived': True})).status_code == 200)
    check('restoring a batch of an archived course refused', (await a.patch(f'{base}/batches/{b2["id"]}', json={'archived': False})).status_code == 404)
    check('adding a batch to an archived course refused', (await a.post(base + '/batches', json={'name': 'Z', 'course_id': c2['id']})).status_code == 404)
    await a.patch(f'{base}/courses/{c2["id"]}', json={'archived': False})
    check('restore course then batch', (await a.patch(f'{base}/batches/{b2["id"]}', json={'archived': False})).status_code == 200)
    await a.patch(f'{base}/subjects/{chem["id"]}', json={'archived': True})
    check('archived name can be reused by a new one', (await a.post(base + '/subjects', json={'name': 'Chemistry'})).status_code == 200)
    check('restoring the old one now clashes (409)', (await a.patch(f'{base}/subjects/{chem["id"]}', json={'archived': False})).status_code == 409)
    check('archived items kept, never deleted', await T.subjects.count_documents({'institute_id': iid}) == 3)
    # ---- roles
    await member(iid, b_id, 'teacher'); await member(iid, d_id, 'student')
    r = await b.get(base); sb = body(r)
    check('teacher reads setup, cannot manage', r.status_code == 200 and sb['can_manage'] is False, r.text)
    check('teacher never sees join codes', all('code' not in x for x in sb['batches']), sb['batches'][:1])
    check('teacher cannot add (403)', (await b.post(base + '/rooms', json={'name': 'R2'})).status_code == 403)
    check('teacher cannot change codes (403)', (await b.post(f'{base}/batches/{b1["id"]}/code')).status_code == 403)
    check('student cannot read setup (403)', (await d.get(base)).status_code == 403)
    await S.members.update_one({'institute_id': iid, 'user_id': b_id}, {'$set': {'role': 'manager'}})
    check('manager can add', (await b.post(base + '/rooms', json={'name': 'Lab'})).status_code == 200)
    await S.members.update_one({'institute_id': iid, 'user_id': b_id}, {'$set': {'role': 'teacher'}})
    # ---- other institute
    check('other owner cannot read (404)', (await c.get(base)).status_code == 404)
    check('other owner cannot add (404)', (await c.post(base + '/courses', json={'name': 'Hack'})).status_code == 404)
    r = await c.post(f'/api/institutes/{other}/setup/batches', json={'name': 'Mine', 'course_id': course['id']})
    check("another institute's course cannot be used (404)", r.status_code == 404, r.status_code)
    r = await c.patch(f'/api/institutes/{other}/setup/batches/{b1["id"]}', json={'name': 'Stolen'})
    check("another institute's batch cannot be renamed through mine (404)", r.status_code == 404, r.status_code)
    # ---- teachers per subject per batch
    r = await a.put(base + '/assignments', json={'batch_id': b1['id'], 'subject_id': phys['id'], 'teacher_ids': [b_id, a_id, b_id]})
    check('assign teacher + owner (duplicates dropped)', r.status_code == 200 and body(r)['teacher_ids'] == [b_id, a_id], r.text)
    check('a student cannot be assigned (422)', (await a.put(base + '/assignments', json={'batch_id': b1['id'], 'subject_id': phys['id'], 'teacher_ids': [d_id]})).status_code == 422)
    check('an outsider cannot be assigned (422)', (await a.put(base + '/assignments', json={'batch_id': b1['id'], 'subject_id': phys['id'], 'teacher_ids': [c_id]})).status_code == 422)
    check('archived subject cannot be assigned (404)', (await a.put(base + '/assignments', json={'batch_id': b1['id'], 'subject_id': chem['id'], 'teacher_ids': [a_id]})).status_code == 404)
    check('six teachers refused (422)', (await a.put(base + '/assignments', json={'batch_id': b1['id'], 'subject_id': phys['id'], 'teacher_ids': [str(uuid.uuid4()) for _ in range(6)]})).status_code == 422)
    s = body(await a.get(base))
    check('assignment listed with teacher names', s['assignments'] == [{'batch_id': b1['id'], 'subject_id': phys['id'], 'teacher_ids': [b_id, a_id]}]
          and {x['user_id'] for x in s['staff']} == {a_id, b_id}, (s['assignments'], s['staff']))
    await a.put(base + '/assignments', json={'batch_id': b1['id'], 'subject_id': phys['id'], 'teacher_ids': []})
    check('cleared assignment not listed', body(await a.get(base))['assignments'] == [])
    # ---- year and holidays
    check('year end before start refused', (await a.put(base + '/year', json={'start': '2027-03-31', 'end': '2026-04-01'})).status_code == 422)
    check('impossible date refused', (await a.put(base + '/year', json={'start': '2026-02-30', 'end': '2027-03-31'})).status_code == 422)
    check('year saved', (await a.put(base + '/year', json={'start': '2026-04-01', 'end': '2027-03-31'})).status_code == 200)
    await asyncio.gather(*[a.put(base + '/year', json={'start': '2026-04-02', 'end': '2027-03-31'}) for _ in range(4)])
    check('year kept as one record', await T.calendar.count_documents({'institute_id': iid, 'kind': 'year'}) == 1)
    check('year read back', body(await a.get(base))['year'] == {'start': '2026-04-02', 'end': '2027-03-31'})
    r = await a.post(base + '/holidays', json={'name': 'Diwali', 'start': '2026-11-08', 'end': '2026-11-10'}); hol = body(r).get('holiday')
    check('holiday range added', r.status_code == 200 and hol['end'] == '2026-11-10', r.text)
    r = await a.post(base + '/holidays', json={'name': 'Holi', 'start': '2027-03-22'}); check('one-day holiday (end = start)', body(r)['holiday']['end'] == '2027-03-22', r.text)
    check('same days again refused (409)', (await a.post(base + '/holidays', json={'name': 'Diwali 2', 'start': '2026-11-08', 'end': '2026-11-10'})).status_code == 409)
    check('end before start refused', (await a.post(base + '/holidays', json={'name': 'X', 'start': '2026-11-08', 'end': '2026-11-01'})).status_code == 422)
    check('over three months refused', (await a.post(base + '/holidays', json={'name': 'X', 'start': '2026-05-01', 'end': '2026-09-01'})).status_code == 422)
    check('teacher cannot add holiday (403)', (await b.post(base + '/holidays', json={'name': 'Mine', 'start': '2026-12-25'})).status_code == 403)
    check('remove holiday', (await a.delete(f'{base}/holidays/{hol["id"]}')).status_code == 200)
    check('removed softly, not deleted', (await T.calendar.find_one({'id': hol['id']}))['status'] == 'removed')
    check('remove again 404', (await a.delete(f'{base}/holidays/{hol["id"]}')).status_code == 404)
    check('list shows only Holi', [h['name'] for h in body(await a.get(base))['holidays']] == ['Holi'])
    # ---- limits, log, pause, switch
    T.MAX['rooms'] = await T.rooms.count_documents({'institute_id': iid})
    check('room limit reached (409)', (await a.post(base + '/rooms', json={'name': 'Room 9'})).status_code == 409)
    T.MAX['rooms'] = 500
    check('every change is in the institute log', await S.logbook.count_documents({'institute_id': iid}) >= 15)
    check('nothing of this institute in the other one', await S.logbook.count_documents({'institute_id': other}) == 0
          and await T.courses.count_documents({'institute_id': other}) == 0)
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'TEST pause'})
    check('paused: setup 423', (await a.get(base)).status_code == 423)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    await P.mode(own, 'off')
    check('switch off: setup 404', (await a.get(base)).status_code == 404)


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
