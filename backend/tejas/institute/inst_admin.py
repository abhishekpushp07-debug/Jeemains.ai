"""Run Your Institute, pocket 1: Super Admin's Institutes tab. The section's switch (off / test accounts / all), the default Drive space,
AI page limit and student cap, every institute with its usage, a limit per institute, pausing and restoring. Owner only, audited.
Reads institutes' counts and usage; never reads an institute's papers, files or students' answers."""
import re
import time
from typing import Annotated, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field, StringConstraints

from ..auth import owner
from ..db import audit, db, now
from ..request_contracts import Payload
from . import inst_store as S

router = APIRouter(prefix='/api/admin/institutes', tags=['Super Admin institutes'])
_OWN = 'jeelive_owner_only_institutes_control'
CONTRACTS = {
    'inst_admin.overview': (_OWN, 'normal', 'read'),
    'inst_admin.listing': (_OWN, 'normal', 'read'),
    'inst_admin.save_settings': (_OWN, 'control', 'idempotent_set_audited'),
    'inst_admin.set_limits': (_OWN, 'control', 'idempotent_set_audited'),
    'inst_admin.suspend': (_OWN, 'control', 'idempotent_set_audited'),
    'inst_admin.unsuspend': (_OWN, 'control', 'idempotent_unset_audited'),
    'inst_admin.restore': (_OWN, 'control', 'idempotent_restore_audited'),
    'inst_admin.set_part': (_OWN, 'control', 'idempotent_set_audited'),
}
PAGE = 25


class Settings(Payload):
    mode: Literal['off', 'test', 'chosen', 'all']
    drive_gb: float = Field(ge=0.1, le=10000)
    ai_pages_month: int = Field(ge=0, le=1_000_000)
    students_max: Optional[int] = Field(default=None, ge=1, le=1_000_000)
    phones: Optional[list[Annotated[str, StringConstraints(pattern=r'^[6-9][0-9]{9}$')]]] = Field(default=None, max_length=20)   # None: keep the list


class Limits(Payload):
    drive_gb: Optional[float] = Field(default=None, ge=0.1, le=10000)
    ai_pages_month: Optional[int] = Field(default=None, ge=0, le=1_000_000)
    students_max: Optional[int] = Field(default=None, ge=1, le=1_000_000)
    bank_papers_day: Optional[int] = Field(default=None, ge=0, le=10_000)
    use_default: list[Literal['drive_bytes', 'ai_pages_month', 'students_max', 'bank_papers_day']] = Field(default_factory=list, max_length=4)


class PartChange(Payload):
    part: str = Field(pattern=r'^[a-z_]{2,20}$')   # one of S.PARTS (checked below), so a new part never changes this file
    on: bool


class Reason(Payload):
    reason: str = Field(min_length=3, max_length=300)


MODELS = {'inst_admin.save_settings': Settings, 'inst_admin.set_limits': Limits, 'inst_admin.suspend': Reason, 'inst_admin.set_part': PartChange}


def _month():
    return time.strftime('%Y-%m', time.gmtime(now() + 19800))


def _public(s):
    return {'mode': s['mode'], 'drive_gb': round(s['drive_bytes'] / S.GB, 2), 'ai_pages_month': s['ai_pages_month'], 'students_max': s['students_max'],
            'bank_papers_day': s['bank_papers_day'], 'parts': s['parts'], 'part_names': S.PARTS, 'phones': s['phones']}


@router.get('/overview')
async def overview(u=Depends(owner)):
    s = await S.settings(fresh=True)
    by = {r['_id']: r['n'] async for r in S.institutes.aggregate([{'$group': {'_id': '$status', 'n': {'$sum': 1}}}])}
    people = {r['_id']: r['n'] async for r in S.members.aggregate([{'$match': {'status': 'active'}},
                                                                   {'$group': {'_id': {'$eq': ['$role', 'student']}, 'n': {'$sum': 1}}}])}
    return {'settings': _public(s), 'totals': {'institutes': sum(by.values()), 'active': by.get('active', 0), 'suspended': by.get('suspended', 0),
                                              'deleted': by.get('deleted', 0), 'students': people.get(True, 0), 'staff': people.get(False, 0)}}


@router.put('/settings')
async def save_settings(body: Settings, u=Depends(owner)):
    change = {'mode': body.mode, 'drive_bytes': int(body.drive_gb * S.GB), 'ai_pages_month': body.ai_pages_month, 'students_max': body.students_max}
    if body.phones is not None:
        change['phones'] = sorted(set(body.phones))
    if body.mode == 'chosen' and not change.get('phones', (await S.settings(fresh=True))['phones']):
        raise HTTPException(422, 'Add at least one phone number for "Chosen numbers".')
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {**change, 'by': u['id'], 'at': now()}}, upsert=True)
    S.forget()
    await audit(u['id'], 'Institutes settings', 'institutes', f"mode={body.mode} drive_gb={body.drive_gb} ai={body.ai_pages_month} students={body.students_max}"
                + (f" phones={len(change['phones'])}" if 'phones' in change else ''))
    said = {'off': 'Run Your Institute is Off. JeeLive looks exactly as before.', 'test': 'Run Your Institute is open for test accounts only.',
            'chosen': 'Run Your Institute is open only for the chosen phone numbers.', 'all': 'Run Your Institute is open for everyone.'}[body.mode]
    return {'settings': _public(await S.settings(fresh=True)), 'message': said}


@router.put('/parts')
async def set_part(body: PartChange, u=Depends(owner)):
    if body.part not in S.PARTS:
        raise HTTPException(422, 'There is no such part.')
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {f'parts.{body.part}': body.on, 'by': u['id'], 'at': now()}}, upsert=True)
    S.forget()
    await audit(u['id'], 'Institutes part switch', 'institutes', f'{body.part}={body.on}')
    return {'settings': _public(await S.settings(fresh=True)), 'message': f"{S.PARTS[body.part]} is {'On' if body.on else 'Off'} for institutes."}


async def _owners(ids):
    rows = await db.tejas_phone_profiles.find({'id': {'$in': list(ids)}}, {'_id': 0, 'id': 1, 'name': 1, 'display_name': 1, 'phone': 1}).to_list(None)
    return {r['id']: {'name': r.get('display_name') or r.get('name') or 'Learner', 'phone_last4': (r.get('phone') or '')[-4:]} for r in rows}


@router.get('')
async def listing(q: str = Query('', max_length=60), status: Literal['all', 'active', 'suspended', 'deleted'] = 'all',
                  page: int = Query(1, ge=1, le=10000), u=Depends(owner)):
    find = {} if status == 'all' else {'status': status}
    text = re.sub(r'\s+', ' ', q).strip().lower()
    if text:
        pat = re.escape(text)
        find['$or'] = [{'name_key': {'$regex': pat}}, {'city': {'$regex': pat, '$options': 'i'}}]
    total = await S.institutes.count_documents(find)
    rows = await S.institutes.find(find, {'_id': 0}).sort('created_at', -1).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE)
    s, month, ids = await S.settings(), _month(), [r['id'] for r in rows]
    names = await _owners({r['owner_id'] for r in rows})
    extra = {}
    for hook in S.ADMIN_STATS:
        for iid, v in (await hook(ids)).items():
            extra.setdefault(iid, {}).update(v)
    items = [{**S.view(r), 'owner': names.get(r['owner_id'], {'name': 'Learner', 'phone_last4': ''}), 'counts': r.get('counts') or {},
              'usage': {'drive_bytes': (r.get('usage') or {}).get('drive_bytes', 0), 'ai_pages_month': ((r.get('usage') or {}).get('ai_pages') or {}).get(month, 0)},
              'limits': S.effective_limits(r, s), 'own_limits': r.get('limits') or {},
              'suspended': {'at': r.get('suspended_at'), 'reason': r.get('suspend_reason')} if r['status'] == 'suspended' else None,
              'deleted': {'at': r.get('deleted_at'), 'purge_after': r.get('purge_after')} if r['status'] == 'deleted' else None,
              'stats': extra.get(r['id'], {})} for r in rows]
    return {'items': items, 'total': total, 'page': page, 'pages': max(1, -(-total // PAGE))}


async def _inst(iid):
    inst = await S.institutes.find_one({'id': iid}, {'_id': 0, 'id': 1, 'name': 1, 'status': 1, 'limits': 1, 'purge_after': 1})
    if not inst:
        raise HTTPException(404, 'No such institute.')
    return inst


@router.put('/{iid}/limits')
async def set_limits(body: Limits, iid: str = S.IID, u=Depends(owner)):
    inst = await _inst(iid)
    given = {'drive_bytes': int(body.drive_gb * S.GB) if body.drive_gb is not None else None, 'ai_pages_month': body.ai_pages_month,
             'students_max': body.students_max, 'bank_papers_day': body.bank_papers_day}
    sets = {f'limits.{k}': v for k, v in given.items() if v is not None and k not in body.use_default}
    unsets = {f'limits.{k}': '' for k in body.use_default}
    if not sets and not unsets:
        raise HTTPException(422, 'Nothing to change.')
    await S.institutes.update_one({'id': iid}, {**({'$set': sets} if sets else {}), **({'$unset': unsets} if unsets else {})})
    await audit(u['id'], 'Institute limits', 'institute:' + iid, f'set={sets} default={list(unsets)}')
    fresh = await S.institutes.find_one({'id': iid}, {'_id': 0, 'limits': 1})
    return {'limits': S.effective_limits(fresh, await S.settings()), 'own_limits': fresh.get('limits') or {}, 'message': f'Limits saved for {inst["name"]}.'}


@router.post('/{iid}/suspend')
async def suspend(body: Reason, iid: str = S.IID, u=Depends(owner)):
    inst = await _inst(iid)
    if inst['status'] == 'deleted':
        raise HTTPException(409, 'This institute is deleted. Restore it first.')
    await S.institutes.update_one({'id': iid}, {'$set': {'status': 'suspended', 'suspended_at': now(), 'suspended_by': u['id'],
                                                         'suspend_reason': body.reason.strip()}})
    await audit(u['id'], 'Institute paused', 'institute:' + iid, body.reason.strip())
    return {'status': 'suspended', 'message': f'{inst["name"]} is paused. Its members see a pause note; nothing is deleted.'}


@router.post('/{iid}/unsuspend')
async def unsuspend(iid: str = S.IID, u=Depends(owner)):
    inst = await _inst(iid)
    if inst['status'] != 'suspended':
        raise HTTPException(409, 'This institute is not paused.')
    await S.institutes.update_one({'id': iid, 'status': 'suspended'}, {'$set': {'status': 'active', 'unsuspended_at': now(), 'unsuspended_by': u['id']},
                                                                       '$unset': {'suspended_at': '', 'suspended_by': '', 'suspend_reason': ''}})
    await audit(u['id'], 'Institute unpaused', 'institute:' + iid)
    return {'status': 'active', 'message': f'{inst["name"]} is open again.'}


@router.post('/{iid}/restore')
async def restore(iid: str = S.IID, u=Depends(owner)):
    inst = await _inst(iid)
    if inst['status'] != 'deleted' or (inst.get('purge_after') or 0) <= now():
        raise HTTPException(409, 'Only an institute deleted in the last 30 days can be restored.')
    await S.institutes.update_one({'id': iid, 'status': 'deleted'}, {'$set': {'status': 'active', 'restored_at': now(), 'restored_by': u['id']},
                                                                     '$unset': {'deleted_at': '', 'deleted_by': '', 'purge_after': ''}})
    await audit(u['id'], 'Institute restored by JeeLive', 'institute:' + iid)
    return {'status': 'active', 'message': f'{inst["name"]} is back.'}
