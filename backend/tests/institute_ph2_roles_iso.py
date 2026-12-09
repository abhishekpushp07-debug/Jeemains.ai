"""TEST-ONLY: Run Your Institute Phase 2 pocket 3 (more staff roles: counsellor, front desk, accounts) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_ph2_roles_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end).
Each new role reaches only its own area; teachers and managers keep exactly what they had; switch Off = no access for the new roles."""
import asyncio, io, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_store as S, inst_timetable as TT  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


async def codes(c, url):
    return (await c.get(url)).status_code


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    for p in ('parents', 'followup', 'fees'):
        await part(own, p, True)
    a, _, _ = await user()
    (t, t_id, t_ph), (c, c_id, c_ph), (fd, fd_id, fd_ph), (ac, ac_id, ac_ph), (s1, s1_id, s1_ph), (x, x_id, x_ph), (s3, s3_id, s3_ph) = [await user() for _ in range(7)]
    await s1.put('/api/profile/display-name', json={'name': 'TEST Riya Sharma'})
    iid = body(await a.post('/api/institutes', json={'name': 'Roles Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    base = f'/api/institutes/{iid}'
    su, pe = base + '/setup', base + '/people'
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    await a.post(pe + '/staff', json={'phone': t_ph, 'role': 'teacher'}); await t.get('/api/institutes/mine')
    await s1.post('/api/institutes/join', json={'code': mb['code']})
    # ---- the switch
    r = await a.post(pe + '/staff', json={'phone': c_ph, 'role': 'counsellor'})
    check('switch Off: the new roles cannot be added (404)', r.status_code == 404, r.text[:200])
    await part(own, 'roles', True)
    for ph, role in ((c_ph, 'counsellor'), (fd_ph, 'front_desk'), (ac_ph, 'accounts')):
        r = await a.post(pe + '/staff', json={'phone': ph, 'role': role})
        check(f'owner adds a {role}', r.status_code == 200, r.text[:200])
    for cl in (c, fd, ac):
        await cl.get('/api/institutes/mine')
    roles = {r['user_id']: r['role'] for r in body(await a.get(pe + '?kind=staff'))['items']}
    check('they show in the staff list with their roles', (roles.get(c_id), roles.get(fd_id), roles.get(ac_id)) == ('counsellor', 'front_desk', 'accounts'), roles)
    check('a teacher cannot add a counsellor (403)', (await t.post(pe + '/staff', json={'phone': x_ph, 'role': 'counsellor'})).status_code == 403)
    check('...nor a front desk add staff at all (403)', (await fd.post(pe + '/staff', json={'phone': x_ph, 'role': 'teacher'})).status_code == 403)
    await a.post(pe + '/staff', json={'phone': x_ph, 'role': 'teacher'})   # a staff invite still waiting
    # ---- each sees its own role and a Today of its own
    for cl, role in ((c, 'counsellor'), (fd, 'front_desk'), (ac, 'accounts')):
        inst, td = body(await cl.get(base)), body(await cl.get(base + '/today'))
        check(f'{role}: the institute opens with that role; Today has no classes and no manager desk', inst['role'] == role and td['role'] == role
              and td['classes'] == [] and 'setup' not in td and 'unmarked' not in td and 'limits' not in inst, {k: td.get(k) for k in ('role', 'classes')})
    check("the counsellor's Today counts follow-ups; the front desk's does not", 'followups' in body(await c.get(base + '/today')) and 'followups' not in body(await fd.get(base + '/today')))
    # ---- the students' desk: counsellor and front desk
    for cl, role in ((c, 'counsellor'), (fd, 'front_desk')):
        check(f'{role}: the student list opens (200), the staff list does not (403)', await codes(cl, pe + '?kind=students') == 200 and await codes(cl, pe + '?kind=staff') == 403)
        pend = body(await cl.get(pe + '/pending'))
        check(f"{role}: waiting invites show students only (no staff numbers)", all(i['role'] == 'student' for i in pend['invites']) and pend['can_manage'] is False, pend['invites'])
        check(f'{role}: setup reads (batches for the pages) but cannot change it', body(await cl.get(su))['can_manage'] is False
              and (await cl.post(su + '/batches', json={'name': 'Night ' + role, 'course_id': course['id']})).status_code == 403)
    r = await fd.post(pe + '/students', json={'phone': s3_ph, 'batch_ids': [eb['id']], 'label': 'TEST Kabir Rao'})
    check('the front desk adds a student by number', r.status_code == 200, r.text[:200])
    staff_inv = next(i for i in body(await a.get(pe + '/pending'))['invites'] if i['role'] == 'teacher')
    check("the front desk cannot cancel a staff invite (404)", (await fd.delete(f"{pe}/invites/{staff_inv['id']}")).status_code == 404)
    check('the counsellor renames a student (200) but not a teacher (403)', (await c.patch(f'{pe}/members/{s1_id}', json={'label': 'TEST Riya S'})).status_code == 200
          and (await c.patch(f'{pe}/members/{t_id}', json={'label': 'X'})).status_code == 403)
    check('...and cannot change anyone\'s role (403)', (await c.patch(f'{pe}/members/{t_id}', json={'role': 'manager'})).status_code == 403)
    check('the counsellor moves a student to Evening too (200)', (await c.put(f'{pe}/members/{s1_id}/batches', json={'batch_ids': [mb['id'], eb['id']]})).status_code == 200)
    check('neither can remove a student or change join approval (403)', (await fd.post(f'{pe}/members/{s1_id}/remove')).status_code == 403
          and (await c.put(pe + '/settings', json={'join_approval': True})).status_code == 403)
    imp = await fd.post(pe + '/import', files={'file': ('list.csv', b'Phone,Name,Batch\n9876500011,TEST A,Morning\n', 'text/csv')})
    check('the front desk reads an Excel list of students (200)', imp.status_code == 200, imp.text[:200])
    check('the front desk makes a parent code (200)', (await fd.post(f'{base}/parents/students/{s1_id}/code')).status_code == 200)
    # ---- what each may not open
    check('counsellor: follow-ups (200, no refresh) and attendance (200); not fees, papers, Work, Drive uploads', await codes(c, base + '/followups') == 200
          and body(await c.get(base + '/followups'))['can_refresh'] is False and await codes(c, f"{base}/attendance/batches/{mb['id']}") == 200
          and await codes(c, base + '/fees/dues') == 403 and await codes(c, base + '/papers') == 403 and await codes(c, base + '/releases') == 403)
    check('front desk: no follow-ups, attendance, fees or papers (403)', [await codes(fd, u) for u in (base + '/followups', f"{base}/attendance/batches/{mb['id']}",
          base + '/fees/dues', base + '/papers')] == [403, 403, 403, 403])
    check('both see the timetable', await codes(c, f'{base}/timetable/week?start={TT.ist_now().date().isoformat()}') == 200
          and await codes(fd, f'{base}/timetable/week?start={TT.ist_now().date().isoformat()}') == 200)
    check('accounts: fees open (200)', await codes(ac, base + '/fees/dues') == 200 and await codes(ac, base + '/fees/book') == 200)
    check('accounts: the student list opens only to reach fees (200); staff list and waiting invites do not (403)', await codes(ac, pe + '?kind=students') == 200
          and await codes(ac, pe + '?kind=staff') == 403 and await codes(ac, pe + '/pending') == 403
          and (await ac.post(pe + '/students', json={'phone': '9876500012', 'batch_ids': [mb['id']]})).status_code == 403
          and (await ac.put(f'{pe}/members/{s1_id}/batches', json={'batch_ids': [mb['id']]})).status_code == 403)
    check('accounts: no timetable, follow-ups, attendance, papers or parent codes', [await codes(ac, u) for u in (f'{base}/timetable/week?start=2026-01-05',
          base + '/followups', f"{base}/attendance/batches/{mb['id']}", base + '/papers')] == [403, 403, 403, 403]
          and (await ac.post(f'{base}/parents/students/{s1_id}/code')).status_code == 403)
    plan = await ac.post(base + '/fees/plans', json={'name': 'JEE 2027 fees', 'scope': 'batch', 'scope_id': mb['id'], 'instalments': [{'label': 'First', 'amount': 10000.0, 'due_on': '2027-01-10'}]})
    check('accounts makes a fee plan (200)', plan.status_code == 200, plan.text[:300])
    check('teachers still see no fees and no people (403)', await codes(t, base + '/fees/dues') == 403 and await codes(t, pe + '?kind=students') == 403)
    check('the drive shows nothing to the new roles', body(await ac.get(base + '/drive'))['items'] == [] if (await ac.get(base + '/drive')).status_code == 200 else True)
    # ---- role changes and the switch Off
    check('the owner makes the teacher a counsellor (200) and back (200)', (await a.patch(f'{pe}/members/{t_id}', json={'role': 'counsellor'})).status_code == 200
          and (await a.patch(f'{pe}/members/{t_id}', json={'role': 'teacher'})).status_code == 200)
    await part(own, 'roles', False)
    check('switch Off: the counsellor\'s institute closes (404) and leaves "my institutes"', await codes(c, base) == 404
          and iid not in [i['id'] for i in body(await c.get('/api/institutes/mine'))['items']])
    check('...accounts loses fees too (404)', await codes(ac, base + '/fees/dues') == 404)
    check('...the owner cannot make anyone a counsellor (404)', (await a.patch(f'{pe}/members/{t_id}', json={'role': 'counsellor'})).status_code == 404)
    check('...the teacher and the student are untouched', await codes(t, base) == 200 and await codes(s1, base) == 200)
    await part(own, 'roles', True)
    check('switch On again: the counsellor is back with all records', await codes(c, base) == 200 and body(await c.get(base))['role'] == 'counsellor')
    check('the audit keeps the role invites', await S.logbook.count_documents({'institute_id': iid, 'what': {'$in': ['counsellor invited', 'front_desk invited', 'accounts invited']}}) == 3)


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
