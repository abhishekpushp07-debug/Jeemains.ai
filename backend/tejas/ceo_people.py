"""JLive Command feed, registrations: every student account (one account = one signup, whatever later logs in), newest first, 100 a page,
with the student's own registered phone in full and the contacts the student chose to share (Mission "Contacts se invite").
Search goes in the body. Daily counts in India time. Older accounts show "unknown" for where they signed up."""
from datetime import datetime
from typing import Literal
from fastapi import APIRouter, Depends, Query
from .ceo import DATE, day_key, left_out, span, start_of, DAY
from .ceo_aits import Search, ist, who
from .db import db
from . import ceo_feed as F

router = APIRouter(prefix='/api/ceo/v1/registrations', tags=['JLive Command feed (read-only)'])
contacts = db.tejas_invite_contacts
SHOWN = 20


def state_of(p):
    return 'deleted' if p.get('purged_at') else 'deleting' if p.get('deleted_at') else 'blocked' if p.get('blocked_at') else 'active'


async def shared(ids):
    out = {}
    async for r in contacts.aggregate([{'$match': {'user_id': {'$in': ids}, 'removed_at': None}}, {'$sort': {'at': -1}},
                                       {'$group': {'_id': '$user_id', 'total': {'$sum': 1}, 'items': {'$push': {'name': '$name', 'phone': '$phone', 'at': '$at'}}}}]):
        out[r['_id']] = {'total': r['total'], 'items': [{'name': c.get('name') or '', 'phone': c['phone'], 'shared_at_utc': F.utc(c['at'])} for c in r['items'][:SHOWN]]}
    return out


def reg_row(p, c):
    gone = state_of(p) in ('deleted', 'deleting')   # the student asked to delete the account: their friends' numbers stay out
    who = F.student(p)
    return {**who, **({'phone': None, 'name': 'Account deleted', 'name_provided': False} if state_of(p) == 'deleted' else {}),
            'joined_at_utc': F.utc(p.get('created_at')), 'joined_at_ist': ist(p.get('created_at')),
            'signup_source': F.signup_source(p), 'signup_device': p.get('signup_device') if F.signup_source(p) == 'web' else None,
            'account_state': state_of(p), 'contacts_shared': {'total': 0, 'items': []} if gone or not c else c,
            'contacts_note': f'Up to {SHOWN} newest here; GET /api/ceo/v1/students/{{id}} lists all.'}


async def page_of(match, page, order):
    total = await F.profiles.count_documents(match)
    rows = await F.profiles.find(match, F.PROFILE).sort(order).skip((page - 1) * F.PAGE).limit(F.PAGE).to_list(F.PAGE)
    c = await shared([p['id'] for p in rows if not p.get('deleted_at')]) if rows else {}
    return {'total': total, 'page': page, 'pages': max(1, -(-total // F.PAGE)), 'page_size': F.PAGE, 'items': [reg_row(p, c.get(p['id'])) for p in rows]}


def joined(frm, to):
    if not frm and not to:
        return {}
    a, b = span(frm, to, days=30, cap=4000)
    return {'created_at': {'$gte': start_of(a), '$lt': start_of(b) + DAY}}


@router.get('')
async def registrations(page: int = Query(1, ge=1, le=100000), sort: Literal['new', 'old'] = 'new', frm: str | None = Query(None, alias='from', pattern=DATE),
                        to: str | None = Query(None, pattern=DATE), _=Depends(F.feed)):
    match = {'id': {'$nin': (await left_out())['students']}, **joined(frm, to)}
    order = [('created_at', -1 if sort == 'new' else 1), ('id', 1)]
    return F.envelope({'sort': sort, **await page_of(match, page, order)})


@router.post('/search')
async def search(data: Search, _=Depends(F.feed)):
    out = set((await left_out())['students'])
    ids = [i for i in await who(data.q) if i not in out][:5000]
    return F.envelope({'searched_by': 'name_or_phone', **await page_of({'id': {'$in': ids}}, data.page, [('created_at', -1), ('id', 1)])})


@router.get('/daily')
async def daily(frm: str | None = Query(None, alias='from', pattern=DATE), to: str | None = Query(None, pattern=DATE), _=Depends(F.feed)):
    a, b = span(frm, to, days=30, cap=400)
    days = [datetime.fromordinal(a.toordinal() + i).date().isoformat() for i in range((b - a).days + 1)]
    rows = {d: {'date': d, 'signups': 0, 'web': 0, 'android': 0, 'unknown': 0} for d in days}
    ch = lambda c: {'$sum': {'$cond': [{'$eq': ['$signup_channel', c]}, 1, 0]}}  # noqa: E731
    async for r in F.profiles.aggregate([{'$match': {'id': {'$nin': (await left_out())['students']}, 'created_at': {'$gte': start_of(a), '$lt': start_of(b) + DAY}}},
                                         {'$group': {'_id': day_key('created_at'), 'n': {'$sum': 1}, 'web': ch('web'), 'app': ch('app')}}]):
        if r['_id'] in rows:
            rows[r['_id']].update(signups=r['n'], web=r['web'], android=r['app'], unknown=r['n'] - r['web'] - r['app'])
    return F.envelope({'from': a.isoformat(), 'to': b.isoformat(), 'timezone': 'Asia/Kolkata', 'rows': [rows[d] for d in days]})


CONTRACTS = {f'ceo_people.{n}': F._R for n in ('registrations', 'search', 'daily')}
MODELS = {'ceo_people.search': Search}
