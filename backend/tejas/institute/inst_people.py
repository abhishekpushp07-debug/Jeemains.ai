"""Run Your Institute, pocket 3: people and roles. Staff are invited by phone number; students join with a batch's join code (or are
listed by the institute, one by one or from an Excel sheet). An invite waits for that number's own JeeLive account and lands when it signs
in, so adding a number never tells anyone whether that number has an account. Moving or removing keeps history: an ended batch place is
marked ended, a removed member is marked removed; access stops at once because every request reads the membership again."""
import asyncio
import csv
import io
import re
import time
from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from pydantic import Field
from pymongo import UpdateOne
from pymongo.errors import DuplicateKeyError

from ..db import SafeIndexes, db, now, uid
from ..phone import normalize_phone
from ..request_contracts import Payload
from . import inst_setup as T
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/people', tags=['Run Your Institute'])
entry = APIRouter(prefix='/api/institutes', tags=['Run Your Institute'])
invites = db.tejas_inst_invites
enrol = db.tejas_inst_enrolments
asks = db.tejas_inst_requests
imports = db.tejas_inst_imports
tries = db.tejas_inst_join_tries
ID = r'^[0-9a-f-]{36}$'
PAGE = 50
WRONG_CODES_PER_HOUR = 15
INVITES_MAX = 20000
IMPORT_ROWS = 5000
IMPORT_BYTES = 2 * 1024 * 1024
_MANAGE = 'institute_owner_or_manager_own_institute_only'
_OFFICE = 'institute_students_desk_owner_manager_counsellor_front_desk'
CONTRACTS = {
    'inst_people.join': ('any_phone_account_with_a_live_batch_code', 'control', 'idempotent_join_or_request'),
    'inst_people.leave': ('member_leaves_own_membership', 'control', 'idempotent_status_set'),
    'inst_people.me': ('member_reads_own_place_only', 'normal', 'read'),
    'inst_people.people': ('institute_office_reads_students_managers_read_staff', 'normal', 'read'),
    'inst_people.pending': ('institute_office_sees_student_invites_managers_all', 'normal', 'read'),
    'inst_people.add_staff': ('institute_owner_adds_managers_owner_or_manager_adds_teachers_and_office_roles', 'control', 'one_pending_invite_per_number'),
    'inst_people.add_student': (_OFFICE, 'control', 'one_pending_invite_per_number'),
    'inst_people.cancel_invite': ('institute_office_cancels_student_invites_managers_all', 'control', 'soft_cancel_logged'),
    'inst_people.answer': (_OFFICE, 'control', 'idempotent_answer_once'),
    'inst_people.change_member': ('institute_office_renames_students_managers_change_staff', 'control', 'idempotent_set_logged'),
    'inst_people.set_batches': (_OFFICE, 'control', 'history_kept_ended_places'),
    'inst_people.remove': (_MANAGE, 'control', 'soft_remove_history_kept'),
    'inst_people.settings': (_MANAGE, 'control', 'idempotent_set_logged'),
    'inst_people.import_preview': (_OFFICE, 'control', 'preview_only_nothing_saved'),
    'inst_people.import_apply': (_OFFICE, 'control', 'apply_once_per_preview'),
}
Name = Annotated[str, Field(max_length=60)]
BatchIds = list[Annotated[str, Field(pattern=ID)]]


class Join(Payload):
    code: str = Field(min_length=4, max_length=20)


class Staff(Payload):
    phone: str = Field(min_length=6, max_length=20)
    role: Literal['manager', 'teacher', 'counsellor', 'front_desk', 'accounts']
    label: Optional[Name] = None


class Student(Payload):
    phone: str = Field(min_length=6, max_length=20)
    batch_ids: BatchIds = Field(min_length=1, max_length=10)
    label: Optional[Name] = None


class Answer(Payload):
    approve: bool


class Change(Payload):
    role: Optional[Literal['manager', 'teacher', 'counsellor', 'front_desk', 'accounts']] = None
    label: Optional[Name] = None


class Batches(Payload):
    batch_ids: BatchIds = Field(max_length=10)


class Settings(Payload):
    join_approval: bool


MODELS = {'inst_people.join': Join, 'inst_people.add_staff': Staff, 'inst_people.add_student': Student, 'inst_people.answer': Answer,
          'inst_people.change_member': Change, 'inst_people.set_batches': Batches, 'inst_people.settings': Settings}


def _phone(raw):
    return normalize_phone(raw)


async def _phone_of(u):
    if u.get('phone'):
        return u['phone']
    p = await S.profiles.find_one({'id': u['id']}, {'_id': 0, 'phone': 1})
    return (p or {}).get('phone')


async def recount(iid):
    by = {r['_id']: r['n'] async for r in S.members.aggregate([
        {'$match': {'institute_id': iid, 'status': 'active'}}, {'$group': {'_id': {'$eq': ['$role', 'student']}, 'n': {'$sum': 1}}}])}
    await S.institutes.update_one({'id': iid}, {'$set': {'counts.staff': by.get(False, 0), 'counts.students': by.get(True, 0)}})


async def _room_for_student(inst):
    cap = S.effective_limits(inst, await S.settings())['students_max']
    return cap is None or await S.members.count_documents({'institute_id': inst['id'], 'role': 'student', 'status': 'active'}) < cap


async def _live_batches(iid, ids):
    ids = list(dict.fromkeys(ids))
    if ids and await T.batches.count_documents({'institute_id': iid, 'id': {'$in': ids}, 'status': 'active'}) != len(ids):
        raise HTTPException(404, 'Pick batches of your institute that are not archived.')
    return ids


async def _add_places(iid, user_id, batch_ids, by):
    t = now()
    for b in batch_ids:
        try:
            await enrol.insert_one({'id': uid(), 'institute_id': iid, 'user_id': user_id, 'batch_id': b, 'status': 'active', 'from_at': t, 'by': by})
        except DuplicateKeyError:
            pass  # already in that batch


async def _end_places(iid, user_id, by, batch_ids=None, why='moved'):
    find = {'institute_id': iid, 'user_id': user_id, 'status': 'active'}
    if batch_ids is not None:
        find['batch_id'] = {'$in': list(batch_ids)}
    await enrol.update_many(find, {'$set': {'status': 'ended', 'to_at': now(), 'ended_by': by, 'why': why}})


async def _search_name(user_id, label):
    if label:
        return label.lower()
    p = await S.profiles.find_one({'id': user_id}, {'_id': 0, 'name': 1, 'display_name': 1}) or {}
    return S.text(p.get('display_name') or p.get('name')).lower()


async def make_member(inst, user_id, role, by, label=None, batch_ids=()):
    """An active membership with this role (new, or a removed one coming back). Returns 'joined', 'added' (more batches) or 'same'."""
    iid = inst['id']
    m = await S.members.find_one({'institute_id': iid, 'user_id': user_id}, {'_id': 0})
    if m and m['status'] == 'active':
        if m['role'] == 'owner' or (m['role'] == role and role != 'student'):
            return 'same'
        if role == 'student':
            if m['role'] != 'student':
                return 'same'  # staff stay staff
            before = set(await enrol.distinct('batch_id', {'institute_id': iid, 'user_id': user_id, 'status': 'active'}))
            await _add_places(iid, user_id, batch_ids, by)
            return 'added' if set(batch_ids) - before else 'same'
        if m['role'] == 'student':
            await _end_places(iid, user_id, by, why='became staff')
        await S.members.update_one({'institute_id': iid, 'user_id': user_id}, {'$set': {'role': role, 'role_at': now(), 'role_by': by}})
        await recount(iid)
        return 'joined'
    label = S.text(label) or None
    change = {'role': role, 'status': 'active', 'added_by': by, 'added_at': now(), 'search': await _search_name(user_id, label)}
    if label:
        change['label'] = label
    for _ in range(2):
        try:
            await S.members.update_one({'institute_id': iid, 'user_id': user_id},
                                       {'$set': change, '$setOnInsert': {'id': uid()}, '$unset': {'removed_at': '', 'removed_by': ''}}, upsert=True)
            break
        except DuplicateKeyError:
            continue
    if role == 'student':
        await _add_places(iid, user_id, batch_ids, by)
    await recount(iid)
    return 'joined'


async def claim(u):
    """Runs before "my institutes" is read: invites waiting for this account's number land now."""
    phone = await _phone_of(u)
    if not phone:
        return
    async for inv in invites.find({'phone': phone, 'status': 'pending'}, {'_id': 0}).limit(20):
        inst = await S.institutes.find_one({'id': inv['institute_id'], 'status': 'active'}, {'_id': 0})
        if not inst:
            continue
        m = await S.members.find_one({'institute_id': inst['id'], 'user_id': u['id'], 'status': 'active'}, {'_id': 0, 'role': 1})
        if inv['role'] == 'student' and not m and not await _room_for_student(inst):
            continue  # waits until the institute has room
        live = await T.batches.distinct('id', {'institute_id': inst['id'], 'id': {'$in': inv.get('batch_ids') or []}, 'status': 'active'})
        await make_member(inst, u['id'], inv['role'], inv['by'], inv.get('label'), live)
        await invites.update_one({'id': inv['id'], 'status': 'pending'}, {'$set': {'status': 'claimed', 'claimed_by': u['id'], 'claimed_at': now()}})
        await S.log(inst['id'], u, 'invite accepted on sign-in', inv['role'])

S.ON_MINE.append(claim)


async def _wrong_code(u):
    key = f"{u['id']}:{int(time.time() // 3600)}"
    await tries.update_one({'_id': key}, {'$inc': {'n': 1}, '$setOnInsert': {'gone_at': datetime.now(timezone.utc) + timedelta(hours=2)}}, upsert=True)


@entry.post('/join')
async def join(body: Join, u=Depends(S.account)):
    hit = await tries.find_one({'_id': f"{u['id']}:{int(time.time() // 3600)}"}, {'n': 1})
    if hit and hit['n'] >= WRONG_CODES_PER_HOUR:
        raise HTTPException(429, 'Too many codes that did not work. Please try again in an hour.')
    code = re.sub(r'[^A-Z0-9]', '', body.code.upper())
    batch = await T.batches.find_one({'code': code, 'status': 'active'}, {'_id': 0})
    inst = batch and await S.institutes.find_one({'id': batch['institute_id'], 'status': 'active'}, {'_id': 0})
    if not inst:
        await _wrong_code(u)
        raise HTTPException(404, 'This join code is not right. Check it with your institute.')
    iid = inst['id']
    m = await S.members.find_one({'institute_id': iid, 'user_id': u['id']}, {'_id': 0})
    if m and m['status'] == 'active' and m['role'] != 'student':
        raise HTTPException(409, f'You are already {m["role"]} at {inst["name"]}.')
    if (m or {}).get('status') == 'active':
        got = await make_member(inst, u['id'], 'student', u['id'], batch_ids=[batch['id']])
        said = f'You are now also in {batch["name"]}.' if got == 'added' else f'You are already in {batch["name"]}.'
        return {'status': 'joined', 'institute_id': iid, 'message': said}
    if inst.get('join_approval') or (m or {}).get('status') in ('removed', 'left'):
        try:
            await asks.update_one({'institute_id': iid, 'user_id': u['id'], 'batch_id': batch['id'], 'status': 'pending'},
                                  {'$setOnInsert': {'id': uid(), 'at': now()}}, upsert=True)
        except DuplicateKeyError:
            pass
        return {'status': 'requested', 'message': f'Request sent. {inst["name"]} will let you in soon.'}
    if not await _room_for_student(inst):
        raise HTTPException(409, f'{inst["name"]} is full right now. Please tell your institute.')
    await make_member(inst, u['id'], 'student', u['id'], batch_ids=[batch['id']])
    await S.log(iid, u, 'joined with a code', batch['name'])
    return {'status': 'joined', 'institute_id': iid, 'message': f'Welcome to {inst["name"]}, {batch["name"]}.'}


@entry.post('/{iid}/leave')
async def leave(iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u)
    if m['role'] == 'owner':
        raise HTTPException(409, 'The owner cannot leave. Delete the institute in Settings instead.')
    await S.members.update_one({'institute_id': iid, 'user_id': u['id'], 'status': 'active'}, {'$set': {'status': 'left', 'removed_at': now(), 'removed_by': u['id']}})
    await _end_places(iid, u['id'], u['id'], why='left')
    await recount(iid)
    await S.log(iid, u, 'left the institute', m['role'])
    return {'message': 'You have left the institute.'}


async def _batch_names(iid, ids):
    rows = await T.batches.find({'institute_id': iid, 'id': {'$in': list(ids)}}, {'_id': 0, 'id': 1, 'name': 1, 'course_id': 1, 'status': 1}).to_list(len(ids) or 1)
    return {r['id']: r for r in rows}


@router.get('/me')
async def me(iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u)
    ids = await enrol.distinct('batch_id', {'institute_id': iid, 'user_id': u['id'], 'status': 'active'})
    b = await _batch_names(iid, ids)
    courses = {c['id']: c['name'] for c in await T.courses.find({'institute_id': iid, 'id': {'$in': [x['course_id'] for x in b.values()]}},
                                                                 {'_id': 0, 'id': 1, 'name': 1}).to_list(50)}
    return {'role': m['role'], 'batches': [{'id': x['id'], 'name': x['name'], 'course': courses.get(x['course_id'], '')}
                                           for x in b.values() if x['status'] == 'active']}


@router.get('')
async def people(iid: str = S.IID, kind: Literal['students', 'staff'] = 'students', q: str = Query('', max_length=60),
                 batch: Optional[str] = Query(None, pattern=ID), status: Literal['active', 'removed'] = 'active',
                 page: int = Query(1, ge=1, le=10000), u=Depends(S.account)):
    await S.need(iid, u, S.STUDENT_LIST if kind == 'students' else S.MANAGE)
    find = {'institute_id': iid, 'status': 'active' if status == 'active' else {'$in': ['removed', 'left']},
            'role': 'student' if kind == 'students' else {'$in': list(S.EVERY_STAFF)}}
    if batch:
        find['user_id'] = {'$in': await enrol.distinct('user_id', {'institute_id': iid, 'batch_id': batch, 'status': 'active'})}
    if q.strip():
        find['search'] = {'$regex': re.escape(S.text(q).lower())}
    total = await S.members.count_documents(find)
    rows = await S.members.find(find, {'_id': 0}).sort('added_at', -1).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE)
    ids = [r['user_id'] for r in rows]
    who = await S.names(ids, iid)
    phones = {p['id']: p.get('phone') or '' for p in await S.profiles.find({'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'phone': 1}).to_list(PAGE)}
    places = await enrol.find({'institute_id': iid, 'user_id': {'$in': ids}, 'status': 'active'}, {'_id': 0, 'user_id': 1, 'batch_id': 1}).to_list(PAGE * 10)
    bn = await _batch_names(iid, {p['batch_id'] for p in places})
    items = [{'user_id': r['user_id'], 'name': who.get(r['user_id'], 'Member'), 'label': r.get('label'), 'role': r['role'], 'status': r['status'],
              'since': r.get('added_at'), 'phone_last4': phones.get(r['user_id'], '')[-4:],
              'batches': [{'id': p['batch_id'], 'name': bn[p['batch_id']]['name']} for p in places if p['user_id'] == r['user_id'] and p['batch_id'] in bn]}
             for r in rows]
    return {'items': items, 'total': total, 'page': page, 'pages': max(1, -(-total // PAGE))}


@router.get('/pending')
async def pending(iid: str = S.IID, u=Depends(S.account)):
    inst, me_ = await S.need(iid, u, S.OFFICE)
    only = {} if me_['role'] in S.MANAGE else {'role': 'student'}   # the students' desk never sees staff invites (phone numbers of staff)
    inv = await invites.find({'institute_id': iid, 'status': 'pending', **only}, {'_id': 0, 'id': 1, 'phone': 1, 'role': 1, 'label': 1, 'batch_ids': 1, 'at': 1}
                             ).sort('at', -1).to_list(500)
    req = await asks.find({'institute_id': iid, 'status': 'pending'}, {'_id': 0, 'id': 1, 'user_id': 1, 'batch_id': 1, 'at': 1}).sort('at', 1).to_list(500)
    who = await S.names([r['user_id'] for r in req], iid)
    bn = await _batch_names(iid, {b for i in inv for b in i.get('batch_ids') or []} | {r['batch_id'] for r in req})
    for i in inv:
        i['batches'] = [bn[b]['name'] for b in i.pop('batch_ids', None) or [] if b in bn]
    for r in req:
        r['name'] = who.get(r['user_id'], 'Student'); r['batch'] = bn.get(r['batch_id'], {}).get('name', '')
    return {'invites': inv, 'requests': req, 'invites_total': await invites.count_documents({'institute_id': iid, 'status': 'pending', **only}),
            'join_approval': bool(inst.get('join_approval')), 'can_manage': me_['role'] in S.MANAGE}


async def _invite(inst, u, phone_raw, role, label, batch_ids=()):
    iid, phone = inst['id'], _phone(phone_raw)
    p = await S.profiles.find_one({'phone': phone}, {'_id': 0, 'id': 1})
    if p and await S.members.find_one({'institute_id': iid, 'user_id': p['id'], 'status': 'active'}, {'_id': 1}):
        raise HTTPException(409, 'This number is already in your institute.')
    if await invites.count_documents({'institute_id': iid, 'status': 'pending'}) >= INVITES_MAX:
        raise HTTPException(409, f'An institute can keep up to {INVITES_MAX} waiting invites.')
    label = S.text(label) or None
    change = {'role': role, 'label': label, 'batch_ids': list(batch_ids), 'by': u['id'], 'at': now()}
    try:
        await invites.update_one({'institute_id': iid, 'phone': phone, 'status': 'pending'}, {'$set': change, '$setOnInsert': {'id': uid()}}, upsert=True)
    except DuplicateKeyError:
        await invites.update_one({'institute_id': iid, 'phone': phone, 'status': 'pending'}, {'$set': change})
    await S.log(iid, u, f'{role} invited', phone[-4:])
    return {'message': f'Added. {label or "They"} will see {inst["name"]} when they sign in to JeeLive with this number.'}


@router.post('/staff')
async def add_staff(body: Staff, iid: str = S.IID, u=Depends(S.account)):
    inst, m = await S.need(iid, u, S.MANAGE)
    if body.role == 'manager' and m['role'] != 'owner':
        raise HTTPException(403, 'Only the owner adds managers.')
    if body.role in S.OFFICE_ROLES:
        await S.need_part('roles')
    return await _invite(inst, u, body.phone, body.role, body.label)


@router.post('/students')
async def add_student(body: Student, iid: str = S.IID, u=Depends(S.account)):
    inst, _ = await S.need(iid, u, S.OFFICE)
    return await _invite(inst, u, body.phone, 'student', body.label, await _live_batches(iid, body.batch_ids))


@router.delete('/invites/{rid}')
async def cancel_invite(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, me_ = await S.need(iid, u, S.OFFICE)
    done = await invites.find_one_and_update({'id': rid, 'institute_id': iid, 'status': 'pending', **({} if me_['role'] in S.MANAGE else {'role': 'student'})},
                                             {'$set': {'status': 'cancelled', 'cancelled_at': now(), 'cancelled_by': u['id']}})
    if not done:
        raise HTTPException(404, 'This invite is not waiting any more.')
    await S.log(iid, u, 'invite cancelled', done['phone'][-4:])
    return {'message': 'Invite cancelled.'}


@router.post('/requests/{rid}')
async def answer(body: Answer, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    inst, _ = await S.need(iid, u, S.OFFICE)
    req = await asks.find_one({'id': rid, 'institute_id': iid, 'status': 'pending'}, {'_id': 0})
    if not req:
        raise HTTPException(404, 'This request is already answered.')
    if body.approve:
        m = await S.members.find_one({'institute_id': iid, 'user_id': req['user_id'], 'status': 'active'}, {'_id': 0, 'role': 1})
        if not m and not await _room_for_student(inst):
            raise HTTPException(409, 'Your institute is full. Ask JeeLive for a higher student limit.')
        live = await T.batches.distinct('id', {'institute_id': iid, 'id': req['batch_id'], 'status': 'active'})
        await make_member(inst, req['user_id'], 'student', u['id'], batch_ids=live)
    done = await asks.update_one({'id': rid, 'status': 'pending'}, {'$set': {'status': 'approved' if body.approve else 'declined', 'answered_by': u['id'], 'answered_at': now()}})
    await S.log(iid, u, 'join request ' + ('approved' if body.approve else 'declined'))
    return {'message': 'Let in.' if body.approve else 'Declined.', 'changed': done.modified_count == 1}


async def _member(iid, user_id):
    m = await S.members.find_one({'institute_id': iid, 'user_id': user_id, 'status': 'active'}, {'_id': 0})
    if not m:
        raise HTTPException(404, 'This person is not in your institute.')
    return m


def _may_touch(me, them):
    if them['role'] == 'owner' or (them['role'] == 'manager' and me['role'] != 'owner'):
        raise HTTPException(403, 'Only the owner can change a manager, and nobody can change the owner here.')


@router.patch('/members/{rid}')
async def change_member(body: Change, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, me_ = await S.need(iid, u, S.OFFICE)
    them = await _member(iid, rid)
    if me_['role'] not in S.MANAGE and (body.role is not None or them['role'] != 'student'):
        raise HTTPException(403, 'Your role can change only the names of students.')
    change = {}
    if body.role is not None:
        if them['role'] == 'student':
            raise HTTPException(422, 'Add a student as staff by phone number instead.')
        _may_touch(me_, them)
        if body.role == 'manager' and me_['role'] != 'owner':
            raise HTTPException(403, 'Only the owner makes managers.')
        if body.role in S.OFFICE_ROLES:
            await S.need_part('roles')
        change['role'] = body.role
    if body.label is not None:
        if them['role'] != 'student' and them['user_id'] != u['id']:
            _may_touch(me_, them)
        label = S.text(body.label)
        change['label'] = label or None
        change['search'] = await _search_name(rid, label)
    if change:
        await S.members.update_one({'institute_id': iid, 'user_id': rid, 'status': 'active'}, {'$set': change})
        await S.log(iid, u, 'member changed', ', '.join(sorted(change)))
    return {'message': 'Saved.'}


@router.put('/members/{rid}/batches')
async def set_batches(body: Batches, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.OFFICE)
    them = await _member(iid, rid)
    if them['role'] != 'student':
        raise HTTPException(422, 'Only students sit in batches.')
    want = await _live_batches(iid, body.batch_ids)
    have = set(await enrol.distinct('batch_id', {'institute_id': iid, 'user_id': rid, 'status': 'active'}))
    gone, new = have - set(want), [b for b in want if b not in have]
    if gone:
        await _end_places(iid, rid, u['id'], gone)
    await _add_places(iid, rid, new, u['id'])
    if gone or new:
        await S.log(iid, u, 'batches changed', f'+{len(new)} -{len(gone)}')
    return {'message': 'Batches saved. Past attendance and results stay where they happened.'}


@router.post('/members/{rid}/remove')
async def remove(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, me_ = await S.need(iid, u, S.MANAGE)
    them = await _member(iid, rid)
    if rid == u['id']:
        raise HTTPException(409, 'You cannot remove yourself.')
    _may_touch(me_, them)
    await S.members.update_one({'institute_id': iid, 'user_id': rid, 'status': 'active'}, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
    await _end_places(iid, rid, u['id'], why='removed')
    await recount(iid)
    await S.log(iid, u, 'member removed', them['role'])
    return {'message': 'Removed. They lost access at once; their records stay with your institute.'}


@router.put('/settings')
async def settings(body: Settings, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    await S.institutes.update_one({'id': iid}, {'$set': {'join_approval': body.join_approval}})
    await S.log(iid, u, 'join approval ' + ('on' if body.join_approval else 'off'))
    return {'join_approval': body.join_approval, 'message': 'Each join now waits for you.' if body.join_approval else 'Students now join at once with the code.'}


def _rows(raw, name):
    """[(phone, name, batch)] from an .xlsx or .csv list. A header row (phone / mobile / number, name, batch) is found if there is one."""
    if name.lower().endswith('.xlsx'):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True, keep_links=False)
        grid = [[('' if c is None else str(c)).strip() for c in row] for row in wb.worksheets[0].iter_rows(values_only=True, max_row=IMPORT_ROWS + 1)]
    else:
        grid = [[c.strip() for c in row] for row in csv.reader(io.StringIO(raw.decode('utf-8-sig', errors='replace')))][:IMPORT_ROWS + 1]
    grid = [r for r in grid if any(r)]
    head = [c.lower() for c in grid[0]] if grid else []
    find = lambda *words: next((i for i, c in enumerate(head) if any(w in c for w in words)), None)  # noqa: E731
    ph, nm, bt = find('phone', 'mobile', 'number', 'contact'), find('name'), find('batch')
    if ph is None:
        ph, nm, bt = 0, 1, None
    else:
        grid = grid[1:]
    pick = lambda r, i: r[i] if i is not None and i < len(r) else ''  # noqa: E731
    return [(re.sub(r'\.0$', '', pick(r, ph)), pick(r, nm), pick(r, bt)) for r in grid[:IMPORT_ROWS]]


@router.post('/import')
async def import_preview(iid: str = S.IID, file: UploadFile = File(...), batch_id: Optional[str] = Form(None, pattern=ID), u=Depends(S.account)):
    await S.need(iid, u, S.OFFICE)
    if not (file.filename or '').lower().endswith(('.xlsx', '.csv')):
        raise HTTPException(422, 'Use an Excel (.xlsx) or CSV file.')
    raw = await file.read(IMPORT_BYTES + 1)
    if len(raw) > IMPORT_BYTES:
        raise HTTPException(413, 'Keep the list under 2 MB.')
    try:
        rows = await asyncio.to_thread(_rows, raw, file.filename)
    except Exception:  # noqa: BLE001  any unreadable sheet
        raise HTTPException(422, 'This file could not be read. Save it again as .xlsx or .csv and try once more.') from None
    if not rows:
        raise HTTPException(422, 'The list is empty.')
    default = (await _live_batches(iid, [batch_id]))[0] if batch_id else None
    live = await T.batches.find({'institute_id': iid, 'status': 'active'}, {'_id': 0, 'id': 1, 'name_key': 1, 'code': 1}).to_list(T.MAX['batches'])
    by_name = {b['name_key']: b['id'] for b in live} | {b['code'].lower(): b['id'] for b in live if b.get('code')}
    out, seen = [], set()
    for n, (raw_phone, name, batch) in enumerate(rows, 1):
        row = {'row': n, 'phone': raw_phone, 'name': S.text(name)[:60]}
        try:
            row['phone'] = _phone(raw_phone)
        except HTTPException:
            out.append({**row, 'status': 'bad_number'}); continue
        b = by_name.get(S.text(batch).lower()) if S.text(batch) else default
        if not b:
            out.append({**row, 'status': 'no_batch', 'batch': batch}); continue
        if row['phone'] in seen:
            out.append({**row, 'status': 'repeat'}); continue
        seen.add(row['phone'])
        out.append({**row, 'status': 'new', 'batch_id': b})
    phones = [r['phone'] for r in out if r['status'] == 'new']
    ids = {p['phone']: p['id'] for p in await S.profiles.find({'phone': {'$in': phones}}, {'_id': 0, 'id': 1, 'phone': 1}).to_list(len(phones) or 1)}
    inside = set(await S.members.distinct('user_id', {'institute_id': iid, 'status': 'active', 'user_id': {'$in': list(ids.values())}}))
    waiting = set(await invites.distinct('phone', {'institute_id': iid, 'status': 'pending', 'phone': {'$in': phones}}))
    for r in out:
        if r['status'] == 'new' and ids.get(r['phone']) in inside:
            r['status'] = 'already_in'
        elif r['status'] == 'new' and r['phone'] in waiting:
            r['status'] = 'already_invited'
    good = [{'phone': r['phone'], 'label': r['name'] or None, 'batch_id': r['batch_id']} for r in out if r['status'] in ('new', 'already_invited')]
    token = uid()
    await imports.insert_one({'id': token, 'institute_id': iid, 'by': u['id'], 'rows': good, 'at': now(), 'expires_at': now() + 1800, 'applied': False,
                              'gone_at': datetime.now(timezone.utc) + timedelta(days=1)})  # the phone list itself is dropped after a day
    counts = {}
    for r in out:
        counts[r['status']] = counts.get(r['status'], 0) + 1
    bn = await _batch_names(iid, {r['batch_id'] for r in out if r.get('batch_id')})
    for r in out:
        if r.get('batch_id'):
            r['batch'] = bn[r.pop('batch_id')]['name']
    return {'token': token, 'counts': counts, 'will_add': len(good), 'rows': out[:300], 'total_rows': len(out)}


@router.post('/import/{rid}/apply')
async def import_apply(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    inst, _ = await S.need(iid, u, S.OFFICE)
    job = await imports.find_one_and_update({'id': rid, 'institute_id': iid, 'by': u['id'], 'applied': False, 'expires_at': {'$gt': now()}},
                                            {'$set': {'applied': True, 'applied_at': now()}})
    if not job:
        raise HTTPException(404, 'This preview has expired or was already saved. Upload the list again.')
    if await invites.count_documents({'institute_id': iid, 'status': 'pending'}) + len(job['rows']) > INVITES_MAX:
        await imports.update_one({'id': rid}, {'$set': {'applied': False}})
        raise HTTPException(409, f'An institute can keep up to {INVITES_MAX} waiting invites.')
    t = now()
    ops = [UpdateOne({'institute_id': iid, 'phone': r['phone'], 'status': 'pending'},
                     {'$set': {'role': 'student', 'label': r['label'], 'batch_ids': [r['batch_id']], 'by': u['id'], 'at': t},
                      '$setOnInsert': {'id': uid()}}, upsert=True) for r in job['rows']]
    for start in range(0, len(ops), 500):
        await invites.bulk_write(ops[start:start + 500], ordered=False)
    await S.log(iid, u, 'student list added', str(len(ops)))
    return {'added': len(ops), 'message': f'{len(ops)} students added. Each one lands in the batch when they sign in to JeeLive.'}


async def indexes():
    i = SafeIndexes(invites)
    await i.create_index('id', unique=True)
    await i.create_index([('institute_id', 1), ('phone', 1)], unique=True, partialFilterExpression={'status': 'pending'}, name='one_pending_invite')
    await i.create_index([('phone', 1), ('status', 1)])
    await i.create_index([('institute_id', 1), ('status', 1), ('at', -1)])
    e = SafeIndexes(enrol)
    await e.create_index([('institute_id', 1), ('user_id', 1), ('batch_id', 1)], unique=True, partialFilterExpression={'status': 'active'}, name='one_active_place')
    await e.create_index([('institute_id', 1), ('batch_id', 1), ('status', 1)])
    a = SafeIndexes(asks)
    await a.create_index('id', unique=True)
    await a.create_index([('institute_id', 1), ('user_id', 1), ('batch_id', 1)], unique=True, partialFilterExpression={'status': 'pending'}, name='one_pending_ask')
    await a.create_index([('institute_id', 1), ('status', 1), ('at', 1)])
    await SafeIndexes(imports).create_index('id', unique=True)
    await SafeIndexes(imports).create_index('gone_at', expireAfterSeconds=0)
    await SafeIndexes(tries).create_index('gone_at', expireAfterSeconds=0)
    await SafeIndexes(S.members).create_index([('institute_id', 1), ('status', 1), ('role', 1), ('search', 1)])
