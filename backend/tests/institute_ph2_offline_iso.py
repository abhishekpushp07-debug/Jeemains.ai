"""TEST-ONLY: Run Your Institute Phase 2 pocket 2 (offline/OMR results from a sheet, makeup tests) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_ph2_offline_iso.py   (MONGO_URL/DB_NAME untouched; only this run's test DB is dropped at the end)."""
import asyncio, io, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p8_iso import INT, MCQ, take  # noqa: E402
from openpyxl import Workbook, load_workbook  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_offline as OF, inst_store as S, inst_timetable as TT, inst_work as WK  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def xlsx(rows):
    wb = Workbook(); ws = wb.active
    for r in rows:
        ws.append(r)
    out = io.BytesIO(); wb.save(out); return out.getvalue()


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (t, t_id, t_ph), (t2, t2_id, t2_ph), (s1, s1_id, _), (s2, s2_id, s2_ph), (s3, s3_id, s3_ph), (p1, _, _) = [await user() for _ in range(6)]
    for c, n in ((s1, 'TEST Riya Sharma'), (s2, 'TEST Aman Verma'), (s3, 'TEST Kabir Rao')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Offline Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, of, rel, pa = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'offline', 'releases', 'papers'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, c in ((t_ph, t), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    for c, b in ((s1, mb), (s2, mb), (s3, eb)):
        await c.post('/api/institutes/join', json={'code': b['code']})
    today = TT.ist_now().date().isoformat()
    # ---- the switch, adding a test
    new = {'title': 'Unit test 3 (OMR)', 'held_on': today, 'batch_ids': [mb['id'], eb['id']], 'subjects': [{'name': 'Physics', 'max': 100}, {'name': 'Chemistry', 'max': 100}]}
    check('offline results Off: refused (404)', (await a.post(of, json=new)).status_code == 404)
    await part(own, 'omr', True)
    check('a teacher cannot add a test for a batch he does not teach (403)', (await t.post(of, json=new)).status_code == 403)
    check('a future date is refused (422)', (await a.post(of, json={**new, 'held_on': '2099-01-01'})).status_code == 422)
    check('two subjects with one name are refused (422)', (await a.post(of, json={**new, 'subjects': [{'name': 'Physics', 'max': 50}] * 2})).status_code == 422)
    r = await a.post(of, json=new)
    ot = body(r)['item']
    check('the owner adds an offline test: 2 subjects, out of 200', r.status_code == 200 and ot['out_of'] == 200 and ot['published'] is False, r.text[:200])
    # ---- the template and the sheet
    tpl = await a.get(f"{of}/{ot['id']}/template")
    ws = load_workbook(io.BytesIO(tpl.content)).active
    head = [c.value for c in ws[1]]
    check("the owner's template lists the 3 students with Student ID, Phone and a column per subject", head == ['Student ID', 'Name', 'Batch', 'Phone', 'Physics (out of 100)',
          'Chemistry (out of 100)', 'Absent (write A)'] and ws.max_row == 4, head)
    tt = await t.get(f"{of}/{ot['id']}/template")
    check("a teacher's template has no phone numbers", tt.status_code == 200 and 'Phone' not in [c.value for c in load_workbook(io.BytesIO(tt.content)).active[1]])
    check('a teacher of neither batch cannot get it (404)', (await t2.get(f"{of}/{ot['id']}/template")).status_code == 404)
    rows = [head, [s1_id[:8], 'Riya', 'Morning', '', 72, 65, ''], ['', 'Aman', 'Morning', s2_ph, '', '', 'A'], ['', '', '', s3_ph, '80.5', '-4', ''],
            ['zzzzzzzz', 'Ghost', 'Morning', '', 50, 50, ''], [s1_id[:8], 'Riya again', '', '', 1, 1, '']]
    sh = await a.post(f"{of}/{ot['id']}/sheet", files={'file': ('omr.xlsx', xlsx(rows), 'application/octet-stream')})
    pv = body(sh)
    st = [(r['row'], r['status'], r.get('absent')) for r in pv['rows']]
    check('the sheet is read (rows as Excel numbers them): by Student ID, by phone, absent "A", an unknown ID, a repeat', st == [(2, 'ok', False), (3, 'ok', True), (4, 'ok', False), (5, 'not_found', None),
          (6, 'repeat', None)], st)
    check('...and its summary: 3 ready (1 absent), 2 problems, nobody missing', pv['summary'] == {'ok': 3, 'absent': 1, 'problems': 2, 'missing': 0}, pv['summary'])
    bad = await a.post(f"{of}/{ot['id']}/sheet", files={'file': ('x.csv', b'Student ID,Physics,Chemistry\n' + s1_id[:8].encode() + b',150,10\n', 'text/csv')})
    check('marks above full marks are shown as a problem', body(bad)['rows'][0]['status'] == 'bad_marks' and 'Physics' in body(bad)['rows'][0]['why'])
    check('a sheet without the subject columns is refused (422)', (await a.post(f"{of}/{ot['id']}/sheet", files={'file': ('x.csv', b'Phone,Total\n9,1\n', 'text/csv')})).status_code == 422)
    check('nothing is saved by reading a sheet', await OF.marks.count_documents({'test_id': ot['id']}) == 0)
    ok = [{'user_id': r['user_id'], 'marks': r['marks'] or [], 'absent': r['absent']} for r in pv['rows'] if r['status'] == 'ok']
    check('a teacher who did not add it cannot save marks (403 or 404)', (await t2.put(f"{of}/{ot['id']}/marks", json={'rows': ok})).status_code in (403, 404))
    check('marks with the wrong count are refused (422)', (await a.put(f"{of}/{ot['id']}/marks", json={'rows': [{'user_id': s1_id, 'marks': [10]}]})).status_code == 422)
    r = await a.put(f"{of}/{ot['id']}/marks", json={'rows': ok})
    check('the owner saves the 3 rows; students see nothing before publishing', r.status_code == 200 and body(r)['saved'] == 3 and body(await s1.get(of + '/mine'))['items'] == [])
    d = body(await a.get(f"{of}/{ot['id']}"))
    rk = {s['id']: (s['rank'], s['batch_rank'], s['total']) for s in d['students']}
    check('ranks: Riya 137 first, Kabir 76.5 second (first in Evening), Aman absent', rk == {s1_id: (1, 1, 137.0), s3_id: (2, 1, 76.5), s2_id: (None, None, None)}, rk)
    check('stats: 3 entered, 2 sat, average 106.75, top 137, Physics average 76.25', (d['stats']['entered'], d['stats']['sat'], d['stats']['average'], d['stats']['top'],
          d['stats']['subjects'][0]) == (3, 2, 106.75, 137.0, 76.25), d['stats'])
    # ---- publish, the student and the parent
    await part(own, 'parents', True)
    code = body(await a.post(f'/api/institutes/{iid}/parents/students/{s1_id}/code'))['code']
    await p1.post('/api/institutes/parents/claim', json={'code': code})
    check("before publishing, Riya's parent sees no offline result", body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}'))['offline_results'] == [])
    check('publishing needs the giver or a manager (403 or 404 for others)', (await t2.post(f"{of}/{ot['id']}/publish", json={'on': True})).status_code in (403, 404))
    await a.post(f"{of}/{ot['id']}/publish", json={'on': True})
    mine = body(await s1.get(of + '/mine'))['items'][0]
    check('Riya sees her marks 72 + 65 = 137, rank 1 of 2, batch rank 1 of 1, average and top', (mine['marks'], mine['total'], mine['rank'], mine['of'], mine['batch_rank'],
          mine['batch_of'], mine['average'], mine['top']) == ([72.0, 65.0], 137.0, 1, 2, 1, 1, 106.75, 137.0), mine)
    check("her parent sees the same result, and no other student's marks", body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}'))['offline_results'][0]['total'] == 137.0
          and 'Kabir' not in str(body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}'))['offline_results']))
    check('Aman sees he was absent', body(await s2.get(of + '/mine'))['items'][0]['absent'] is True)
    check('a student cannot open the staff view (403)', (await s1.get(f"{of}/{ot['id']}")).status_code == 403)
    await a.put(f"{of}/{ot['id']}/marks", json={'rows': [{'user_id': s2_id, 'marks': [50, 50]}]})
    mk = {s['id']: s for s in body(await a.get(f"{of}/{ot['id']}"))['students']}[s2_id]
    check("Aman's makeup marks after publishing: 100, marked makeup, rank 2", mk['total'] == 100.0 and mk['makeup'] is True and mk['rank'] == 2, mk)
    await a.put(f"{of}/{ot['id']}/marks", json={'rows': [{'user_id': s2_id, 'absent': True}]})
    check('marked absent again: the makeup flag goes', {s['id']: s for s in body(await a.get(f"{of}/{ot['id']}"))['students']}[s2_id]['makeup'] is False)
    await a.put(f"{of}/{ot['id']}/marks", json={'rows': [{'user_id': s2_id, 'marks': [50, 50]}]})
    # ---- a one-column OMR export by phone
    one = body(await a.post(of, json={**new, 'title': 'OMR mock', 'subjects': [{'name': 'Total', 'max': 300}]}))['item']
    sh = body(await a.post(f"{of}/{one['id']}/sheet", files={'file': ('omr.csv', f'Roll,Mobile,Score\n1,{s2_ph},212\n2,{s3_ph},AB\n'.encode(), 'text/csv')}))
    check('an OMR export with Mobile and Score columns is read (Score -> Total, AB -> absent)', [(r['status'], r.get('marks'), r.get('absent')) for r in sh['rows']]
          == [('ok', [212.0], False), ('ok', None, True)], sh['rows'])
    tp = body(await t.post(f"{of}/{one['id']}/sheet", files={'file': ('omr.csv', f'Mobile,Score\n{s2_ph},212\n'.encode(), 'text/csv')}))['rows'][0]
    check('a teacher cannot match by phone (so cannot look phones up): not found, with the reason', tp['status'] == 'not_found' and 'owners and managers' in tp['why']
          and 'user_id' not in tp and tp['name'] == '', tp)
    lab = body(await a.post(of, json={**new, 'title': 'Lab + theory', 'subjects': [{'name': 'Physics Lab', 'max': 20}, {'name': 'Physics', 'max': 100}]}))['item']
    hd = ['Student ID', 'Name', 'Batch', 'Physics Lab (out of 20)', 'Physics (out of 100)', 'Absent (write A)']
    lr = body(await a.post(f"{of}/{lab['id']}/sheet", files={'file': ('lab.xlsx', xlsx([hd, [s1_id[:8], '', '', 15, 88, '']]), 'application/octet-stream')}))['rows'][0]
    check("'Physics Lab' and 'Physics' each read their own column (template headings)", lr.get('marks') == [15.0, 88.0], lr)
    lr = body(await a.post(f"{of}/{lab['id']}/sheet", files={'file': ('lab.csv', f'Phone,Physics Lab marks,Physics marks\n{s2_ph},12,70\n'.encode(), 'text/csv')}))['rows'][0]
    check('...and with free headings that only start with the names', lr.get('marks') == [12.0, 70.0], lr)
    # ---- makeup for an online timed test and a DPP
    pid = body(await t.post(pa, json={'title': 'Makeup paper', 'subject': 'Physics'}))['item']['id']
    await t.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1}); await t.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 2})
    now = int(time.time())
    tst = body(await t.post(rel, json={'kind': 'test', 'title': 'Unit test online', 'batch_ids': [mb['id']], 'paper_id': pid, 'start_at': now - 280, 'start_window': 1,
                                       'minutes': 30, 'correct': 4, 'wrong': -1}))['item']
    r1, _ = await take(s1, tst['id'], ['B', '60'])
    check('the batch window has closed: Aman cannot start (409)', r1.status_code == 409)
    mu = f"{rel}/{tst['id']}/makeup"
    check('a teacher of another batch cannot give a makeup (404)', (await t2.post(mu, json={'student_ids': [s2_id], 'start_at': now - 100})).status_code == 404)
    check('a makeup before the batch window closed is refused (422)', (await t.post(mu, json={'student_ids': [s2_id], 'start_at': now - 290})).status_code == 422)
    check('a student of another batch cannot get it (404)', (await t.post(mu, json={'student_ids': [s3_id], 'start_at': now - 100})).status_code == 404)
    r = await t.post(mu, json={'student_ids': [s2_id], 'start_at': now - 100, 'start_window': 15})
    check('the teacher gives Aman a makeup window, open now', r.status_code == 200 and 'Makeup given to 1 student' in body(r)['message'], r.text[:200])
    w2 = {i['id']: i for i in body(await s2.get(f'/api/institutes/{iid}/work'))['items']}[tst['id']]
    check("Aman's Work shows the test open, with his own window", w2['state'] == 'open' and w2['start_at'] == now - 100, w2)
    check("Riya's Work still shows it missed", {i['id']: i for i in body(await s1.get(f'/api/institutes/{iid}/work'))['items']}[tst['id']]['state'] == 'missed')
    r2, sub2 = await take(s2, tst['id'], ['B', '60'])
    check('Aman takes the makeup and submits', r2.status_code == 200 and sub.status_code in (200, 202) if (sub := sub2) else False, (r2.status_code, r2.text[:200]))
    await s2.get(f"/api/attempts/{body(r2)['id']}/results")
    det = body(await t.get(f"{rel}/{tst['id']}"))
    row2 = {s['id']: s for s in det['students']}[s2_id]
    check("his score joins the same results: rank 1, makeup shown to staff", row2['status'] == 'submitted' and row2['rank'] == 1 and row2.get('makeup'), row2)
    check('a makeup for a student who has started is refused (409)', (await t.post(mu, json={'student_ids': [s2_id], 'start_at': now})).status_code == 409)
    r = await t.post(mu, json={'student_ids': [s1_id], 'start_at': now + 3600})
    can = await t.post(mu + '/cancel', json={'student_ids': [s1_id]})
    check('an unused makeup can be cancelled', r.status_code == 200 and can.status_code == 200 and s1_id not in ((await WK.releases.find_one({'id': tst['id']})).get('makeup') or {}))
    check('cancelling for a student with no makeup is refused (422)', (await t.post(mu + '/cancel', json={'student_ids': [s1_id]})).status_code == 422)
    check('a makeup more than 6 months ahead is refused (422)', (await t.post(mu, json={'student_ids': [s1_id], 'start_at': now + 200 * 86400})).status_code == 422)
    dpp = body(await t.post(rel, json={'kind': 'dpp', 'title': 'DPP makeup', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now + 3600}))['item']
    await WK.releases.update_one({'id': dpp['id']}, {'$set': {'due_at': now - 60}})
    check('DPP past due: Riya cannot start (409)', (await take(s1, dpp['id'], ['B', '60']))[0].status_code == 409)
    r = await t.post(f"{rel}/{dpp['id']}/makeup", json={'student_ids': [s1_id], 'due_at': now + 7200})
    r3, sub3 = await take(s1, dpp['id'], ['B', '1'])
    check('with a later due time given to her alone, Riya does the DPP', r.status_code == 200 and r3.status_code == 200 and sub3.status_code in (200, 202), r.text[:200])
    await s1.get(f"/api/attempts/{body(r3)['id']}/results")
    check('Aman, without one, still cannot (409)', (await take(s2, dpp['id'], ['B', '60']))[0].status_code == 409)
    late = {s['id']: s for s in body(await t.get(f"{rel}/{dpp['id']}"))['students']}[s1_id]
    check('her DPP is not marked late (her own due time counts)', late['late'] is False)
    await part(own, 'omr', False)
    check('switch Off: offline results and makeups close (404)', (await a.get(of)).status_code == 404 and (await t.post(mu, json={'student_ids': [s1_id], 'start_at': now})).status_code == 404
          and 'offline_results' not in body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}')))
    check('the audit keeps offline marks and makeups', await S.logbook.count_documents({'institute_id': iid, 'what': 'offline marks saved'}) == 4
          and await S.logbook.count_documents({'institute_id': iid, 'what': 'makeup given'}) == 3)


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
