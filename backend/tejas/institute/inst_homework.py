"""Run Your Institute, Phase 2 pocket 1: homework uploads (Super Admin switch "homework", Off until turned On).
A teacher gives homework to the batches he teaches: a title, an optional question file from the Drive, a due time, marks out of N
(0 = just "checked") and whether late hand-ins are taken. Each student hands in photos or PDFs: up to 10 files of 15 MB, sent in 4 MB
parts with their sha-256 (a dropped network carries on). He may change his hand-in until it is checked. The teacher who gave it (or a
manager) opens the files and gives marks and a comment, or asks for a redo (the earlier hand-in is kept). Files use the institute's
Drive space. Its own collections: Work (notes, worksheets, DPPs, tests) is untouched and nothing reaches public JeeLive."""
import asyncio
import hashlib
import math
import re
from typing import Annotated, Optional

from bson import Binary
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi import Path as FPath
from pydantic import Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

import tejas_storage as store

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_drive as D
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_today as TD
from . import inst_work as W

router = APIRouter(prefix='/api/institutes/{iid}/homework', tags=['Run Your Institute'])
homework = db.tejas_inst_homework
subs = db.tejas_inst_homework_subs
files = db.tejas_inst_homework_files
parts = db.tejas_inst_homework_parts
ID = r'^[0-9a-f-]{36}$'
FILE_MAX = 15 * 2 ** 20
FILES_MAX = 10
TYPES = ('pdf', 'jpg', 'jpeg', 'png', 'webp')
NOT_YOURS = 'This homework is not given to your batch.'
NOT_HERE = 'This homework is not in your institute.'
ORDER = {'handed': 0, 'redo': 1, 'not_handed': 2, 'checked': 3}
MINE_ORDER = {'redo': 0, 'to_do': 1, 'late': 2, 'handed': 3, 'checked': 4, 'missed': 5}
_STAFF = 'institute_staff_teacher_own_batches'
_MEMBER = 'institute_student_own_batches'
CONTRACTS = {
    'inst_homework.give': (_STAFF, 'control', 'single_create'),
    'inst_homework.given': (_STAFF, 'normal', 'read'),
    'inst_homework.given_one': (_STAFF, 'normal', 'read'),
    'inst_homework.handed': (_STAFF, 'normal', 'read'),
    'inst_homework.check': ('institute_giver_or_manager', 'control', 'revision_checked'),
    'inst_homework.take_back': ('institute_giver_or_manager', 'control', 'soft_withdraw'),
    'inst_homework.file': ('institute_staff_of_batch_or_own_student', 'normal', 'read'),
    'inst_homework.mine': (_MEMBER, 'normal', 'read'),
    'inst_homework.mine_one': (_MEMBER, 'normal', 'read'),
    'inst_homework.new_file': (_MEMBER, 'control', 'quota_reserved_resume_same_file'),
    'inst_homework.put_part': (_MEMBER, 'control', 'immutable_part_hash'),
    'inst_homework.complete': (_MEMBER, 'control', 'single_completion_hash_checked'),
    'inst_homework.remove_file': (_MEMBER, 'control', 'space_released_once'),
    'inst_homework.hand_in': (_MEMBER, 'control', 'replace_until_checked'),
}
Bid = Annotated[str, Field(pattern=ID)]
HID, SID, FID = (FPath(pattern=ID) for _ in range(3))  # one per parameter name (FastAPI ties a shared Path() to its first name)


class Give(Payload):
    title: str = Field(min_length=2, max_length=120)
    note: str = Field(default='', max_length=1000)
    batch_ids: list[Bid] = Field(min_length=1, max_length=20)
    file_id: Optional[str] = Field(default=None, pattern=ID)
    due_at: int = Field(ge=0)
    out_of: int = Field(default=10, ge=0, le=100)
    late: bool = True


class NewFile(Payload):
    name: str = Field(min_length=1, max_length=120)
    size: int = Field(ge=1, le=FILE_MAX)
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')


class HandIn(Payload):
    file_ids: list[Bid] = Field(min_length=1, max_length=FILES_MAX)
    note: str = Field(default='', max_length=500)


class Check(Payload):
    marks: Optional[float] = Field(default=None, ge=0, le=100)
    comment: str = Field(default='', max_length=1000)
    redo: bool = False
    revision: int = Field(ge=1)


MODELS = {'inst_homework.give': Give, 'inst_homework.new_file': NewFile, 'inst_homework.hand_in': HandIn, 'inst_homework.check': Check}
LIMITS = {'inst_homework.give': 8 * 1024, 'inst_homework.check': 8 * 1024}


async def _on(iid, u, roles=None):
    await S.need_part('homework')
    return await S.need(iid, u, roles)


def _view(h, names=None):
    out = {k: h.get(k) for k in ('id', 'title', 'note', 'batch_ids', 'due_at', 'out_of', 'late', 'status', 'created_at', 'file')}
    if names is not None:
        out['batches'] = [names.get(b, 'Batch') for b in h['batch_ids']]
    return out


def _file_view(f):
    return {k: f.get(k) for k in ('id', 'name', 'ext', 'size', 'state', 'created_at')}


async def _fmap(s):
    ids = list(s['file_ids']) + [i for v in s.get('history', []) for i in v.get('file_ids', [])]
    return {f['id']: _file_view(f) async for f in files.find({'id': {'$in': ids}}, {'_id': 0})}


def _sub_view(s, fmap):
    keys = ('version', 'handed_at', 'late', 'note', 'status', 'marks', 'comment', 'checked_at')
    out = {k: s.get(k) for k in ('id', 'revision', *keys)}
    out['files'] = [fmap[i] for i in s['file_ids'] if i in fmap]
    out['history'] = [{**{k: v.get(k) for k in keys}, 'files': [fmap[i] for i in v.get('file_ids', []) if i in fmap]} for v in reversed(s.get('history', []))]
    return out


# ------------------------------------------------------------------ the teacher's side

@router.post('')
async def give(body: Give, iid: str = S.IID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    t = now()
    ids = list(dict.fromkeys(body.batch_ids))
    if await T.batches.count_documents({'institute_id': iid, 'id': {'$in': ids}, 'status': 'active'}) != len(ids):
        raise HTTPException(404, 'One of these batches is not in your institute.')
    if m['role'] == 'teacher' and set(ids) - await W._taught(iid, u):
        raise HTTPException(403, 'A teacher gives homework only to the batches he teaches.')
    if not t + 600 <= body.due_at <= t + 366 * 86400:
        raise HTTPException(422, 'Give a due time from 10 minutes from now up to a year ahead.')
    title = S.text(body.title)
    if len(title) < 2:
        raise HTTPException(422, 'Give the homework a title.')
    doc = {'id': uid(), 'institute_id': iid, 'title': title, 'note': (body.note or '').strip(), 'batch_ids': ids, 'due_at': body.due_at,
           'out_of': body.out_of, 'late': body.late, 'file': None, 'status': 'active', 'by': u['id'], 'created_at': t}
    if body.file_id:
        f = await D.items.find_one({'id': body.file_id, 'institute_id': iid, 'kind': 'file', 'status': 'active', 'state': 'ready'}, {'_id': 0})
        if not f:
            raise HTTPException(404, 'Choose a file from your Drive.')
        doc['file'] = {'id': f['id'], 'name': f['name'], 'ext': f['ext'], 'size': f['size']}
        await D.items.update_one({'id': f['id']}, {'$addToSet': {'batch_ids': {'$each': ids}}})
    await homework.insert_one(dict(doc))
    await S.log(iid, u, 'homework given', title)
    names = await W._batch_names(iid)
    return {'item': _view(doc, names), 'message': f"Homework given to {', '.join(names.get(b, 'Batch') for b in ids)}."}


async def _counts(iid, rows):
    by = {}
    async for x in subs.aggregate([{'$match': {'homework_id': {'$in': [h['id'] for h in rows]}}},
                                   {'$group': {'_id': {'h': '$homework_id', 's': '$status'}, 'n': {'$sum': 1}}}]):
        by.setdefault(x['_id']['h'], {})[x['_id']['s']] = x['n']
    out = {}
    for h in rows:
        c = by.get(h['id'], {})
        out[h['id']] = {'students': await PE.enrol.count_documents({'institute_id': iid, 'batch_id': {'$in': h['batch_ids']}, 'status': 'active'}),
                        'handed': c.get('handed', 0) + c.get('checked', 0), 'to_check': c.get('handed', 0), 'checked': c.get('checked', 0), 'redo': c.get('redo', 0)}
    return out


async def _space(inst):
    used = [x async for x in files.aggregate([{'$match': {'institute_id': inst['id'], 'state': 'ready'}}, {'$group': {'_id': None, 'n': {'$sum': '$size'}}}])]
    return {'homework': used[0]['n'] if used else 0, 'used': (inst.get('usage') or {}).get('drive_bytes', 0), 'limit': await D._limit(inst)}


@router.get('')
async def given(iid: str = S.IID, u=Depends(S.account)):
    inst, m = await _on(iid, u, S.STAFF)
    taught = await W._taught(iid, u)
    rows = [h for h in await homework.find({'institute_id': iid, 'status': 'active'}, {'_id': 0}).sort('created_at', -1).to_list(300)
            if W._may_see(h, u, m, taught)]
    names, counts = await W._batch_names(iid), await _counts(iid, rows)
    return {'items': [{**_view(h, names), **counts[h['id']], 'mine': h['by'] == u['id']} for h in rows], 'server_now': now(), 'space': await _space(inst)}


# literal paths first: /mine and /files/... must not be read as a homework id

@router.get('/mine')
async def mine(iid: str = S.IID, u=Depends(S.account)):
    await _student(iid, u)
    my = await W._my_batches(iid, u)
    rows = await homework.find({'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': my}}, {'_id': 0}).sort('due_at', -1).to_list(300)
    ss = {s['homework_id']: s async for s in subs.find({'user_id': u['id'], 'homework_id': {'$in': [h['id'] for h in rows]}}, {'_id': 0})}
    t = now()
    items = []
    for h in rows:
        s = ss.get(h['id'])
        items.append({**_view(h), 'state': _state(h, s, t), **({'marks': s.get('marks'), 'comment': s.get('comment')} if s and s['status'] in ('checked', 'redo') else {}),
                      'handed_late': bool(s and s.get('late'))})
    items.sort(key=lambda x: (MINE_ORDER[x['state']], x['due_at'] if x['state'] in ('redo', 'to_do', 'late') else -x['due_at']))
    return {'items': items, 'server_now': t}


@router.get('/files/{fid}')
async def file(iid: str = S.IID, fid: str = FID, u=Depends(S.account)):
    _, m = await _on(iid, u)
    f = await files.find_one({'id': fid, 'institute_id': iid, 'state': 'ready'}, {'_id': 0})
    ok = False
    if f and m['role'] == 'student':
        ok = f['user_id'] == u['id']
    elif f and m['role'] in S.STAFF:
        h = await homework.find_one({'id': f['homework_id'], 'institute_id': iid}, {'_id': 0, 'by': 1, 'batch_ids': 1})
        ok = bool(h) and W._may_see(h, u, m, await W._taught(iid, u))
    if not ok:
        raise HTTPException(404, 'This file is not open to you.')
    try:
        raw = await asyncio.to_thread(store.get_object, f['ref'])
    except Exception:  # noqa: BLE001
        raise HTTPException(503, 'The file could not be read just now. Please try again in a minute.', headers={'Retry-After': '20'}) from None
    safe = re.sub(r'[^A-Za-z0-9 ._()-]', '_', f['name'])[:120]
    return Response(raw, media_type=f['mime'], headers={'Content-Disposition': f'inline; filename="{safe}"', 'Cache-Control': 'private, no-store',
                                                        'X-Content-Type-Options': 'nosniff'})


async def _hw(iid, hid, u, m):
    h = await homework.find_one({'id': hid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not h or not W._may_see(h, u, m, await W._taught(iid, u)):
        raise HTTPException(404, NOT_HERE)
    return h


def _may_change(h, u, m):
    return m['role'] in S.MANAGE or h['by'] == u['id']


@router.get('/{hid}')
async def given_one(iid: str = S.IID, hid: str = HID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    h = await _hw(iid, hid, u, m)
    roster = {e['user_id']: e['batch_id'] async for e in PE.enrol.find({'institute_id': iid, 'batch_id': {'$in': h['batch_ids']}, 'status': 'active'},
                                                                       {'_id': 0, 'user_id': 1, 'batch_id': 1})}
    got = {s['user_id']: s async for s in subs.find({'homework_id': hid}, {'_id': 0, 'history': 0})}
    people, bn = await S.names(set(roster) | set(got), iid), await W._batch_names(iid)
    rows = []
    for sid in set(roster) | set(got):
        s = got.get(sid)
        rows.append({'id': sid, 'name': people.get(sid, 'Student'), 'batch': bn.get(roster.get(sid) or (s or {}).get('batch_id'), ''), 'in_batch': sid in roster,
                     'status': s['status'] if s else 'not_handed', 'late': bool(s and s.get('late')), 'handed_at': s.get('handed_at') if s else None,
                     'marks': s.get('marks') if s else None, 'files': len(s['file_ids']) if s else 0})
    rows.sort(key=lambda r: (ORDER[r['status']], r['name'].lower()))
    return {'item': _view(h, bn), 'students': rows, 'server_now': now(), 'can_change': _may_change(h, u, m)}


@router.get('/{hid}/students/{sid}')
async def handed(iid: str = S.IID, hid: str = HID, sid: str = SID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    h = await _hw(iid, hid, u, m)
    s = await subs.find_one({'homework_id': hid, 'user_id': sid}, {'_id': 0})
    if not s:
        raise HTTPException(404, 'This student has not handed it in yet.')
    name = (await S.names([sid], iid)).get(sid, 'Student')
    return {'item': _view(h), 'student': {'id': sid, 'name': name}, 'hand_in': _sub_view(s, await _fmap(s)), 'can_check': _may_change(h, u, m)}


@router.post('/{hid}/students/{sid}/check')
async def check(body: Check, iid: str = S.IID, hid: str = HID, sid: str = SID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    h = await _hw(iid, hid, u, m)
    if not _may_change(h, u, m):
        raise HTTPException(403, 'Only the teacher who gave it (or a manager) checks it.')
    comment = (body.comment or '').strip()
    if body.redo:
        if len(S.text(comment)) < 3:
            raise HTTPException(422, 'Tell the student what to redo.')
        sets, msg = {'status': 'redo', 'marks': None}, 'Sent back to redo. The student sees your comment.'
    else:
        marks = None
        if h['out_of']:
            if body.marks is None:
                raise HTTPException(422, f"Give marks out of {h['out_of']}.")
            if body.marks > h['out_of']:
                raise HTTPException(422, f"Marks go up to {h['out_of']}.")
            marks = round(body.marks, 1)
        sets, msg = {'status': 'checked', 'marks': marks}, (f"Checked: {marks:g} / {h['out_of']}." if h['out_of'] else 'Marked as checked.')
    sets.update(comment=comment, checked_at=now(), checked_by=u['id'])
    r = await subs.find_one_and_update({'homework_id': hid, 'user_id': sid, 'revision': body.revision, 'status': {'$in': ['handed', 'checked']}},
                                       {'$set': sets, '$inc': {'revision': 1}}, projection={'_id': 0, 'revision': 1}, return_document=ReturnDocument.AFTER)
    if not r:
        s = await subs.find_one({'homework_id': hid, 'user_id': sid}, {'_id': 0, 'status': 1})
        if not s:
            raise HTTPException(404, 'This student has not handed it in yet.')
        raise HTTPException(409, 'This is waiting for the student to redo it.' if s['status'] == 'redo'
                            else 'The student changed this hand-in a moment ago. Open it again.')
    await S.log(iid, u, 'homework checked', f"{h['title']}: {msg}")
    return {'message': msg, 'revision': r['revision']}


@router.post('/{hid}/take-back')
async def take_back(iid: str = S.IID, hid: str = HID, u=Depends(S.account)):
    _, m = await _on(iid, u, S.STAFF)
    h = await _hw(iid, hid, u, m)
    if not _may_change(h, u, m):
        raise HTTPException(403, 'Only the teacher who gave it (or a manager) takes it back.')
    await homework.update_one({'id': hid, 'status': 'active'}, {'$set': {'status': 'withdrawn', 'withdrawn_at': now(), 'withdrawn_by': u['id']}})
    await S.log(iid, u, 'homework taken back', h['title'])
    return {'message': f'"{h["title"]}" taken back. What students handed in stays saved.'}


# ------------------------------------------------------------------ the student's side

async def _student(iid, u):
    inst, m = await _on(iid, u)
    if m['role'] != 'student':
        raise HTTPException(403, 'Only students hand in homework.')
    return inst


async def _my(iid, hid, u):
    h = await homework.find_one({'id': hid, 'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': await W._my_batches(iid, u)}}, {'_id': 0})
    if not h:
        raise HTTPException(404, NOT_YOURS)
    return h


def _state(h, s, t):
    if s:
        return s['status']
    return 'to_do' if t <= h['due_at'] else 'late' if h['late'] else 'missed'


def _why_not(h, s, t):
    """Why this student cannot hand in (or change his hand-in) now, or ''."""
    if s and s['status'] == 'checked':
        return 'Your teacher has checked this already.'
    if t > h['due_at'] and not h['late'] and not (s and s['status'] == 'redo'):
        return f"This was due at {W.at_text(h['due_at'])} IST and your teacher is not taking late hand-ins."
    return ''


def _may_hand(h, s, t):
    why = _why_not(h, s, t)
    if why:
        raise HTTPException(409, why)


async def _sub(hid, u):
    return await subs.find_one({'homework_id': hid, 'user_id': u['id']}, {'_id': 0})


@router.get('/mine/{hid}')
async def mine_one(iid: str = S.IID, hid: str = HID, u=Depends(S.account)):
    await _student(iid, u)
    h, s, t = await _my(iid, hid, u), await _sub(hid, u), now()
    drafts = await files.find({'homework_id': hid, 'user_id': u['id'], 'state': 'ready', 'used': {'$ne': True}}, {'_id': 0}).sort('created_at', 1).to_list(FILES_MAX)
    return {'item': {**_view(h), 'state': _state(h, s, t)}, 'hand_in': _sub_view(s, await _fmap(s)) if s else None,
            'drafts': [_file_view(f) for f in drafts], 'why_not': _why_not(h, s, t), 'server_now': t,
            'file_max': FILE_MAX, 'files_max': FILES_MAX, 'chunk_size': D.CHUNK, 'types': TYPES}


def _upload_view(d, have):
    return {'id': d['id'], 'state': d['state'], 'chunk_size': D.CHUNK, 'parts': d['parts'], 'received_parts': have, 'item': _file_view(d)}


async def _stale(iid):
    t = now()
    async for d in files.find({'institute_id': iid, 'state': 'uploading', 'created_at': {'$lt': t - D.STALE}}, {'_id': 0, 'id': 1, 'size': 1}):
        if (await files.update_one({'id': d['id'], 'state': 'uploading'}, {'$set': {'state': 'abandoned', 'ended_at': t}})).modified_count:
            await D._release(iid, d['size'])
            await parts.update_many({'file_id': d['id']}, {'$unset': {'data': ''}, '$set': {'cleared_at': t}})


@router.post('/mine/{hid}/files')
async def new_file(body: NewFile, iid: str = S.IID, hid: str = HID, u=Depends(S.account)):
    inst = await _student(iid, u)
    h = await _my(iid, hid, u)
    _may_hand(h, await _sub(hid, u), now())
    name, ext = D._clean(body.name), D._ext(body.name)
    if ext not in TYPES:
        raise HTTPException(415, 'Hand in photos (JPG, PNG, WebP) or a PDF.')
    same = await files.find_one({'homework_id': hid, 'user_id': u['id'], 'name': name, 'sha256': body.sha256, 'size': body.size, 'state': 'uploading'}, {'_id': 0})
    if same:  # the same file again after a drop: carry on from the parts that arrived
        return _upload_view(same, sorted([p['n'] async for p in parts.find({'file_id': same['id'], 'data': {'$exists': True}}, {'n': 1})]))
    await _stale(iid)
    if await files.count_documents({'homework_id': hid, 'user_id': u['id'], 'state': {'$in': ['uploading', 'ready']}, 'used': {'$ne': True}}) >= FILES_MAX:
        raise HTTPException(409, f'Up to {FILES_MAX} files at a time. Remove one first.')
    limit = await D._limit(inst)
    got = await S.institutes.update_one({'id': iid, '$expr': {'$lte': [{'$add': [{'$ifNull': ['$usage.drive_bytes', 0]}, body.size]}, limit]}},
                                        {'$inc': {'usage.drive_bytes': body.size}})
    if not got.modified_count:
        raise HTTPException(413, "Your institute's storage is full. Tell your teacher.")
    doc = {'id': uid(), 'institute_id': iid, 'homework_id': hid, 'user_id': u['id'], 'name': name, 'ext': ext, 'mime': D.KINDS[ext][1], 'size': body.size,
           'sha256': body.sha256, 'parts': max(1, math.ceil(body.size / D.CHUNK)), 'state': 'uploading', 'created_at': now()}
    await files.insert_one(dict(doc))
    return _upload_view(doc, [])


async def _uploading(iid, hid, fid, u):
    d = await files.find_one({'id': fid, 'institute_id': iid, 'homework_id': hid, 'user_id': u['id']}, {'_id': 0})
    if not d:
        raise HTTPException(404, 'This upload is not yours.')
    if d['state'] != 'uploading':
        raise HTTPException(409, 'This upload is already finished.' if d['state'] == 'ready' else 'This upload was stopped. Choose the file again.')
    return d


@router.put('/mine/{hid}/files/{fid}/parts/{n}')
async def put_part(n: int, request: Request, iid: str = S.IID, hid: str = HID, fid: str = FID, sha256: str = Query(pattern=r'^[0-9a-f]{64}$'),
                   u=Depends(S.account)):
    await _student(iid, u)
    d = await _uploading(iid, hid, fid, u)
    if not 0 <= n < d['parts']:
        raise HTTPException(422, 'This part is outside the file.')
    want = D.CHUNK if n < d['parts'] - 1 else d['size'] - D.CHUNK * (d['parts'] - 1)
    declared = request.headers.get('content-length')
    if declared and (not declared.isdigit() or int(declared) != want):
        raise HTTPException(422 if declared.isdigit() and int(declared) < want else 413, 'This part is not the size it should be.')
    data = bytearray()

    async def receive():
        nonlocal data
        async for chunk in request.stream():
            data += chunk
            if len(data) > want:
                raise HTTPException(413, 'This part is bigger than it should be.')
    try:
        await asyncio.wait_for(receive(), 60)
    except asyncio.TimeoutError:
        raise HTTPException(408, 'This part did not arrive in time. It will be sent again.') from None
    if len(data) != want:
        raise HTTPException(422, 'This part arrived incomplete. It will be sent again.')
    if hashlib.sha256(data).hexdigest() != sha256:
        raise HTTPException(422, 'This part arrived damaged. It will be sent again.')
    if n == 0 and not D.real(d['ext'], data):
        if (await files.update_one({'id': fid, 'state': 'uploading'}, {'$set': {'state': 'refused', 'ended_at': now()}})).modified_count:
            await D._release(iid, d['size'])
        raise HTTPException(415, f"This file is not a real {D.KINDS[d['ext']][0]} file inside. Renaming a file does not change what it is.")
    old = await parts.find_one({'_id': f'{fid}:{n}'}, {'sha': 1, 'data': 1})
    if old and old.get('data') is not None and old.get('sha') != sha256:
        raise HTTPException(409, 'This part belongs to different bytes. Choose the exact same file again.')
    await parts.update_one({'_id': f'{fid}:{n}'}, {'$set': {'file_id': fid, 'n': n, 'sha': sha256, 'data': Binary(bytes(data)), 'at': now()}}, upsert=True)
    return {'received': await parts.count_documents({'file_id': fid, 'data': {'$exists': True}})}


@router.post('/mine/{hid}/files/{fid}/complete')
async def complete(iid: str = S.IID, hid: str = HID, fid: str = FID, u=Depends(S.account)):
    await _student(iid, u)
    d = await _uploading(iid, hid, fid, u)
    if not (await files.update_one({'id': fid, 'state': 'uploading', 'joining': {'$ne': True}}, {'$set': {'joining': True}})).modified_count:
        raise HTTPException(409, 'This file is being joined already. Wait a moment.')
    try:
        rows = await parts.find({'file_id': fid, 'data': {'$exists': True}}).sort('n', 1).to_list(d['parts'])
        if [r['n'] for r in rows] != list(range(d['parts'])):
            raise HTTPException(409, f"{len(rows)} of {d['parts']} parts have arrived. Choose the same file again to send the rest.")
        raw = b''.join(bytes(r['data']) for r in rows)
        if len(raw) != d['size'] or hashlib.sha256(raw).hexdigest() != d['sha256']:
            await parts.update_many({'file_id': fid}, {'$unset': {'data': ''}, '$set': {'cleared_at': now()}})
            raise HTTPException(422, 'The joined file is not the one announced. Choose the file again.')
        try:
            ref = await asyncio.to_thread(store.put_object, f"institutes/{iid}/homework/{hid}/{fid}.{d['ext']}", raw, d['mime'])
        except Exception:  # noqa: BLE001  storage resting: the parts stay, the student tries again
            raise HTTPException(503, 'The file arrived but could not be stored just now. Tap "Try again" in a minute; nothing is lost.',
                                headers={'Retry-After': '30'}) from None
        await files.update_one({'id': fid, 'state': 'uploading'}, {'$set': {'state': 'ready', 'ref': ref}, '$unset': {'joining': ''}})
        await parts.update_many({'file_id': fid}, {'$unset': {'data': ''}, '$set': {'cleared_at': now()}})
    finally:
        await files.update_one({'id': fid, 'joining': True}, {'$unset': {'joining': ''}})
    return {'item': _file_view({**d, 'state': 'ready'}), 'message': f"{d['name']} is ready to hand in."}


@router.post('/mine/{hid}/files/{fid}/remove')
async def remove_file(iid: str = S.IID, hid: str = HID, fid: str = FID, u=Depends(S.account)):
    await _student(iid, u)
    d = await files.find_one({'id': fid, 'institute_id': iid, 'homework_id': hid, 'user_id': u['id'], 'state': {'$in': ['uploading', 'ready']}}, {'_id': 0})
    if not d:
        raise HTTPException(404, 'This file is not here.')
    if d.get('used'):
        raise HTTPException(409, 'This file is part of your hand-in. Hand in again without it instead.')
    if (await files.update_one({'id': fid, 'state': d['state'], 'used': {'$ne': True}}, {'$set': {'state': 'removed', 'ended_at': now()}})).modified_count:
        await D._release(iid, d['size'])
        await parts.update_many({'file_id': fid}, {'$unset': {'data': ''}, '$set': {'cleared_at': now()}})
    return {'message': 'File removed.'}


@router.post('/mine/{hid}/hand-in')
async def hand_in(body: HandIn, iid: str = S.IID, hid: str = HID, u=Depends(S.account)):
    await _student(iid, u)
    h, s, t = await _my(iid, hid, u), await _sub(hid, u), now()
    _may_hand(h, s, t)
    ids = list(dict.fromkeys(body.file_ids))
    keep = set(s['file_ids']) if s and s['status'] == 'handed' else set()  # while unchecked, files already handed in may stay
    rows = await files.find({'id': {'$in': ids}, 'homework_id': hid, 'user_id': u['id'], 'state': 'ready'}, {'_id': 0, 'id': 1, 'used': 1}).to_list(FILES_MAX)
    if len(rows) != len(ids) or any(r.get('used') and r['id'] not in keep for r in rows):
        raise HTTPException(404, 'One of these files is not ready. Send it again.')
    e = await PE.enrol.find_one({'institute_id': iid, 'user_id': u['id'], 'status': 'active', 'batch_id': {'$in': h['batch_ids']}}, {'_id': 0, 'batch_id': 1})
    entry = {'file_ids': ids, 'note': S.text(body.note), 'handed_at': t, 'late': t > h['due_at'], 'batch_id': e['batch_id']}
    if not s:
        try:
            await subs.insert_one({'id': uid(), 'institute_id': iid, 'homework_id': hid, 'user_id': u['id'], 'status': 'handed', 'version': 1, 'revision': 1,
                                   'marks': None, 'comment': '', 'history': [], **entry})
        except DuplicateKeyError:
            raise HTTPException(409, 'You handed this in a moment ago on another screen. Open it again.') from None
    else:
        past = {k: s.get(k) for k in ('version', 'file_ids', 'note', 'handed_at', 'late', 'status', 'marks', 'comment', 'checked_at')}
        if s['status'] == 'handed':
            past['status'] = 'replaced'
        done = await subs.update_one({'id': s['id'], 'revision': s['revision']},
                                     {'$set': {**entry, 'status': 'handed', 'marks': None, 'comment': '', 'checked_at': None,
                                               'version': s['version'] + (s['status'] == 'redo')},
                                      '$push': {'history': {'$each': [past], '$slice': -20}}, '$inc': {'revision': 1}})
        if not done.modified_count:
            raise HTTPException(409, 'This changed a moment ago (maybe your teacher checked it). Open it again.')
    await files.update_many({'id': {'$in': ids}}, {'$set': {'used': True}})
    return {'message': ('Handed in late. ' if entry['late'] else 'Handed in. ') + 'Your teacher will check it.'}


# ------------------------------------------------------------------ Today

async def _today_hook(iid, u, m):
    if not (await S.settings())['parts'].get('homework'):
        return {}
    t = now()
    if m['role'] == 'student':
        rows = await homework.find({'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': await W._my_batches(iid, u)}},
                                   {'_id': 0, 'id': 1, 'title': 1, 'due_at': 1, 'late': 1}).to_list(300)
        st = {s['homework_id']: s['status'] async for s in subs.find({'user_id': u['id'], 'homework_id': {'$in': [h['id'] for h in rows]}},
                                                                     {'_id': 0, 'homework_id': 1, 'status': 1})}
        todo = [h for h in rows if st.get(h['id']) == 'redo' or (h['id'] not in st and (t <= h['due_at'] or h['late']))]
        nxt = min((h for h in todo if h['due_at'] >= t), key=lambda h: h['due_at'], default=None)
        return {'homework': {'due': len(todo), 'next': {'title': nxt['title'], 'due_at': nxt['due_at']} if nxt else None}}
    if m['role'] not in S.STAFF:
        return {}
    find = {'institute_id': iid, 'status': 'active'} if m['role'] in S.MANAGE else {'institute_id': iid, 'status': 'active', 'by': u['id']}
    ids = await homework.distinct('id', find)
    return {'homework': {'to_check': await subs.count_documents({'homework_id': {'$in': ids}, 'status': 'handed'}) if ids else 0}}


TD.EXTRA.append(_today_hook)


async def indexes():
    h = SafeIndexes(homework)
    await h.create_index('id', unique=True)
    await h.create_index([('institute_id', 1), ('status', 1), ('batch_ids', 1), ('created_at', -1)])
    s = SafeIndexes(subs)
    await s.create_index([('homework_id', 1), ('user_id', 1)], unique=True)
    await s.create_index([('homework_id', 1), ('status', 1)])
    f = SafeIndexes(files)
    await f.create_index('id', unique=True)
    await f.create_index([('homework_id', 1), ('user_id', 1), ('state', 1)])
    await f.create_index([('institute_id', 1), ('state', 1), ('created_at', 1)])
    await SafeIndexes(parts).create_index([('file_id', 1), ('n', 1)])
