"""TEST-ONLY: Run Your Institute stage 2 pocket 7 (fees and receipts, offline) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_s2_fees_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end).
Writes the receipts it checks to /root/p2/fees/ so they can be rendered and looked at."""
import asyncio, os, sys, uuid
from datetime import date, timedelta
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.institute import inst_fees as FE, inst_fees_pdf as FP, inst_store as S, inst_timetable as TT  # noqa: E402

OUT = Path('/root/p2/fees')


async def part(own, name, on):
    r = await own.put('/api/admin/institutes/parts', json={'part': name, 'on': on})
    S._settings.update(at=-1e9)
    return r


def day(n):
    return (TT.ist_now().date() + timedelta(days=n)).isoformat()


def pay(amount, way='cash', ref='', on=None, rev=1, rid=None):
    return {'amount': amount, 'way': way, 'reference': ref, 'paid_on': on or day(0), 'note': '', 'request_id': rid or uuid.uuid4().hex, 'revision': rev}


def pdf_text(raw):
    with fitz.open(stream=raw, filetype='pdf') as d:
        return ' '.join(' '.join(p.get_text().split()) for p in d)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    OUT.mkdir(parents=True, exist_ok=True)
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (mg, _, mg_ph), (t, _, t_ph), (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _), (p1, _, _), (x, _, _) = [await user() for _ in range(7)]
    for c, n in ((s1, 'TEST Riya Sharma'), (s2, 'TEST Aman Verma'), (s3, 'TEST Kabir'), (p1, 'TEST Mother'), (a, 'TEST Ravi Desk')):
        await c.put('/api/profile/display-name', json={'name': n})
    iid = body(await a.post('/api/institutes', json={'name': 'Fee Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, fe = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'fees'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    await a.post(pe + '/staff', json={'phone': mg_ph, 'role': 'manager'}); await mg.get('/api/institutes/mine')
    await a.post(pe + '/staff', json={'phone': t_ph, 'role': 'teacher'}); await t.get('/api/institutes/mine')
    for c in (s1, s2, s3):
        await c.post('/api/institutes/join', json={'code': mb['code']})
    # ---- the switch and who may enter
    check('fees Off: settings refused (404)', (await a.get(fe + '/settings')).status_code == 404)
    check("fees Off: a student's own fees refused (404) and no line on Today", (await s1.get(fe + '/mine')).status_code == 404
          and 'fees' not in body(await s1.get(f'/api/institutes/{iid}/today')))
    check('Super Admin turns fees On', body(await part(own, 'fees', True))['settings']['parts']['fees'] is True)
    for path in ('/settings', '/plans', '/dues', '/book', f'/students/{s1_id}'):
        check(f'a teacher never sees fees: {path} (403)', (await t.get(fe + path)).status_code == 403)
    check('a student cannot open the dues list (403)', (await s1.get(fe + '/dues')).status_code == 403)
    check('an outsider sees nothing (404)', (await x.get(fe + '/dues')).status_code == 404)
    st = body(await mg.get(fe + '/settings'))
    check('a manager runs fees; receipt code from the city, this financial year, number 1', st['prefix'] == 'KOTA' and st['year'] == FE.fy_of(TT.ist_now().date())
          and st['next_number'] == 1 and st['gst_on'] is False, st)
    # ---- plans
    ins = [{'label': 'Admission', 'due_on': day(-30), 'amount': 10000}, {'label': 'Term 1', 'due_on': day(10), 'amount': 20000},
           {'label': 'Term 2', 'due_on': day(60), 'amount': 20000}]
    check('two instalments with one name are refused (422)', (await a.post(fe + '/plans', json={'name': 'Bad', 'scope': 'batch', 'scope_id': mb['id'],
          'instalments': [ins[0], ins[0]]})).status_code == 422)
    check('an instalment named only with spaces is refused (422)', (await a.post(fe + '/plans', json={'name': 'Bad', 'scope': 'batch', 'scope_id': mb['id'],
          'instalments': [{**ins[0], 'label': '   '}]})).status_code == 422)
    check('a plan for a batch of another institute is refused (404)', (await a.post(fe + '/plans', json={'name': 'Bad', 'scope': 'batch', 'scope_id': str(uuid.uuid4()),
          'instalments': ins})).status_code == 404)
    r = await a.post(fe + '/plans', json={'name': 'JEE 2027 Morning', 'scope': 'batch', 'scope_id': mb['id'], 'instalments': ins})
    plan = body(r)['item']
    check('owner makes a plan: Rs. 50,000 in 3 instalments', r.status_code == 200 and plan['total'] == 5000000 and '₹50,000' in body(r)['message'], r.text[:200])
    other = body(await a.post(fe + '/plans', json={'name': 'Crash course', 'scope': 'course', 'scope_id': course['id'],
                                                   'instalments': [{'label': 'Full', 'due_on': day(5), 'amount': 8000}]}))['item']
    # ---- a student's plan, with a discount
    acc = f'{fe}/students/{s1_id}/accounts'
    check('a discount bigger than the plan is refused (422)', (await a.post(acc, json={'plan_id': plan['id'], 'discount': {'amount': 60000, 'reason': 'x y z'}})).status_code == 422)
    check('a discount needs its reason (422)', (await a.post(acc, json={'plan_id': plan['id'], 'discount': {'amount': 5000, 'reason': ''}})).status_code == 422)
    r = await a.post(acc, json={'plan_id': plan['id'], 'discount': {'amount': 5000, 'kind': 'scholarship', 'reason': 'Merit scholarship'}})
    check('Riya gets the plan with a Rs. 5,000 scholarship', r.status_code == 200, r.text[:200])
    check('the same plan twice is refused (409)', (await a.post(acc, json={'plan_id': plan['id']})).status_code == 409)
    v = body(await a.get(f'{fe}/students/{s1_id}'))
    ac = v['accounts'][0]
    check('her fee: 50,000 less 5,000 = 45,000; the scholarship comes off the last instalment', ac['net'] == 4500000 and ac['balance'] == 4500000
          and [i['amount'] for i in ac['instalments']] == [1000000, 2000000, 1500000], [i['amount'] for i in ac['instalments']])
    check('Admission (due a month ago) shows overdue', ac['overdue'] == 1000000 and ac['instalments'][0]['state'] == 'overdue' and v['overdue'] == 1000000)
    check("plans for her batch and her course are both marked as fitting", {p['id']: p['fits'] for p in v['plans']} == {plan['id']: True, other['id']: True}, v['plans'])
    # ---- payments
    pp = f"{fe}/accounts/{ac['id']}/payments"
    check('more than what is left is refused (422)', (await a.post(pp, json=pay(45001, rev=ac['revision']))).status_code == 422)
    check('UPI needs its reference (422)', (await a.post(pp, json=pay(100, 'upi', rev=ac['revision']))).status_code == 422)
    check('a future payment date is refused (422)', (await a.post(pp, json=pay(100, on=day(1), rev=ac['revision']))).status_code == 422)
    check('a date more than 60 days back is refused (422)', (await a.post(pp, json=pay(100, on=day(-61), rev=ac['revision']))).status_code == 422)
    check('a teacher cannot record money (403)', (await t.post(pp, json=pay(100, rev=ac['revision']))).status_code == 403)
    rid1 = uuid.uuid4().hex
    r = await a.post(pp, json=pay(12000, rev=ac['revision'], rid=rid1))
    r1 = body(r)['receipt']
    check('Rs. 12,000 in cash: receipt KOTA/<year>/0001', r.status_code == 200 and r1['number'] == f"KOTA/{st['year']}/0001" and r1['amount'] == 1200000
          and '₹12,000' in body(r)['message'], r.text[:300])
    check('it pays the oldest first: Admission cleared, Term 1 in part', r1['towards'] == [{'label': 'Admission', 'amount': 1000000, 'cleared': True},
          {'label': 'Term 1', 'amount': 200000, 'cleared': False}], r1['towards'])
    r = await a.post(pp, json=pay(12000, rev=ac['revision'], rid=rid1))
    check('the same tap again (same request) gives the same receipt, not a second one', r.status_code == 200 and body(r)['receipt']['id'] == r1['id']
          and await FE.receipts.count_documents({'institute_id': iid}) == 1)
    check('an old screen (stale revision) is refused (409)', (await a.post(pp, json=pay(100, rev=ac['revision']))).status_code == 409)
    rev = body(await a.get(f'{fe}/students/{s1_id}'))['accounts'][0]['revision']
    r2 = body(await mg.post(pp, json=pay(3000, 'upi', 'UPI 412345678901', rev=rev)))['receipt']
    check('manager records Rs. 3,000 by UPI: 0002, with its reference', r2['number'].endswith('/0002') and r2['reference'] == 'UPI 412345678901' and r2['way_name'] == 'UPI')
    check('reversing needs a reason (422)', (await a.post(f"{fe}/receipts/{r2['id']}/reverse", json={'reason': ''})).status_code == 422)
    r = await a.post(f"{fe}/receipts/{r2['id']}/reverse", json={'reason': 'Entered twice by mistake'})
    check('owner reverses 0002 with a reason', r.status_code == 200, r.text[:200])
    check('reversing it again: not found (404)', (await a.post(f"{fe}/receipts/{r2['id']}/reverse", json={'reason': 'again'})).status_code == 404)
    v = body(await a.get(f'{fe}/students/{s1_id}'))
    check('the reversed receipt stays, marked reversed; the money is owed again', [x['status'] for x in v['receipts']] == ['reversed', 'valid']
          and v['receipts'][0]['reversed']['reason'] == 'Entered twice by mistake' and v['balance'] == 3300000, v['balance'])
    # ---- GST
    bad = {'prefix': 'kota', 'gst_on': True, 'gstin': 'ABC', 'gst_rate': 18, 'gst_inclusive': True, 'address': 'Talwandi, Kota'}
    check('GST receipts need a real GSTIN (422)', (await a.put(fe + '/settings', json=bad)).status_code == 422)
    r = await a.put(fe + '/settings', json={**bad, 'gstin': '08AAPFU0939F1ZV'})
    check('GST on: 18%, fees include GST', r.status_code == 200 and body(r)['gst_on'] and body(r)['prefix'] == 'KOTA', r.text[:200])
    rev = v['accounts'][0]['revision']
    r3 = body(await a.post(pp, json=pay(11800, 'cheque', 'SBI 004512', rev=rev)))['receipt']
    check('the next receipt is 0003 (0002 is never used again)', r3['number'].endswith('/0003'), r3['number'])
    check('GST inside Rs. 11,800: taxable 10,000, CGST 900, SGST 900', r3['gst'] and (r3['gst']['taxable'], r3['gst']['cgst'], r3['gst']['sgst'], r3['collected'])
          == (1000000, 90000, 90000, 1180000), r3['gst'])
    await a.put(fe + '/settings', json={**bad, 'gstin': '08AAPFU0939F1ZV', 'gst_inclusive': False})
    rev = body(await a.get(f'{fe}/students/{s1_id}'))['accounts'][0]['revision']
    r4 = body(await a.post(pp, json=pay(10000, 'transfer', 'NEFT N123456', rev=rev)))['receipt']
    check('GST on top of Rs. 10,000: Rs. 11,800 received, Rs. 10,000 counts to the fee', r4['collected'] == 1180000 and r4['amount'] == 1000000)
    v = body(await a.get(f'{fe}/students/{s1_id}'))
    ac = v['accounts'][0]
    check('left: 45,000 - 12,000 - 11,800 - 10,000 = 11,200, Term 2 next, nothing overdue', ac['balance'] == 1120000 and ac['overdue'] == 0
          and ac['next']['label'] == 'Term 2' and ac['next']['left'] == 1120000, (ac['balance'], ac['next']))
    # ---- the counter book
    b = body(await a.get(fe + '/book'))
    check('counter book: 4 receipts this month, the reversed one counted apart; totals are the money collected (GST on top included)', len(b['items']) == 4
          and b['totals']['reversed'] == 1 and b['totals']['month'] == 1200000 + 1180000 + 1180000 and b['totals']['today'] == b['totals']['month']
          and b['totals']['gst'] == 360000, b['totals'])
    check('book totals by way: cash 12,000, cheque 11,800, transfer 11,800 (10,000 + GST), UPI 0 (reversed)', b['totals']['by_way'] == {'cash': 1200000, 'upi': 0,
          'cheque': 1180000, 'transfer': 1180000, 'card': 0}, b['totals']['by_way'])
    check('the book names the student and who took the money', b['items'][-1]['student']['name'] == 'TEST Riya Sharma' and b['items'][-1]['by'] == 'TEST Ravi Desk', b['items'][-1])
    # ---- dues, overdue first, reminders
    await a.post(f'{fe}/students/{s2_id}/accounts', json={'plan_id': plan['id']})
    d = body(await a.get(fe + '/dues'))
    check('dues: Aman (overdue Rs. 10,000) before Riya; Kabir (no plan) not listed', [r['id'] for r in d['items']] == [s2_id, s1_id]
          and d['items'][0]['overdue'] == 1000000 and d['total_due'] == 5000000 + 1120000, [(r['name'], r['overdue']) for r in d['items']])
    r = await a.post(fe + '/remind', json={'student_ids': [s1_id, s2_id, s3_id]})
    check('Remind: 2 sent, Kabir skipped (nothing due)', body(r)['sent'] == 2 and body(r)['skipped'] == 1, r.text[:200])
    r = await a.post(fe + '/remind', json={'student_ids': [s1_id, s2_id]})
    check('Remind again within 20 hours: both skipped', body(r)['sent'] == 0 and body(r)['skipped'] == 2)
    td = body(await s2.get(f'/api/institutes/{iid}/today'))['fees']
    check("Aman's Today: Rs. 50,000 to pay, 10,000 overdue, the reminder", td['balance'] == 5000000 and td['overdue'] == 1000000
          and '₹10,000 was due by' in td['reminder']['text'], td)
    mine = body(await s2.get(fe + '/mine'))
    check("Aman's own fees page: his plan only", [x['plan_name'] for x in mine['accounts']] == ['JEE 2027 Morning'] and mine['receipts'] == [])
    check("a student cannot open another student's fees (403)", (await s2.get(f'{fe}/students/{s1_id}')).status_code == 403)
    check("a teacher's Today has no fees", 'fees' not in body(await t.get(f'/api/institutes/{iid}/today')))
    # ---- discounts later, removing a plan
    rev = ac['revision']
    r = await a.post(f"{fe}/accounts/{ac['id']}/discount", json={'amount': 20000, 'kind': 'discount', 'reason': 'Too big', 'revision': rev})
    check('a discount that would leave less than already paid is refused (409)', r.status_code == 409, r.text[:200])
    r = await a.post(f"{fe}/accounts/{ac['id']}/discount", json={'amount': 2000, 'kind': 'discount', 'reason': 'Sibling discount', 'revision': rev})
    check('the scholarship becomes a Rs. 2,000 sibling discount: left 14,200', r.status_code == 200 and body(await a.get(f'{fe}/students/{s1_id}'))['balance'] == 1420000, r.text[:200])
    check('a plan with receipts cannot be removed (409)', (await a.post(f"{fe}/accounts/{ac['id']}/remove")).status_code == 409)
    k = body(await a.post(f'{fe}/students/{s3_id}/accounts', json={'plan_id': other['id']}))['id']
    r = await a.post(f'{fe}/accounts/{k}/remove')
    check('a plan added by mistake (no receipts) is removed, kept as removed', r.status_code == 200 and (await FE.accounts.find_one({'id': k}))['status'] == 'removed')
    await a.patch(f"{fe}/plans/{other['id']}", json={'archived': True, 'revision': other['revision']})
    check('an archived plan is no longer offered', other['id'] not in [p['id'] for p in body(await a.get(f'{fe}/students/{s3_id}'))['plans']])
    # ---- receipts as PDF: who may download
    url = f"{fe}/receipts/{r1['id']}/pdf"
    r = await a.get(url)
    check('owner downloads receipt 0001 as a PDF', r.status_code == 200 and r.headers['content-type'] == 'application/pdf', r.status_code)
    (OUT / 'receipt-0001-cash.pdf').write_bytes(r.content)
    txt = pdf_text(r.content)
    check('the receipt shows its number, the student, the amount in figures and words', all(s in txt for s in (r1['number'], 'TEST Riya Sharma', 'Rs. 12,000',
          'Rupees Twelve Thousand Only', 'Admission (cleared)', 'Cash')), txt[:400])
    raw2 = (await a.get(f"{fe}/receipts/{r2['id']}/pdf")).content
    (OUT / 'receipt-0002-reversed.pdf').write_bytes(raw2)
    check('a reversed receipt still prints, marked REVERSED with its reason', 'REVERSED' in pdf_text(raw2) and 'Entered twice by mistake' in pdf_text(raw2))
    raw3 = (await a.get(f"{fe}/receipts/{r3['id']}/pdf")).content
    (OUT / 'receipt-0003-gst.pdf').write_bytes(raw3)
    t3 = pdf_text(raw3)
    check('a GST receipt shows the GSTIN, taxable value, CGST and SGST 9%', all(s in t3 for s in ('08AAPFU0939F1ZV', 'Taxable value', 'CGST 9%', 'SGST 9%', 'Rs. 11,800')), t3[:400])
    check('the manager may download it', (await mg.get(url)).status_code == 200)
    check('Riya downloads her own receipt', (await s1.get(url)).status_code == 200)
    check("Aman cannot download Riya's receipt (404)", (await s2.get(url)).status_code == 404)
    check('a teacher cannot download a receipt (404)', (await t.get(url)).status_code == 404)
    check('an outsider cannot download a receipt (404)', (await x.get(url)).status_code == 404)
    # ---- the parent
    await part(own, 'parents', True)
    code = body(await a.post(f'/api/institutes/{iid}/parents/students/{s1_id}/code'))['code']
    await p1.post('/api/institutes/parents/claim', json={'code': code})
    cv = body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}'))
    check("Riya's mother sees her fees: 14,200 left and the 4 receipts", cv['fees']['balance'] == 1420000 and len(cv['fees']['receipts']) == 4
          and 'Aman' not in str(cv['fees']), cv.get('fees', {}).get('balance'))
    check("the mother downloads Riya's receipt", (await p1.get(url)).status_code == 200)
    rev2 = body(await a.get(f'{fe}/students/{s2_id}'))['accounts'][0]
    ra = body(await a.post(f"{fe}/accounts/{rev2['id']}/payments", json=pay(1000, rev=rev2['revision'])))['receipt']
    check("the mother cannot download Aman's receipt (404)", (await p1.get(f"{fe}/receipts/{ra['id']}/pdf")).status_code == 404)
    await part(own, 'fees', False)
    check("fees Off: the parent's page drops the fees, the PDF closes (404)", 'fees' not in body(await p1.get(f'/api/institutes/{iid}/parents/children/{s1_id}'))
          and (await a.get(url)).status_code == 404)
    await part(own, 'fees', True)
    await own.post(f'/api/admin/institutes/{iid}/suspend', json={'reason': 'TEST pause'})
    check('institute paused by JeeLive: fees answer "paused" (423)', (await a.get(fe + '/dues')).status_code == 423 and (await s1.get(url)).status_code == 423)
    await own.post(f'/api/admin/institutes/{iid}/unsuspend')
    # ---- a late reversal, a reason of spaces, a double tap
    acc2 = body(await a.get(f'{fe}/students/{s2_id}'))['accounts'][0]
    p2url = f"{fe}/accounts/{acc2['id']}/payments"
    rl = body(await a.post(p2url, json=pay(2000, on=day(-40), rev=acc2['revision'])))['receipt']
    check('a payment dated 40 days back is fine', rl['paid_on'] == day(-40))
    check('a reversal reason of only spaces is refused (422)', (await a.post(f"{fe}/receipts/{rl['id']}/reverse", json={'reason': '     '})).status_code == 422)
    before = body(await a.get(fe + '/book'))['totals']['month']
    await a.post(f"{fe}/receipts/{rl['id']}/reverse", json={'reason': 'Cheque bounced'})
    bm, bo = body(await a.get(fe + '/book')), body(await a.get(fe + '/book?month=' + day(-40)[:7]))
    check("this month's book lists the earlier receipt reversed today, without counting it", [x['id'] for x in bm['reversed_later']] == [rl['id']]
          and bm['totals']['month'] == before and rl['id'] not in [x['id'] for x in bm['items']])
    check("its own month's book shows it reversed and no longer counts it", [x['status'] for x in bo['items'] if x['id'] == rl['id']] == ['reversed']
          and bo['totals']['month'] == 0, bo['totals'])
    acc2 = body(await a.get(f'{fe}/students/{s2_id}'))['accounts'][0]
    rid2 = uuid.uuid4().hex
    x1, x2 = await asyncio.gather(*[a.post(p2url, json=pay(500, rev=acc2['revision'], rid=rid2)) for _ in range(2)])
    check('two taps of the same payment at once: both get the same receipt, only one is made', x1.status_code == x2.status_code == 200
          and body(x1)['receipt']['id'] == body(x2)['receipt']['id'] and await FE.receipts.count_documents({'institute_id': iid, 'request_id': rid2}) == 1,
          (x1.status_code, x2.status_code))
    # ---- kept records, numbers, words
    check('nothing is deleted: 7 receipts kept, numbers 0001-0007 in order, none reused', sorted([r['seq'] async for r in FE.receipts.find({'institute_id': iid})]) == list(range(1, 8)))
    check('the audit keeps money in and reversals', await S.logbook.count_documents({'institute_id': iid, 'what': 'Fee received'}) == 7
          and await S.logbook.count_documents({'institute_id': iid, 'what': 'Receipt reversed'}) == 2)
    check('financial year: 31 Mar 2027 is 2026-27; 1 Apr 2027 is 2027-28', FE.fy_of(date(2027, 3, 31)) == '2026-27' and FE.fy_of(date(2027, 4, 1)) == '2027-28')
    check('amounts in words, the Indian way', FP.words(12345678900) == 'Rupees Twelve Crore Thirty Four Lakh Fifty Six Thousand Seven Hundred Eighty Nine Only'
          and FP.words(100050) == 'Rupees One Thousand and Fifty Paise Only', FP.words(12345678900))
    check('rupees grouped the Indian way', FE.rs(1234567800) == '₹1,23,45,678' and FE.rs(99) == '₹0.99')
    os.chmod(OUT, 0o700)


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
