"""Run Your Institute, second stage pocket 7: fees and receipts, recorded at the counter (behind Super Admin's "Fees and receipts" switch).
No online payment: the owner or a manager records money already received. Fee plans (per course or batch) have a total and instalments
with due dates; a student's copy of a plan can carry a discount or scholarship with a reason (later plan edits never change it).
A payment (cash, UPI with its reference, cheque, bank transfer, card machine; partial is fine) becomes a numbered receipt, in order for
each coaching and Indian financial year (April to March), e.g. KOTA/2026-27/0001, plain or with GST as the coaching chooses. A mistaken
receipt is reversed with a reason: it stays visible as reversed and its number is never reused. Money is paid against the oldest
instalment first. The dues list shows who owes what, overdue first; "Remind" leaves an in-app reminder for the student and linked
parents. Owners and managers handle fees; teachers never see them; a student or parent sees only their own. Amounts are kept in paise."""
import asyncio
import re
from datetime import date, datetime, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_parents as PR
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from . import inst_today as TD

router = APIRouter(prefix='/api/institutes/{iid}/fees', tags=['Run Your Institute'])
plans = db.tejas_inst_fee_plans
accounts = db.tejas_inst_fee_accounts
receipts = db.tejas_inst_fee_receipts
counters = db.tejas_inst_fee_counters
reminders = db.tejas_inst_fee_reminders
setts = db.tejas_inst_fee_settings
WAYS = {'cash': 'Cash', 'upi': 'UPI', 'cheque': 'Cheque', 'transfer': 'Bank transfer', 'card': 'Card machine'}
NEEDS_REF = ('upi', 'cheque', 'transfer')
GSTIN = r'^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$'
DAY = r'^\d{4}-\d{2}-\d{2}$'
MAX_RUPEES, BACKDATE_DAYS, REMIND_GAP = 10_000_000, 60, 20 * 3600
_MANAGE, _OWN = 'institute_owner_manager_or_accounts_fees', 'institute_student_or_linked_parent_own_fees'
CONTRACTS = {
    'inst_fees.get_settings': (_MANAGE, 'normal', 'read'),
    'inst_fees.put_settings': (_MANAGE, 'control', 'audited'),
    'inst_fees.list_plans': (_MANAGE, 'normal', 'read'),
    'inst_fees.new_plan': (_MANAGE, 'control', 'audited'),
    'inst_fees.change_plan': (_MANAGE, 'control', 'revision_checked'),
    'inst_fees.student_fees': (_MANAGE, 'normal', 'read'),
    'inst_fees.add_account': (_MANAGE, 'control', 'one_active_per_plan'),
    'inst_fees.set_discount': (_MANAGE, 'control', 'revision_checked'),
    'inst_fees.remove_account': (_MANAGE, 'control', 'soft_remove_without_receipts'),
    'inst_fees.pay': (_MANAGE, 'control', 'request_id_once_account_revision_locked'),
    'inst_fees.reverse': (_MANAGE, 'control', 'reversed_kept_number_never_reused'),
    'inst_fees.dues': (_MANAGE, 'normal', 'read'),
    'inst_fees.book': (_MANAGE, 'normal', 'read'),
    'inst_fees.remind': (_MANAGE, 'control', 'once_per_student_per_20_hours'),
    'inst_fees.mine': (_OWN, 'normal', 'read'),
}


class Settings(Payload):
    prefix: str = Field(pattern=r'^[A-Za-z0-9]{2,8}$')
    gst_on: bool = False
    gstin: str = Field(default='', max_length=15)
    gst_rate: float = Field(default=18, ge=0, le=28)
    gst_inclusive: bool = True
    address: str = Field(default='', max_length=200)


class Instalment(Payload):
    label: str = Field(min_length=1, max_length=60)
    due_on: str = Field(pattern=DAY)
    amount: float = Field(gt=0, le=MAX_RUPEES)


class NewPlan(Payload):
    name: str = Field(min_length=2, max_length=80)
    scope: Literal['course', 'batch']
    scope_id: str = Field(pattern=r'^[0-9a-f-]{36}$')
    instalments: list[Instalment] = Field(min_length=1, max_length=24)


class PlanChange(Payload):
    name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    instalments: Optional[list[Instalment]] = Field(default=None, min_length=1, max_length=24)
    archived: Optional[bool] = None
    revision: int = Field(ge=1)


class Discount(Payload):
    amount: float = Field(ge=0, le=MAX_RUPEES)
    kind: Literal['discount', 'scholarship'] = 'discount'
    reason: str = Field(default='', max_length=200)


class NewAccount(Payload):
    plan_id: str = Field(pattern=r'^[0-9a-f-]{36}$')
    discount: Optional[Discount] = None


class DiscountChange(Discount):
    revision: int = Field(ge=1)


class Pay(Payload):
    amount: float = Field(gt=0, le=MAX_RUPEES)
    way: Literal['cash', 'upi', 'cheque', 'transfer', 'card']
    reference: str = Field(default='', max_length=60)
    paid_on: str = Field(pattern=DAY)
    note: str = Field(default='', max_length=200)
    request_id: str = Field(pattern=r'^[A-Za-z0-9-]{8,64}$')
    revision: int = Field(ge=1)


class Reverse(Payload):
    reason: str = Field(min_length=3, max_length=200)


class Remind(Payload):
    student_ids: list[str] = Field(min_length=1, max_length=300)


MODELS = {'inst_fees.put_settings': Settings, 'inst_fees.new_plan': NewPlan, 'inst_fees.change_plan': PlanChange, 'inst_fees.add_account': NewAccount,
          'inst_fees.set_discount': DiscountChange, 'inst_fees.pay': Pay, 'inst_fees.reverse': Reverse, 'inst_fees.remind': Remind}
LIMITS = {'inst_fees.new_plan': 16 * 1024, 'inst_fees.change_plan': 16 * 1024, 'inst_fees.remind': 24 * 1024}


# ------------------------------------------------------------------ money

def paise(rupees):
    return int(round(rupees * 100))


def rs(p):
    """₹1,23,456 (or ₹1,23,456.50), the Indian way. The printed receipt writes Rs. instead (its font has no ₹)."""
    whole, part = divmod(abs(int(p)), 100)
    head, s = str(whole)[:-3], str(whole)[-3:]
    while head:
        s, head = head[-2:] + ',' + s, head[:-2]
    return ('-' if p < 0 else '') + '₹' + s + (f'.{part:02d}' if part else '')


def day_text(d):
    x = date.fromisoformat(d)
    return f'{x.day} {x:%b %Y}'


def ist_day(ts):
    return datetime.fromtimestamp(ts, TT.IST).date().isoformat()


def fy_of(d):
    y = d.year if d.month >= 4 else d.year - 1
    return f'{y}-{str(y + 1)[2:]}'


def today():
    return TT.ist_now().date()


def month_bounds(m):
    """Start and end (epoch seconds, IST) of a YYYY-MM month."""
    y, mo = int(m[:4]), int(m[5:])
    a = datetime(y, mo, 1, tzinfo=TT.IST)
    b = datetime(y + mo // 12, mo % 12 + 1, 1, tzinfo=TT.IST)
    return a.timestamp(), b.timestamp()


def collected(r):
    """Money actually taken for a receipt: with GST on top that is fee + GST."""
    return (r.get('gst') or {}).get('total', r['amount'])


def gst_parts(amount, g):
    """GST on a fee payment of `amount` paise: inclusive (the tax is inside) or exclusive (added on top). CGST and SGST are half each."""
    rate = g['rate']
    if g['inclusive']:
        taxable = int(round(amount * 100 / (100 + rate)))
        tax = amount - taxable
    else:
        taxable, tax = amount, int(round(amount * rate / 100))
    cgst = tax // 2
    return {'gstin': g['gstin'], 'rate': rate, 'inclusive': g['inclusive'], 'taxable': taxable, 'cgst': cgst, 'sgst': tax - cgst, 'tax': tax, 'total': taxable + tax}


def net_instalments(acc):
    """The account's instalments after its discount (taken off the last instalments first), oldest due first."""
    rows = sorted(({**i} for i in acc['instalments']), key=lambda i: (i['due_on'], i['label']))
    off = (acc.get('discount') or {}).get('amount', 0)
    for i in reversed(rows):
        cut = min(off, i['amount'])
        i['amount'] -= cut; off -= cut
    return rows


def standing(acc, paid, on=None):
    """Instalments with what is paid and left (oldest first), and the account's totals."""
    on = (on or today()).isoformat()
    left_money, rows = paid, []
    for i in net_instalments(acc):
        got = min(left_money, i['amount']); left_money -= got
        left = i['amount'] - got
        state = 'paid' if not left else 'overdue' if i['due_on'] < on else 'part' if got else 'due'
        rows.append({'id': i['id'], 'label': i['label'], 'due_on': i['due_on'], 'amount': i['amount'], 'paid': got, 'left': left, 'state': state})
    net = sum(r['amount'] for r in rows)
    overdue = [r for r in rows if r['state'] == 'overdue']
    nxt = next((r for r in rows if r['left']), None)
    return {'instalments': rows, 'total': acc['total'], 'discount': acc.get('discount'), 'net': net, 'paid': min(paid, net), 'balance': max(0, net - paid),
            'overdue': sum(r['left'] for r in overdue), 'overdue_since': overdue[0]['due_on'] if overdue else None,
            'next': {'label': nxt['label'], 'due_on': nxt['due_on'], 'left': nxt['left']} if nxt else None}


# ------------------------------------------------------------------ helpers

async def _staff(iid, u):
    await S.need_part('fees')
    return await S.need(iid, u, S.FEES)


async def settings_of(inst):
    d = await setts.find_one({'_id': inst['id']}, {'_id': 0}) or {}
    base = re.sub(r'[^A-Za-z0-9]', '', inst.get('city') or '')[:4] or ''.join(w[0] for w in re.findall(r'[A-Za-z0-9]+', inst['name']))[:4] or 'FEE'
    return {'prefix': (d.get('prefix') or base).upper(), 'gst_on': bool(d.get('gst_on')), 'gstin': d.get('gstin', ''), 'gst_rate': d.get('gst_rate', 18),
            'gst_inclusive': d.get('gst_inclusive', True), 'address': d.get('address', '')}


async def _student(iid, sid):
    if not re.fullmatch(r'^[0-9a-f-]{36}$', sid or '') or not await S.members.find_one({'institute_id': iid, 'user_id': sid, 'role': 'student', 'status': 'active'}, {'_id': 1}):
        raise HTTPException(404, 'This student is not in your institute.')


async def _paid(account_ids):
    out = {}
    async for g in receipts.aggregate([{'$match': {'account_id': {'$in': list(account_ids)}, 'status': 'valid'}}, {'$group': {'_id': '$account_id', 'p': {'$sum': '$amount'}}}]):
        out[g['_id']] = g['p']
    return out


def _receipt_view(r, names=None):
    out = {k: r.get(k) for k in ('id', 'number', 'amount', 'way', 'reference', 'paid_on', 'note', 'status', 'created_at', 'towards', 'gst', 'plan_name')}
    out['way_name'] = WAYS[r['way']]
    out['collected'] = collected(r)
    if r['status'] == 'reversed':
        out['reversed'] = {'at': r['reversed']['at'], 'reason': r['reversed']['reason'], 'by': (names or {}).get(r['reversed']['by'], 'Staff')}
    if names is not None:
        out['by'] = names.get(r['by'], 'Staff')
        out['student'] = {'id': r['student_id'], 'name': names.get(r['student_id'], 'Student')}
    return out


async def fees_of(iid, sid, staff=False):
    """Everything about one student's fees: each plan with its instalments, the receipts, the latest reminders."""
    accs = await accounts.find({'institute_id': iid, 'student_id': sid, 'status': 'active'}, {'_id': 0}).sort('created_at', 1).to_list(20)
    paid = await _paid(a['id'] for a in accs)
    rows = await receipts.find({'institute_id': iid, 'student_id': sid}, {'_id': 0}).sort('created_at', -1).to_list(200)
    names = await S.names({r['by'] for r in rows} | {r['reversed']['by'] for r in rows if r.get('reversed')}, iid) if staff else None
    out_acc = [{'id': a['id'], 'plan_id': a['plan_id'], 'plan_name': a['plan_name'], 'revision': a['revision'], **standing(a, paid.get(a['id'], 0))} for a in accs]
    rem = await reminders.find({'institute_id': iid, 'student_id': sid}, {'_id': 0}).sort('at', -1).limit(5).to_list(5)
    return {'accounts': out_acc, 'receipts': [_receipt_view(r, names) for r in rows], 'balance': sum(a['balance'] for a in out_acc),
            'overdue': sum(a['overdue'] for a in out_acc), 'reminders': [{'text': r['text'], 'at': r['at']} for r in rem]}


# ------------------------------------------------------------------ settings

@router.get('/settings')
async def get_settings(iid: str = S.IID, u=Depends(S.account)):
    inst, _ = await _staff(iid, u)
    fy = fy_of(today())
    c = await counters.find_one({'_id': f'{iid}:{fy}'}, {'_id': 0, 'seq': 1})
    return {**await settings_of(inst), 'year': fy, 'next_number': (c or {}).get('seq', 0) + 1}


@router.put('/settings')
async def put_settings(body: Settings, iid: str = S.IID, u=Depends(S.account)):
    inst, _ = await _staff(iid, u)
    gstin = body.gstin.strip().upper()
    if body.gst_on and not re.fullmatch(GSTIN, gstin):
        raise HTTPException(422, 'Enter your 15-character GSTIN to make GST receipts.')
    if body.gst_on and not body.gst_rate:
        raise HTTPException(422, 'Enter the GST rate.')
    await setts.update_one({'_id': iid}, {'$set': {'prefix': body.prefix.upper(), 'gst_on': body.gst_on, 'gstin': gstin, 'gst_rate': body.gst_rate,
                                                   'gst_inclusive': body.gst_inclusive, 'address': S.text(body.address), 'at': now(), 'by': u['id']}}, upsert=True)
    await S.log(iid, u, 'Fee settings saved', f"{body.prefix.upper()} · GST {'on' if body.gst_on else 'off'}")
    return {**await settings_of(inst), 'message': 'Fee settings saved. New receipts use them; earlier receipts stay as they were.'}


# ------------------------------------------------------------------ plans

def _instalments(rows):
    out = []
    for r in rows:
        TT._day(r.due_on, 'An instalment date')
        label = S.text(r.label)
        if not label:
            raise HTTPException(422, 'Give each instalment a name.')
        out.append({'id': uid(), 'label': label, 'due_on': r.due_on, 'amount': paise(r.amount)})
    if len({r['label'].lower() for r in out}) != len(out):
        raise HTTPException(422, 'Give each instalment its own name.')
    return out


def _plan_view(p, scopes):
    return {**{k: p[k] for k in ('id', 'name', 'scope', 'scope_id', 'total', 'instalments', 'status', 'revision')}, 'scope_name': scopes.get(p['scope_id'], '')}


async def _scopes(iid):
    return {x['id']: x['name'] for k in ('courses', 'batches') async for x in T.coll(k).find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})}


@router.get('/plans')
async def list_plans(iid: str = S.IID, u=Depends(S.account)):
    await _staff(iid, u)
    rows = await plans.find({'institute_id': iid}, {'_id': 0}).sort('created_at', -1).to_list(300)
    used = {g['_id']: g['n'] async for g in accounts.aggregate([{'$match': {'institute_id': iid, 'status': 'active'}}, {'$group': {'_id': '$plan_id', 'n': {'$sum': 1}}}])}
    scopes = await _scopes(iid)
    return {'items': [{**_plan_view(p, scopes), 'students': used.get(p['id'], 0)} for p in rows]}


@router.post('/plans')
async def new_plan(body: NewPlan, iid: str = S.IID, u=Depends(S.account)):
    await _staff(iid, u)
    await T._active('courses' if body.scope == 'course' else 'batches', iid, body.scope_id)
    if len(S.text(body.name)) < 2:
        raise HTTPException(422, 'Give the plan a name.')
    if await plans.count_documents({'institute_id': iid, 'status': 'active'}) >= 300:
        raise HTTPException(409, 'Your institute has 300 active fee plans. Archive old ones first.')
    ins = _instalments(body.instalments)
    p = {'id': uid(), 'institute_id': iid, 'name': S.text(body.name), 'scope': body.scope, 'scope_id': body.scope_id, 'instalments': ins,
         'total': sum(i['amount'] for i in ins), 'status': 'active', 'revision': 1, 'created_at': now(), 'by': u['id']}
    await plans.insert_one(dict(p))
    await S.log(iid, u, 'Fee plan made', f"{p['name']}: {rs(p['total'])}")
    return {'item': _plan_view(p, await _scopes(iid)), 'message': f"Fee plan \"{p['name']}\" made: {rs(p['total'])} in {len(ins)} instalment{'s' if len(ins) != 1 else ''}."}


@router.patch('/plans/{rid}')
async def change_plan(body: PlanChange, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await _staff(iid, u)
    p = await plans.find_one({'id': rid, 'institute_id': iid}, {'_id': 0})
    if not p:
        raise HTTPException(404, 'This fee plan is not in your institute.')
    sets = {}
    if body.name is not None:
        if len(S.text(body.name)) < 2:
            raise HTTPException(422, 'Give the plan a name.')
        sets['name'] = S.text(body.name)
    if body.instalments is not None:
        sets['instalments'] = _instalments(body.instalments); sets['total'] = sum(i['amount'] for i in sets['instalments'])
    if body.archived is not None:
        sets['status'] = 'archived' if body.archived else 'active'
    if not sets:
        return {'revision': p['revision'], 'message': 'Nothing changed.'}
    done = await plans.update_one({'id': rid, 'revision': body.revision}, {'$set': {**sets, 'updated_at': now()}, '$inc': {'revision': 1}})
    if not done.modified_count:
        raise HTTPException(409, 'This plan changed a moment ago. Reload and try again.')
    await S.log(iid, u, 'Fee plan changed', p['name'])
    return {'revision': body.revision + 1, 'message': 'Plan archived.' if sets.get('status') == 'archived' else 'Plan saved. Students already on it keep their own copy.'}


# ------------------------------------------------------------------ a student's fees (staff)

def _discount(d, total):
    if not d or not d.amount:
        return None
    if paise(d.amount) > total:
        raise HTTPException(422, f'The {d.kind} cannot be more than the plan total, {rs(total)}.')
    if len(S.text(d.reason)) < 3:
        raise HTTPException(422, f'Write the reason for the {d.kind}.')
    return {'amount': paise(d.amount), 'kind': d.kind, 'reason': S.text(d.reason)}


@router.get('/students/{rid}')
async def student_fees(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await _staff(iid, u)
    await _student(iid, rid)
    mine = await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': rid, 'status': 'active'})
    courses = await T.batches.distinct('course_id', {'institute_id': iid, 'id': {'$in': mine}})
    scopes = await _scopes(iid)
    offer = await plans.find({'institute_id': iid, 'status': 'active'}, {'_id': 0}).sort('name', 1).to_list(300)
    offer.sort(key=lambda p: (p['scope_id'] not in mine and p['scope_id'] not in courses, p['name'].lower()))
    name = (await S.names([rid], iid)).get(rid, 'Student')
    return {'student': {'id': rid, 'name': name, 'batches': [scopes.get(b, '') for b in mine]}, **await fees_of(iid, rid, staff=True),
            'plans': [{**_plan_view(p, scopes), 'fits': p['scope_id'] in mine or p['scope_id'] in courses} for p in offer], 'ways': WAYS, 'today': today().isoformat()}


@router.post('/students/{rid}/accounts')
async def add_account(body: NewAccount, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await _staff(iid, u)
    await _student(iid, rid)
    p = await plans.find_one({'id': body.plan_id, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not p:
        raise HTTPException(404, 'Choose an active fee plan of your institute.')
    disc = _discount(body.discount, p['total'])
    if await accounts.find_one({'institute_id': iid, 'student_id': rid, 'plan_id': p['id'], 'status': 'active'}, {'_id': 1}):
        raise HTTPException(409, 'This student is already on this plan.')
    a = {'id': uid(), 'institute_id': iid, 'student_id': rid, 'plan_id': p['id'], 'plan_name': p['name'], 'total': p['total'],
         'instalments': p['instalments'], 'discount': disc, 'status': 'active', 'revision': 1, 'created_at': now(), 'by': u['id'],
         'history': [{'at': now(), 'by': u['id'], 'what': f"Plan added: {p['name']}" + (f" with {disc['kind']} {rs(disc['amount'])} ({disc['reason']})" if disc else '')}]}
    try:
        await accounts.insert_one(dict(a))
    except DuplicateKeyError:
        raise HTTPException(409, 'This student is already on this plan.') from None
    await S.log(iid, u, 'Fee plan added to student', f"{p['name']}" + (f" · {disc['kind']} {rs(disc['amount'])}" if disc else ''))
    return {'id': a['id'], 'message': f"{p['name']} added." + (f" {disc['kind'].capitalize()} {rs(disc['amount'])}." if disc else '')}


async def _account(iid, rid):
    a = await accounts.find_one({'id': rid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not a:
        raise HTTPException(404, 'This fee record is not in your institute.')
    return a


@router.post('/accounts/{rid}/discount')
async def set_discount(body: DiscountChange, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await _staff(iid, u)
    a = await _account(iid, rid)
    disc = _discount(body, a['total'])
    paid = (await _paid([rid])).get(rid, 0)
    if a['total'] - (disc or {}).get('amount', 0) < paid:
        raise HTTPException(409, f'{rs(paid)} is already paid, more than the fee would be after this. Reverse a receipt first.')
    what = f"{disc['kind'].capitalize()} set to {rs(disc['amount'])}: {disc['reason']}" if disc else 'Discount removed'
    done = await accounts.update_one({'id': rid, 'revision': body.revision}, {'$set': {'discount': disc, 'updated_at': now()}, '$inc': {'revision': 1},
                                                                            '$push': {'history': {'at': now(), 'by': u['id'], 'what': what}}})
    if not done.modified_count:
        raise HTTPException(409, 'This fee record changed a moment ago. Reload and try again.')
    await S.log(iid, u, 'Fee discount changed', what)
    return {'revision': body.revision + 1, 'message': what + '.'}


@router.post('/accounts/{rid}/remove')
async def remove_account(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await _staff(iid, u)
    a = await _account(iid, rid)
    if await receipts.find_one({'account_id': rid, 'status': 'valid'}, {'_id': 1}):
        raise HTTPException(409, 'This plan has receipts. Reverse them first if it was added by mistake.')
    await accounts.update_one({'id': rid, 'status': 'active'}, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
    await S.log(iid, u, 'Fee plan removed from student', a['plan_name'])
    return {'message': f"{a['plan_name']} removed from this student."}


# ------------------------------------------------------------------ payments and receipts

@router.post('/accounts/{rid}/payments')
async def pay(body: Pay, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    inst, _ = await _staff(iid, u)
    old = await receipts.find_one({'institute_id': iid, 'request_id': body.request_id}, {'_id': 0})
    if old:
        return {'receipt': _receipt_view(old), 'message': f"Already saved as receipt {old['number']}."}
    a = await _account(iid, rid)
    await _student(iid, a['student_id'])
    on = TT._day(body.paid_on, 'The payment date')
    if not today() - timedelta(days=BACKDATE_DAYS) <= on <= today():
        raise HTTPException(422, f'The payment date must be today or in the last {BACKDATE_DAYS} days.')
    ref = S.text(body.reference)
    if body.way in NEEDS_REF and len(ref) < 4:
        raise HTTPException(422, {'upi': 'Enter the UPI reference number.', 'cheque': 'Enter the cheque number and bank.', 'transfer': 'Enter the bank transfer reference.'}[body.way])
    amount = paise(body.amount)
    before = standing(a, (await _paid([rid])).get(rid, 0), on)
    if amount > before['balance']:
        raise HTTPException(422, f"That is more than the {rs(before['balance'])} still due on this plan.")
    locked = await accounts.update_one({'id': rid, 'revision': body.revision, 'status': 'active'}, {'$inc': {'revision': 1}})
    if not locked.modified_count:
        for _ in range(6):   # the same tap a moment ago on another screen: give back that receipt instead of an error
            old = await receipts.find_one({'institute_id': iid, 'request_id': body.request_id}, {'_id': 0})
            if old:
                return {'receipt': _receipt_view(old), 'message': f"Already saved as receipt {old['number']}."}
            await asyncio.sleep(0.25)
        raise HTTPException(409, 'This fee record changed a moment ago (maybe another payment). Reload and check before saving again.')
    fs = await settings_of(inst)
    fy = fy_of(on)
    c = await counters.find_one_and_update({'_id': f'{iid}:{fy}'}, {'$inc': {'seq': 1}}, upsert=True, return_document=ReturnDocument.AFTER)
    towards, money = [], amount
    for i in before['instalments']:
        if money and i['left']:
            got = min(money, i['left']); money -= got
            towards.append({'label': i['label'], 'amount': got, 'cleared': got == i['left']})
    r = {'id': uid(), 'institute_id': iid, 'student_id': a['student_id'], 'account_id': rid, 'plan_name': a['plan_name'], 'request_id': body.request_id,
         'number': f"{fs['prefix']}/{fy}/{c['seq']:04d}", 'fy': fy, 'seq': c['seq'], 'amount': amount, 'way': body.way, 'reference': ref,
         'paid_on': body.paid_on, 'note': S.text(body.note), 'towards': towards, 'balance_after': before['balance'] - amount,
         'gst': gst_parts(amount, {'gstin': fs['gstin'], 'rate': fs['gst_rate'], 'inclusive': fs['gst_inclusive']}) if fs['gst_on'] else None,
         'status': 'valid', 'created_at': now(), 'by': u['id']}
    try:
        await receipts.insert_one(dict(r))
    except DuplicateKeyError:   # the same request a moment ago, on another screen
        old = await receipts.find_one({'institute_id': iid, 'request_id': body.request_id}, {'_id': 0})
        return {'receipt': _receipt_view(old), 'message': f"Already saved as receipt {old['number']}."}
    await S.log(iid, u, 'Fee received', f"{r['number']}: {rs(amount)} by {WAYS[body.way]}")
    return {'receipt': _receipt_view(r), 'message': f"Receipt {r['number']} saved: {rs(r['gst']['total'] if r['gst'] else amount)} by {WAYS[body.way]}."}


@router.post('/receipts/{rid}/reverse')
async def reverse(body: Reverse, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await _staff(iid, u)
    why = S.text(body.reason)
    if len(why) < 3:
        raise HTTPException(422, 'Write the reason for reversing this receipt.')
    t = now()
    r = await receipts.find_one_and_update({'id': rid, 'institute_id': iid, 'status': 'valid'},
                                           {'$set': {'status': 'reversed', 'reversed': {'at': t, 'by': u['id'], 'reason': why}}},
                                           projection={'_id': 0}, return_document=ReturnDocument.AFTER)
    if not r:
        raise HTTPException(404, 'This receipt is not here or is already reversed.')
    await accounts.update_one({'id': r['account_id']}, {'$inc': {'revision': 1}})
    await S.log(iid, u, 'Receipt reversed', f"{r['number']}: {why}")
    return {'message': f"Receipt {r['number']} reversed. It stays in the book as reversed; its number is not used again."}


# ------------------------------------------------------------------ dues, the counter book, reminders

async def _dues(iid, batch=None):
    students = await S.members.distinct('user_id', {'institute_id': iid, 'role': 'student', 'status': 'active'})
    if batch:
        students = await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': batch, 'status': 'active', 'user_id': {'$in': students}})
    accs = await accounts.find({'institute_id': iid, 'status': 'active', 'student_id': {'$in': students}}, {'_id': 0, 'history': 0}).to_list(20000)
    paid = await _paid(a['id'] for a in accs)
    by = {}
    for a in accs:
        st = standing(a, paid.get(a['id'], 0))
        b = by.setdefault(a['student_id'], {'balance': 0, 'overdue': 0, 'overdue_since': None, 'next': None, 'net': 0, 'paid': 0})
        b['balance'] += st['balance']; b['overdue'] += st['overdue']; b['net'] += st['net']; b['paid'] += st['paid']
        if st['overdue_since'] and (not b['overdue_since'] or st['overdue_since'] < b['overdue_since']):
            b['overdue_since'] = st['overdue_since']
        if st['next'] and (not b['next'] or st['next']['due_on'] < b['next']['due_on']):
            b['next'] = st['next']
    return by


@router.get('/dues')
async def dues(batch: Optional[str] = Query(None, pattern=r'^[0-9a-f-]{36}$'), iid: str = S.IID, u=Depends(S.account)):
    await _staff(iid, u)
    by = await _dues(iid, batch)
    owing = {k: v for k, v in by.items() if v['balance'] > 0}
    names = await S.names(owing, iid)
    batch_names = {x['id']: x['name'] async for x in T.batches.find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})}
    of = {}
    async for e in PE.enrol.find({'institute_id': iid, 'status': 'active', 'user_id': {'$in': list(owing)}}, {'_id': 0, 'user_id': 1, 'batch_id': 1}):
        of.setdefault(e['user_id'], []).append(batch_names.get(e['batch_id'], ''))
    last = {g['_id']: g['at'] async for g in reminders.aggregate([{'$match': {'institute_id': iid, 'student_id': {'$in': list(owing)}}},
                                                                   {'$group': {'_id': '$student_id', 'at': {'$max': '$at'}}}])}
    rows = [{'id': k, 'name': names.get(k, 'Student'), 'batches': sorted(filter(None, of.get(k, []))), 'reminded_at': last.get(k), **v} for k, v in owing.items()]
    rows.sort(key=lambda r: (r['overdue'] == 0, r['overdue_since'] or '9999', (r['next'] or {}).get('due_on') or '9999', r['name'].lower()))
    return {'items': rows, 'total_due': sum(r['balance'] for r in rows), 'total_overdue': sum(r['overdue'] for r in rows),
            'students_on_plans': len(by), 'today': today().isoformat()}


@router.get('/book')
async def book(month: Optional[str] = Query(None, pattern=r'^\d{4}-\d{2}$'), iid: str = S.IID, u=Depends(S.account)):
    await _staff(iid, u)
    m = month or today().isoformat()[:7]
    rows = await receipts.find({'institute_id': iid, 'paid_on': {'$regex': '^' + m}}, {'_id': 0}).sort([('paid_on', -1), ('created_at', -1)]).to_list(5000)
    a, b = month_bounds(m)   # receipts of earlier months reversed in this month are shown too (not counted again)
    late = await receipts.find({'institute_id': iid, 'status': 'reversed', 'reversed.at': {'$gte': a, '$lt': b}, 'paid_on': {'$lt': m}}, {'_id': 0}).sort('reversed.at', -1).to_list(500)
    names = await S.names({r['student_id'] for r in rows + late} | {r['by'] for r in rows + late} | {r['reversed']['by'] for r in rows + late if r.get('reversed')}, iid)
    valid = [r for r in rows if r['status'] == 'valid']
    d = today().isoformat()
    return {'month': m, 'items': [_receipt_view(r, names) for r in rows], 'reversed_later': [_receipt_view(r, names) for r in late],
            'totals': {'month': sum(collected(r) for r in valid), 'today': sum(collected(r) for r in valid if r['paid_on'] == d),
                       'by_way': {w: sum(collected(r) for r in valid if r['way'] == w) for w in WAYS}, 'reversed': sum(1 for r in rows if r['status'] == 'reversed'),
                       'gst': sum((r.get('gst') or {}).get('tax', 0) for r in valid)}}


@router.post('/remind')
async def remind(body: Remind, iid: str = S.IID, u=Depends(S.account)):
    await _staff(iid, u)
    ids = list(dict.fromkeys(body.student_ids))
    by = await _dues(iid)
    t = now()
    sent = skipped = 0
    for sid in ids:
        d = by.get(sid)
        if not d or d['balance'] <= 0:
            skipped += 1
            continue
        if await reminders.find_one({'institute_id': iid, 'student_id': sid, 'at': {'$gt': t - REMIND_GAP}}, {'_id': 1}):
            skipped += 1
            continue
        due = (f"{rs(d['overdue'])} was due by {day_text(d['overdue_since'])}" if d['overdue'] else
               f"{rs(d['next']['left'])} is due on {day_text(d['next']['due_on'])}" if d['next'] else rs(d['balance']) + ' is due')
        await reminders.insert_one({'id': uid(), 'institute_id': iid, 'student_id': sid, 'text': f"Fee reminder: {due}. Total still to pay: {rs(d['balance'])}. Please pay at the institute counter.",
                                    'at': t, 'by': u['id']})
        sent += 1
    await S.log(iid, u, 'Fee reminders sent', f'{sent} sent, {skipped} skipped')
    msg = f"Reminder sent to {sent} student{'s' if sent != 1 else ''} and their linked parents (in the app)." if sent else 'No reminder sent.'
    return {'sent': sent, 'skipped': skipped, 'message': msg + (f' {skipped} skipped (nothing due, or reminded in the last 20 hours).' if skipped else '')}


# ------------------------------------------------------------------ the student, the parent

@router.get('/mine')
async def mine(iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('fees')
    _, m = await S.need(iid, u)
    if m['role'] != 'student':
        raise HTTPException(403, 'Fees here are for students. Staff open Fees from the Fees tab.')
    return await fees_of(iid, u['id'])


async def _today_hook(iid, u, m):
    if m['role'] != 'student' or not (await S.settings())['parts']['fees']:
        return {}
    f = await fees_of(iid, u['id'])
    if not f['accounts']:
        return {}
    nxt = min((a['next'] for a in f['accounts'] if a['next']), key=lambda n: n['due_on'], default=None)
    fresh = [r for r in f['reminders'] if r['at'] > now() - 14 * 86400]
    return {'fees': {'balance': f['balance'], 'overdue': f['overdue'], 'next': nxt, 'reminder': fresh[0] if fresh else None}}


async def _child_hook(iid, sid):
    if not (await S.settings())['parts']['fees']:
        return {}
    return {'fees': await fees_of(iid, sid)}


async def indexes():
    for c in (plans, accounts, receipts, reminders):
        await SafeIndexes(c).create_index('id', unique=True)
    await SafeIndexes(plans).create_index([('institute_id', 1), ('status', 1)])
    a = SafeIndexes(accounts)
    await a.create_index([('institute_id', 1), ('student_id', 1), ('status', 1)])
    await a.create_index([('student_id', 1), ('plan_id', 1)], unique=True, partialFilterExpression={'status': 'active'}, name='one_active_per_plan')
    r = SafeIndexes(receipts)
    await r.create_index([('institute_id', 1), ('request_id', 1)], unique=True)
    await r.create_index([('institute_id', 1), ('number', 1)], unique=True)
    await r.create_index([('institute_id', 1), ('student_id', 1), ('created_at', -1)])
    await r.create_index([('institute_id', 1), ('paid_on', -1)])
    await r.create_index([('account_id', 1), ('status', 1)])
    await SafeIndexes(reminders).create_index([('institute_id', 1), ('student_id', 1), ('at', -1)])


TD.EXTRA.append(_today_hook)
PR.CHILD_EXTRA.append(_child_hook)
