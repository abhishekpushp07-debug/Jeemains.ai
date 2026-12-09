"""Run Your Institute, pocket 1: the entry. Whether the section is open, my institutes, starting one at once (name, city, exams, logo),
its profile, and the owner deleting it (restorable for 30 days). Only the institute's own records are written; nothing of JeeLive."""
import asyncio
import hashlib
import io
import re
import time
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Path, Response, UploadFile
from pydantic import Field

from ..auth import maybe_current
from ..db import audit, now, uid
from ..request_contracts import Payload
from . import inst_store as S

router = APIRouter(prefix='/api/institutes', tags=['Run Your Institute'])
media = APIRouter(prefix='/api/media', tags=['Run Your Institute'])  # the logo: public picture, cached by its content hash
_OWN = 'institute_owner_only_own_institute'
_MEMBER = 'institute_member_reads_own_institute_only'
CONTRACTS = {
    'inst_core.state': ('public_switch_state_no_institute_data', 'normal', 'read'),
    'inst_core.mine': ('own_memberships_only', 'normal', 'read'),
    'inst_core.start': ('any_phone_account_starts_own_institute', 'control', 'unique_name_per_owner'),
    'inst_core.one': (_MEMBER, 'normal', 'read'),
    'inst_core.update': (_OWN, 'control', 'idempotent_set_audited'),
    'inst_core.upload_logo': (_OWN, 'control', 'replace_by_content_hash'),
    'inst_core.remove_logo': (_OWN, 'control', 'idempotent_unset_audited'),
    'inst_core.logo': ('public_logo_by_content_hash', 'normal', 'read'),
    'inst_core.delete': (_OWN, 'control', 'soft_delete_restorable_30_days'),
    'inst_core.restore': (_OWN, 'control', 'idempotent_restore_audited'),
}
LOGO_MAX = 2 * 1024 * 1024
HASH = Path(pattern=r'^[0-9a-f]{20}$')


def _clean(text):
    return re.sub(r'\s+', ' ', text or '').strip()


class Start(Payload):
    name: str = Field(min_length=2, max_length=80)
    city: str = Field(min_length=2, max_length=60)
    exams: List[str] = Field(min_length=1, max_length=8)


class Update(Payload):
    name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    city: Optional[str] = Field(default=None, min_length=2, max_length=60)
    exams: Optional[List[str]] = Field(default=None, min_length=1, max_length=8)


class Delete(Payload):
    confirm_name: str = Field(min_length=1, max_length=80)


MODELS = {'inst_core.start': Start, 'inst_core.update': Update, 'inst_core.delete': Delete}


def _exams(items):
    out = list(dict.fromkeys(items))
    bad = [e for e in out if e not in S.EXAMS]
    if bad:
        raise HTTPException(422, 'Pick exams from the list.')
    return out


def _named(name, city):
    name, city = _clean(name), _clean(city)
    if len(name) < 2 or len(city) < 2:
        raise HTTPException(422, 'Write the institute name and city.')
    return name, city


@router.get('/state')
async def state(u=Depends(maybe_current)):
    return {'open': await S.open_for(u) if u and u.get('access_type') == 'unverified_phone' else (await S.settings())['mode'] == 'all',
            'exams': list(S.EXAMS)}


@router.get('/mine')
async def mine(u=Depends(S.account)):
    for hook in S.ON_MINE:
        await hook(u)
    rows = await S.members.find({'user_id': u['id'], 'status': 'active'}, {'_id': 0, 'institute_id': 1, 'role': 1}).to_list(50)
    if not (await S.settings())['parts']['roles']:
        rows = [r for r in rows if r['role'] not in S.OFFICE_ROLES]
    insts = {i['id']: i for i in await S.institutes.find({'id': {'$in': [r['institute_id'] for r in rows]}, 'status': {'$ne': 'deleted'}},
                                                         {'_id': 0}).to_list(50)}
    items = [S.view(insts[r['institute_id']], r) for r in rows if r['institute_id'] in insts]
    items.sort(key=lambda x: (x['status'] != 'active', -(x['created_at'] or 0)))
    gone = await S.institutes.find({'owner_id': u['id'], 'status': 'deleted', 'purge_after': {'$gt': now()}},
                                   {'_id': 0, 'id': 1, 'name': 1, 'purge_after': 1}).to_list(10)
    owned = await S.institutes.count_documents({'owner_id': u['id'], 'status': {'$ne': 'deleted'}})
    return {'items': items, 'deleted': gone, 'can_start': owned < S.OWNED_MAX, 'owned_max': S.OWNED_MAX}


@router.post('')
async def start(body: Start, u=Depends(S.account)):
    name, city = _named(body.name, body.city)
    exams = _exams(body.exams)
    if await S.institutes.count_documents({'owner_id': u['id'], 'status': {'$ne': 'deleted'}}) >= S.OWNED_MAX:
        raise HTTPException(409, f'One account can run up to {S.OWNED_MAX} institutes.')
    key = name.lower()
    if await S.institutes.find_one({'owner_id': u['id'], 'name_key': key, 'status': {'$ne': 'deleted'}}, {'_id': 1}):
        raise HTTPException(409, f'You already run an institute named "{name}".')
    t, iid = now(), uid()
    inst = {'id': iid, 'name': name, 'name_key': key, 'city': city, 'exams': exams, 'owner_id': u['id'], 'status': 'active',
            'created_at': t, 'logo': None, 'limits': {}, 'counts': {'staff': 1, 'students': 0}, 'usage': {'drive_bytes': 0, 'ai_pages': {}}}
    await S.institutes.insert_one(inst)
    await S.members.insert_one({'id': uid(), 'institute_id': iid, 'user_id': u['id'], 'role': 'owner', 'status': 'active',
                                'added_by': u['id'], 'added_at': t})
    await audit(u['id'], 'Institute started', 'institute:' + iid, name)
    return {**S.view(inst, {'role': 'owner'}), 'message': f'{name} is ready.'}


@router.get('/{iid}')
async def one(iid: str = S.IID, u=Depends(S.account)):
    inst, m = await S.need(iid, u)
    out = {**S.view(inst, m), 'counts': inst.get('counts') or {}, 'parts': (await S.settings())['parts']}
    if m['role'] in ('owner', 'manager'):
        lim = S.effective_limits(inst, await S.settings())
        month = time.strftime('%Y-%m', time.gmtime(now() + 19800))
        out['limits'] = lim
        out['usage'] = {'drive_bytes': (inst.get('usage') or {}).get('drive_bytes', 0),
                        'ai_pages_month': ((inst.get('usage') or {}).get('ai_pages') or {}).get(month, 0)}
    return out


@router.patch('/{iid}')
async def update(body: Update, iid: str = S.IID, u=Depends(S.account)):
    inst, _ = await S.need(iid, u, ('owner',))
    change = {}
    if body.name is not None or body.city is not None:
        name, city = _named(body.name if body.name is not None else inst['name'], body.city if body.city is not None else inst['city'])
        if name.lower() != inst['name_key'] and await S.institutes.find_one(
                {'owner_id': u['id'], 'name_key': name.lower(), 'status': {'$ne': 'deleted'}, 'id': {'$ne': iid}}, {'_id': 1}):
            raise HTTPException(409, f'You already run an institute named "{name}".')
        change.update(name=name, name_key=name.lower(), city=city)
    if body.exams is not None:
        change['exams'] = _exams(body.exams)
    if change:
        await S.institutes.update_one({'id': iid}, {'$set': {**change, 'updated_at': now(), 'updated_by': u['id']}})
        await audit(u['id'], 'Institute profile changed', 'institute:' + iid, ', '.join(sorted(change)))
    return {**S.view({**inst, **change}, {'role': 'owner'}), 'message': 'Saved.'}


def _logo_bytes(raw):
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = 40_000_000
    with Image.open(io.BytesIO(raw)) as im:
        if im.format not in ('PNG', 'JPEG', 'WEBP'):
            raise ValueError('format')
        im = ImageOps.exif_transpose(im).convert('RGBA')
        im.thumbnail((512, 512))
        out = io.BytesIO()
        im.save(out, 'WEBP', quality=88, method=4)
        return out.getvalue()


@router.post('/{iid}/logo')
async def upload_logo(iid: str = S.IID, file: UploadFile = File(...), u=Depends(S.account)):
    await S.need(iid, u, ('owner',))
    raw = await file.read(LOGO_MAX + 1)
    if len(raw) > LOGO_MAX:
        raise HTTPException(413, 'Keep the logo under 2 MB.')
    try:
        data = await asyncio.to_thread(_logo_bytes, raw)
    except Exception:  # noqa: BLE001  any unreadable picture
        raise HTTPException(422, 'Use a PNG, JPG or WebP picture for the logo.')
    digest = hashlib.sha256(data).hexdigest()[:20]
    import tejas_storage as store
    try:
        ref = await asyncio.to_thread(store.put_object, f'institutes/{iid}/logo-{digest}.webp', data, 'image/webp')
    except store.StorageError:
        raise HTTPException(503, 'The logo could not be saved just now. Please try again in a minute.')
    await S.institutes.update_one({'id': iid}, {'$set': {'logo': {'ref': ref, 'hash': digest, 'at': now(), 'by': u['id']}}})
    await audit(u['id'], 'Institute logo changed', 'institute:' + iid, digest)
    return {'logo': S.logo_url({'id': iid, 'logo': {'hash': digest}}), 'message': 'Logo saved.'}


@router.delete('/{iid}/logo')
async def remove_logo(iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, ('owner',))
    await S.institutes.update_one({'id': iid}, {'$set': {'logo': None}})
    await audit(u['id'], 'Institute logo removed', 'institute:' + iid)
    return {'logo': None, 'message': 'Logo removed.'}


@media.get('/institute-logo/{iid}/{digest}.webp')
async def logo(iid: str = S.IID, digest: str = HASH):
    inst = await S.institutes.find_one({'id': iid, 'logo.hash': digest, 'status': {'$ne': 'deleted'}}, {'_id': 0, 'logo': 1})
    if not inst:
        raise HTTPException(404, 'Not found')
    import tejas_storage as store
    try:
        data = await asyncio.to_thread(store.get_object, inst['logo']['ref'])
    except store.StorageError:
        raise HTTPException(503, 'Logo not available just now.', headers={'Retry-After': '30'})
    return Response(data, media_type='image/webp', headers={'Cache-Control': 'public, max-age=31536000, s-maxage=31536000, immutable',
                                                            'Access-Control-Allow-Origin': '*', 'Cross-Origin-Resource-Policy': 'cross-origin'})


@router.post('/{iid}/delete')
async def delete(body: Delete, iid: str = S.IID, u=Depends(S.account)):
    inst, _ = await S.need(iid, u, ('owner',))
    if _clean(body.confirm_name).lower() != inst['name_key']:
        raise HTTPException(422, 'Type the institute name exactly to delete it.')
    t = now()
    await S.institutes.update_one({'id': iid, 'status': 'active'}, {'$set': {
        'status': 'deleted', 'deleted_at': t, 'deleted_by': u['id'], 'purge_after': t + S.RESTORE_DAYS * 86400}})
    await audit(u['id'], 'Institute deleted (restorable 30 days)', 'institute:' + iid, inst['name'])
    return {'message': f'{inst["name"]} is deleted. You can restore it for {S.RESTORE_DAYS} days from Run Your Institute.'}


@router.post('/{iid}/restore')
async def restore(iid: str = S.IID, u=Depends(S.account)):
    inst = await S.institutes.find_one({'id': iid, 'owner_id': u['id'], 'status': 'deleted', 'purge_after': {'$gt': now()}}, {'_id': 0})
    if not inst:
        raise HTTPException(404, 'There is nothing to restore here.')
    if await S.institutes.find_one({'owner_id': u['id'], 'name_key': inst['name_key'], 'status': {'$ne': 'deleted'}}, {'_id': 1}):
        raise HTTPException(409, f'You already run an institute named "{inst["name"]}". Rename that one first.')
    if await S.institutes.count_documents({'owner_id': u['id'], 'status': {'$ne': 'deleted'}}) >= S.OWNED_MAX:
        raise HTTPException(409, f'One account can run up to {S.OWNED_MAX} institutes.')
    await S.institutes.update_one({'id': iid, 'status': 'deleted'}, {'$set': {'status': 'active', 'restored_at': now(), 'restored_by': u['id']},
                                                                     '$unset': {'deleted_at': '', 'deleted_by': '', 'purge_after': ''}})
    await audit(u['id'], 'Institute restored', 'institute:' + iid, inst['name'])
    return {**S.view({**inst, 'status': 'active'}, {'role': 'owner'}), 'message': f'{inst["name"]} is back.'}
