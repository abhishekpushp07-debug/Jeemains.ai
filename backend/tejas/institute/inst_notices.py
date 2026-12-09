"""Run Your Institute, notices: in-app only (no SMS, WhatsApp or email in Phase 1). Staff post to the whole institute, chosen batches
or the teachers; timetable changes post their own notice automatically (auto()), to the batch and the teachers involved.
Each member sees only what is meant for them; "new" is counted from the last time they opened their notices."""
from datetime import timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/notices', tags=['Run Your Institute'])
notices = db.tejas_inst_notices
seen = db.tejas_inst_notice_seen
ID = r'^[0-9a-f-]{36}$'
PAGE = 30
MANUAL_PER_DAY = 60
_READ = 'institute_member_reads_notices_meant_for_them'
CONTRACTS = {
    'inst_notices.list_notices': (_READ, 'normal', 'read_marks_seen'),
    'inst_notices.post_notice': ('institute_staff_teacher_own_batches_only', 'control', 'daily_cap_per_institute'),
    'inst_notices.remove_notice': ('institute_author_or_manager', 'control', 'soft_remove'),
}


class Notice(Payload):
    audience: Literal['all', 'batches', 'teachers']
    batch_ids: list[str] = Field(default_factory=list, max_length=50)
    title: str = Field(min_length=2, max_length=100)
    body: str = Field(default='', max_length=2000)


MODELS = {'inst_notices.post_notice': Notice}
LIMITS = {'inst_notices.post_notice': 16 * 1024}  # 2000 characters of Hindi are up to 6 KB


async def auto(iid, u, title, body, batch_ids=(), user_ids=(), class_ids=()):
    """A notice the timetable writes by itself when classes change: the batch(es) and the teachers involved see it."""
    await notices.insert_one({'id': uid(), 'institute_id': iid, 'kind': 'change', 'audience': 'batches', 'batch_ids': sorted(set(batch_ids)),
                              'user_ids': sorted({i for i in user_ids if i}), 'title': title[:100], 'body': body[:2000],
                              'class_ids': list(class_ids)[:50], 'at': now(), 'by': u['id'], 'status': 'active'})


async def _mine(iid, u, m):
    if m['role'] in S.MANAGE:
        return {'institute_id': iid, 'status': 'active'}
    ors = [{'audience': 'all'}, {'user_ids': u['id']}, {'by': u['id']}]
    if m['role'] == 'student':
        ors.append({'audience': 'batches', 'batch_ids': {'$in': await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': u['id'], 'status': 'active'})}})
    else:
        ors.append({'audience': 'teachers'})
    return {'institute_id': iid, 'status': 'active', '$or': ors}


async def unread(iid, u, m):
    last = await seen.find_one({'institute_id': iid, 'user_id': u['id']}, {'_id': 0, 'at': 1})
    find = await _mine(iid, u, m)
    find['at'] = {'$gt': last['at'] if last else 0}
    find['by'] = {'$ne': u['id']}
    return await notices.count_documents(find)


@router.get('')
async def list_notices(iid: str = S.IID, page: int = Query(1, ge=1, le=1000), u=Depends(S.account)):
    _, m = await S.need(iid, u)
    find = await _mine(iid, u, m)
    last = await seen.find_one({'institute_id': iid, 'user_id': u['id']}, {'_id': 0, 'at': 1})
    total = await notices.count_documents(find)
    rows = await notices.find(find, {'_id': 0}).sort('at', -1).skip((page - 1) * PAGE).limit(PAGE).to_list(PAGE)
    who = await S.names({r['by'] for r in rows}, iid)
    bn = {b['id']: b['name'] for b in await T.batches.find({'institute_id': iid, 'id': {'$in': list({b for r in rows for b in r.get('batch_ids', [])})}},
                                                            {'_id': 0, 'id': 1, 'name': 1}).to_list(500)}
    if page == 1:
        await seen.update_one({'institute_id': iid, 'user_id': u['id']}, {'$set': {'at': now()}}, upsert=True)
    items = [{'id': r['id'], 'kind': r['kind'], 'audience': r['audience'], 'title': r['title'], 'body': r['body'], 'at': r['at'],
              'by': who.get(r['by'], 'Staff'), 'new': r['at'] > (last['at'] if last else 0) and r['by'] != u['id'],
              'batches': [bn[b] for b in r.get('batch_ids', []) if b in bn],
              'can_remove': m['role'] in S.MANAGE or r['by'] == u['id']} for r in rows]
    return {'items': items, 'total': total, 'page': page, 'pages': max(1, -(-total // PAGE)), 'can_post': m['role'] in S.STAFF,
            'post_all': m['role'] in S.MANAGE}


@router.post('')
async def post_notice(body: Notice, iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    ids = list(dict.fromkeys(body.batch_ids))
    if body.audience == 'batches':
        if not ids:
            raise HTTPException(422, 'Pick at least one batch.')
        if await T.batches.count_documents({'institute_id': iid, 'id': {'$in': ids}, 'status': 'active'}) != len(ids):
            raise HTTPException(404, 'One of these batches is not in your institute.')
        if m['role'] == 'teacher':
            mine = set(await T.assignments.distinct('batch_id', {'institute_id': iid, 'teacher_ids': u['id']}))
            if not set(ids) <= mine:
                raise HTTPException(403, 'A teacher can post only to the batches he teaches.')
    elif m['role'] == 'teacher':
        raise HTTPException(403, 'Only the owner or a manager can post to everyone or to all teachers.')
    if await notices.count_documents({'institute_id': iid, 'kind': 'manual', 'at': {'$gt': now() - timedelta(days=1).total_seconds()}}) >= MANUAL_PER_DAY:
        raise HTTPException(429, f'Up to {MANUAL_PER_DAY} notices a day. Please try tomorrow.')
    doc = {'id': uid(), 'institute_id': iid, 'kind': 'manual', 'audience': body.audience, 'batch_ids': ids if body.audience == 'batches' else [],
           'user_ids': [], 'title': S.text(body.title), 'body': body.body.strip(), 'at': now(), 'by': u['id'], 'status': 'active'}
    await notices.insert_one(dict(doc))
    await S.log(iid, u, 'notice posted', doc['title'])
    return {'id': doc['id'], 'message': 'Notice posted.'}


@router.post('/{rid}/remove')
async def remove_notice(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    find = {'id': rid, 'institute_id': iid, 'status': 'active'}
    if m['role'] not in S.MANAGE:
        find['by'] = u['id']
    done = await notices.update_one(find, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
    if not done.modified_count:
        raise HTTPException(404, 'This notice is not here.')
    return {'message': 'Notice removed.'}


async def indexes():
    n = SafeIndexes(notices)
    await n.create_index('id', unique=True)
    await n.create_index([('institute_id', 1), ('status', 1), ('at', -1)])
    await SafeIndexes(seen).create_index([('institute_id', 1), ('user_id', 1)], unique=True)
