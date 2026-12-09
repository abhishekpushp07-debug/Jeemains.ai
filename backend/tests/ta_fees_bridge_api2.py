"""TEST-ONLY (testing agent iter 347): follow-up checks on the bridge: blank (3-space) reversal reason, reversed PDF + parent view after a clean reverse."""
import asyncio
from ta_fees_bridge_api import B, D, FE, IID, RES, SID, acct, check, day, pay, pdf_text, phone


async def main():
    ph = B['phones']
    own, kid, mum = await phone(ph[0]), await phone(ph[2]), await phone(ph[3])
    s, a = await acct(own)
    r = D(await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(100, rev=a['revision']))).get('receipt', {})
    rv = await own.post(f"{FE}/receipts/{r['id']}/reverse", json={'reason': '   '})
    check('reverse with 3 spaces refused', rv.status_code == 422, (rv.status_code, rv.text[:160]))
    s, a = await acct(own)
    x = [y for y in s['receipts'] if y['id'] == r['id']][0]
    print('stored reason:', repr((x.get('reversed') or {}).get('reason')))
    s, a = await acct(own)
    r = D(await own.post(f"{FE}/accounts/{a['id']}/payments", json=pay(2500, 'cheque', 'CHQ 112233 SBI', on=day(-3), rev=a['revision']))).get('receipt', {})
    s, a = await acct(own); bal = s['balance']
    cv = D(await mum.get(f'/api/institutes/{IID}/parents/children/{SID}'))
    check('parent card balance matches staff balance', cv['fees']['balance'] == bal, (cv['fees']['balance'], bal))
    rv = await own.post(f"{FE}/receipts/{r['id']}/reverse", json={'reason': 'TEST cheque bounced'})
    check('reverse ok', rv.status_code == 200, rv.text[:150])
    for who, c in [('owner', own), ('student', kid), ('parent', mum)]:
        pr = await c.get(f"{FE}/receipts/{r['id']}/pdf")
        t, _ = pdf_text(pr.content) if pr.status_code == 200 else ('', [])
        check(f'reversed pdf for {who}: REVERSED + reason + cheque ref', 'REVERSED' in t and 'TEST cheque bounced' in t and 'CHQ 112233 SBI' in t, (pr.status_code, t[-400:]))
    s2, _ = await acct(own)
    check('balance back up by 2,500', s2['balance'] - bal == 250000, (bal, s2['balance']))
    m = D(await kid.get(FE + '/mine'))
    y = [q for q in m['receipts'] if q['id'] == r['id']]
    check('student My fees keeps reversed receipt', y and y[0]['status'] == 'reversed' and y[0]['reversed']['reason'] == 'TEST cheque bounced', y)
    bk = D(await own.get(FE + '/book'))
    check('book keeps reversed backdated receipt', any(q['id'] == r['id'] and q['status'] == 'reversed' for q in bk['items']), '')
    print(f'TOTAL {sum(ok for _, ok in RES)}/{len(RES)}')

asyncio.run(main())
