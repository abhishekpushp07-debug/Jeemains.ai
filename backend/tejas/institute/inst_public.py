"""Run Your Institute, Phase 2 pocket 5: the coaching's public page and admission enquiries (Super Admin switch "public").
Owner and managers write the page at /coaching/<address>: about, highlights, the courses they pick, and only the contact details they
type for it. Anyone may read a published page and send an enquiry (no login; limited per visitor, per phone and per institute; a hidden
field catches bots). Enquiries reach the students' desk (owner, managers, counsellor, front desk) with a status, a note and a date to
call next. Teachers and accounts never see them. Nothing is shown publicly that the owner did not write for the page."""
import hashlib
import re
from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal, Optional

import phonenumbers
from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request
from pydantic import Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from ..db import SafeIndexes, db, now, uid
from ..phone import client_ip, normalize_phone
from ..rate_limits import increment
from ..request_contracts import Payload
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from . import inst_today as TD

router = APIRouter(tags=['Run Your Institute'])
pages = db.tejas_inst_pages
enquiries = db.tejas_inst_enquiries
counters = db.tejas_phone_limits   # short-lived counters that expire by themselves (TTL on expires_at)
MOBILE = (phonenumbers.PhoneNumberType.MOBILE, phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE)

ID = r'^[0-9a-f-]{36}$'
SLUG = r'^[a-z0-9][a-z0-9-]{1,38}[a-z0-9]$'
RESERVED = {'admin', 'api', 'app', 'edit', 'help', 'institute', 'jeelive', 'login', 'new', 'support', 'test', 'www', 'coaching'}
STATUSES = ('new', 'called', 'visited', 'joined', 'closed')
CLASSES = {'9': 'Class 9', '10': 'Class 10', '11': 'Class 11', '12': 'Class 12', 'dropper': 'Dropper (12th passed)', 'other': 'Other'}
PER_IP_HOUR, PER_PHONE_DAY, PER_INSTITUTE_DAY = 6, 2, 300
EMAIL = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]{2,}$')
THANKS = 'Thank you. {name} will call you soon.'
_PAGE = 'institute_owner_or_manager_public_page_own_institute'
_DESK = 'institute_students_desk_enquiries_own_institute'
CONTRACTS = {
    'inst_public.page_settings': (_PAGE, 'normal', 'read'),
    'inst_public.save_page': (_PAGE, 'control', 'revision_checked_unique_address'),
    'inst_public.list_enquiries': (_DESK, 'normal', 'read'),
    'inst_public.update_enquiry': (_DESK, 'control', 'revision_checked_audited'),
    'inst_public.public_page': ('public_published_page_fields_only', 'normal', 'read'),
    'inst_public.send_enquiry': ('public_enquiry_rate_limited_no_login', 'control', 'append_only_rate_limited'),
}
Line = Annotated[str, Field(max_length=90)]
Uid = Annotated[str, Field(pattern=ID)]


class Page(Payload):
    slug: str = Field(pattern=SLUG)
    published: bool
    about: str = Field(default='', max_length=1500)
    highlights: list[Line] = Field(default_factory=list, max_length=6)
    course_ids: list[Uid] = Field(default_factory=list, max_length=20)
    phone: str = Field(default='', max_length=20)
    email: str = Field(default='', max_length=120)
    address: str = Field(default='', max_length=240)
    timings: str = Field(default='', max_length=120)
    revision: int = Field(ge=0)


class Enquiry(Payload):
    name: str = Field(min_length=2, max_length=60)
    phone: str = Field(min_length=6, max_length=20)
    class_level: Literal['9', '10', '11', '12', 'dropper', 'other']
    course_id: Optional[Uid] = None
    message: str = Field(default='', max_length=600)
    website: str = Field(default='', max_length=200)   # hidden in the form: people leave it empty, bots fill it


class EnquiryEdit(Payload):
    status: Literal['new', 'called', 'visited', 'joined', 'closed']
    note: str = Field(default='', max_length=500)
    next_on: Optional[str] = Field(default=None, pattern=TT.DAY)
    revision: int = Field(ge=1)


MODELS = {'inst_public.save_page': Page, 'inst_public.send_enquiry': Enquiry, 'inst_public.update_enquiry': EnquiryEdit}
LIMITS = {'inst_public.save_page': 16 * 1024}


def _h(v):
    return hashlib.sha256(v.encode()).hexdigest()[:24]


def _slugify(v):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', (v or '').lower())).strip('-')[:30].strip('-')


async def _suggest(inst):
    base = _slugify(f"{inst['name']} {inst.get('city') or ''}") or 'my-coaching'
    base = base if len(base) >= 3 and base not in RESERVED else f'{base}-classes'.strip('-')
    for n in range(1, 50):
        s = base if n == 1 else f'{base[:36]}-{n}'
        if not await pages.find_one({'slug': s}, {'_id': 1}):
            return s
    return f'{base[:30]}-{uid()[:6]}'


async def _courses(iid, ids=None):
    q = {'institute_id': iid, 'status': 'active', **({'id': {'$in': ids}} if ids is not None else {})}
    return [{'id': c['id'], 'name': c['name']} async for c in T.courses.find(q, {'_id': 0, 'id': 1, 'name': 1}).sort('name', 1)]


def _own(p):
    return {k: p.get(k) for k in ('slug', 'published', 'about', 'highlights', 'course_ids', 'phone', 'email', 'address', 'timings', 'revision', 'updated_at')}


# ------------------------------------------------------------------ the page (owner and managers)

@router.get('/api/institutes/{iid}/public')
async def page_settings(iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('public')
    inst, _ = await S.need(iid, u, S.MANAGE)
    p = await pages.find_one({'institute_id': iid}, {'_id': 0}) or {'slug': await _suggest(inst), 'published': False, 'about': '', 'highlights': [],
                                                                     'course_ids': [], 'phone': '', 'email': '', 'address': '', 'timings': '', 'revision': 0}
    return {'page': _own(p), 'courses': await _courses(iid), 'live': (await S.settings())['mode'] == 'all'}


@router.put('/api/institutes/{iid}/public')
async def save_page(body: Page, iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('public')
    await S.need(iid, u, S.MANAGE)
    if body.slug in RESERVED:
        raise HTTPException(422, 'This address is kept for JeeLive. Choose another.')
    phone = normalize_phone(body.phone) if body.phone.strip() else ''
    email = body.email.strip().lower()
    if email and not EMAIL.match(email):
        raise HTTPException(422, 'Enter a valid email address, or leave it empty.')
    ids = list(dict.fromkeys(body.course_ids))
    if len(await _courses(iid, ids)) != len(ids):
        raise HTTPException(422, 'Pick courses of your institute (active ones).')
    about = (body.about or '').strip()
    if body.published and len(S.text(about)) < 20:
        raise HTTPException(422, 'Write at least a line or two about your coaching before publishing.')
    doc = {'slug': body.slug, 'published': body.published, 'about': re.sub(r'\n{3,}', '\n\n', about), 'highlights': [S.text(x) for x in body.highlights if S.text(x)],
           'course_ids': ids, 'phone': phone, 'email': email, 'address': S.text(body.address), 'timings': S.text(body.timings), 'updated_at': now(), 'updated_by': u['id']}
    busy = HTTPException(409, 'Someone changed this page just now. Reload and try again.')
    try:
        if body.revision == 0:
            await pages.insert_one({**doc, 'institute_id': iid, 'revision': 1, 'created_at': doc['updated_at']})
        elif not (await pages.update_one({'institute_id': iid, 'revision': body.revision}, {'$set': doc, '$inc': {'revision': 1}})).matched_count:
            raise busy
    except DuplicateKeyError:
        if await pages.find_one({'slug': body.slug, 'institute_id': {'$ne': iid}}, {'_id': 1}):
            raise HTTPException(409, 'Another coaching uses this address. Choose another.')
        raise busy
    await S.log(iid, u, 'public page saved', f"/coaching/{body.slug} {'published' if body.published else 'hidden'}")
    p = await pages.find_one({'institute_id': iid}, {'_id': 0})
    return {'page': _own(p), 'message': 'Saved. Your page is open to everyone.' if body.published else 'Saved. The page is hidden.'}


# ------------------------------------------------------------------ the public side (no login)

async def _live(slug):
    s = await S.settings()
    p = s['mode'] == 'all' and s['parts']['public'] and await pages.find_one({'slug': slug, 'published': True}, {'_id': 0})
    inst = p and await S.institutes.find_one({'id': p['institute_id'], 'status': 'active'}, {'_id': 0})
    if not inst:
        raise HTTPException(404, 'This page is not open.')
    return p, inst


@router.get('/api/public/coaching/{slug}')
async def public_page(slug: str = Path(pattern=SLUG)):
    p, inst = await _live(slug)
    return {'slug': slug, 'name': inst['name'], 'city': inst.get('city') or '', 'exams': inst.get('exams') or [], 'logo': S.logo_url(inst),
            'about': p['about'], 'highlights': p['highlights'], 'courses': await _courses(inst['id'], p['course_ids']),
            'contact': {k: p[k] for k in ('phone', 'email', 'address', 'timings') if p.get(k)}, 'classes': CLASSES}


@router.post('/api/public/coaching/{slug}/enquiries')
async def send_enquiry(body: Enquiry, request: Request, slug: str = Path(pattern=SLUG)):
    p, inst = await _live(slug)
    iid, thanks = inst['id'], {'message': THANKS.format(name=inst['name'])}
    if body.website.strip():
        return thanks   # a bot: nothing is kept
    name, phone = S.text(body.name), normalize_phone(body.phone)
    if not re.fullmatch(r'\+91[6-9]\d{9}', phone) or phonenumbers.number_type(phonenumbers.parse(phone)) not in MOBILE:
        raise HTTPException(422, 'Enter a 10-digit Indian mobile number.')
    if len(name) < 2:
        raise HTTPException(422, 'Write the student\'s name.')
    course = None
    if body.course_id:
        found = await _courses(iid, [body.course_id]) if body.course_id in p['course_ids'] else []
        if not found:
            raise HTTPException(422, 'Pick a course from this page.')
        course = found[0]['name']
    t, utc = now(), datetime.now(timezone.utc)
    hour, day = utc.strftime('%Y%m%d%H'), utc.strftime('%Y%m%d')
    ip = client_ip(request)
    if ip and await increment(counters, f'inst-enq-ip:{_h(ip)}:{hour}', utc + timedelta(hours=2)) > PER_IP_HOUR:
        raise HTTPException(429, 'Too many enquiries from here. Please try again in an hour.')
    if await increment(counters, f'inst-enq-phone:{iid}:{_h(phone)}:{day}', utc + timedelta(days=2)) > PER_PHONE_DAY:
        raise HTTPException(429, f"{inst['name']} already has your enquiry from today. They will call you.")
    if await increment(counters, f'inst-enq-day:{iid}:{day}', utc + timedelta(days=2)) > PER_INSTITUTE_DAY:
        raise HTTPException(429, f"{inst['name']} has many enquiries today. Please call them, or try tomorrow.")
    await enquiries.insert_one({'id': uid(), 'institute_id': iid, 'name': name, 'phone': phone, 'class_level': body.class_level, 'course_id': body.course_id,
                                'course': course, 'message': S.text(body.message), 'status': 'new', 'note': '', 'next_on': None, 'created_at': t,
                                'updated_at': t, 'revision': 1})
    return thanks


# ------------------------------------------------------------------ the enquiries desk (owner, managers, counsellor, front desk)

def _view(e, names):
    return {**{k: e.get(k) for k in ('id', 'name', 'phone', 'class_level', 'course', 'message', 'status', 'note', 'next_on', 'created_at', 'updated_at', 'revision')},
            'class': CLASSES.get(e['class_level'], 'Other'), 'by': names.get(e.get('updated_by')) if e.get('updated_by') else None}


@router.get('/api/institutes/{iid}/enquiries')
async def list_enquiries(iid: str = S.IID, status: Optional[str] = Query(None, pattern='^(new|called|visited|joined|closed)$'), u=Depends(S.account)):
    await S.need_part('public')
    await S.need(iid, u, S.OFFICE)
    q = {'institute_id': iid, **({'status': status} if status else {})}
    rows = await enquiries.find(q, {'_id': 0}).sort('created_at', -1).to_list(500)
    counts = {g['_id']: g['n'] async for g in enquiries.aggregate([{'$match': {'institute_id': iid}}, {'$group': {'_id': '$status', 'n': {'$sum': 1}}}])}
    names = await S.names([e.get('updated_by') for e in rows], iid)
    return {'items': [_view(e, names) for e in rows], 'counts': {s: counts.get(s, 0) for s in STATUSES}, 'more': len(rows) == 500}


@router.patch('/api/institutes/{iid}/enquiries/{eid}')
async def update_enquiry(body: EnquiryEdit, iid: str = S.IID, eid: str = Path(pattern=ID), u=Depends(S.account)):
    await S.need_part('public')
    await S.need(iid, u, S.OFFICE)
    if body.next_on:
        TT._day(body.next_on, 'The call date')
    e = await enquiries.find_one_and_update({'id': eid, 'institute_id': iid, 'revision': body.revision},
                                            {'$set': {'status': body.status, 'note': S.text(body.note), 'next_on': body.next_on, 'updated_at': now(), 'updated_by': u['id']},
                                             '$inc': {'revision': 1}}, projection={'_id': 0}, return_document=ReturnDocument.AFTER)
    if not e:
        if await enquiries.find_one({'id': eid, 'institute_id': iid}, {'_id': 1}):
            raise HTTPException(409, 'Someone changed this enquiry just now. Reload and try again.')
        raise HTTPException(404, 'This enquiry is not in your institute.')
    await S.log(iid, u, 'enquiry updated', f"{e['name']}: {body.status}")
    return {'item': _view(e, await S.names([u['id']], iid)), 'message': 'Saved.'}


async def _today(iid, u, m):
    if m['role'] not in S.OFFICE or not (await S.settings())['parts'].get('public'):
        return {}
    day = TT.ist_now().date().isoformat()
    return {'enquiries': {'new': await enquiries.count_documents({'institute_id': iid, 'status': 'new'}),
                          'due': await enquiries.count_documents({'institute_id': iid, 'status': {'$in': ['called', 'visited']}, 'next_on': {'$lte': day}})}}


TD.EXTRA.append(_today)


async def indexes():
    p = SafeIndexes(pages)
    await p.create_index('institute_id', unique=True)
    await p.create_index('slug', unique=True)
    e = SafeIndexes(enquiries)
    await e.create_index('id', unique=True)
    await e.create_index([('institute_id', 1), ('status', 1), ('created_at', -1)])
