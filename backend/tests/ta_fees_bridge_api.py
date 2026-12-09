"""TEST-ONLY (testing agent, iteration 347): Run Your Institute stage 2 fees/receipts + access, over HTTP against the disposable bridge
(tests/institute_bridge.py with BRIDGE_EXTRA=fees_bridge_seed BRIDGE_PHONES=6). Never points at the preview backend.
Run: BRIDGE_OUT=/root/ta_bridge BRIDGE_PORT=8793 python -u tests/ta_fees_bridge_api.py"""
import asyncio, json, os, time, uuid
from datetime import datetime, timedelta, timezone

import fitz
import httpx

B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ['BRIDGE_PORT']
IID, SID = B.get('iid'), B.get('sid')
FE = f'/api/institutes/{IID}/fees'
RES = []


def check(name, ok, detail=''):
    RES.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {str(detail)[:300]}'), flush=True)


def day(n):
    return (datetime.now(timezone(timedelta(hours=5, minutes=30))).date() + timedelta(days=n)).isoformat()


class C:
    def __init__(self):
        self.jar = {}
        self.h = httpx.AsyncClient(base_url=API, timeout=60, headers={'Origin': BASE})

    async def req(self, m, path, **kw):
        hd = {**({'cookie': '; '.join(f'{k}={v}' for k, v in self.jar.items())} if self.jar else {}), **kw.pop('headers', {})}
        r = await self.h.request(m, path, headers=hd, **kw)
        for v in r.headers.get_list('set-cookie'):
            n, _, rest = v.partition('='); val = rest.split(';', 1)[0]
            if not val or 'max-age=0' in v.lower():
                self.jar.pop(n.strip(), None)
            else:
                self.jar[n.strip()] = val
        return r

    def get(self, p, **k): return self.req('GET', p, **k)
    def post(self, p, **k): return self.req('POST', p, **k)
    def put(self, p, **k): return self.req('PUT', p, **k)
    def patch(self, p, **k): return self.req('PATCH', p, **k)


def D(r):
    try:
        d = r.json()
    except Exception:
        return {}
    return d['data'] if isinstance(d, dict) and 'meta' in d and 'data' in d else d


async def phone(p):
    c = C(); r = await c.post('/api/auth/phone', json={'phone': p, 'pin': B['pin']})
    assert r.status_code == 200, r.text
    return c


def pay(amount, way='cash', ref='', on=None, rev=1, rid=None):
    return {'amount': amount, 'way': way, 'reference': ref, 'paid_on': on or day(0), 'note': 'TEST', 'request_id': rid or uuid.uuid4().hex, 'revision': rev}


def pdf_text(raw):
    with fitz.open(stream=raw, filetype='pdf') as d:
        return ' '.join(' '.join(p.get_text().split()) for p in d), [tuple(round(x) for x in p.rect[2:]) for p in d]


async def acct(own):
    s = D(await own.get(f'{FE}/students/{SID}'))
    return s, s['accounts'][0]


async def main():
    ph = B['phones']
    own, teach, kid, mum, kid2, dad2 = [await phone(p) for p in ph[:6]]
    sa = C(); r = await sa.post('/api/auth/login', json={'email': B['owner']['email'], 'password': B['owner']['password']})
    check('super admin signs in', r.status_code == 200, r.text)
    # second student (Evening batch) + unlinked parent of that student; phones[5] is an outsider before linking
    course = {'items': D(await own.get(f'/api/institutes/{IID}/setup')).get('courses') or []}
    b2 = D(await own.post(f'/api/institutes/{IID}/setup/batches', json={'name': 'Evening', 'course_id': (course.get('items') or [{}])[0].get('id')}))
    code2 = (b2.get('item') or {}).get('code')
    r = await kid2.post('/api/institutes/join', json={'code': code2}); check('second student joins', r.status_code == 200, r.text)
    await kid2.put('/api/profile/display-name', json={'name': 'TEST Aman Verma'})
    me = D(await kid2.get('/api/auth/me')); sid2 = me.get('id') or (me.get('user') or {}).get('id'); print('sid2', sid2)

    # ---------- dues
    d = D(await own.get(FE + '/dues'))
    check('dues total 50,000', d.get('total_due') == 5_000_000, d.get('total_due'))
    check('dues overdue 10,000', d.get('total_overdue') == 1_000_000, d.get('total_overdue'))
    check('dues first row is overdue Riya', d['items'] and d['items'][0]['id'] == SID and d['items'][0]['overdue'] == 1_000_000, d.get('items'))
    s, a = await acct(own)
    check('instalments states overdue/due/due', [i['state'] for i in a['instalments']] == ['overdue', 'due', 'due'], a['instalments'])

    # ---------- pay validations
    rev = a['revision']
    for name, body, code in [('UPI without ref', pay(100, 'upi', '', rev=rev), 422), ('cheque without ref', pay(100, 'cheque', '', rev=rev), 422),
                             ('transfer without ref', pay(100, 'transfer', 'ab', rev=rev), 422), ('future date', pay(100, on=day(1), rev=rev), 422),
                             ('61 days back', pay(100, on=day(-61), rev=rev), 422), ('more than balance', pay(50000.01, rev=rev), 422),
                             ('zero amount', pay(0, rev=rev), 422), ('bad way', {**pay(10, rev=rev), 'way': 'paytm'}, 422)]:
        r = await own.post(f"{FE}/accounts/{a['id']}/payments", json=body)
        check('pay refused: ' + name, r.status_code == code, (r.status_code, r.text[:200]))
    r = await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(100, on=day(-60), rev=rev, rid='TESTback60' + uuid.uuid4().hex[:6]))
    check('60 days back accepted', r.status_code == 200, r.text)
    r60 = D(r)['receipt']
    check('first receipt KOTA/2026-27/0001', r60['number'] == 'KOTA/2026-27/0001', r60['number'])
    r = await own.post(f"{FE}/receipts/{r60['id']}/reverse", json={'reason': 'TEST wrong date'})
    check('reverse 60-day receipt', r.status_code == 200, r.text)

    # ---------- pay 12,000 cash (oldest first), same request twice
    s, a = await acct(own)
    rid = 'TESTpay' + uuid.uuid4().hex[:10]
    r1 = await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(12000, rev=a['revision'], rid=rid))
    rc = D(r1).get('receipt', {})
    check('pay 12,000 -> 0002 (reversed 0001 not reused)', rc.get('number') == 'KOTA/2026-27/0002', (r1.status_code, rc.get('number'), r1.text[:200]))
    check('towards Admission cleared + Term 1 part', rc.get('towards') == [{'label': 'Admission', 'amount': 1_000_000, 'cleared': True},
                                                                         {'label': 'Term 1', 'amount': 200_000, 'cleared': False}], rc.get('towards'))
    r2 = await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(12000, rev=a['revision'], rid=rid))
    check('same request twice -> same receipt', r2.status_code == 200 and D(r2)['receipt']['number'] == rc['number'], r2.text[:200])
    s, a = await acct(own)
    check('states paid/part/due', [i['state'] for i in a['instalments']] == ['paid', 'part', 'due'], a['instalments'])
    check('balance 38,000', s['balance'] == 3_800_000, s['balance'])
    check('only 2 receipts (no duplicate)', len(s['receipts']) == 2, [x['number'] for x in s['receipts']])
    # stale revision
    r = await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(10, rev=a['revision'] - 1))
    check('stale revision -> 409', r.status_code == 409, r.status_code)
    # parallel two different payments same revision
    rr = await asyncio.gather(*[own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(10, rev=a['revision'])) for _ in range(2)])
    check('parallel pays: one saved, one 409', sorted(x.status_code for x in rr) == [200, 409], [x.status_code for x in rr])
    s, a = await acct(own)
    okr = [D(x)['receipt'] for x in rr if x.status_code == 200]
    if okr:
        await own.post(f"{FE}/receipts/{okr[0]['id']}/reverse", json={'reason': 'TEST parallel'})
    # parallel same request id (double click from two tabs)
    s, a = await acct(own)
    same = 'TESTdbl' + uuid.uuid4().hex[:10]
    rr = await asyncio.gather(*[own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(10, rev=a['revision'], rid=same)) for _ in range(2)])
    check('parallel same request id: both 200 same receipt', all(x.status_code == 200 for x in rr) and len({D(x)['receipt']['number'] for x in rr}) == 1,
          [(x.status_code, x.text[:120]) for x in rr])
    num_same = [D(x)['receipt'] for x in rr if x.status_code == 200]
    if num_same:
        await own.post(f"{FE}/receipts/{num_same[0]['id']}/reverse", json={'reason': 'TEST dbl'})

    # ---------- PDF
    pr = await own.get(f"{FE}/receipts/{rc['id']}/pdf")
    check('receipt pdf 200 application/pdf', pr.status_code == 200 and pr.headers.get('content-type', '').startswith('application/pdf'), (pr.status_code, pr.text[:200]))
    txt, sizes = pdf_text(pr.content) if pr.status_code == 200 else ('', [])
    check('pdf A4', sizes and abs(sizes[0][0] - 595) <= 2 and abs(sizes[0][1] - 842) <= 2, sizes)
    for w in ['KOTA/2026-27/0002', 'Rs. 12,000', 'Twelve Thousand', 'Admission', 'Term 1', 'Cash', 'Rs. 38,000', 'TEST Ravi Desk', 'TEST Riya Sharma']:
        check('pdf has ' + w, w.lower() in txt.lower(), txt[:600])
    rv = await own.post(f"{FE}/receipts/{rc['id']}/reverse", json={'reason': '  '})
    check('reverse blank reason refused', rv.status_code == 422, (rv.status_code, rv.text[:150]))
    rv = await own.post(f"{FE}/receipts/{rc['id']}/reverse", json={'reason': '   x  '})
    check('reverse whitespace-padded 1-char reason refused', rv.status_code == 422, (rv.status_code, rv.text[:150]))
    rv = await own.post(f"{FE}/receipts/{rc['id']}/reverse", json={})
    check('reverse no reason refused', rv.status_code == 422, rv.status_code)

    # ---------- access before reversing
    probes = [('GET', '/settings', None), ('GET', '/plans', None), ('GET', f'/students/{SID}', None), ('GET', '/dues', None), ('GET', '/book', None),
              ('POST', '/remind', {'student_ids': [SID]}), ('POST', f"/accounts/{a['id']}/payments", pay(10, rev=a['revision'])),
              ('POST', f"/receipts/{rc['id']}/reverse", {'reason': 'TEST teacher'}), ('PUT', '/settings', {'prefix': 'HACK'}),
              ('POST', f"/accounts/{a['id']}/discount", {'amount': 1, 'reason': 'xxx', 'revision': a['revision']}),
              ('POST', f"/accounts/{a['id']}/remove", None), ('POST', f'/students/{SID}/accounts', {'plan_id': a['plan_id']})]
    for m, p, body in probes:
        r = await teach.req(m, FE + p, **({'json': body} if body is not None else {}))
        check(f'teacher {m} {p.split("/")[1]} -> 403', r.status_code == 403, (r.status_code, r.text[:120]))
    for m, p, body in probes[:6]:
        r = await kid.req(m, FE + p, **({'json': body} if body is not None else {}))
        check(f'student {m} {p.split("/")[1]} -> 403', r.status_code == 403, (r.status_code, r.text[:120]))
        r = await dad2.req(m, FE + p, **({'json': body} if body is not None else {}))
        check(f'outsider {m} {p.split("/")[1]} -> 403/404', r.status_code in (403, 404), (r.status_code, r.text[:120]))
    r = await teach.get(FE + '/mine'); check('teacher /mine 403', r.status_code == 403, r.status_code)
    for who, c in [('teacher', teach), ('outsider', dad2), ('other student', kid2)]:
        r = await c.get(f"{FE}/receipts/{rc['id']}/pdf"); check(f'pdf 404 for {who}', r.status_code == 404, r.status_code)
    r = await kid.get(f"{FE}/receipts/{rc['id']}/pdf"); check('pdf 200 for own student', r.status_code == 200, r.status_code)
    r = await mum.get(f"{FE}/receipts/{rc['id']}/pdf"); check('pdf 200 for linked parent', r.status_code == 200, r.status_code)
    # link dad2 to student 2, then he is a parent of a different child
    c2 = D(await own.post(f'/api/institutes/{IID}/parents/students/{sid2}/code')).get('code')
    r = await dad2.post('/api/institutes/parents/claim', json={'code': c2}); check('dad2 claims code for student 2', r.status_code == 200, r.text[:200])
    r = await dad2.get(f"{FE}/receipts/{rc['id']}/pdf"); check('pdf 404 for parent of other child', r.status_code == 404, r.status_code)
    r = await dad2.get(f'/api/institutes/{IID}/parents/children/{SID}'); check('parent2 cannot open Riya child page', r.status_code == 404, r.status_code)
    r = await mum.get(f'/api/institutes/{IID}/parents/children/{sid2}'); check('mum cannot open Aman child page', r.status_code == 404, r.status_code)
    cv = D(await mum.get(f'/api/institutes/{IID}/parents/children/{SID}'))
    check('mum child view has fees balance 38,000', (cv.get('fees') or {}).get('balance') == 3_800_000, cv.get('fees'))
    check('child-view fees receipts have no staff names', all('by' not in x and 'student' not in x for x in cv.get('fees', {}).get('receipts', [])), cv.get('fees', {}).get('receipts'))
    blob = json.dumps(cv)
    check('child view never mentions other student', 'Aman' not in blob, '')

    # ---------- reverse 0002
    rv = await own.post(f"{FE}/receipts/{rc['id']}/reverse", json={'reason': 'TEST wrong amount'})
    check('reverse 0002', rv.status_code == 200, rv.text[:200])
    rv = await own.post(f"{FE}/receipts/{rc['id']}/reverse", json={'reason': 'TEST again'})
    check('reverse twice -> 404', rv.status_code == 404, rv.status_code)
    s, a = await acct(own)
    check('money owed again 50,000', s['balance'] == 5_000_000, s['balance'])
    rvw = [x for x in s['receipts'] if x['id'] == rc['id']]
    check('reversed receipt stays in student view', rvw and rvw[0]['status'] == 'reversed' and rvw[0]['reversed']['reason'] == 'TEST wrong amount', rvw)
    pr = await own.get(f"{FE}/receipts/{rc['id']}/pdf")
    txt, _ = pdf_text(pr.content) if pr.status_code == 200 else ('', [])
    check('reversed pdf downloads, marked REVERSED + reason', 'REVERSED' in txt and 'TEST wrong amount' in txt, (pr.status_code, txt[:400]))
    r = await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(5000.5, 'upi', 'UPI123456', rev=a['revision']))
    nx = D(r).get('receipt', {})
    check('next receipt takes next number', nx.get('number', '').endswith('/0005'), nx.get('number'))
    bk = D(await own.get(FE + '/book'))
    check('book today total excludes reversed = 5,000.50', bk['totals']['today'] == 500_050, bk['totals'])
    check('book by_way upi 5,000.50, cash 0', bk['totals']['by_way'].get('upi') == 500_050 and bk['totals']['by_way'].get('cash') == 0, bk['totals']['by_way'])
    check('book lists reversed receipts too', bk['totals']['reversed'] >= 3 and any(x['status'] == 'reversed' for x in bk['items']), bk['totals'])
    nums = [x['number'] for x in bk['items']]
    check('book numbers unique', len(nums) == len(set(nums)), nums)
    st = D(await own.get(FE + '/settings'))
    check('settings prefix KOTA + next number 6', st.get('prefix') == 'KOTA' and st.get('next_number') == 6, st)

    # ---------- discounts / plans
    s, a = await acct(own)
    for name, body, code in [('discount without reason', {'amount': 1000, 'reason': '', 'revision': a['revision']}, 422),
                             ('discount > total', {'amount': 50001, 'reason': 'TEST big', 'revision': a['revision']}, 422),
                             ('discount leaves fee < paid', {'amount': 46000, 'reason': 'TEST too much', 'revision': a['revision']}, 409)]:
        r = await own.post(f"{FE}/accounts/{a['id']}/discount", json=body); check('refused: ' + name, r.status_code == code, (r.status_code, r.text[:150]))
    r = await own.post(f"{FE}/accounts/{a['id']}/discount", json={'amount': 5000, 'kind': 'scholarship', 'reason': 'TEST merit', 'revision': a['revision']})
    check('scholarship 5,000 saved', r.status_code == 200, r.text[:150])
    s, a = await acct(own)
    check('net 45,000 and last instalment cut', a['net'] == 4_500_000 and a['instalments'][-1]['amount'] == 1_500_000, (a['net'], a['instalments']))
    r = await own.post(f"{FE}/accounts/{a['id']}/remove"); check('remove plan with receipts -> 409', r.status_code == 409, r.status_code)
    batch = B['batch']
    r = await own.post(FE + '/plans', json={'name': 'TEST dup', 'scope': 'batch', 'scope_id': batch, 'instalments': [
        {'label': 'Term', 'due_on': day(5), 'amount': 10}, {'label': 'term', 'due_on': day(9), 'amount': 10}]})
    check('duplicate instalment names refused', r.status_code == 422, r.status_code)
    r = await own.post(FE + '/plans', json={'name': 'TEST paise', 'scope': 'course', 'scope_id': (course.get('items') or [{}])[0].get('id'), 'instalments': [
        {'label': 'A', 'due_on': day(5), 'amount': 3333.33}, {'label': 'B', 'due_on': day(9), 'amount': 3333.33}, {'label': 'C', 'due_on': day(19), 'amount': 3333.34}]})
    p2 = D(r).get('item', {}); check('paise plan total 10,000.00', p2.get('total') == 1_000_000, (r.status_code, r.text[:200]))
    r = await own.post(FE + '/plans', json={'name': 'TEST bad date', 'scope': 'batch', 'scope_id': batch, 'instalments': [{'label': 'A', 'due_on': '2026-02-30', 'amount': 10}]})
    check('impossible date refused', r.status_code == 422, r.status_code)
    for name, disc in [('add plan discount no reason', {'amount': 100, 'reason': ''}), ('add plan discount > total', {'amount': 10000.01, 'reason': 'TEST x'})]:
        r = await own.post(f'{FE}/students/{SID}/accounts', json={'plan_id': p2['id'], 'discount': disc}); check(name + ' refused', r.status_code == 422, r.status_code)
    r = await own.post(f'{FE}/students/{SID}/accounts', json={'plan_id': p2['id'], 'discount': {'amount': 1000, 'reason': 'TEST sibling'}})
    acc2 = D(r).get('id'); check('add second plan with discount', r.status_code == 200, r.text[:150])
    r = await own.post(f'{FE}/students/{SID}/accounts', json={'plan_id': p2['id']}); check('same plan twice -> 409', r.status_code == 409, r.status_code)
    r = await own.post(f"{FE}/accounts/{acc2}/remove"); check('remove plan without receipts ok', r.status_code == 200, r.status_code)
    pl = D(await own.get(FE + '/plans'))['items']; pp = [x for x in pl if x['id'] == p2['id']][0]
    r = await own.patch(f"{FE}/plans/{p2['id']}", json={'archived': True, 'revision': pp['revision']}); check('archive plan', r.status_code == 200, r.text[:150])
    r = await own.post(f'{FE}/students/{SID}/accounts', json={'plan_id': p2['id']}); check('archived plan cannot be added', r.status_code == 404, r.status_code)

    # ---------- GST settings + maths
    r = await own.put(FE + '/settings', json={'prefix': 'KOTA', 'gst_on': True, 'gstin': '27ABCDE1234F1Z', 'gst_rate': 18, 'gst_inclusive': True})
    check('bad GSTIN refused', r.status_code == 422, r.status_code)
    r = await own.put(FE + '/settings', json={'prefix': 'KOTA', 'gst_on': True, 'gstin': '27abcde1234f1z5', 'gst_rate': 18, 'gst_inclusive': True})
    check('GST on with valid GSTIN', r.status_code == 200, r.text[:150])
    s, a = await acct(own)
    g1 = D(await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(11800, 'card', rev=a['revision']))).get('receipt', {})
    gg = g1.get('gst') or {}
    check('inclusive 11,800 -> 10,000 + 900 + 900', (gg.get('taxable'), gg.get('cgst'), gg.get('sgst'), g1.get('collected')) == (1_000_000, 90_000, 90_000, 1_180_000), gg)
    pt, _ = pdf_text((await own.get(f"{FE}/receipts/{g1['id']}/pdf")).content)
    for w in ['27ABCDE1234F1Z5', 'CGST', 'SGST', 'Rs. 10,000', 'Rs. 900']:
        check('gst pdf has ' + w, w in pt, pt[:500])
    await own.put(FE + '/settings', json={'prefix': 'KOTA', 'gst_on': True, 'gstin': '27ABCDE1234F1Z5', 'gst_rate': 18, 'gst_inclusive': False})
    s, a = await acct(own); bal0 = s['balance']
    g2 = D(await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(10000, 'cash', rev=a['revision']))).get('receipt', {})
    check('on top 10,000 -> 11,800 collected', g2.get('collected') == 1_180_000 and (g2.get('gst') or {}).get('tax') == 180_000, g2.get('gst'))
    s, a = await acct(own)
    check('on top: fee balance drops by 10,000 only', bal0 - s['balance'] == 1_000_000, (bal0, s['balance']))
    bk = D(await own.get(FE + '/book'))
    check('book today shows money actually collected (5,000.50+11,800+11,800)', bk['totals']['today'] == 500_050 + 1_180_000 + 1_180_000,
          f"today={bk['totals']['today']} (fee part only?) gst={bk['totals'].get('gst')}")
    await own.put(FE + '/settings', json={'prefix': 'KOTA', 'gst_on': False, 'gstin': '', 'gst_rate': 18, 'gst_inclusive': True})

    # ---------- remind
    r = D(await own.post(FE + '/remind', json={'student_ids': [SID, sid2, SID]}))
    check('remind: 1 sent, 1 skipped (nothing due)', r.get('sent') == 1 and r.get('skipped') == 1, r)
    r = D(await own.post(FE + '/remind', json={'student_ids': [SID]}))
    check('second remind within 20 h skipped', r.get('sent') == 0 and r.get('skipped') == 1, r)
    t = D(await kid.get(f'/api/institutes/{IID}/today'))
    check('student Today has fees line with balance + reminder', (t.get('fees') or {}).get('balance') == s['balance'] and (t.get('fees') or {}).get('reminder'), t.get('fees'))
    m = D(await kid.get(FE + '/mine'))
    check('My fees: own plan, reminder, receipts', m.get('accounts') and m.get('reminders') and m.get('receipts'), list(m))
    check('My fees receipts carry no staff names', all('by' not in x for x in m.get('receipts', [])), '')
    m2 = D(await kid2.get(FE + '/mine'))
    check('other student My fees empty', m2.get('accounts') == [] and m2.get('receipts') == [], m2)
    t2 = D(await teach.get(f'/api/institutes/{IID}/today')); check('teacher Today has no fees', 'fees' not in t2, list(t2))
    cv = D(await mum.get(f'/api/institutes/{IID}/parents/children/{SID}'))
    check('parent sees reminder', bool((cv.get('fees') or {}).get('reminders')), cv.get('fees', {}).get('reminders'))

    # ---------- switch off / pause
    r = await sa.put('/api/admin/institutes/parts', json={'part': 'fees', 'on': False}); check('switch fees off', r.status_code == 200, r.text[:150])
    await asyncio.sleep(16)
    codes = [(await own.get(FE + p)).status_code for p in ('/settings', '/plans', '/dues', '/book', f'/students/{SID}')]
    codes += [(await kid.get(FE + '/mine')).status_code, (await kid.get(f"{FE}/receipts/{g1['id']}/pdf")).status_code,
              (await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(1, rev=a['revision']))).status_code]
    check('fees off: all fee routes 404', all(c == 404 for c in codes), codes)
    cv = D(await mum.get(f'/api/institutes/{IID}/parents/children/{SID}')); check('fees off: parent card gone', 'fees' not in cv, list(cv))
    t = D(await kid.get(f'/api/institutes/{IID}/today')); check('fees off: Today line gone', 'fees' not in t, t.get('fees'))
    await sa.put('/api/admin/institutes/parts', json={'part': 'fees', 'on': True}); await asyncio.sleep(16)
    r = await sa.post(f'/api/admin/institutes/{IID}/suspend', json={'reason': 'TEST pause'}); check('pause institute', r.status_code == 200, r.text[:150])
    codes = [(await own.get(FE + '/dues')).status_code, (await kid.get(FE + '/mine')).status_code, (await mum.get(f"{FE}/receipts/{g1['id']}/pdf")).status_code,
             (await own.get(f"{FE}/receipts/{g1['id']}/pdf")).status_code]
    check('paused: 423', all(c == 423 for c in codes), codes)
    r = await sa.post(f'/api/admin/institutes/{IID}/unsuspend'); check('unpause', r.status_code == 200, r.text[:150])
    print(f'TOTAL {sum(ok for _, ok in RES)}/{len(RES)}')
    print('FAILED:', [n for n, ok in RES if not ok])

if __name__ == "__main__":
    asyncio.run(main())
