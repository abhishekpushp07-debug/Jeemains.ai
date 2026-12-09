"""Run Your Institute, second stage pocket 5: parent access (behind Super Admin's "Parent access" switch).
The owner or a manager makes a one-time code for a student (valid 7 days; a new code cancels the old one; at most 2 parents per child).
A parent signs in with his own normal JeeLive phone + PIN account and enters the code. He then reads only his own child: today's classes,
attendance, released results with the child's own rank, the notices the child gets. He never sees another student's name or marks,
and changes nothing. Staff or the parent can remove a link at once; the child sees who is linked. Every parent read re-checks the link,
the child's place in the institute and the switch, so a removal works on the next tap."""
import hashlib
import secrets
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import Field

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_notices as N
from . import inst_people as PE
from . import inst_store as S
from . import inst_today as TD
from . import inst_work as WK

router = APIRouter(prefix='/api/institutes/{iid}/parents', tags=['Run Your Institute'])
entry = APIRouter(prefix='/api/institutes/parents', tags=['Run Your Institute'])
codes = db.tejas_inst_parent_codes
links = db.tejas_inst_parents
tries = db.tejas_inst_parent_tries
DAYS, MAX_PARENTS, TRIES_HOUR = 7, 2, 10
CHILD_EXTRA = []  # later pockets: async (iid, sid) -> {key: value} merged into a parent's child page (e.g. fees)
ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
UID = r'^[0-9a-f-]{36}$'
NO_CHILD = 'This child is not linked to your account.'
BAD_CODE = 'This parent code is wrong or has expired. Ask the institute for a new one.'
_MANAGE, _PARENT = 'institute_students_desk_parent_links', 'parent_own_child_read_only'
CONTRACTS = {
    'inst_parents.student_parents': (_MANAGE, 'normal', 'read'),
    'inst_parents.new_code': (_MANAGE, 'control', 'replace_single_active_code'),
    'inst_parents.remove_link': ('institute_manager_or_linked_parent', 'control', 'soft_remove_audited'),
    'inst_parents.claim': ('signed_in_phone_account_with_code', 'control', 'single_use_code_rate_limited'),
    'inst_parents.my_children': (_PARENT, 'normal', 'read'),
    'inst_parents.child_view': (_PARENT, 'normal', 'read'),
    'inst_parents.my_parents': ('institute_student_own', 'normal', 'read'),
}


class Claim(Payload):
    code: str = Field(min_length=6, max_length=20)


MODELS = {'inst_parents.claim': Claim}
SID = Path(pattern=UID)  # a FastAPI Path object binds one name: only `sid`
LID = Path(pattern=UID)  # only `lid`


def _hash(code):
    return hashlib.sha256(('jeelive-parent:' + code).encode()).hexdigest()


def _clean(raw):
    return ''.join(ch for ch in raw.upper() if ch in ALPHABET)


async def _student(iid, sid):
    if not await S.members.find_one({'institute_id': iid, 'user_id': sid, 'role': 'student', 'status': 'active'}, {'_id': 1}):
        raise HTTPException(404, 'This student is not in your institute.')


async def _parents_of(iid, sid):
    rows = await links.find({'institute_id': iid, 'student_id': sid, 'status': 'active'}, {'_id': 0}).sort('at', 1).to_list(MAX_PARENTS + 2)
    who = await S.names({r['parent_id'] for r in rows})
    return [{'id': r['id'], 'name': who.get(r['parent_id'], 'Parent'), 'since': r['at']} for r in rows]


# ------------------------------------------------------------------ staff

@router.get('/students/{sid}')
async def student_parents(iid: str = S.IID, sid: str = SID, u=Depends(S.account)):
    await S.need_part('parents')
    await S.need(iid, u, S.OFFICE)
    await _student(iid, sid)
    code = await codes.find_one({'institute_id': iid, 'student_id': sid, 'status': 'active', 'expires_at': {'$gt': now()}}, {'_id': 0, 'expires_at': 1})
    parents = await _parents_of(iid, sid)
    return {'parents': parents, 'code_expires_at': code['expires_at'] if code else None, 'max': MAX_PARENTS, 'can_add': len(parents) < MAX_PARENTS}


@router.post('/students/{sid}/code')
async def new_code(iid: str = S.IID, sid: str = SID, u=Depends(S.account)):
    await S.need_part('parents')
    await S.need(iid, u, S.OFFICE)
    await _student(iid, sid)
    if await links.count_documents({'institute_id': iid, 'student_id': sid, 'status': 'active'}) >= MAX_PARENTS:
        raise HTTPException(409, f'This child already has {MAX_PARENTS} parents linked. Remove one first.')
    code = ''.join(secrets.choice(ALPHABET) for _ in range(8))
    t = now()
    await codes.update_many({'institute_id': iid, 'student_id': sid, 'status': 'active'}, {'$set': {'status': 'replaced', 'replaced_at': t}})
    await codes.insert_one({'id': uid(), 'institute_id': iid, 'student_id': sid, 'hash': _hash(code), 'status': 'active', 'at': t,
                            'expires_at': t + DAYS * 86400, 'by': u['id']})
    await S.log(iid, u, 'Parent code made', sid)
    return {'code': code, 'expires_at': t + DAYS * 86400,
            'message': f'Parent code made. It works once, for {DAYS} days. Any older code for this child stops working.'}


@router.post('/links/{lid}/remove')
async def remove_link(iid: str = S.IID, lid: str = LID, u=Depends(S.account)):
    await S.need_part('parents')
    link = await links.find_one({'id': lid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not link or link['parent_id'] != u['id']:
        await S.need(iid, u, S.OFFICE)
        if not link:
            raise HTTPException(404, 'This parent is no longer linked.')
    await links.update_one({'id': lid, 'status': 'active'}, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
    await S.log(iid, u, 'Parent link removed', link['student_id'])
    return {'message': 'Parent removed. They can no longer see this child.' if link['parent_id'] != u['id'] else 'You are no longer linked to this child.'}


# ------------------------------------------------------------------ the parent

@entry.post('/claim')
async def claim(body: Claim, u=Depends(S.account)):
    await S.need_part('parents')
    if await tries.count_documents({'user_id': u['id'], 'at': {'$gt': now() - 3600}}) >= TRIES_HOUR:
        raise HTTPException(429, 'Too many wrong codes. Try again in an hour.')
    code = _clean(body.code)
    t = now()
    found = await codes.find_one_and_update({'hash': _hash(code), 'status': 'active', 'expires_at': {'$gt': t}},
                                            {'$set': {'status': 'used', 'used_at': t, 'used_by': u['id']}}, projection={'_id': 0})
    if not found:
        await tries.insert_one({'user_id': u['id'], 'at': t})
        raise HTTPException(422, BAD_CODE)
    iid, sid = found['institute_id'], found['student_id']

    async def undo(msg, status=409):
        await codes.update_one({'id': found['id'], 'status': 'used'}, {'$set': {'status': 'active'}, '$unset': {'used_at': '', 'used_by': ''}})
        raise HTTPException(status, msg)
    inst = await S.institutes.find_one({'id': iid, 'status': 'active'}, {'_id': 0, 'id': 1, 'name': 1})
    child = await S.members.find_one({'institute_id': iid, 'user_id': sid, 'role': 'student', 'status': 'active'}, {'_id': 1})
    if not inst or not child:
        raise HTTPException(422, BAD_CODE)
    if sid == u['id']:
        await undo('This code is for a parent. Ask your parent to enter it on their own phone.', 422)
    if await links.find_one({'institute_id': iid, 'student_id': sid, 'parent_id': u['id'], 'status': 'active'}, {'_id': 1}):
        await undo('You are already linked to this child.')
    if await links.count_documents({'institute_id': iid, 'student_id': sid, 'status': 'active'}) >= MAX_PARENTS:
        await undo(f'This child already has {MAX_PARENTS} parents linked.')
    await links.insert_one({'id': uid(), 'institute_id': iid, 'student_id': sid, 'parent_id': u['id'], 'status': 'active', 'at': t, 'code_id': found['id']})
    name = (await S.names([sid], iid)).get(sid, 'your child')
    await S.log(iid, u, 'Parent linked', sid)
    return {'institute_id': iid, 'student_id': sid, 'message': f'Linked. You can now follow {name} at {inst["name"]}.'}


async def _my_links(u):
    rows = await links.find({'parent_id': u['id'], 'status': 'active'}, {'_id': 0}).sort('at', 1).to_list(50)
    out = []
    for r in rows:
        inst = await S.institutes.find_one({'id': r['institute_id'], 'status': {'$in': ['active', 'suspended']}}, {'_id': 0})
        if inst and await S.members.find_one({'institute_id': r['institute_id'], 'user_id': r['student_id'], 'role': 'student', 'status': 'active'}, {'_id': 1}):
            out.append((r, inst))
    return out


@entry.get('/children')
async def my_children(u=Depends(S.account)):
    await S.need_part('parents')
    rows = await _my_links(u)
    names = {}
    for r, inst in rows:
        names.update(await S.names([r['student_id']], inst['id']))
    return {'items': [{'link_id': r['id'], 'institute': {'id': inst['id'], 'name': inst['name'], 'city': inst.get('city', ''), 'logo': S.logo_url(inst),
                                                         'paused': inst['status'] == 'suspended'},
                       'child': {'id': r['student_id'], 'name': names.get(r['student_id'], 'Student')}, 'since': r['at']} for r, inst in rows]}


async def _results(iid, child):
    work = await WK.my_work(iid, child)
    done = [x for x in work['items'] if x.get('state') == 'done' and x.get('score')][:20]
    out = []
    for x in done:
        one = await WK.my_one(iid, x['id'], child) if x.get('answers_open') else {}
        out.append({'id': x['id'], 'kind': x['kind'], 'title': x['title'], 'at': x.get('due_at') or x.get('start_at') or x.get('created_at'),
                    'score': x['score'], 'late': x.get('late', False), 'rank': (one.get('ranks') or {}).get('institute')})
    pending = [{'id': x['id'], 'kind': x['kind'], 'title': x['title'], 'state': x['state'], 'due_at': x.get('due_at'), 'start_at': x.get('start_at')}
               for x in work['items'] if x.get('state') in ('open', 'upcoming', 'in_progress', 'missed')][:20]
    return out, pending


@router.get('/children/{sid}')
async def child_view(iid: str = S.IID, sid: str = SID, u=Depends(S.account)):
    await S.need_part('parents')
    link = await links.find_one({'institute_id': iid, 'student_id': sid, 'parent_id': u['id'], 'status': 'active'}, {'_id': 0})
    if not link:
        raise HTTPException(404, NO_CHILD)
    child = {'id': sid}
    try:
        inst, m = await S.need(iid, child, ('student',))
    except HTTPException as e:
        raise HTTPException(e.status_code if e.status_code == 423 else 404, S.PAUSED if e.status_code == 423 else NO_CHILD)
    day = TD.TT.ist_now().date().isoformat()
    mine = await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': sid, 'status': 'active'})
    classes = await TD._day_classes(iid, {'batch_id': {'$in': mine}}, day)
    since = (date.fromisoformat(day) - timedelta(days=30)).isoformat()
    month = await TD._summary({'institute_id': iid, 'user_id': sid, 'date': {'$gte': since}}, {'u': '$user_id'})
    results, pending = await _results(iid, child)
    rows = await N.notices.find(await N._mine(iid, child, m), {'_id': 0}).sort('at', -1).limit(10).to_list(10)
    who = await S.names({r['by'] for r in rows}, iid)
    name = (await S.names([sid], iid)).get(sid, 'Student')
    out = {'child': {'id': sid, 'name': name}, 'institute': {'id': iid, 'name': inst['name'], 'logo': S.logo_url(inst)}, 'link_id': link['id'],
           'today': {'date': day, 'classes': [{k: v for k, v in c.items() if k not in ('files', 'attendance_count', 'can_mark', 'marked')} for c in classes]},
           'attendance': {**await TD.my_attendance(iid, child), 'last_30_days': TD.pct(next(iter(month.values()), {}))},
           'results': results, 'pending': pending,
           'notices': [{'id': r['id'], 'title': r['title'], 'body': r['body'], 'at': r['at'], 'by': who.get(r['by'], 'Staff')} for r in rows]}
    for hook in CHILD_EXTRA:
        out.update(await hook(iid, sid))
    return out


# ------------------------------------------------------------------ the child

@router.get('/mine')
async def my_parents(iid: str = S.IID, u=Depends(S.account)):
    await S.need_part('parents')
    _, m = await S.need(iid, u)
    if m['role'] != 'student':
        return {'parents': []}
    return {'parents': [{'name': p['name'], 'since': p['since']} for p in await _parents_of(iid, u['id'])]}


async def indexes():
    c, l, t = SafeIndexes(codes), SafeIndexes(links), SafeIndexes(tries)
    await c.create_index('hash')
    await c.create_index([('institute_id', 1), ('student_id', 1), ('status', 1)])
    await l.create_index('id', unique=True)
    await l.create_index([('institute_id', 1), ('student_id', 1), ('status', 1)])
    await l.create_index([('parent_id', 1), ('status', 1)])
    await t.create_index([('user_id', 1), ('at', -1)])


async def _today_hook(iid, u, m):
    """A student's Today lists the parents who can follow him."""
    if m['role'] != 'student' or not (await S.settings())['parts']['parents']:
        return {}
    return {'parents': [p['name'] for p in await _parents_of(iid, u['id'])]}


TD.EXTRA.append(_today_hook)
