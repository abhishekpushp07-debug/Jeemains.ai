"""Run Your Institute, second stage pocket 7: the printable fee receipt (A4, black and white friendly).
One address serves everyone allowed to see a receipt: the owner or a manager, the student it belongs to, and a parent linked to that
student. A teacher or anyone else gets "not found". A reversed receipt still prints, marked REVERSED with its reason."""
import html
import re

import fitz
from fastapi import APIRouter, Depends, HTTPException, Response
from starlette.concurrency import run_in_threadpool

from . import inst_fees as FE
from . import inst_parents as PR
from . import inst_people as PE
from . import inst_print as PT
from . import inst_setup as T
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/fees', tags=['Run Your Institute'])
CONTRACTS = {'inst_fees_pdf.receipt_pdf': ('institute_manager_or_own_student_or_linked_parent', 'normal', 'read')}
MODELS = {}
W, H, L, R, TOP = 595, 842, 48, 547, 50
NOT_YOURS = 'This receipt is not open to you.'
ONES = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen',
        'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen']
TENS = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']


def _two(n):
    return ONES[n] if n < 20 else (TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else ''))


def _three(n):
    return ((ONES[n // 100] + ' Hundred' + (' ' if n % 100 else '')) if n >= 100 else '') + (_two(n % 100) if n % 100 else '')


def _say(n):
    out = []
    for size, name in ((10 ** 7, 'Crore'), (10 ** 5, 'Lakh'), (1000, 'Thousand')):
        if n >= size:
            out.append((_say(n // size) if size == 10 ** 7 else _two(n // size)) + ' ' + name); n %= size
    if n:
        out.append(_three(n))
    return ' '.join(out)


def _rs(p):
    return FE.rs(p).replace('₹', 'Rs. ')   # the print font has no ₹ sign


def words(p):
    """Rupees in words, the Indian way (lakh, crore): 'Rupees Fifteen Thousand Only'."""
    n, paise = divmod(int(p), 100)
    return 'Rupees ' + (_say(n) or 'Zero') + (f' and {_two(paise)} Paise' if paise else '') + ' Only'


def _build(inst, logo, fs, r, student, batches, by):
    doc = fitz.open(); page = doc.new_page(width=W, height=H)

    def box(x0, y0, x1, y1, inner, size=10.5, align='left'):
        page.insert_htmlbox(fitz.Rect(x0, y0, x1, y1), f'<div style="font-family:sans-serif;font-size:{size}pt;line-height:1.35;text-align:{align}">{inner}</div>')

    x = L
    if logo:
        page.insert_image(fitz.Rect(L, TOP - 4, L + 48, TOP + 44), stream=logo, keep_proportion=True); x = L + 60
    e = html.escape
    box(x, TOP - 2, 360, TOP + 22, f'<b>{e(inst["name"])}</b>', 16)
    city = inst.get('city') or ''
    where = fs['address'] if city.lower() in fs['address'].lower() else ', '.join(filter(None, [fs['address'], city]))
    box(x, TOP + 22, 360, TOP + 60, e(where) + (f'<br>GSTIN: {e(r["gst"]["gstin"])}' if r.get('gst') else ''), 9.5)
    box(370, TOP - 2, R, TOP + 60, f'<b>FEE RECEIPT</b><br>No. <b>{e(r["number"])}</b><br>Date: {e(FE.day_text(r["paid_on"]))}', 11, 'right')
    y = TOP + 70
    page.draw_line((L, y), (R, y), width=0.9); y += 14
    box(L, y, R, y + 40, f'Received from <b>{e(student)}</b>' + (f' ({e(", ".join(batches))})' if batches else '') + f'<br>Fee plan: {e(r.get("plan_name", ""))}', 11)
    y += 46
    td, num = 'padding:3px 0;vertical-align:top', 'padding:3px 0;vertical-align:top;text-align:right'
    rows = ''.join(f'<tr><td style="{td}">{e(t["label"])}{" (cleared)" if t.get("cleared") else " (part)"}</td><td style="{num}">{_rs(t["amount"])}</td></tr>'
                   for t in r.get('towards') or [])
    g = r.get('gst')
    if g:
        half = f'{g["rate"] / 2:g}%'
        rows += (f'<tr><td style="{td};border-top:1px solid #000">Taxable value</td><td style="{num};border-top:1px solid #000">{_rs(g["taxable"])}</td></tr>'
                 f'<tr><td style="{td}">CGST {half}</td><td style="{num}">{_rs(g["cgst"])}</td></tr><tr><td style="{td}">SGST {half}</td><td style="{num}">{_rs(g["sgst"])}</td></tr>')
    total = g['total'] if g else r['amount']
    rows += f'<tr><td style="{td};border-top:1.5px solid #000"><b>Total received</b></td><td style="{num};border-top:1.5px solid #000"><b>{_rs(total)}</b></td></tr>'
    box(L, y, R, y + 220, f'<table style="width:100%;border-collapse:collapse">{rows}</table>', 11)
    y += 40 + 22 * (len(r.get('towards') or []) + (3 if g else 0))
    paid = FE.WAYS[r['way']] + (f' (ref. {e(r["reference"])})' if r.get('reference') else '')
    box(L, y, R, y + 120, f'<i>{e(words(total))}</i><br><br>Paid by: <b>{paid}</b><br>Balance on this plan after this payment: <b>{_rs(r.get("balance_after", 0))}</b>'
        + (f'<br>Note: {e(r["note"])}' if r.get('note') else '') + f'<br>Received by: {e(by)}', 10.5)
    y += 130
    if r['status'] == 'reversed':
        page.insert_text((L + 40, y + 70), 'REVERSED', fontsize=64, fontname='hebo', color=(0.55, 0.55, 0.55), rotate=0)
        box(L, y + 86, R, y + 130, f'Reversed on {e(FE.day_text(FE.ist_day(r["reversed"]["at"])))}: {e(r["reversed"]["reason"])}. This receipt no longer counts; its number is not used again.', 10)
    foot = 'Money received at the counter (offline) and recorded on JeeLive.ai.' + (' The institute is responsible for its tax figures.' if g else '')
    box(L, H - 70, R, H - 40, f'<span style="color:#555">{foot}</span>', 8.5)
    doc.subset_fonts()
    return doc.tobytes(garbage=3, deflate=True)


@router.get('/receipts/{rid}/pdf')
async def receipt_pdf(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need_part('fees')
    inst = await S.institutes.find_one({'id': iid}, {'_id': 0})
    r = await FE.receipts.find_one({'id': rid, 'institute_id': iid}, {'_id': 0}) if inst and inst.get('status') != 'deleted' else None
    if not r:
        raise HTTPException(404, NOT_YOURS)
    m = await S.members.find_one({'institute_id': iid, 'user_id': u['id'], 'status': 'active'}, {'_id': 0, 'role': 1})
    if m and m['role'] in S.OFFICE_ROLES and not (await S.settings())['parts']['roles']:
        m = None   # office roles count as outsiders while "More staff roles" is Off, as in S.need
    child = await S.members.find_one({'institute_id': iid, 'user_id': r['student_id'], 'role': 'student', 'status': 'active'}, {'_id': 1})
    ok = bool(m and m['role'] in S.FEES) or bool(m and m['role'] == 'student' and r['student_id'] == u['id'])
    if not ok and child and (await S.settings())['parts']['parents']:
        ok = bool(await PR.links.find_one({'institute_id': iid, 'student_id': r['student_id'], 'parent_id': u['id'], 'status': 'active'}, {'_id': 1}))
    if not ok:
        raise HTTPException(404, NOT_YOURS)
    if inst['status'] == 'suspended':
        raise HTTPException(423, S.PAUSED)
    names = await S.names([r['student_id'], r['by']], iid)
    mine = await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': r['student_id'], 'status': 'active'})
    batches = [b['name'] async for b in T.batches.find({'institute_id': iid, 'id': {'$in': mine}}, {'_id': 0, 'name': 1})]
    logo = None
    if inst.get('logo'):
        import tejas_storage as store
        try:
            logo = await run_in_threadpool(lambda: PT._png(store.get_object(inst['logo']['ref'])))
        except Exception:  # noqa: BLE001  a missing logo never stops a receipt
            logo = None
    fs = await FE.settings_of(inst)
    try:
        raw = await run_in_threadpool(_build, inst, logo, fs, r, names.get(r['student_id'], 'Student'), batches, names.get(r['by'], 'Staff'))
    except Exception:  # noqa: BLE001
        raise HTTPException(503, 'The receipt could not be made just now. Please try again in a minute.') from None
    name = re.sub(r'[^A-Za-z0-9._-]+', '-', 'Receipt ' + r['number']).strip('-')[:90]
    return Response(raw, media_type='application/pdf', headers={'Content-Disposition': f'attachment; filename="{name}.pdf"', 'Cache-Control': 'private, no-store'})
