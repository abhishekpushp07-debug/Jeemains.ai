"""TEST-ONLY (testing agent, iteration 349): adversarial checks of Phase 2 pocket 3 (more staff roles) and pocket 4 (reports) in a disposable DB.
Run: cd /app/backend && python -u tests/ta_ph2_roles_reports_api.py   (MONGO_URL/DB_NAME untouched; only this run's tejas_isolated_* DB is dropped)."""
import asyncio, sys, time, uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p8_iso import INT, MCQ, take  # noqa: E402
import fitz  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_store as S, inst_timetable as TT, inst_today as TD, inst_work as WK  # noqa: E402


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


def text(raw):
    with fitz.open(stream=raw, filetype='pdf') as d:
        return ' '.join(p.get_text() for p in d)


async def sc(c, url, method='get', **kw):
    return (await getattr(c, method)(url, **kw)).status_code


async def mark(iid, sid, bid, sub, status, n, on):
    for _ in range(n):
        await TD.attendance.insert_one({'class_id': uuid.uuid4().hex, 'user_id': sid, 'status': status, 'institute_id': iid, 'batch_id': bid, 'subject_id': sub, 'date': on})


async def main():
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    for p in ('parents', 'followup', 'fees', 'homework', 'omr'):
        await part(own, p, True)
    a, _, _ = await user()
    (mg, mg_id, mg_ph), (t, t_id, t_ph), (co, co_id, co_ph), (fd, fd_id, fd_ph), (ac, ac_id, ac_ph), (s1, s1_id, _), (s2, s2_id, _), (p1, _, _), (x, _, _), (a2, _, _), (ac2, ac2_id, ac2_ph) = [await user() for _ in range(11)]
    await s1.put('/api/profile/display-name', json={'name': 'TEST Riya Sharma'}); await s2.put('/api/profile/display-name', json={'name': 'TEST Aman Verma'})
    iid = body(await a.post('/api/institutes', json={'name': 'TA Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    base = f'/api/institutes/{iid}'
    su, pe, fe, rp, rel, pa = (f'{base}/{p}' for p in ('setup', 'people', 'fees', 'reports', 'releases', 'papers'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, c, role in ((mg_ph, mg, 'manager'), (t_ph, t, 'teacher')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    # ---- pocket 3: roles Off
    check('roles Off: manager cannot invite accounts', (await sc(mg, pe + '/staff', 'post', json={'phone': ac_ph, 'role': 'accounts'})) in (403, 404, 422))
    await part(own, 'roles', True)
    r = await mg.post(pe + '/staff', json={'phone': ac_ph, 'role': 'accounts'})
    check('roles On: manager invites accounts (200)', r.status_code == 200, r.text[:200])
    for ph, c, role in ((co_ph, co, 'counsellor'), (fd_ph, fd, 'front_desk')):
        await a.post(pe + '/staff', json={'phone': ph, 'role': role}); await c.get('/api/institutes/mine')
    await ac.get('/api/institutes/mine')
    for c, b in ((s1, mb), (s2, mb)):
        await c.post('/api/institutes/join', json={'code': b['code']})
    await a.put(f'{pe}/members/{s1_id}/batches', json={'batch_ids': [mb['id'], eb['id']]})
    check('counsellor cannot invite a counsellor/accounts (403)', await sc(co, pe + '/staff', 'post', json={'phone': x and '9876509999', 'role': 'accounts'}) == 403)
    check('counsellor cannot remove a teacher or student (403)', await sc(co, f'{pe}/members/{t_id}/remove', 'post') == 403 and await sc(co, f'{pe}/members/{s1_id}/remove', 'post') == 403)
    check('front desk cannot change a role (403)', await sc(fd, f'{pe}/members/{s1_id}', 'patch', json={'role': 'teacher'}) == 403)
    check('counsellor/front desk cannot open a student fee page (403)', await sc(co, f'{fe}/students/{s1_id}') == 403 and await sc(fd, f'{fe}/students/{s1_id}') == 403)
    check('accounts opens a student fee page (200)', await sc(ac, f'{fe}/students/{s1_id}') == 200)
    check('accounts cannot rename a student (403)', await sc(ac, f'{pe}/members/{s1_id}', 'patch', json={'label': 'X'}) == 403)
    check('accounts cannot read parent links of a student (403)', await sc(ac, f'{base}/parents/students/{s1_id}') == 403)
    check('accounts cannot answer join requests / read pending (403)', await sc(ac, pe + '/pending') == 403)
    check('accounts cannot post a notice (403)', await sc(ac, base + '/notices', 'post', json={'title': 'TEST', 'text': 'x', 'batch_ids': []}) in (403, 422))
    codes_ = [await sc(c, pa, 'post', json={'title': 'TEST office paper', 'subject': 'Physics'}) for c in (co, fd, ac)]
    check('office roles cannot create papers (403)', codes_ == [403, 403, 403], codes_)
    check('office roles cannot list offline tests or homework (403)', all([await sc(c, base + '/offline') == 403 for c in (co, fd, ac)]))
    check('office roles cannot list homework (403)', all([await sc(c, base + '/homework') in (403, 404) for c in (co, fd, ac)]), [await sc(c, base + '/homework') for c in (co, fd, ac)])
    # another institute: outsider
    iid2 = body(await a2.post('/api/institutes', json={'name': 'Other Classes', 'city': 'Pune', 'exams': ['JEE Main']}))['id']
    await a2.post(f'/api/institutes/{iid2}/people/staff', json={'phone': ac2_ph, 'role': 'accounts'}); await ac2.get('/api/institutes/mine')
    check('accounts of another institute is an outsider here (404)', await sc(ac2, f'{fe}/dues') == 404 and await sc(ac2, pe + '?kind=students') == 404)
    # fee + receipt
    plan = body(await ac.post(fe + '/plans', json={'name': 'Morning plan', 'scope': 'batch', 'scope_id': mb['id'],
                                                   'instalments': [{'label': 'Admission', 'due_on': day(-10), 'amount': 10000}]}))['item']
    await ac.post(f'{fe}/students/{s1_id}/accounts', json={'plan_id': plan['id']})
    acc = await institute.inst_fees.accounts.find_one({'student_id': s1_id})
    pay = await ac.post(f"{fe}/accounts/{acc['id']}/payments", json={'amount': 10000, 'way': 'cash', 'reference': '', 'paid_on': day(0), 'note': '',
                                                                     'request_id': uuid.uuid4().hex, 'revision': acc.get('revision', 1)})
    rid = body(pay)['receipt']['id']
    check('accounts records a payment and opens its receipt PDF (200)', pay.status_code == 200 and await sc(ac, f'{fe}/receipts/{rid}/pdf') == 200, pay.text[:200])
    # ---- pocket 4 setup
    await part(own, 'reports', True)
    await mark(iid, s1_id, mb['id'], phy['id'], 'present', 3, day(-2)); await mark(iid, s1_id, eb['id'], phy['id'], 'absent', 5, day(-2))
    pid = body(await t.post(pa, json={'title': 'TA paper', 'subject': 'Physics'}))['item']['id']
    await t.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1}); await t.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 2})
    now = int(time.time())
    dpp = body(await t.post(rel, json={'kind': 'dpp', 'title': 'TA DPP closed', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now + 3600}))['item']
    r1, _ = await take(s1, dpp['id'], ['B', '1']); await take(s2, dpp['id'], ['A', '2'])
    await WK.releases.update_one({'id': dpp['id']}, {'$set': {'due_at': now - 60, 'solutions': 'by_hand'}})
    # an Evening-only DPP so the Morning teacher's view of Riya's card can be checked
    t2_dpp = await a.post(rel, json={'kind': 'dpp', 'title': 'TA Evening DPP', 'batch_ids': [eb['id']], 'paper_id': pid, 'due_at': now + 3600})
    logs = await S.logbook.count_documents({'institute_id': iid})
    rep = f"{rp}/batches/{mb['id']}?start={day(-29)}&end={day(0)}"
    d = body(await mg.get(rep))
    rows = {x['id']: x for x in d['rows']}
    check('manager reads report with fees (Riya paid -> balance 0)', d.get('fees') is True and rows[s1_id]['fees']['balance'] == 0 and rows[s1_id]['fees']['net'] == 1000000, d.get('rows'))
    check("Morning report counts only Morning attendance for Riya (3 present, 0 absent)", (rows[s1_id]['attendance']['present'], rows[s1_id]['attendance']['absent']) == (3, 0), rows[s1_id]['attendance'])
    check('Aman with no fee plan: fees all zero', rows[s2_id]['fees'] == {'net': 0, 'paid': 0, 'balance': 0, 'overdue': 0}, rows[s2_id].get('fees'))
    check('front desk / accounts cannot read batch report (403)', await sc(fd, rep) == 403 and await sc(ac, rep) == 403)
    card = f"{rp}/students/{s1_id}/card?start={day(-29)}&end={day(0)}"
    check('front desk / accounts / other-institute accounts cannot read a card (404)', [await sc(c, card) for c in (fd, ac, ac2)] == [404, 404, 404])
    # rank hidden while solutions are by hand
    txt = text((await s1.get(card)).content)
    check('card: DPP shown, rank hidden while answers are not open ("of" not shown for it)', 'TA DPP closed' in txt and ' of 2' not in txt, txt[txt.find('TA DPP'):txt.find('TA DPP') + 120])
    await WK.releases.update_one({'id': dpp['id']}, {'$set': {'solutions': 'after_submit'}})
    txt = text((await s1.get(card)).content)
    check('card: rank shows once answers open ("of 2")', ' of 2' in txt, txt[txt.find('TA DPP'):txt.find('TA DPP') + 120])
    txt2 = text((await s2.get(f"{rp}/students/{s2_id}/card?start={day(-29)}&end={day(0)}")).content)
    check("Aman's card (no plan) says 'No fee plan yet.' and has no Riya data", 'No fee plan yet.' in txt2 and 'TEST Riya' not in txt2)
    tt = text((await t.get(card)).content)
    check('Morning teacher card for Riya has no fees', 'Fees (as of today)' not in tt and 'TEST Riya Sharma' in tt)
    check('[design] Morning teacher card for Riya does NOT include Evening-only attendance (5 absences)', 'Absent 5' not in tt, tt[tt.find('Present'):tt.find('Present') + 80])
    bc = text((await a.get(f"{rp}/batches/{mb['id']}/cards?start={day(-29)}&end={day(0)}")).content)
    sc_ = text((await a.get(card + f"&batch={mb['id']}")).content)   # the row button sends ?batch= of the report it sits on
    i, j = bc.find('Present'), sc_.find('Present')
    check('[consistency] Riya row card (students/card) == her page in All cards (batch) for attendance', bc[i:i + 60] == sc_[j:j + 60], (bc[i:i + 60], sc_[j:j + 60]))
    # periods
    check('a future-only period (start=end=tomorrow) is refused (422)', await sc(mg, f"{rp}/batches/{mb['id']}?start={day(1)}&end={day(1)}") == 422)
    check('exactly 400 days is accepted (200)', await sc(mg, f"{rp}/batches/{mb['id']}?start={day(-400)}&end={day(0)}") == 200)
    check('401 days is refused (422)', await sc(mg, f"{rp}/batches/{mb['id']}?start={day(-401)}&end={day(0)}") == 422)
    check('missing start is refused (422)', await sc(mg, f"{rp}/batches/{mb['id']}?end={day(0)}") == 422)
    check('a malformed student id in card path (422)', await sc(a, f"{rp}/students/abc/card?start={day(-1)}&end={day(0)}") == 422)
    check('Feb 30 refused (422)', await sc(a, f"{rp}/batches/{mb['id']}?start=2026-02-30&end={day(0)}") == 422)
    # fees part Off
    await part(own, 'fees', False)
    d = body(await a.get(rep))
    check('fees Off: owner report has fees False and no fee key', d['fees'] is False and 'fees' not in d['rows'][0])
    check('fees Off: student card has no Fees section', 'Fees (as of today)' not in text((await s1.get(card)).content))
    await part(own, 'fees', True)
    # parent with parents part Off
    code = body(await a.post(f'{base}/parents/students/{s1_id}/code'))['code']
    await p1.post('/api/institutes/parents/claim', json={'code': code})
    check('linked parent reads card (200) with fees', await sc(p1, card) == 200 and 'Fees (as of today)' in text((await p1.get(card)).content))
    await part(own, 'parents', False)
    check('parents Off: linked parent card 404', await sc(p1, card) == 404)
    await part(own, 'parents', True)
    # roles off: counsellor shut from card; accounts shut from receipt PDF
    check('roles On: counsellor card 200', await sc(co, card) == 200)
    await part(own, 'roles', False)
    check('roles Off: counsellor card 404', await sc(co, card) == 404)
    check('roles Off: accounts fee dues 404', await sc(ac, f'{fe}/dues') == 404)
    rc = await sc(ac, f'{fe}/receipts/{rid}/pdf')
    check('roles Off: accounts cannot download a receipt PDF (expected 404)', rc == 404, f'got {rc}')
    await part(own, 'roles', True)
    # archived batch & paused
    logs = await S.logbook.count_documents({'institute_id': iid})
    for c in (a, mg, t, co):
        await c.get(rep); await c.get(card); await c.get(f"{rp}/batches/{mb['id']}/excel?start={day(-29)}&end={day(0)}")
    await a.get(f"{rp}/batches/{mb['id']}/cards?start={day(-29)}&end={day(0)}")
    check('nothing written to the logbook by reading reports/excel/cards', await S.logbook.count_documents({'institute_id': iid}) == logs)
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'Checking a complaint'})
    check('paused: counsellor report 423, outsider 404', await sc(co, rep) == 423 and await sc(x, rep) == 404 and await sc(x, card) == 404)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    # a student who left
    await s2.post(f'/api/institutes/{iid}/leave')
    d = body(await a.get(rep))
    check('a student who left is not in the report and his card is gone (404)', s2_id not in [r['id'] for r in d['rows']]
          and await sc(a, f"{rp}/students/{s2_id}/card?start={day(-1)}&end={day(0)}") == 404)
    print('evening dpp create', t2_dpp.status_code)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
