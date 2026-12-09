"""TEST-ONLY: Run Your Institute pocket 3 (people and roles) in a disposable DB.
Run: cd /app/backend && python tests/institute_p3_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, io, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
import openpyxl  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_people as PE, inst_store as S  # noqa: E402


async def user(phone=None):
    c = P.client(); phone = phone or '96' + str(uuid.uuid4().int)[:8]
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '4826', 'confirm_pin': '4826'})
    assert r.status_code == 200, r.text
    me = body(await c.get('/api/auth/me'))
    return c, (me.get('user') or me)['id'], phone


async def role_of(iid, user_id):
    m = await S.members.find_one({'institute_id': iid, 'user_id': user_id})
    return m and (m['status'], m['role'])


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    a, a_id, a_ph = await user(); t, t_id, t_ph = await user(); s1, s1_id, s1_ph = await user(); s2, s2_id, _ = await user()
    x, x_id, _ = await user()
    await P.mode(own, 'all')
    iid = body(await a.post('/api/institutes', json={'name': 'People Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    other = body(await x.post('/api/institutes', json={'name': 'Elsewhere', 'city': 'Pune', 'exams': ['JEE Main']}))['id']
    su = f'/api/institutes/{iid}/setup'; pe = f'/api/institutes/{iid}/people'
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    b1 = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    b2 = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    # ---- join with a code
    r = await s1.post('/api/institutes/join', json={'code': ' ' + b1['code'].lower()[:3] + ' ' + b1['code'].lower()[3:]})
    check('student joins with the code (spaces, small letters ok)', r.status_code == 200 and body(r)['status'] == 'joined', r.text)
    check('joined as student', await role_of(iid, s1_id) == ('active', 'student'))
    m = body(await s1.get('/api/institutes/mine')); check('it shows in his institutes', [i['role'] for i in m['items']] == ['student'])
    r = body(await s1.get(pe + '/me')); check('student sees his batch', [b['name'] for b in r['batches']] == ['Morning'] and r['batches'][0]['course'] == 'JEE 2027', r)
    check('counts: 1 student', (await S.institutes.find_one({'id': iid}))['counts'] == {'staff': 1, 'students': 1})
    r = await s1.post('/api/institutes/join', json={'code': b2['code']}); check('second batch with its code', 'also in Evening' in body(r)['message'], r.text)
    r = await s1.post('/api/institutes/join', json={'code': b2['code']}); check('same code again is harmless', 'already in Evening' in body(r)['message'], r.text)
    check('owner cannot join his own as student (409)', (await a.post('/api/institutes/join', json={'code': b1['code']})).status_code == 409)
    check('student cannot read people (403)', (await s1.get(pe)).status_code == 403)
    # wrong codes are limited
    codes = [(await s2.post('/api/institutes/join', json={'code': 'ZZZZ' + str(n).zfill(3)})).status_code for n in range(16)]
    check('wrong codes 404 then 429 after 15 in an hour', codes[:15] == [404] * 15 and codes[15] == 429, codes)
    await PE.tries.delete_many({})
    # ---- join approval
    check('approval on', (await a.put(pe + '/settings', json={'join_approval': True})).status_code == 200)
    r = await s2.post('/api/institutes/join', json={'code': b2['code']}); check('with approval on: request sent', body(r)['status'] == 'requested', r.text)
    check('not a member yet', await role_of(iid, s2_id) is None)
    await s2.post('/api/institutes/join', json={'code': b2['code']})
    pend = body(await a.get(pe + '/pending'))
    check('one pending request listed with batch', len(pend['requests']) == 1 and pend['requests'][0]['batch'] == 'Evening' and pend['join_approval'], pend)
    rid = pend['requests'][0]['id']
    check('approve', (await a.post(f'{pe}/requests/{rid}', json={'approve': True})).status_code == 200)
    check('approved student is in Evening', await role_of(iid, s2_id) == ('active', 'student') and [b['name'] for b in body(await s2.get(pe + '/me'))['batches']] == ['Evening'])
    check('answer twice 404', (await a.post(f'{pe}/requests/{rid}', json={'approve': False})).status_code == 404)
    await a.put(pe + '/settings', json={'join_approval': False})
    # ---- staff by phone (an invite waits for that number's account)
    r1 = await a.post(pe + '/staff', json={'phone': t_ph, 'role': 'teacher', 'label': 'Sharma Sir'})
    ghost = '93' + str(uuid.uuid4().int)[:8]
    r2 = await a.post(pe + '/staff', json={'phone': ghost, 'role': 'teacher', 'label': 'Sharma Sir'})
    check('invite answer never tells whether a number has an account', r1.status_code == r2.status_code == 200 and body(r1)['message'] == body(r2)['message'], (r1.text, r2.text))
    check('not a member before signing in', await role_of(iid, t_id) is None)
    await t.get('/api/institutes/mine')
    check('teacher lands on sign-in (claim)', await role_of(iid, t_id) == ('active', 'teacher'))
    check('his invite is marked claimed', (await PE.invites.find_one({'institute_id': iid, 'phone': '+91' + t_ph}))['status'] == 'claimed')
    check('teacher cannot read people (403)', (await t.get(pe)).status_code == 403)
    check('adding a number already inside refused (409)', (await a.post(pe + '/staff', json={'phone': t_ph, 'role': 'teacher'})).status_code == 409)
    check('bad number refused (422)', (await a.post(pe + '/staff', json={'phone': '12345', 'role': 'teacher'})).status_code == 422)
    # the ghost number signs up later and lands
    g, g_id, _ = await user(ghost)
    await g.get('/api/institutes/mine')
    check('a number invited before it had an account lands after signing up', await role_of(iid, g_id) == ('active', 'teacher'))
    # manager powers
    r = await a.patch(f'{pe}/members/{g_id}', json={'role': 'manager'})
    check('owner promotes teacher to manager', r.status_code == 200, r.text)
    check('manager cannot add a manager (403)', (await g.post(pe + '/staff', json={'phone': '9' + str(uuid.uuid4().int)[:9], 'role': 'manager'})).status_code == 403)
    check('manager can add a teacher', (await g.post(pe + '/staff', json={'phone': '9' + str(uuid.uuid4().int)[:9], 'role': 'teacher'})).status_code == 200)
    check('manager cannot remove the owner (403)', (await g.post(f'{pe}/members/{a_id}/remove')).status_code == 403)
    check('nobody changes the owner role (403)', (await a.patch(f'{pe}/members/{a_id}', json={'role': 'teacher'})).status_code == 403)
    check('owner cannot remove himself (409)', (await a.post(f'{pe}/members/{a_id}/remove')).status_code == 409)
    check('owner cannot leave (409)', (await a.post(f'/api/institutes/{iid}/leave')).status_code == 409)
    # ---- students listed by the institute
    s3_ph = '94' + str(uuid.uuid4().int)[:8]
    check('add a student by phone into Morning', (await g.post(pe + '/students', json={'phone': s3_ph, 'batch_ids': [b1['id']], 'label': 'Ravi'})).status_code == 200)
    check('student add with a foreign batch refused (404)', (await a.post(pe + '/students', json={'phone': s3_ph, 'batch_ids': [str(uuid.uuid4())]})).status_code == 404)
    s3, s3_id, _ = await user(s3_ph)
    await s3.get('/api/institutes/mine')
    me = body(await s3.get(pe + '/me'))
    check('listed student lands in Morning on sign-up', me['role'] == 'student' and [b['name'] for b in me['batches']] == ['Morning'], me)
    cancel_ph = '95' + str(uuid.uuid4().int)[:8]
    await a.post(pe + '/students', json={'phone': cancel_ph, 'batch_ids': [b1['id']]})
    inv = next(i for i in body(await a.get(pe + '/pending'))['invites'] if i['phone'].endswith(cancel_ph))
    check('cancel invite', (await a.delete(f'{pe}/invites/{inv["id"]}')).status_code == 200)
    c4, c4_id, _ = await user(cancel_ph); await c4.get('/api/institutes/mine')
    check('a cancelled invite never lands', await role_of(iid, c4_id) is None)
    # ---- the list
    L = body(await a.get(pe, params={'kind': 'students'}))
    check('three students listed', L['total'] == 3, L['total'])
    raw = (await a.get(pe, params={'kind': 'students'})).text
    check('full phone numbers never in the list', s1_ph not in raw and s3_ph not in raw and all(len(i['phone_last4']) == 4 for i in L['items']))
    check('label shown as name', any(i['name'] == 'Ravi' for i in L['items']))
    check('filter by batch', body(await a.get(pe, params={'kind': 'students', 'batch': b2['id']}))['total'] == 2)
    check('search by name', body(await a.get(pe, params={'kind': 'students', 'q': 'rav'}))['total'] == 1)
    S_ = body(await a.get(pe, params={'kind': 'staff'})); check('staff list: owner, teacher, manager', sorted(i['role'] for i in S_['items']) == ['manager', 'owner', 'teacher'], S_['items'])
    # ---- move batches with history
    r = await a.put(f'{pe}/members/{s3_id}/batches', json={'batch_ids': [b2['id']]})
    check('move Ravi to Evening', r.status_code == 200 and [b['name'] for b in body(await s3.get(pe + '/me'))['batches']] == ['Evening'], r.text)
    hist = await PE.enrol.find({'institute_id': iid, 'user_id': s3_id}).to_list(10)
    check('old place kept as ended, new place active', sorted(h['status'] for h in hist) == ['active', 'ended'] and all(h.get('to_at') for h in hist if h['status'] == 'ended'))
    check('teacher cannot be put in a batch (422)', (await a.put(f'{pe}/members/{t_id}/batches', json={'batch_ids': [b1['id']]})).status_code == 422)
    # ---- remove and leave
    check('remove Ravi', (await g.post(f'{pe}/members/{s3_id}/remove')).status_code == 200)
    check('removed: access stops at once (404)', (await s3.get(f'/api/institutes/{iid}')).status_code == 404)
    check('removed: his places ended, records kept', await PE.enrol.count_documents({'institute_id': iid, 'user_id': s3_id, 'status': 'active'}) == 0
          and await PE.enrol.count_documents({'institute_id': iid, 'user_id': s3_id}) == 2)
    check('removed list shows him', body(await a.get(pe, params={'kind': 'students', 'status': 'removed'}))['total'] == 1)
    r = await s3.post('/api/institutes/join', json={'code': b1['code']}); check('a removed student coming back by code needs approval', body(r)['status'] == 'requested', r.text)
    check('teacher leaves', (await t.post(f'/api/institutes/{iid}/leave')).status_code == 200 and (await t.get(f'/api/institutes/{iid}')).status_code == 404)
    check('counts follow', (await S.institutes.find_one({'id': iid}))['counts'] == {'staff': 2, 'students': 2})
    # ---- student limit
    await own.put(f'/api/admin/institutes/{iid}/limits', json={'students_max': 2})
    n5, n5_id, _ = await user()
    r = await n5.post('/api/institutes/join', json={'code': b1['code']}); check('full institute refuses a new student (409)', r.status_code == 409, r.text)
    await own.put(f'/api/admin/institutes/{iid}/limits', json={'use_default': ['students_max']})
    # ---- Excel / CSV list
    csv_text = 'Phone,Name,Batch\n9812300001,Asha,Morning\n9812300001,Asha again,Morning\n12,Bad,Morning\n9812300002,Nobatch,Night\n' \
               f'{s1_ph},Already,Morning\n{cancel_ph[:2]}12300009,Fresh,{b2["code"]}\n9812300003,,\n'
    r = await a.post(pe + '/import', files={'file': ('list.csv', csv_text.encode(), 'text/csv')}, data={'batch_id': b1['id']})
    pv = body(r)
    check('preview counts each kind', r.status_code == 200 and pv['counts'] == {'new': 3, 'repeat': 1, 'bad_number': 1, 'no_batch': 1, 'already_in': 1}, pv.get('counts', r.text))
    check('preview saves nothing', await PE.invites.count_documents({'institute_id': iid, 'phone': '+919812300001'}) == 0)
    check('another manager cannot apply my preview (404)', (await g.post(f'{pe}/import/{pv["token"]}/apply')).status_code == 404)
    r = await a.post(f'{pe}/import/{pv["token"]}/apply'); check('apply adds 3', r.status_code == 200 and body(r)['added'] == 3, r.text)
    check('apply twice refused (404)', (await a.post(f'{pe}/import/{pv["token"]}/apply')).status_code == 404)
    inv = await PE.invites.find_one({'institute_id': iid, 'phone': '+919812300003', 'status': 'pending'})
    check('row without a batch uses the chosen batch', inv and inv['batch_ids'] == [b1['id']])
    wb = openpyxl.Workbook(); ws = wb.active; ws.append(['Mobile number', 'Student name']); ws.append([9812300004, 'Excel kid']); ws.append([9812300001, 'Asha'])
    buf = io.BytesIO(); wb.save(buf)
    r = await a.post(pe + '/import', files={'file': ('list.xlsx', buf.getvalue(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}, data={'batch_id': b2['id']})
    check('xlsx read: one new, one already invited', body(r)['counts'] == {'new': 1, 'already_invited': 1}, r.text)
    check('pdf refused', (await a.post(pe + '/import', files={'file': ('x.pdf', b'%PDF', 'application/pdf')})).status_code == 422)
    # ---- other institute
    check('other owner cannot list (404)', (await x.get(pe)).status_code == 404)
    check('other owner cannot remove (404)', (await x.post(f'{pe}/members/{s1_id}/remove')).status_code == 404)
    check('other owner cannot add students into my batch via his institute', (await x.post(f'/api/institutes/{other}/people/students', json={'phone': '9812300099', 'batch_ids': [b1['id']]})).status_code == 404)
    # paused institute: the code stops working
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'TEST pause'})
    n6, _, _ = await user()
    check('code of a paused institute does not work (404)', (await n6.post('/api/institutes/join', json={'code': b1['code']})).status_code == 404)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    await a.patch(f'{su}/batches/{b1["id"]}', json={'archived': True})
    check('code of an archived batch does not work (404)', (await n6.post('/api/institutes/join', json={'code': b1['code']})).status_code == 404)
    await P.mode(own, 'off')
    check('switch off: join 404', (await n6.post('/api/institutes/join', json={'code': b2['code']})).status_code == 404)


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
