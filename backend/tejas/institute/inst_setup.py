"""Run Your Institute, pocket 2: academic setup. Courses, batches (each with its own join code), subjects, who teaches which subject in
which batch, rooms, the academic year and holidays. Owner and managers change it; teachers read it. Nothing is hard-deleted: an archived
item leaves the pickers and keeps its history, a removed holiday is only marked removed."""
import secrets
from datetime import date
from typing import Annotated, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/setup', tags=['Run Your Institute'])
# each collection is its own module name (never inside a dict), so nothing holds a handle that cannot be swapped
courses = db.tejas_inst_courses
batches = db.tejas_inst_batches
subjects = db.tejas_inst_subjects
rooms = db.tejas_inst_rooms
KINDS = ('courses', 'batches', 'subjects', 'rooms')


def coll(kind):
    return globals()[kind]

assignments = db.tejas_inst_assignments
calendar = db.tejas_inst_calendar
MAX = {'courses': 200, 'batches': 2000, 'subjects': 100, 'rooms': 500}
ONE = {'courses': 'course', 'batches': 'batch', 'subjects': 'subject', 'rooms': 'room'}
HOLIDAYS_MAX = 1000
CODE_ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
ID = r'^[0-9a-f-]{36}$'
DAY = r'^\d{4}-\d{2}-\d{2}$'
Kind = Literal['courses', 'batches', 'subjects', 'rooms']
_READ = 'institute_staff_read_own_institute_only'
_MANAGE = 'institute_owner_or_manager_own_institute_only'
CONTRACTS = {
    'inst_setup.setup': (_READ, 'normal', 'read'),
    'inst_setup.create_item': (_MANAGE, 'control', 'unique_active_name_per_institute'),
    'inst_setup.update_item': (_MANAGE, 'control', 'idempotent_set_logged'),
    'inst_setup.new_code': (_MANAGE, 'control', 'replace_code_logged'),
    'inst_setup.set_year': (_MANAGE, 'control', 'idempotent_upsert_logged'),
    'inst_setup.add_holiday': (_MANAGE, 'control', 'unique_holiday_per_dates'),
    'inst_setup.remove_holiday': (_MANAGE, 'control', 'soft_remove_logged'),
    'inst_setup.assign': (_MANAGE, 'control', 'idempotent_upsert_logged'),
}


class Item(Payload):
    name: str = Field(min_length=1, max_length=60)
    course_id: Optional[str] = Field(default=None, pattern=ID)
    capacity: Optional[int] = Field(default=None, ge=0, le=5000)


class ItemChange(Payload):
    name: Optional[str] = Field(default=None, min_length=1, max_length=60)
    course_id: Optional[str] = Field(default=None, pattern=ID)
    capacity: Optional[int] = Field(default=None, ge=0, le=5000)
    archived: Optional[bool] = None


class Year(Payload):
    start: str = Field(pattern=DAY)
    end: str = Field(pattern=DAY)


class Holiday(Payload):
    name: str = Field(min_length=1, max_length=60)
    start: str = Field(pattern=DAY)
    end: Optional[str] = Field(default=None, pattern=DAY)


class Assign(Payload):
    batch_id: str = Field(pattern=ID)
    subject_id: str = Field(pattern=ID)
    teacher_ids: list[Annotated[str, Field(pattern=ID)]] = Field(max_length=5)


MODELS = {'inst_setup.create_item': Item, 'inst_setup.update_item': ItemChange, 'inst_setup.set_year': Year,
          'inst_setup.add_holiday': Holiday, 'inst_setup.assign': Assign}


def _day(value, what):
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise HTTPException(422, f'{what} is not a real date.') from None


def _view(kind, doc, manage):
    out = {k: doc.get(k) for k in ('id', 'name', 'status', 'created_at')}
    if kind == 'batches':
        out['course_id'] = doc['course_id']
        if manage:
            out['code'] = doc.get('code')
    if kind == 'rooms':
        out['capacity'] = doc.get('capacity')
    return out


async def _active(kind, iid, rid):
    doc = await coll(kind).find_one({'id': rid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not doc:
        raise HTTPException(404, f'This {ONE[kind]} is not in your institute (or it is archived).')
    return doc


async def _name_free(kind, iid, doc, not_id=None):
    find = {'institute_id': iid, 'name_key': doc['name_key'], 'status': 'active'}
    if kind == 'batches':
        find['course_id'] = doc['course_id']
    if not_id:
        find['id'] = {'$ne': not_id}
    if await coll(kind).find_one(find, {'_id': 1}):
        where = ' in this course' if kind == 'batches' else ''
        raise HTTPException(409, f'There is already a {ONE[kind]} named "{doc["name"]}"{where}.')


def _code():
    return ''.join(secrets.choice(CODE_ABC) for _ in range(7))


@router.get('')
async def setup(iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.EVERY_STAFF)   # structure only (courses, batches, subjects, rooms); People and Fees pages need the batches
    manage = m['role'] in S.MANAGE
    out = {'can_manage': manage}
    for kind in KINDS:
        rows = await coll(kind).find({'institute_id': iid, 'status': {'$in': ['active', 'archived']}}, {'_id': 0}).sort('name_key', 1).to_list(MAX[kind])
        out[kind] = [_view(kind, r, manage) for r in rows]
    out['year'] = await calendar.find_one({'institute_id': iid, 'kind': 'year'}, {'_id': 0, 'start': 1, 'end': 1})
    out['holidays'] = await calendar.find({'institute_id': iid, 'kind': 'holiday', 'status': 'active'},
                                          {'_id': 0, 'id': 1, 'name': 1, 'start': 1, 'end': 1}).sort('start', 1).to_list(HOLIDAYS_MAX)
    out['assignments'] = await assignments.find({'institute_id': iid, 'teacher_ids.0': {'$exists': True}},
                                                {'_id': 0, 'batch_id': 1, 'subject_id': 1, 'teacher_ids': 1}).to_list(20000)
    staff = await S.members.find({'institute_id': iid, 'status': 'active', 'role': {'$in': list(S.STAFF)}},
                                 {'_id': 0, 'user_id': 1, 'role': 1}).to_list(2000)
    who = await S.names([s['user_id'] for s in staff], iid)
    out['staff'] = sorted(({'user_id': s['user_id'], 'role': s['role'], 'name': who.get(s['user_id'], 'Member')} for s in staff),
                          key=lambda s: (S.RANK[s['role']] * -1, s['name'].lower()))
    return out


async def create_item(body: Item, kind: Kind, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    name = S.text(body.name)
    if not name:
        raise HTTPException(422, 'Write a name.')
    doc = {'id': uid(), 'institute_id': iid, 'name': name, 'name_key': name.lower(), 'status': 'active', 'created_at': now(), 'by': u['id']}
    if kind == 'batches':
        if not body.course_id:
            raise HTTPException(422, 'Pick the course for this batch.')
        await _active('courses', iid, body.course_id)
        doc['course_id'] = body.course_id
    elif body.course_id:
        raise HTTPException(422, 'Only a batch belongs to a course.')
    if kind == 'rooms':
        doc['capacity'] = body.capacity or None
    elif body.capacity is not None:
        raise HTTPException(422, 'Only a room has a capacity.')
    if await coll(kind).count_documents({'institute_id': iid}) >= MAX[kind]:
        raise HTTPException(409, f'An institute can have up to {MAX[kind]} {kind}.')
    await _name_free(kind, iid, doc)
    for _ in range(6):
        if kind == 'batches':
            doc['code'] = _code()
        try:
            await coll(kind).insert_one(dict(doc))
            break
        except DuplicateKeyError as e:
            if 'code' not in str((e.details or {}).get('keyPattern', {})):
                raise HTTPException(409, f'There is already a {ONE[kind]} named "{name}".') from None
    else:
        raise HTTPException(503, 'Please try again.')
    await S.log(iid, u, f'{ONE[kind]} added', name)
    return {'item': _view(kind, doc, True), 'message': f'{name} added.'}


async def update_item(body: ItemChange, kind: Kind, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    doc = await coll(kind).find_one({'id': rid, 'institute_id': iid, 'status': {'$in': ['active', 'archived']}}, {'_id': 0})
    if not doc:
        raise HTTPException(404, f'This {ONE[kind]} is not in your institute.')
    change = {}
    if body.name is not None:
        name = S.text(body.name)
        if not name:
            raise HTTPException(422, 'Write a name.')
        change.update(name=name, name_key=name.lower())
    if body.course_id is not None:
        if kind != 'batches':
            raise HTTPException(422, 'Only a batch belongs to a course.')
        await _active('courses', iid, body.course_id)
        change['course_id'] = body.course_id
    if body.capacity is not None:
        if kind != 'rooms':
            raise HTTPException(422, 'Only a room has a capacity.')
        change['capacity'] = body.capacity or None
    if body.archived is not None:
        if kind == 'courses' and body.archived and await batches.find_one({'institute_id': iid, 'course_id': rid, 'status': 'active'}, {'_id': 1}):
            raise HTTPException(409, 'This course still has batches. Archive them or move them to another course first.')
        if kind == 'batches' and not body.archived:
            await _active('courses', iid, change.get('course_id', doc['course_id']))
        change['status'] = 'archived' if body.archived else 'active'
    change = {k: v for k, v in change.items() if doc.get(k) != v}
    if not change:
        return {'item': _view(kind, doc, True), 'message': 'Nothing changed.'}
    merged = {**doc, **change}
    if merged['status'] == 'active':
        await _name_free(kind, iid, merged, not_id=rid)
    try:
        await coll(kind).update_one({'id': rid, 'institute_id': iid}, {'$set': {**change, 'updated_at': now(), 'updated_by': u['id']}})
    except DuplicateKeyError:
        raise HTTPException(409, f'There is already an active {ONE[kind]} named "{merged["name"]}".') from None
    what = {'archived': 'archived', 'active': 'restored'}.get(change.get('status'), 'changed')
    await S.log(iid, u, f'{ONE[kind]} {what}', merged['name'])
    return {'item': _view(kind, merged, True), 'message': f'{merged["name"]} {what}.' if what != 'changed' else 'Saved.'}


@router.post('/batches/{rid}/code')
async def new_code(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    batch = await _active('batches', iid, rid)
    for _ in range(6):
        code = _code()
        try:
            await batches.update_one({'id': rid, 'institute_id': iid}, {'$set': {'code': code, 'code_at': now(), 'code_by': u['id']}})
            break
        except DuplicateKeyError:
            continue
    else:
        raise HTTPException(503, 'Please try again.')
    await S.log(iid, u, 'batch join code changed', batch['name'])
    return {'code': code, 'message': f'New join code for {batch["name"]}. The old code stops working now.'}


@router.put('/year')
async def set_year(body: Year, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    start, end = _day(body.start, 'The start'), _day(body.end, 'The end')
    if not start < end or (end - start).days > 3 * 366:
        raise HTTPException(422, 'The year must end after it starts, and last at most three years.')
    change = {'$set': {'start': body.start, 'end': body.end, 'at': now(), 'by': u['id']}, '$setOnInsert': {'id': uid()}}
    try:
        await calendar.update_one({'institute_id': iid, 'kind': 'year'}, change, upsert=True)
    except DuplicateKeyError:  # two saves at once: the other one made the record; this one now just sets it
        await calendar.update_one({'institute_id': iid, 'kind': 'year'}, {'$set': change['$set']})
    await S.log(iid, u, 'academic year set', f'{body.start} to {body.end}')
    return {'year': {'start': body.start, 'end': body.end}, 'message': 'Academic year saved.'}


@router.post('/holidays')
async def add_holiday(body: Holiday, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    name, end_text = S.text(body.name), body.end or body.start
    start, end = _day(body.start, 'The first day'), _day(end_text, 'The last day')
    if not name:
        raise HTTPException(422, 'Write the holiday name.')
    if end < start or (end - start).days > 92:
        raise HTTPException(422, 'The last day must be on or after the first day, within three months.')
    if await calendar.count_documents({'institute_id': iid, 'kind': 'holiday', 'status': 'active'}) >= HOLIDAYS_MAX:
        raise HTTPException(409, f'An institute can keep up to {HOLIDAYS_MAX} holidays.')
    if await calendar.find_one({'institute_id': iid, 'kind': 'holiday', 'status': 'active', 'start': body.start, 'end': end_text}, {'_id': 1}):
        raise HTTPException(409, 'These days are already a holiday.')
    doc = {'id': uid(), 'institute_id': iid, 'kind': 'holiday', 'status': 'active', 'name': name, 'start': body.start, 'end': end_text,
           'at': now(), 'by': u['id']}
    await calendar.insert_one(dict(doc))
    await S.log(iid, u, 'holiday added', f'{name} {body.start} to {end_text}')
    return {'holiday': {k: doc[k] for k in ('id', 'name', 'start', 'end')}, 'message': f'{name} added.'}


@router.delete('/holidays/{rid}')
async def remove_holiday(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    done = await calendar.find_one_and_update({'id': rid, 'institute_id': iid, 'kind': 'holiday', 'status': 'active'},
                                              {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
    if not done:
        raise HTTPException(404, 'This holiday is not here.')
    await S.log(iid, u, 'holiday removed', done['name'])
    return {'message': f'{done["name"]} removed.'}


@router.put('/assignments')
async def assign(body: Assign, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    batch = await _active('batches', iid, body.batch_id)
    subject = await _active('subjects', iid, body.subject_id)
    ids = list(dict.fromkeys(body.teacher_ids))
    if ids and await S.members.count_documents({'institute_id': iid, 'user_id': {'$in': ids}, 'status': 'active',
                                                'role': {'$in': list(S.STAFF)}}) != len(ids):
        raise HTTPException(422, 'Pick teachers who are staff of this institute.')
    await assignments.update_one({'institute_id': iid, 'batch_id': body.batch_id, 'subject_id': body.subject_id},
                                 {'$set': {'teacher_ids': ids, 'at': now(), 'by': u['id']}, '$setOnInsert': {'id': uid()}}, upsert=True)
    await S.log(iid, u, 'teachers assigned', f'{subject["name"]} in {batch["name"]}: {len(ids)}')
    return {'teacher_ids': ids, 'message': 'Saved.'}


# the generic routes go last, so /holidays, /year, /assignments and /batches/{id}/code are matched first
router.post('/{kind}')(create_item)
router.patch('/{kind}/{rid}')(update_item)


async def indexes():
    for kind in KINDS:
        ix = SafeIndexes(coll(kind))
        await ix.create_index('id', unique=True)
        await ix.create_index([('institute_id', 1), ('status', 1), ('name_key', 1)])
        keys = [('institute_id', 1)] + ([('course_id', 1)] if kind == 'batches' else []) + [('name_key', 1)]
        await ix.create_index(keys, unique=True, partialFilterExpression={'status': 'active'}, name='one_active_name')
    b = SafeIndexes(batches)
    await b.create_index('code', unique=True, sparse=True)
    await b.create_index([('institute_id', 1), ('course_id', 1), ('status', 1)])
    a = SafeIndexes(assignments)
    await a.create_index([('institute_id', 1), ('batch_id', 1), ('subject_id', 1)], unique=True)
    await a.create_index([('institute_id', 1), ('teacher_ids', 1)])
    c = SafeIndexes(calendar)
    await c.create_index([('institute_id', 1), ('kind', 1), ('status', 1), ('start', 1)])
    await c.create_index('institute_id', unique=True, partialFilterExpression={'kind': 'year'}, name='one_year_per_institute')
