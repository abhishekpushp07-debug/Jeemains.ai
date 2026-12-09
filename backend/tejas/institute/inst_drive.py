"""Run Your Institute, pocket 7: the Drive. Folders and files private to one institute, sent in 4 MB parts (each with its sha-256, a part
that already arrived is never sent again, so a dropped network resumes), joined and kept in JeeLive's storage. Allowed: PDF, pictures,
Word, PowerPoint, Excel and ZIP; no videos. Up to 100 MB a file and the institute's Drive space (2 GB to start), reserved when an upload
starts. A file or folder is shared with batches (a folder shares all inside it); "view only" opens a file without the download button.
Deleting moves to a bin restorable for 30 days; after that the item is marked purged and its space is free again (the stored copy is
kept, nothing is erased from storage here). Teachers manage what they uploaded and share only with batches they teach."""
import asyncio
import hashlib
import math
import re
from typing import Optional

from bson import Binary
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import Field

import tejas_storage as store

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT

router = APIRouter(prefix='/api/institutes/{iid}/drive', tags=['Run Your Institute'])
items = db.tejas_inst_drive
parts = db.tejas_inst_drive_parts
ID = r'^[0-9a-f-]{36}$'
CHUNK = 4 * 2 ** 20
FILE_MAX = 100 * 2 ** 20
BIN_DAYS = 30
STALE = 24 * 3600
PER_FOLDER = 2000
DEPTH = 8
CLASS_FILES = 10
KINDS = {'pdf': ('PDF', 'application/pdf'), 'png': ('Picture', 'image/png'), 'jpg': ('Picture', 'image/jpeg'), 'jpeg': ('Picture', 'image/jpeg'),
         'webp': ('Picture', 'image/webp'), 'gif': ('Picture', 'image/gif'),
         'doc': ('Word', 'application/msword'), 'docx': ('Word', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'),
         'ppt': ('PowerPoint', 'application/vnd.ms-powerpoint'), 'pptx': ('PowerPoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation'),
         'xls': ('Excel', 'application/vnd.ms-excel'), 'xlsx': ('Excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
         'zip': ('ZIP', 'application/zip')}
def real(ext, data):
    """The first part's bytes are really this kind of file (a WebP is RIFF....WEBP; a WAV or AVI is RIFF too)."""
    b = bytes(data[:16])
    return b.startswith(MAGIC[ext]) and (ext != 'webp' or b[8:12] == b'WEBP')


MAGIC = {'pdf': (b'%PDF-',), 'png': (b'\x89PNG\r\n\x1a\n',), 'jpg': (b'\xff\xd8\xff',), 'jpeg': (b'\xff\xd8\xff',), 'webp': (b'RIFF',), 'gif': (b'GIF87a', b'GIF89a'),
         'doc': (b'\xd0\xcf\x11\xe0',), 'ppt': (b'\xd0\xcf\x11\xe0',), 'xls': (b'\xd0\xcf\x11\xe0',),
         'docx': (b'PK\x03\x04',), 'pptx': (b'PK\x03\x04',), 'xlsx': (b'PK\x03\x04',), 'zip': (b'PK\x03\x04', b'PK\x05\x06')}
VIDEO = {'mp4', 'mov', 'avi', 'mkv', 'webm', 'm4v', '3gp', 'wmv', 'flv', 'mpeg', 'mpg'}
_STAFF = 'institute_staff_own_institute_teacher_own_items'
CONTRACTS = {
    'inst_drive.listing': ('institute_member_students_shared_only', 'normal', 'read_purges_expired_bin'),
    'inst_drive.bin_list': (_STAFF, 'normal', 'read'),
    'inst_drive.new_folder': (_STAFF, 'control', 'name_unique_in_folder'),
    'inst_drive.new_file': (_STAFF, 'control', 'quota_reserved_resume_same_file'),
    'inst_drive.put_part': (_STAFF, 'control', 'immutable_part_hash'),
    'inst_drive.complete': (_STAFF, 'control', 'single_completion_hash_checked'),
    'inst_drive.cancel_upload': (_STAFF, 'control', 'reservation_released_once'),
    'inst_drive.change': (_STAFF, 'control', 'owner_of_item_or_manager'),
    'inst_drive.to_bin': (_STAFF, 'control', 'soft_bin_30_days'),
    'inst_drive.restore': (_STAFF, 'control', 'restore_within_30_days'),
    'inst_drive.download': ('institute_member_students_shared_only', 'normal', 'read'),
    'inst_drive.class_files': ('institute_class_teacher_or_manager', 'control', 'replace_list_shares_with_batch'),
}


class Folder(Payload):
    name: str = Field(min_length=1, max_length=80)
    parent_id: Optional[str] = Field(default=None, pattern=ID)


class NewFile(Payload):
    name: str = Field(min_length=1, max_length=120)
    size: int = Field(ge=1, le=FILE_MAX)
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    folder_id: Optional[str] = Field(default=None, pattern=ID)


class Change(Payload):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    folder_id: Optional[str] = Field(default=None, pattern=ID)
    to_root: bool = False
    view_only: Optional[bool] = None
    batch_ids: Optional[list[str]] = Field(default=None, max_length=50)


class ClassFiles(Payload):
    file_ids: list[str] = Field(default_factory=list, max_length=CLASS_FILES)


MODELS = {'inst_drive.new_folder': Folder, 'inst_drive.new_file': NewFile, 'inst_drive.change': Change, 'inst_drive.class_files': ClassFiles}
LIMITS = {'inst_drive.change': 8 * 1024}


def _ext(name):
    m = re.search(r'\.([A-Za-z0-9]{1,5})$', name)
    return m.group(1).lower() if m else ''


def _key(name):
    return S.text(name).lower()


def _clean(name):
    name = S.text(name).replace('/', '-').replace('\\', '-')
    if not name or name in ('.', '..'):
        raise HTTPException(422, 'Give it a name.')
    return name


def _view(d, mine=None):
    out = {k: d.get(k) for k in ('id', 'kind', 'name', 'folder_id', 'size', 'state', 'view_only', 'created_at', 'updated_at')}
    out['type'] = KINDS.get(d.get('ext'), ('Folder',))[0] if d['kind'] == 'file' else 'Folder'
    out['ext'] = d.get('ext')
    out['batch_ids'] = d.get('batch_ids', [])
    if mine is not None:
        out['mine'] = d.get('by') == mine
    if d.get('status') == 'binned':
        out['days_left'] = max(0, BIN_DAYS - int((now() - d['binned_at']) // 86400))
    return out


async def _limit(inst):
    return S.effective_limits(inst, await S.settings())['drive_bytes']


async def _release(iid, size):
    if size:
        await S.institutes.update_one({'id': iid}, {'$inc': {'usage.drive_bytes': -int(size)}})


async def purge_expired(iid):
    """Bin items past 30 days become purged and give their space back; uploads left half-sent for a day give their reservation back."""
    t = now()
    async for d in items.find({'institute_id': iid, 'status': 'binned', 'binned_at': {'$lt': t - BIN_DAYS * 86400}}, {'_id': 0, 'id': 1, 'size': 1, 'kind': 1, 'state': 1}):
        done = await items.update_one({'id': d['id'], 'status': 'binned'}, {'$set': {'status': 'purged', 'purged_at': t}})
        if done.modified_count and d['kind'] == 'file' and d.get('state') == 'ready':
            await _release(iid, d['size'])
    async for d in items.find({'institute_id': iid, 'kind': 'file', 'state': 'uploading', 'created_at': {'$lt': t - STALE}}, {'_id': 0, 'id': 1, 'size': 1}):
        done = await items.update_one({'id': d['id'], 'state': 'uploading'}, {'$set': {'state': 'abandoned', 'ended_at': t}})
        if done.modified_count:
            await _release(iid, d['size'])
            await parts.update_many({'file_id': d['id']}, {'$unset': {'data': ''}, '$set': {'cleared_at': t}})


async def _folder(iid, fid):
    if not fid:
        return None
    f = await items.find_one({'id': fid, 'institute_id': iid, 'kind': 'folder', 'status': 'active'}, {'_id': 0})
    if not f:
        raise HTTPException(404, 'This folder is not in your Drive.')
    return f


async def _chain(iid, d):
    """The folders above an item, nearest first (at most DEPTH)."""
    out, fid = [], d.get('folder_id')
    while fid and len(out) < DEPTH + 1:
        f = await items.find_one({'id': fid, 'institute_id': iid}, {'_id': 0})
        if not f:
            break
        out.append(f); fid = f.get('folder_id')
    return out


async def _my_batches(iid, u):
    return set(await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': u['id'], 'status': 'active'}))


async def _student_sees(iid, d, mine):
    """A student sees an item shared with one of his batches, directly or through a folder above it (all active)."""
    if d.get('status') != 'active' or (d['kind'] == 'file' and d.get('state') != 'ready'):
        return False
    if set(d.get('batch_ids', [])) & mine:
        return True
    for f in await _chain(iid, d):
        if f.get('status') != 'active':
            return False
        if set(f.get('batch_ids', [])) & mine:
            return True
    return False


async def _taught(iid, u):
    return set(await T.assignments.distinct('batch_id', {'institute_id': iid, 'teacher_ids': u['id']}))


async def _may_change(iid, u, m, d):
    if m['role'] not in S.MANAGE and d.get('by') != u['id']:
        raise HTTPException(403, 'A teacher changes only what he uploaded. Ask a manager for the rest.')


async def _item(iid, rid, status='active'):
    d = await items.find_one({'id': rid, 'institute_id': iid, 'status': status}, {'_id': 0})
    if not d:
        raise HTTPException(404, 'This item is not in your Drive.' if status == 'active' else 'This item is not in the bin.')
    return d


async def _name_free(iid, folder_id, name, not_id=None):
    find = {'institute_id': iid, 'folder_id': folder_id, 'name_key': _key(name), 'status': 'active', 'state': {'$nin': ['abandoned', 'cancelled', 'failed']}}
    if not_id:
        find['id'] = {'$ne': not_id}
    if await items.find_one(find, {'_id': 1}):
        raise HTTPException(409, f'There is already "{name}" in this folder.')


async def _room_in(iid, folder_id):
    if await items.count_documents({'institute_id': iid, 'folder_id': folder_id, 'status': 'active'}) >= PER_FOLDER:
        raise HTTPException(409, f'A folder holds up to {PER_FOLDER} items. Make another folder.')


@router.get('')
async def listing(iid: str = S.IID, folder: Optional[str] = Query(None, pattern=ID), u=Depends(S.account)):
    inst, m = await S.need(iid, u)
    await purge_expired(iid)
    inst = await S.institutes.find_one({'id': iid}, {'_id': 0})
    f = await _folder(iid, folder)
    staff = m['role'] in S.STAFF
    find = {'institute_id': iid, 'folder_id': folder, 'status': 'active'}
    if staff:
        rows = await items.find({**find, '$or': [{'kind': 'folder'}, {'state': 'ready'}, {'state': 'uploading', 'by': u['id']}]}, {'_id': 0}).to_list(PER_FOLDER)
    else:
        mine = await _my_batches(iid, u)
        if f and not await _student_sees(iid, f, mine):
            raise HTTPException(404, 'This folder is not shared with you.')
        if f:
            rows = await items.find({**find, '$or': [{'kind': 'folder'}, {'state': 'ready'}]}, {'_id': 0}).to_list(PER_FOLDER)
        else:  # the top: everything shared with my batches, wherever it sits
            rows = [r for r in await items.find({'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': list(mine)}}, {'_id': 0}).to_list(PER_FOLDER)
                    if r['kind'] == 'folder' or r.get('state') == 'ready']
    rows.sort(key=lambda r: (r['kind'] != 'folder', r['name_key']))
    trail = [] if not f else [{'id': x['id'], 'name': x['name']} for x in reversed([f, *await _chain(iid, f)])]
    if not staff and trail:  # a student's path starts at the first folder shared with him
        mine = await _my_batches(iid, u)
        while trail and not await _student_sees(iid, await items.find_one({'id': trail[0]['id']}, {'_id': 0}), mine) :
            trail.pop(0)
    used = (inst.get('usage') or {}).get('drive_bytes', 0)
    return {'items': [_view(r, u['id']) for r in rows], 'folder': {'id': f['id'], 'name': f['name'], 'batch_ids': f.get('batch_ids', [])} if f else None,
            'trail': trail, 'staff': staff, 'can_manage': m['role'] in S.MANAGE,
            'usage': {'used': used, 'limit': await _limit(inst)} if staff else None, 'chunk_size': CHUNK, 'file_max': FILE_MAX,
            'allowed': sorted(KINDS)}


@router.get('/bin')
async def bin_list(iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    await purge_expired(iid)
    find = {'institute_id': iid, 'status': 'binned', 'bin_root': True}
    if m['role'] not in S.MANAGE:
        find['by'] = u['id']
    rows = await items.find(find, {'_id': 0}).sort('binned_at', -1).to_list(500)
    return {'items': [_view(r, u['id']) for r in rows], 'days': BIN_DAYS}


@router.post('/folders')
async def new_folder(body: Folder, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.STAFF)
    parent = await _folder(iid, body.parent_id)
    if parent and len(await _chain(iid, parent)) >= DEPTH - 1:
        raise HTTPException(422, f'Folders go up to {DEPTH} levels deep.')
    name = _clean(body.name)
    await _name_free(iid, body.parent_id, name)
    await _room_in(iid, body.parent_id)
    doc = {'id': uid(), 'institute_id': iid, 'kind': 'folder', 'name': name, 'name_key': _key(name), 'folder_id': body.parent_id, 'status': 'active',
           'batch_ids': [], 'created_at': now(), 'updated_at': now(), 'by': u['id']}
    await items.insert_one(dict(doc))
    return {'item': _view(doc, u['id']), 'message': f'Folder "{name}" made.'}


def _upload_view(d, have):
    return {'id': d['id'], 'state': d['state'], 'chunk_size': CHUNK, 'parts': d['parts'], 'received_parts': have, 'item': _view(d)}


@router.post('/files')
async def new_file(body: NewFile, iid: str = S.IID, u=Depends(S.account)):
    inst, _ = await S.need(iid, u, S.STAFF)
    name, ext = _clean(body.name), _ext(body.name)
    if ext in VIDEO:
        raise HTTPException(415, 'Videos are not allowed in the Drive yet.')
    if ext not in KINDS:
        raise HTTPException(415, 'Use PDF, pictures (PNG, JPG, WebP, GIF), Word, PowerPoint, Excel or ZIP.')
    await _folder(iid, body.folder_id)
    same = await items.find_one({'institute_id': iid, 'folder_id': body.folder_id, 'name_key': _key(name), 'sha256': body.sha256, 'size': body.size,
                                 'state': 'uploading', 'status': 'active', 'by': u['id']}, {'_id': 0})
    if same:  # the same file again after a drop: carry on from the parts that arrived
        have = sorted([p['n'] async for p in parts.find({'file_id': same['id'], 'data': {'$exists': True}}, {'n': 1})])
        return _upload_view(same, have)
    await purge_expired(iid)
    await _name_free(iid, body.folder_id, name)
    await _room_in(iid, body.folder_id)
    limit = await _limit(inst)
    got = await S.institutes.update_one({'id': iid, '$expr': {'$lte': [{'$add': [{'$ifNull': ['$usage.drive_bytes', 0]}, body.size]}, limit]}},
                                        {'$inc': {'usage.drive_bytes': body.size}})
    if not got.modified_count:
        raise HTTPException(413, f'Your Drive is full ({round(limit / S.GB, 1)} GB). Empty the bin or remove files, or ask JeeLive for more space.')
    doc = {'id': uid(), 'institute_id': iid, 'kind': 'file', 'name': name, 'name_key': _key(name), 'ext': ext, 'mime': KINDS[ext][1], 'size': body.size,
           'sha256': body.sha256, 'parts': max(1, math.ceil(body.size / CHUNK)), 'folder_id': body.folder_id, 'state': 'uploading', 'status': 'active',
           'batch_ids': [], 'view_only': False, 'created_at': now(), 'updated_at': now(), 'by': u['id']}
    await items.insert_one(dict(doc))
    return _upload_view(doc, [])


async def _uploading(iid, rid, u):
    d = await items.find_one({'id': rid, 'institute_id': iid, 'kind': 'file', 'by': u['id']}, {'_id': 0})
    if not d:
        raise HTTPException(404, 'This upload is not yours.')
    if d['state'] != 'uploading':
        raise HTTPException(409, 'This upload is already finished.' if d['state'] == 'ready' else 'This upload was stopped. Choose the file again.')
    return d


@router.put('/files/{rid}/parts/{n}')
async def put_part(n: int, request: Request, iid: str = S.IID, rid: str = S.RID, sha256: str = Query(pattern=r'^[0-9a-f]{64}$'), u=Depends(S.account)):
    await S.need(iid, u, S.STAFF)
    d = await _uploading(iid, rid, u)
    if not 0 <= n < d['parts']:
        raise HTTPException(422, 'This part is outside the file.')
    want = CHUNK if n < d['parts'] - 1 else d['size'] - CHUNK * (d['parts'] - 1)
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
    if n == 0 and not real(d['ext'], data):
        raise HTTPException(415, f"This file is not a real {KINDS[d['ext']][0]} file inside. Renaming a file does not change what it is.")
    old = await parts.find_one({'_id': f'{rid}:{n}'}, {'sha': 1, 'data': 1})
    if old and old.get('data') is not None and old.get('sha') != sha256:
        raise HTTPException(409, 'This part belongs to different bytes. Choose the exact same file again.')
    await parts.update_one({'_id': f'{rid}:{n}'}, {'$set': {'file_id': rid, 'n': n, 'sha': sha256, 'data': Binary(bytes(data)), 'at': now()}}, upsert=True)
    return {'received': await parts.count_documents({'file_id': rid, 'data': {'$exists': True}})}


@router.post('/files/{rid}/complete')
async def complete(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.STAFF)
    d = await _uploading(iid, rid, u)
    lock = await items.update_one({'id': rid, 'state': 'uploading', 'joining': {'$ne': True}}, {'$set': {'joining': True}})
    if not lock.modified_count:
        raise HTTPException(409, 'This file is being joined already. Wait a moment.')
    try:
        rows = await parts.find({'file_id': rid, 'data': {'$exists': True}}).sort('n', 1).to_list(d['parts'])
        if [r['n'] for r in rows] != list(range(d['parts'])):
            raise HTTPException(409, f"{len(rows)} of {d['parts']} parts have arrived. Choose the same file again to send the rest.")
        raw = b''.join(bytes(r['data']) for r in rows)
        if len(raw) != d['size'] or hashlib.sha256(raw).hexdigest() != d['sha256']:
            await parts.update_many({'file_id': rid}, {'$unset': {'data': ''}, '$set': {'cleared_at': now()}})
            raise HTTPException(422, 'The joined file is not the one announced. Choose the file again.')
        try:
            ref = await asyncio.to_thread(store.put_object, f"institutes/{iid}/drive/{rid}.{d['ext']}", raw, d['mime'])
        except Exception:  # noqa: BLE001  storage resting: the parts stay, the teacher tries again
            raise HTTPException(503, 'The file arrived but could not be stored just now. Tap "Try again" in a minute; nothing is lost.',
                                headers={'Retry-After': '30'}) from None
        await items.update_one({'id': rid, 'state': 'uploading'}, {'$set': {'state': 'ready', 'ref': ref, 'updated_at': now()}, '$unset': {'joining': ''}})
        await parts.update_many({'file_id': rid}, {'$unset': {'data': ''}, '$set': {'cleared_at': now()}})
    finally:
        await items.update_one({'id': rid, 'joining': True}, {'$unset': {'joining': ''}})
    await S.log(iid, u, 'drive file added', d['name'])
    return {'item': _view({**d, 'state': 'ready'}, u['id']), 'message': f"{d['name']} is in the Drive."}


@router.post('/files/{rid}/cancel')
async def cancel_upload(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.STAFF)
    d = await _uploading(iid, rid, u)
    done = await items.update_one({'id': rid, 'state': 'uploading'}, {'$set': {'state': 'cancelled', 'ended_at': now()}})
    if done.modified_count:
        await _release(iid, d['size'])
        await parts.update_many({'file_id': rid}, {'$unset': {'data': ''}, '$set': {'cleared_at': now()}})
    return {'message': 'Upload stopped.'}


@router.patch('/items/{rid}')
async def change(body: Change, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    d = await _item(iid, rid)
    await _may_change(iid, u, m, d)
    if d['kind'] == 'file' and d.get('state') != 'ready':
        raise HTTPException(409, 'Wait for the upload to finish.')
    sets = {}
    target = d.get('folder_id')
    if body.to_root or body.folder_id:
        target = None if body.to_root else body.folder_id
        f = await _folder(iid, target)
        if d['kind'] == 'folder' and f and (f['id'] == rid or rid in [x['id'] for x in await _chain(iid, f)]):
            raise HTTPException(422, 'A folder cannot go inside itself.')
        if target != d.get('folder_id'):
            await _room_in(iid, target)
            sets['folder_id'] = target
    if body.name is not None:
        name = _clean(body.name)
        if d['kind'] == 'file' and _ext(name) != d['ext']:
            name = f"{name}.{d['ext']}"
        sets.update(name=name, name_key=_key(name))
    if 'name' in sets or 'folder_id' in sets:
        await _name_free(iid, target, sets.get('name', d['name']), rid)
    if body.view_only is not None and d['kind'] == 'file':
        sets['view_only'] = body.view_only
    if body.batch_ids is not None:
        ids = list(dict.fromkeys(body.batch_ids))
        if ids and await T.batches.count_documents({'institute_id': iid, 'id': {'$in': ids}, 'status': 'active'}) != len(ids):
            raise HTTPException(404, 'One of these batches is not in your institute.')
        if m['role'] == 'teacher':
            taught, before = await _taught(iid, u), set(d.get('batch_ids', []))
            if (set(ids) ^ before) - taught:
                raise HTTPException(403, 'A teacher shares only with the batches he teaches.')
        sets['batch_ids'] = ids
    if not sets:
        return {'item': _view(d, u['id']), 'message': 'Nothing changed.'}
    sets['updated_at'] = now()
    await items.update_one({'id': rid, 'status': 'active'}, {'$set': sets})
    return {'item': _view({**d, **sets}, u['id']), 'message': 'Saved.'}


async def _inside(iid, folder_id, status):
    out, todo = [], [folder_id]
    while todo and len(out) < 20000:
        rows = await items.find({'institute_id': iid, 'folder_id': {'$in': todo}, 'status': status}, {'_id': 0, 'id': 1, 'kind': 1}).to_list(20000)
        out += [r['id'] for r in rows]
        todo = [r['id'] for r in rows if r['kind'] == 'folder']
    return out


@router.post('/items/{rid}/bin')
async def to_bin(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    d = await _item(iid, rid)
    await _may_change(iid, u, m, d)
    if d['kind'] == 'file' and d.get('state') == 'uploading':
        raise HTTPException(409, 'Stop the upload instead.')
    inner = await _inside(iid, rid, 'active') if d['kind'] == 'folder' else []
    if inner and m['role'] not in S.MANAGE and await items.count_documents({'id': {'$in': inner}, 'by': {'$ne': u['id']}}):
        raise HTTPException(403, 'This folder holds files of other staff. Ask a manager to move it to the bin.')
    t = now()
    await items.update_one({'id': rid, 'status': 'active'}, {'$set': {'status': 'binned', 'binned_at': t, 'binned_by': u['id'], 'bin_root': True}})
    if inner:
        await items.update_many({'id': {'$in': inner}, 'status': 'active'}, {'$set': {'status': 'binned', 'binned_at': t, 'binned_by': u['id'], 'bin_group': rid}})
    await S.log(iid, u, 'drive to bin', d['name'])
    return {'message': f'"{d["name"]}" moved to the bin. It can come back for {BIN_DAYS} days.'}


@router.post('/items/{rid}/restore')
async def restore(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    await purge_expired(iid)
    d = await _item(iid, rid, 'binned')
    if not d.get('bin_root'):
        raise HTTPException(409, 'Bring back the folder it was in.')
    await _may_change(iid, u, m, d)
    parent = d.get('folder_id')
    if parent and not await items.find_one({'id': parent, 'institute_id': iid, 'kind': 'folder', 'status': 'active'}, {'_id': 1}):
        parent = None  # its folder is gone: it comes back at the top
    name = d['name']
    if await items.find_one({'institute_id': iid, 'folder_id': parent, 'name_key': _key(name), 'status': 'active'}, {'_id': 1}):
        stem, dot, ext = name.rpartition('.') if d['kind'] == 'file' else (name, '', '')
        name = f'{stem} (restored){dot}{ext}' if dot else f'{name} (restored)'
    await items.update_one({'id': rid, 'status': 'binned'}, {'$set': {'status': 'active', 'folder_id': parent, 'name': name, 'name_key': _key(name), 'updated_at': now()},
                                                            '$unset': {'binned_at': '', 'binned_by': '', 'bin_root': ''}})
    await items.update_many({'institute_id': iid, 'bin_group': rid, 'status': 'binned'}, {'$set': {'status': 'active'}, '$unset': {'binned_at': '', 'binned_by': '', 'bin_group': ''}})
    return {'message': f'"{name}" is back.'}


@router.get('/files/{rid}/download')
async def download(iid: str = S.IID, rid: str = S.RID, view: bool = False, u=Depends(S.account)):
    _, m = await S.need(iid, u)
    d = await items.find_one({'id': rid, 'institute_id': iid, 'kind': 'file', 'status': 'active', 'state': 'ready'}, {'_id': 0})
    staff = m['role'] in S.STAFF
    if not d or (not staff and not await _student_sees(iid, d, await _my_batches(iid, u))):
        raise HTTPException(404, 'This file is not shared with you.')
    try:
        raw = await asyncio.to_thread(store.get_object, d['ref'])
    except Exception:  # noqa: BLE001
        raise HTTPException(503, 'The file could not be read just now. Please try again in a minute.', headers={'Retry-After': '20'}) from None
    inline = view or (d.get('view_only') and not staff)
    safe = re.sub(r'[^A-Za-z0-9 ._()-]', '_', d['name'])[:120]
    return Response(raw, media_type=d['mime'], headers={'Content-Disposition': f'{"inline" if inline else "attachment"}; filename="{safe}"',
                                                        'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff'})


@router.put('/classes/{rid}/files')
async def class_files(body: ClassFiles, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    """Files attached to one class; attaching shares the file with that class's batch (said on screen)."""
    _, m = await S.need(iid, u, S.STAFF)
    c = await TT.classes.find_one({'id': rid, 'institute_id': iid, 'status': {'$in': ['scheduled', 'cancelled']}}, {'_id': 0})
    if not c:
        raise HTTPException(404, 'This class is not on the timetable.')
    if m['role'] not in S.MANAGE and c['teacher_id'] != u['id']:
        raise HTTPException(403, 'Only the teacher of this class (or a manager) attaches its files.')
    ids = list(dict.fromkeys(body.file_ids))
    rows = await items.find({'id': {'$in': ids}, 'institute_id': iid, 'kind': 'file', 'status': 'active', 'state': 'ready'}, {'_id': 0, 'id': 1, 'name': 1}).to_list(CLASS_FILES)
    if len(rows) != len(ids):
        raise HTTPException(404, 'One of these files is not in your Drive.')
    names = {r['id']: r['name'] for r in rows}
    await items.update_many({'id': {'$in': ids}}, {'$addToSet': {'batch_ids': c['batch_id']}})
    await TT.classes.update_one({'id': rid}, {'$set': {'files': [{'id': i, 'name': names[i]} for i in ids]}})
    return {'files': [{'id': i, 'name': names[i]} for i in ids], 'message': f'{len(ids)} file{"s" if len(ids) != 1 else ""} attached and shared with the batch.' if ids else 'Files removed from this class.'}


async def indexes():
    i = SafeIndexes(items)
    await i.create_index('id', unique=True)
    await i.create_index([('institute_id', 1), ('folder_id', 1), ('status', 1), ('name_key', 1)])
    await i.create_index([('institute_id', 1), ('status', 1), ('batch_ids', 1)])
    await i.create_index([('institute_id', 1), ('status', 1), ('binned_at', 1)])
    await SafeIndexes(parts).create_index([('file_id', 1), ('n', 1)])
