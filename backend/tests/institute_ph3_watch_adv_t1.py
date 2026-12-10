"""TEST-ONLY T1 adversarial (10 Dec 2026) for the chapter Watch List / Remind. Disposable DB dropped at the end.
Run: cd /app/backend && timeout 250 python -u tests/institute_ph3_watch_adv_t1.py"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_notices as NO, inst_online as OL, inst_store as S  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


async def main():
    assert not H.leftover_real_handles()
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    for k in S.PARTS:
        await part(own, k, True)
    a, a_id, _ = await user()
    people = [await user() for _ in range(9)]
    (mg, mg_id, mg_ph), (t, t_id, t_ph), (t2, t2_id, t2_ph), (co, _, co_ph), (fd, _, fd_ph), (ac, _, ac_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _) = people
    iid = body(await a.post('/api/institutes', json={'name': 'Adv Academy', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, ol = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'online'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    A_ = body(await a.post(su + '/batches', json={'name': 'A', 'course_id': course['id']}))['item']
    B_ = body(await a.post(su + '/batches', json={'name': 'B', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for c, ph, role in ((mg, mg_ph, 'manager'), (t, t_ph, 'teacher'), (t2, t2_ph, 'teacher'), (co, co_ph, 'counsellor'), (fd, fd_ph, 'front_desk'), (ac, ac_ph, 'accounts')):
        r = await a.post(pe + '/staff', json={'phone': ph, 'role': role})
        if r.status_code != 200:
            print('INFO staff add', role, r.status_code, r.text[:150])
        await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': A_['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await a.put(su + '/assignments', json={'batch_id': B_['id'], 'subject_id': phy['id'], 'teacher_ids': [t2_id]})
    for c in (s1, s2):
        await c.post('/api/institutes/join', json={'code': A_['code']})
    await s3.post('/api/institutes/join', json={'code': B_['code']})
    await part(own, 'video', True)
    sub = phy['id']
    r1 = await t.post(ol + '/lectures', json={'title': 'A rot', 'url': 'https://vimeo.com/211111111', 'batch_ids': [A_['id']], 'chapter': 'Rotational Motion', 'subject_id': sub})
    r2 = await t2.post(ol + '/lectures', json={'title': 'B rot', 'url': 'https://vimeo.com/211111112', 'batch_ids': [B_['id']], 'chapter': '  ROTATIONAL   motion ', 'subject_id': sub})
    check('setup: lectures added', r1.status_code == 200 and r2.status_code == 200, (r1.text[:150], r2.text[:150]))
    rx = await t.post(ol + '/lectures', json={'title': 'T into B', 'url': 'https://vimeo.com/211111113', 'batch_ids': [B_['id']], 'chapter': 'Optics', 'subject_id': sub})
    print('INFO teacher A adding a lecture to batch B:', rx.status_code, rx.text[:150])
    W = lambda ch: f"{ol}/course/chapter/students?subject={sub}&chapter={ch}"  # noqa: E731

    v = body(await t.get(W('rotational%20motion')))
    check('teacher of A sees only A students even when B shares the chapter (variant spelling)', sorted(s['id'] for s in v['students']) == sorted([s1_id, s2_id]), v.get('students'))
    v = body(await mg.get(W('Rotational%20Motion')))
    check('manager: one chapter across case/space variants, all 3 students, each total 1', sorted(s['id'] for s in v['students']) == sorted([s1_id, s2_id, s3_id])
          and all(s['total'] == 1 for s in v['students']), v.get('students'))
    if rx.status_code == 200:
        r = await t.get(W('Optics'))
        ids = [s['id'] for s in body(r).get('students', [])] if r.status_code == 200 else []
        check("teacher who added a lecture to a batch he doesn't teach: doesn't see that batch's students", s3_id not in ids, (r.status_code, ids))
        rr = await t.post(ol + '/course/chapter/remind', json={'subject': sub, 'chapter': 'Optics'})
        check("...and cannot remind them", rr.status_code in (403, 404, 409) and await NO.notices.count_documents({'kind': 'reminder', 'user_ids': s3_id}) == 0, rr.text[:150])
    for name, c in (('counsellor', co), ('front_desk', fd), ('accounts', ac), ('student', s1)):
        g = await c.get(W('Rotational%20Motion'))
        p = await c.post(ol + '/course/chapter/remind', json={'subject': sub, 'chapter': 'Rotational Motion'})
        check(f'{name}: list and remind 403', g.status_code == 403 and p.status_code == 403, (g.status_code, p.status_code))

    rm = {'subject': sub, 'chapter': 'rotational motion'}
    got = await asyncio.gather(*[t.post(ol + '/course/chapter/remind', json=rm) for _ in range(5)])
    codes = sorted(x.status_code for x in got)
    n = await NO.notices.count_documents({'kind': 'reminder', 'institute_id': iid})
    check('5 concurrent reminds by the same teacher: one 200, the rest 409, one notice', codes == [200, 409, 409, 409, 409] and n == 1, (codes, n))
    got = await mg.post(ol + '/course/chapter/remind', json={'subject': sub, 'chapter': 'ROTATIONAL MOTION '})
    nn = await NO.notices.find_one({'kind': 'reminder', 'by': mg_id}) or {}
    check('manager with another spelling the same day: only s3 (A students already reminded)', got.status_code == 200 and nn.get('user_ids') == [s3_id], (got.text[:150], nn.get('user_ids')))
    lst = lambda c: c.get(f'/api/institutes/{iid}/notices')  # noqa: E731
    vis = {}
    for name, c in (('s1', s1), ('s2', s2), ('s3', s3), ('t2', t2), ('t', t), ('mg', mg)):
        r = await lst(c)
        vis[name] = sum(1 for x in (body(r).get('items') or []) if x.get('kind') == 'reminder') if r.status_code == 200 else f'HTTP{r.status_code}'
    print('INFO reminder notices visible:', vis)
    check('reminder visible to its own students only (s1,s2: 1; s3: 1 from manager), not to the other teacher t2', vis['s1'] == 1 and vis['s2'] == 1 and vis['s3'] == 1
          and vis['t2'] in (0,), vis)
    check('author teacher and manager can see reminders', (vis['t'] or 0) >= 1 and (vis['mg'] or 0) >= 2, vis)
    ch = (await OL._child_hook(iid, s3_id))['lectures']['week']
    check("s3's parent hook: only B's lectures", [x['title'] for x in ch['list']] in (['B rot'], ['B rot', 'T into B'], ['T into B', 'B rot']) and 'A rot' not in [x['title'] for x in ch['list']], ch)
    await part(own, 'video', False)
    check('video Off: 404', (await mg.get(W('Rotational%20Motion'))).status_code == 404)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


asyncio.run(run())
