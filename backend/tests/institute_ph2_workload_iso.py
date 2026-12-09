"""TEST-ONLY: Run Your Institute Phase 2 pocket 6 (teacher workload report, calendar export) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_ph2_workload_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end)."""
import asyncio, io, sys, uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check, client  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from openpyxl import load_workbook  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_calendar as CA, inst_cover as CV, inst_setup as T, inst_store as S, inst_timetable as TT  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


async def cls(iid, d, start, mins, batch, subject, teacher, **extra):
    c = {'id': str(uuid.uuid4()), 'institute_id': iid, 'series_id': None, 'date': d, 'start': start, 'end': start + mins, 'batch_id': batch, 'subject_id': subject,
         'teacher_id': teacher, 'room_id': None, 'status': 'scheduled', 'edited': False, 'created_at': 0, 'by': teacher, **extra}
    await TT.classes.insert_one(dict(c))
    return c['id']


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    (a, _, _), (t1, t1_id, t1_ph), (t2, t2_id, t2_ph), (t3, t3_id, t3_ph), (co, _, co_ph), (s1, s1_id, _), (x, _, _) = [await user() for _ in range(7)]
    for c, n in ((t1, 'TEST Mehta Sir'), (t2, 'TEST Rao Madam'), (t3, 'TEST Iyer Sir')):
        await c.put('/api/profile/display-name', json={'name': n})
    anon = client()
    iid = body(await a.post('/api/institutes', json={'name': 'Workload Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, wl, ca = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'workload', 'calendar'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    che = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    room = body(await a.post(su + '/rooms', json={'name': 'Room 101'}))['item']
    for ph, c in ((t1_ph, t1), (t2_ph, t2), (t3_ph, t3)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await part(own, 'roles', True)
    await a.post(pe + '/staff', json={'phone': co_ph, 'role': 'counsellor'}); await co.get('/api/institutes/mine')
    await s1.post('/api/institutes/join', json={'code': mb['code']})
    q = f'?start={day(-10)}&end={day(10)}'
    check('switch Off: workload and calendar closed (404)', (await a.get(wl + q)).status_code == 404 and (await t1.get(ca)).status_code == 404)
    await part(own, 'workload', True)
    # ---- the classes
    m, p_, c_ = mb['id'], phy['id'], che['id']
    k1 = await cls(iid, day(-3), 540, 60, m, p_, t1_id, attendance_at=1, room_id=room['id'], topic='Kinematics, part 2')
    k2 = await cls(iid, day(-3), 660, 60, m, c_, t1_id)
    ks = await cls(iid, day(-2), 540, 90, m, p_, t2_id, substitute_for=t1_id, absent_teacher_id=t1_id, attendance_at=1)
    kc = await cls(iid, day(-1), 540, 60, m, p_, t1_id, status='cancelled', cancel_reason='Unit test day')
    ku = await cls(iid, day(1), 540, 60, m, p_, t1_id, uncovered=True, absent_teacher_id=t1_id)
    ka = await cls(iid, day(2), 540, 60, m, p_, t1_id)
    kh = await cls(iid, day(-4), 540, 60, m, p_, t1_id, series_id='s1')
    ke = await cls(iid, day(-3), 1080, 120, eb['id'], c_, t2_id, attendance_at=1)
    await cls(iid, day(-40), 540, 60, m, p_, t1_id)
    await T.calendar.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'kind': 'holiday', 'status': 'active', 'name': 'Diwali, the festival', 'start': day(-4), 'end': day(-4)})
    await CV.leaves.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'teacher_id': t1_id, 'from_date': day(-2), 'to_date': day(-1), 'class_id': None, 'status': 'active'})
    await CV.leaves.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'teacher_id': t1_id, 'from_date': day(-30), 'to_date': day(-12), 'class_id': None, 'status': 'active'})
    # ---- workload
    r = await a.get(wl + q)
    d = body(r)
    rows = {x['id']: x for x in d['rows']}
    check('the owner sees every teacher, by name, Iyer with an empty row', r.status_code == 200 and [x['name'] for x in d['rows']] == ['TEST Iyer Sir', 'TEST Mehta Sir', 'TEST Rao Madam']
          and rows[t3_id]['held'] == 0 and d['all'] is True, r.text[:300])
    w1, w2 = rows[t1_id], rows[t2_id]
    check('Mehta: 2 held (2 h), 1 ahead, 1 covered by others, 2 leave days, 1 cancelled, 1 uncovered, 1 not marked',
          (w1['held'], w1['hours'], w1['ahead'], w1['covered_by_others'], w1['leave_days'], w1['cancelled'], w1['uncovered'], w1['unmarked']) == (2, 2.0, 1, 1, 2, 1, 1, 1), w1)
    check('...the class on the holiday and the class 40 days ago are not counted; hours by subject', w1['subjects'] == [{'name': 'Chemistry', 'hours': 1.0}, {'name': 'Physics', 'hours': 1.0}]
          or w1['subjects'] == [{'name': 'Physics', 'hours': 1.0}, {'name': 'Chemistry', 'hours': 1.0}], w1['subjects'])
    check('Rao: 2 held (3.5 h), 1 taken for Mehta, batches Morning 1 and Evening 1', (w2['held'], w2['hours'], w2['took_for_others']) == (2, 3.5, 1)
          and sorted((b['name'], b['classes']) for b in w2['batches']) == [('Evening', 1), ('Morning', 1)], w2)
    check('totals: 4 held, 5.5 hours', (d['totals']['held'], d['totals']['hours']) == (4, 5.5), d['totals'])
    mine = body(await t1.get(wl + q))
    check('a teacher sees only his own row', mine['all'] is False and [x['id'] for x in mine['rows']] == [t1_id] and mine['rows'][0]['held'] == 2)
    check('...Iyer sees his empty row', [x['held'] for x in body(await t3.get(wl + q))['rows']] == [0])
    for who, c, code in (('the counsellor', co, 403), ('a student', s1, 403), ('an outsider', x, 404)):
        check(f'{who} cannot read workload ({code})', (await c.get(wl + q)).status_code == code)
    check('a bad period is refused (422)', (await a.get(f'{wl}?start={day(2)}&end={day(1)}')).status_code == 422)
    xl = await a.get(wl + '/excel' + q)
    ws = load_workbook(io.BytesIO(xl.content)).active
    vals = [[c.value for c in row] for row in ws.iter_rows()]
    check('Excel: title, heading, a row per teacher', xl.status_code == 200 and vals[1][:3] == ['Teacher', 'Classes held', 'Hours'] and len(vals) == 5
          and vals[3][:3] == ['TEST Mehta Sir', 2, 2.0], vals[:4])
    check("a teacher cannot download everyone's workload (403)", (await t1.get(wl + '/excel' + q)).status_code == 403)
    # ---- calendar file
    st = body(await s1.get(ca))
    check('calendar: a student has no link yet and cannot choose all classes', st['link'] is None and st['can_all'] is False)
    check('the owner can choose all classes', body(await a.get(ca))['can_all'] is True)
    f1 = await t1.get(ca + '/file.ics')
    ics = f1.content.decode()
    check("Mehta's file: a calendar with his classes in the window", f1.status_code == 200 and f1.headers['content-type'].startswith('text/calendar') and ics.startswith('BEGIN:VCALENDAR')
          and all(f'UID:{k}@jeelive.ai' in ics for k in (k1, k2, kc, ku, ka)), ics[:300])
    check('...not the class he did not take, nor the one hidden by the holiday, nor 40 days ago', all(f'UID:{k}@jeelive.ai' not in ics for k in (ks, kh, ke)))
    check('...the cancelled class is marked cancelled; room, topic and the holiday are there', 'SUMMARY:Cancelled: Physics · Morning' in ics and 'STATUS:CANCELLED' in ics
          and 'LOCATION:Room 101' in ics and 'Topic: Kinematics\\, part 2' in ics and 'SUMMARY:Holiday: Diwali\\, the festival' in ics)
    check('...lines end with CRLF and none is longer than 75 bytes', '\r\n' in ics and all(len(line.encode()) <= 75 for line in ics.split('\r\n')))
    check('...times in UTC (9:00 IST is 03:30Z)', f"DTSTART:{day(-3).replace('-', '')}T033000Z" in ics)
    fs = (await s1.get(ca + '/file.ics')).content.decode()
    check("Riya's file: every Morning class (Rao's too), no Evening class", all(f'UID:{k}@jeelive.ai' in fs for k in (k1, ks, ka)) and f'UID:{ke}@jeelive.ai' not in fs)
    check('a student cannot ask for all classes (403)', (await s1.get(ca + '/file.ics?scope=all')).status_code == 403)
    fa = (await a.get(ca + '/file.ics?scope=all')).content.decode()
    check("the owner's all-classes file has the Evening class too", f'UID:{ke}@jeelive.ai' in fa and f'UID:{ks}@jeelive.ai' in fa)
    # ---- the private link
    r = await t1.post(ca + '/link', json={'scope': 'mine'})
    path1 = body(r)['path']
    feed = await anon.get(path1)
    check('Mehta makes a link; anyone holding it (a calendar app) gets his classes', r.status_code == 200 and feed.status_code == 200 and f'UID:{k1}@jeelive.ai' in feed.content.decode())
    tok = path1.split('/')[-1][:-4]
    doc = await CA.feeds.find_one({'user_id': t1_id, 'status': 'active'})
    check('only a hash of the link is kept', doc and tok not in str(doc) and doc['token_hash'] == CA._hash(tok))
    check('the state says a link is working', body(await t1.get(ca))['link']['scope'] == 'mine')
    path2 = body(await t1.post(ca + '/link', json={'scope': 'mine'}))['path']
    check('a new link stops the old one (404) and works itself', (await anon.get(path1)).status_code == 404 and (await anon.get(path2)).status_code == 200)
    check('a teacher cannot make an all-classes link (403)', (await t1.post(ca + '/link', json={'scope': 'all'})).status_code == 403)
    await t1.post(ca + '/stop', json={})
    check('Stop ends it (404); stopping again says there is none (409)', (await anon.get(path2)).status_code == 404 and (await t1.post(ca + '/stop', json={})).status_code == 409)
    check('a made-up link is 404 and a malformed one is refused', (await anon.get('/api/calendar/' + 'A' * 48 + '.ics')).status_code == 404
          and (await anon.get('/api/calendar/short.ics')).status_code in (404, 422))
    sp = body(await s1.post(ca + '/link', json={'scope': 'mine'}))['path']
    cp = body(await co.post(ca + '/link', json={'scope': 'all'}))['path']
    check("Riya's and the counsellor's links work", (await anon.get(sp)).status_code == 200 and (await anon.get(cp)).status_code == 200)
    await part(own, 'roles', False)
    check("with More staff roles Off, the counsellor's link stops (404)", (await anon.get(cp)).status_code == 404)
    await part(own, 'roles', True)
    await a.post(f'{pe}/members/{s1_id}/remove', json={})
    check("Riya removed from the institute: her link stops (404)", (await anon.get(sp)).status_code == 404)
    await part(own, 'workload', False)
    check('switch Off: every link stops (404)', (await anon.get(cp)).status_code == 404)
    check('the classes, leaves and holidays are untouched', await TT.classes.count_documents({'institute_id': iid}) == 9 and await CV.leaves.count_documents({'institute_id': iid}) == 2)
    await anon.aclose()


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
