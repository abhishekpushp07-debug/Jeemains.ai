"""Run Your Institute: the pieces every institute pocket shares. No routes here.
Every institute record carries its institute_id and is read only after need(), so one institute never sees another's.
The owner's switch: off (nobody), test (JeeLive test accounts only), all. While it is off nothing of this section answers."""
import re
import time

from fastapi import Depends, HTTPException, Path

from .. import test_accounts
from ..auth import current
from ..db import SafeIndexes, db, now

institutes = db.tejas_inst_institutes
members = db.tejas_inst_members
logbook = db.tejas_inst_log
profiles = db.tejas_phone_profiles
flags = db.tejas_site_flags
FLAG = 'institutes'
GB = 1024 ** 3
DEFAULTS = {'mode': 'off', 'drive_bytes': 2 * GB, 'ai_pages_month': 0, 'students_max': None, 'bank_papers_day': 50, 'phones': []}
LIMIT_KEYS = ('drive_bytes', 'ai_pages_month', 'students_max', 'bank_papers_day')
# the second stage's parts: each behind its own Super Admin switch, Off until JeeLive's owner turns it On
PARTS = {'bank': "JeeLive's questions", 'print': 'Printable papers', 'parents': 'Parent access', 'followup': 'Follow-up queue', 'fees': 'Fees and receipts',
         'homework': 'Homework uploads', 'omr': 'Offline results and makeup tests', 'roles': 'More staff roles', 'reports': 'Reports and report cards', 'public': 'Public page and enquiries', 'workload': 'Teacher workload and calendar export',
         'video': 'Online classes: class links, recorded lectures and chapter courses'}
PART_OFF = 'This part of Run Your Institute is not open yet.'
RANK = {'student': 0, 'accounts': 1, 'front_desk': 1, 'counsellor': 1, 'teacher': 1, 'manager': 2, 'owner': 3}
STAFF = ('owner', 'manager', 'teacher')
# Phase 2 "More staff roles" (switch "roles"): each sees only its own area; while the switch is Off they have no access at all
OFFICE_ROLES = ('counsellor', 'front_desk', 'accounts')
OFFICE = ('owner', 'manager', 'counsellor', 'front_desk')   # the students' desk: student list, invites, joins, batches, parent codes
FEES = ('owner', 'manager', 'accounts')
STUDENT_LIST = OFFICE + ('accounts',)   # who reads the student list (accounts only to open a student's fees)
EVERY_STAFF = STAFF + OFFICE_ROLES
OWNED_MAX = 5
RESTORE_DAYS = 30
EXAMS = ('JEE Main', 'JEE Advanced', 'NEET UG', 'BITSAT', 'COMEDK', 'WBJEE', 'MHT CET', 'KCET', 'Boards (11-12)', 'Foundation (6-10)',
         'Olympiads', 'Other')
IID = Path(pattern=r'^[0-9a-f-]{36}$')
RID = Path(pattern=r'^[0-9a-f-]{36}$')  # any record inside an institute
MANAGE = ('owner', 'manager')
NOT_FOUND = 'This institute is not open to you.'
PAUSED = 'JeeLive has paused this institute for now. All its records are safe.'
ON_MINE = []      # later pockets add async hooks (u) run before "my institutes" is read, e.g. joining by an invite
ADMIN_STATS = []  # later pockets add async hooks (ids) -> {institute_id: {key: value}} for Super Admin's list
_settings = {'at': 0.0, 'v': None}
TTL = 15


async def settings(fresh=False):
    if not fresh and _settings['v'] and time.monotonic() - _settings['at'] < TTL:
        return _settings['v']
    d = await flags.find_one({'_id': FLAG}, {'_id': 0}) or {}
    v = {**DEFAULTS, **{k: d[k] for k in DEFAULTS if k in d}}
    v['parts'] = {k: (d.get('parts') or {}).get(k) is True for k in PARTS}
    _settings.update(at=time.monotonic(), v=v)
    return v


async def need_part(name):
    if not (await settings())['parts'][name]:
        raise HTTPException(404, PART_OFF)


def forget():
    _settings['v'] = None


async def open_for(u):
    """Who sees Run Your Institute: everyone ('all'), the chosen phone numbers only ('chosen'), JeeLive test accounts ('test'), nobody ('off')."""
    s = await settings()
    if s['mode'] == 'all':
        return True
    if not u:
        return False
    if s['mode'] == 'chosen':
        return (u.get('phone') or '')[-10:] in s['phones']
    return s['mode'] == 'test' and u.get('id') in await test_accounts.ids()


async def account(u=Depends(current)):
    """A signed-in JeeLive phone account while the section is open to it. Staff (email) logins use Super Admin instead."""
    if not await open_for(u):
        raise HTTPException(404, 'Not found')
    if u.get('access_type') != 'unverified_phone':
        raise HTTPException(403, 'Run Your Institute works with your JeeLive phone account. Sign in with your phone number and PIN.')
    return u


def effective_limits(inst, s):
    own = inst.get('limits') or {}
    return {k: own[k] if k in own else s[k] for k in LIMIT_KEYS}


def text(value):
    return re.sub(r'\s+', ' ', value or '').strip()


async def log(iid, u, what, detail=''):
    """The institute's own change history (who changed what, when); never mixed into JeeLive's records."""
    await logbook.insert_one({'institute_id': iid, 'at': now(), 'by': u['id'], 'what': what, 'detail': detail[:300]})


async def names(user_ids, iid=None):
    """{user_id: name} as the institute knows them: the label its staff gave, else the account's own display name."""
    ids = list({i for i in user_ids if i})
    if not ids:
        return {}
    rows = await profiles.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'name': 1, 'display_name': 1}).to_list(len(ids))
    out = {r['id']: text(r.get('display_name') or r.get('name')) or 'Member' for r in rows}
    if iid:
        async for m in members.find({'institute_id': iid, 'user_id': {'$in': ids}, 'label': {'$type': 'string'}}, {'_id': 0, 'user_id': 1, 'label': 1}):
            out[m['user_id']] = m['label']
    return out


def logo_url(inst):
    logo = inst.get('logo')
    return f"/api/media/institute-logo/{inst['id']}/{logo['hash']}.webp" if logo else None


def view(inst, m=None):
    out = {k: inst.get(k) for k in ('id', 'name', 'city', 'exams', 'status', 'created_at')}
    out['logo'] = logo_url(inst)
    if m:
        out['role'] = m['role']
    return out


async def need(iid, u, roles=None):
    """(institute, membership) for an active member; 404 to everyone else (an institute's existence is never told),
    423 while JeeLive has paused it, 403 when the member's role may not do this."""
    inst = await institutes.find_one({'id': iid}, {'_id': 0})
    m = inst and inst.get('status') != 'deleted' and await members.find_one(
        {'institute_id': iid, 'user_id': u['id'], 'status': 'active'}, {'_id': 0})
    if not m:
        raise HTTPException(404, NOT_FOUND)
    if m['role'] in OFFICE_ROLES and not (await settings())['parts']['roles']:
        raise HTTPException(404, NOT_FOUND)
    if inst['status'] == 'suspended':
        raise HTTPException(423, PAUSED)
    if roles and m['role'] not in roles:
        raise HTTPException(403, 'Your role in this institute cannot do this.')
    return inst, m


async def indexes():
    i, m = SafeIndexes(institutes), SafeIndexes(members)
    await i.create_index('id', unique=True)
    await i.create_index([('owner_id', 1), ('status', 1)])
    await i.create_index([('status', 1), ('created_at', -1)])
    await i.create_index('name_key')
    await i.create_index('purge_after', sparse=True)
    await m.create_index([('institute_id', 1), ('user_id', 1)], unique=True)
    await m.create_index([('user_id', 1), ('status', 1)])
    await m.create_index([('institute_id', 1), ('role', 1), ('status', 1)])
    await SafeIndexes(logbook).create_index([('institute_id', 1), ('at', -1)])
