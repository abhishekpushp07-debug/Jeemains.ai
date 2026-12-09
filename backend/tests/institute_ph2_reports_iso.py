"""TEST-ONLY: Run Your Institute Phase 2 pocket 4 (reports and report cards) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_ph2_reports_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end)."""
import asyncio, io, sys, time, uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p8_iso import INT, MCQ, take  # noqa: E402
import fitz  # noqa: E402
from openpyxl import load_workbook  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_homework as HW, inst_store as S, inst_timetable as TT, inst_today as TD, inst_work as WK  # noqa: E402
from tejas.db import attempts  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


def text(raw):
    with fitz.open(stream=raw, filetype='pdf') as d:
        return d.page_count, ' '.join(p.get_text() for p in d)


async def mark(iid, sid, bid, sub, status, n, on):
    for _ in range(n):
        await TD.attendance.insert_one({'class_id': uuid.uuid4().hex, 'user_id': sid, 'status': status, 'institute_id': iid, 'batch_id': bid, 'subject_id': sub, 'date': on})


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (t, t_id, t_ph), (t2, _, t2_ph), (co, _, co_ph), (ac, _, ac_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _), (p1, _, _), (x, _, _) = [await user() for _ in range(9)]
    for c, n in ((s1, 'TEST Riya Sharma'), (s2, 'TEST Aman Verma'), (s3, 'TEST Kabir Rao')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Report Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, of, rel, pa, fe, rp = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'offline', 'releases', 'papers', 'fees', 'reports'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    nb = body(await a.post(su + '/batches', json={'name': 'Empty', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    che = body(await a.post(su + '/subjects', json={'name': 'Chemistry'}))['item']
    for ph, c in ((t_ph, t), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await part(own, 'roles', True)
    for ph, c, role in ((co_ph, co, 'counsellor'), (ac_ph, ac, 'accounts')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    for c, b in ((s1, mb), (s2, mb), (s3, eb)):
        await c.post('/api/institutes/join', json={'code': b['code']})
    mrep = f"{rp}/batches/{mb['id']}?start={day(-29)}&end={day(0)}"
    check('reports Off: refused (404)', (await a.get(mrep)).status_code == 404)
    await part(own, 'reports', True)
    # ---- the records a report reads
    await mark(iid, s1_id, mb['id'], phy['id'], 'present', 4, day(-3)); await mark(iid, s1_id, mb['id'], che['id'], 'late', 1, day(-2))
    await mark(iid, s1_id, mb['id'], che['id'], 'absent', 1, day(-1)); await mark(iid, s1_id, mb['id'], phy['id'], 'absent', 3, day(-50))
    await mark(iid, s2_id, mb['id'], phy['id'], 'present', 2, day(-3)); await mark(iid, s2_id, mb['id'], phy['id'], 'absent', 2, day(-2))
    await mark(iid, s2_id, mb['id'], phy['id'], 'excused', 1, day(-1)); await mark(iid, s3_id, eb['id'], phy['id'], 'absent', 5, day(-1))
    pid = body(await t.post(pa, json={'title': 'Report paper', 'subject': 'Physics'}))['item']['id']
    await t.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1}); await t.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 2})
    now = int(time.time())
    dpp = body(await t.post(rel, json={'kind': 'dpp', 'title': 'DPP 1 Kinematics', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now + 3600}))['item']
    r1, sub = await take(s1, dpp['id'], ['B', '1'])
    await s1.get(f"/api/attempts/{body(r1)['id']}/results")
    await WK.releases.update_one({'id': dpp['id']}, {'$set': {'due_at': now - 60}})
    riya_pct = (await attempts.find_one({'id': body(r1)['id']}))['summary']['percentage']
    await t.post(rel, json={'kind': 'dpp', 'title': 'DPP 2 still open', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now + 7200})
    await part(own, 'omr', True)
    new = {'title': 'Unit test 3', 'held_on': day(-5), 'batch_ids': [mb['id']], 'subjects': [{'name': 'Physics', 'max': 100}, {'name': 'Chemistry', 'max': 100}]}
    ot = body(await a.post(of, json=new))['item']
    await a.put(f"{of}/{ot['id']}/marks", json={'rows': [{'user_id': s1_id, 'marks': [72, 65]}, {'user_id': s2_id, 'absent': True}]})
    await a.post(f"{of}/{ot['id']}/publish", json={'on': True})
    hid = body(await a.post(of, json={**new, 'title': 'Hidden test'}))['item']['id']
    await a.put(f"{of}/{hid}/marks", json={'rows': [{'user_id': s1_id, 'marks': [1, 1]}]})
    await part(own, 'homework', True)
    for h, due in (('h1', now - 3600), ('h2', now + 86400)):
        await HW.homework.insert_one({'id': h + iid[:8], 'institute_id': iid, 'status': 'active', 'title': h, 'batch_ids': [mb['id']], 'due_at': due, 'late': False, 'out_of': 10})
    await HW.subs.insert_one({'id': uuid.uuid4().hex, 'homework_id': 'h1' + iid[:8], 'user_id': s1_id, 'status': 'checked', 'marks': 8})
    await part(own, 'fees', True)
    plan = body(await a.post(fe + '/plans', json={'name': 'Morning plan', 'scope': 'batch', 'scope_id': mb['id'],
                                                  'instalments': [{'label': 'Admission', 'due_on': day(-10), 'amount': 10000}, {'label': 'Term 1', 'due_on': day(30), 'amount': 20000}]}))['item']
    await a.post(f'{fe}/students/{s1_id}/accounts', json={'plan_id': plan['id']})
    acc = await institute.inst_fees.accounts.find_one({'student_id': s1_id})
    await a.post(f"{fe}/accounts/{acc['id']}/payments", json={'amount': 4000, 'way': 'cash', 'reference': '', 'paid_on': day(0), 'note': '', 'request_id': uuid.uuid4().hex,
                                                             'revision': acc.get('revision', 1)})
    logs = await S.logbook.count_documents({'institute_id': iid})
    # ---- the batch report
    r = await a.get(mrep)
    d = body(r)
    rows = {x['id']: x for x in d['rows']}
    check('the owner reads the Morning report: 2 students by name, fees shown', r.status_code == 200 and [x['name'] for x in d['rows']] == ['TEST Aman Verma', 'TEST Riya Sharma']
          and d['fees'] is True, r.text[:300])
    at1, at2 = rows[s1_id]['attendance'], rows[s2_id]['attendance']
    check('Riya: 4 present, 1 late, 1 absent in the last 30 days (the 3 older absences left out)', (at1['present'], at1['late'], at1['absent'], at1['percent'])
          == (4, 1, 1, TD.pct({'present': 4, 'late': 1, 'absent': 1})), at1)
    check('Aman: 2 present, 2 absent, 1 excused -> 50% (excused does not count)', (at2['present'], at2['absent'], at2['excused'], at2['percent']) == (2, 2, 1, 50), at2)
    w1, w2 = rows[s1_id]['work'], rows[s2_id]['work']
    check('online: Riya did the closed DPP (her score), the open DPP is not counted yet', (w1['given'], w1['done'], w1['missed'], w1['average']) == (1, 1, 0, round(riya_pct, 1)), w1)
    check('...Aman missed it, no average', (w2['given'], w2['done'], w2['missed'], w2['average']) == (1, 0, 1, None), w2)
    o1, o2 = rows[s1_id]['offline'], rows[s2_id]['offline']
    check('offline: Riya 137/200 = 68.5%; the unpublished test is left out', (o1['count'], o1['average']) == (1, 68.5), o1)
    check('...Aman absent, no average', (o2['count'], o2['absent'], o2['average']) == (1, 1, None), o2)
    h1, h2 = rows[s1_id]['homework'], rows[s2_id]['homework']
    check('homework: Riya handed in and got 8/10 (80%); the homework still open is not counted', (h1['given'], h1['handed'], h1['checked'], h1['average']) == (1, 1, 1, 80.0), h1)
    check('...Aman given 1, handed none', (h2['given'], h2['handed']) == (1, 0), h2)
    check('fees: Riya owes Rs. 30,000, paid 4,000, 26,000 left, 6,000 overdue', rows[s1_id]['fees'] == {'net': 3000000, 'paid': 400000, 'balance': 2600000, 'overdue': 600000},
          rows[s1_id]['fees'])
    check('batch averages: attendance 67.5, online the DPP score, offline 68.5', (d['batch_average']['attendance'], d['batch_average']['offline'])
          == (round((at1['percent'] + 50) / 2, 1), 68.5), d['batch_average'])
    wide = body(await a.get(f"{rp}/batches/{mb['id']}?start={day(-60)}&end={day(5)}"))
    check('a 60-day period takes in the older absences; an end after today stops at today', {x['id']: x for x in wide['rows']}[s1_id]['attendance']['absent'] == 4
          and wide['end'] == day(0), wide['end'])
    for q, why in ((f'start={day(-1)}&end={day(-3)}', 'start after end'), (f'start={day(-500)}&end={day(0)}', 'more than 400 days'), ('start=2026-13-01&end=2026-12-01', 'a bad date')):
        check(f'a period with {why} is refused (422)', (await a.get(f"{rp}/batches/{mb['id']}?{q}")).status_code == 422)
    check('a batch of another institute is refused (404)', (await a.get(f"{rp}/batches/{uuid.uuid4()}?start={day(-1)}&end={day(0)}")).status_code == 404)
    # ---- who may read it
    tr = await t.get(mrep)
    check("the batch's teacher reads it, without fees", tr.status_code == 200 and body(tr)['fees'] is False and 'fees' not in body(tr)['rows'][0], tr.text[:200])
    check('a teacher cannot read a batch he does not teach (403)', (await t.get(f"{rp}/batches/{eb['id']}?start={day(-1)}&end={day(0)}")).status_code == 403
          and (await t2.get(mrep)).status_code == 403)
    cr = await co.get(mrep)
    check('the counsellor reads every batch, without fees', cr.status_code == 200 and body(cr)['fees'] is False and 'fees' not in body(cr)['rows'][0])
    for who, c, code in (('accounts', ac, 403), ('a student', s1, 403), ('an outsider', x, 404)):
        check(f'{who} cannot read a batch report ({code})', (await c.get(mrep)).status_code == code)
    await part(own, 'roles', False)
    check('with More staff roles Off, the counsellor is shut out (404)', (await co.get(mrep)).status_code == 404)
    await part(own, 'roles', True)
    # ---- Excel
    xl = await a.get(f"{rp}/batches/{mb['id']}/excel?start={day(-29)}&end={day(0)}")
    ws = load_workbook(io.BytesIO(xl.content)).active
    vals = [[c.value for c in row] for row in ws.iter_rows()]
    check('Excel: a title, a heading row with fee columns, a row per student', xl.status_code == 200 and len(vals) == 4 and vals[1][0] == 'Student' and 'Balance (Rs.)' in vals[1]
          and vals[3][0] == 'TEST Riya Sharma' and vals[3][vals[1].index('Balance (Rs.)')] == 26000, vals[:2])
    tx = await t.get(f"{rp}/batches/{mb['id']}/excel?start={day(-29)}&end={day(0)}")
    check("the teacher's Excel has no fee columns", tx.status_code == 200 and 'Balance (Rs.)' not in [c.value for c in load_workbook(io.BytesIO(tx.content)).active[2]])
    # ---- report cards
    card = f"{rp}/students/{s1_id}/card?start={day(-29)}&end={day(0)}"
    r = await s1.get(card)
    Path('/tmp/rp_card.pdf').write_bytes(r.content)
    n, txt = text(r.content)
    check('Riya downloads her own report card (A4 PDF)', r.status_code == 200 and r.headers['content-type'] == 'application/pdf' and r.content[:4] == b'%PDF', r.text[:200])
    for bit in ('TEST Riya Sharma', 'Report Classes', 'Attendance', 'DPP 1 Kinematics', 'Unit test 3', '68.5', 'Homework', 'Fees', 'Morning'):
        check(f'her card shows "{bit}"', bit in txt, txt[:300])
    check('her card leaves out what is not hers or not published', 'Hidden test' not in txt and 'TEST Aman' not in txt and 'DPP 2 still open' not in txt)
    check("Riya cannot download Aman's card (404)", (await s1.get(f"{rp}/students/{s2_id}/card?start={day(-29)}&end={day(0)}")).status_code == 404)
    tc = await t.get(card)
    check("the teacher's copy has no fees", tc.status_code == 200 and 'Fees' not in text(tc.content)[1] and 'TEST Riya Sharma' in text(tc.content)[1])
    check('a teacher of neither batch cannot (404), nor accounts, nor an outsider', all([(await c.get(card)).status_code == 404 for c in (t2, ac, x)]))
    check("the teacher cannot open Kabir's card (Evening) (404)", (await t.get(f"{rp}/students/{s3_id}/card?start={day(-29)}&end={day(0)}")).status_code == 404)
    check('the counsellor can, without fees', (await co.get(card)).status_code == 200 and 'Fees' not in text((await co.get(card)).content)[1])
    check('reading reports, Excel and cards wrote nothing to the logbook', await S.logbook.count_documents({'institute_id': iid}) == logs)
    # ---- a student in two batches: the card's scope
    await a.put(f'{pe}/members/{s1_id}/batches', json={'batch_ids': [mb['id'], eb['id']]})
    await mark(iid, s1_id, eb['id'], phy['id'], 'absent', 5, day(-1))
    ocard = text((await a.get(card)).content)[1]
    check("the owner's card covers both her batches (5 more absences from Evening)", 'Absent 6' in ocard and 'Evening' in ocard, ocard[:400])
    tcard = text((await t.get(card)).content)[1]
    check("the Morning teacher's copy covers only Morning", 'Absent 1' in tcard and 'Evening' not in tcard, tcard[:400])
    rcard = text((await a.get(card + f"&batch={mb['id']}")).content)[1]
    check('a card opened from the Morning report row (?batch=) matches that row', 'Absent 1' in rcard and 'Evening' not in rcard)
    check('?batch= of a batch she is not in is refused (404)', (await a.get(card + f"&batch={nb['id']}")).status_code == 404
          and (await t.get(card + f"&batch={eb['id']}")).status_code == 404)
    fut = await a.get(f"{rp}/batches/{mb['id']}?start={day(1)}&end={day(2)}")
    check('a period starting after today says so (422)', fut.status_code == 422 and 'after today' in fut.text, fut.text[:200])
    await a.put(f'{pe}/members/{s1_id}/batches', json={'batch_ids': [mb['id']]})
    await part(own, 'parents', True)
    code = body(await a.post(f'/api/institutes/{iid}/parents/students/{s1_id}/code'))['code']
    await p1.post('/api/institutes/parents/claim', json={'code': code})
    check("Riya's parent sees the report card button and downloads it", body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}')).get('report_card') is True
          and (await p1.get(card)).status_code == 200)
    check("the parent cannot download another child's card (404)", (await p1.get(f"{rp}/students/{s2_id}/card?start={day(-29)}&end={day(0)}")).status_code == 404)
    bc = await a.get(f"{rp}/batches/{mb['id']}/cards?start={day(-29)}&end={day(0)}")
    bn, bt = text(bc.content)
    Path('/tmp/rp_cards.pdf').write_bytes(bc.content)
    check('all Morning report cards in one PDF: both students, one card each', bc.status_code == 200 and bn >= 2 and 'TEST Aman Verma' in bt and 'TEST Riya Sharma' in bt
          and 'TEST Kabir' not in bt, (bc.status_code, bn))
    check('an empty batch has no cards to make (422)', (await a.get(f"{rp}/batches/{nb['id']}/cards?start={day(-1)}&end={day(0)}")).status_code == 422)
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'Checking a complaint'})
    check('a paused institute: reports closed (423)', (await a.get(mrep)).status_code == 423 and (await s1.get(card)).status_code == 423)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    await part(own, 'reports', False)
    check('switch Off: reports, cards and the parent button go (404)', (await a.get(mrep)).status_code == 404 and (await s1.get(card)).status_code == 404
          and 'report_card' not in body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}')))
    check('the records the reports read are untouched', await TD.attendance.count_documents({'institute_id': iid}) == 24 and sub.status_code in (200, 202))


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
