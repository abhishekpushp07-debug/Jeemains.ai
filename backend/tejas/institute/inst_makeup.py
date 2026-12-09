"""Run Your Institute, Phase 2 pocket 2b: makeup tests (Super Admin switch "omr"). The teacher who gave a DPP or timed test (or a manager)
gives chosen students who have not started it their own window: a later start (timed test, same duration) or a later due time (DPP).
They take the same paper; their scores join the same results and ranks. Only students who have not started can get one; a makeup
can be cancelled while it is still unused. The Work engine reads it through inst_work.for_student; nothing else changes."""
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from ..canonical import database_now
from ..db import attempts
from ..request_contracts import Payload
from . import inst_people as PE
from . import inst_store as S
from . import inst_work as W

router = APIRouter(prefix='/api/institutes/{iid}/releases/{rid}/makeup', tags=['Run Your Institute'])
ID = r'^[0-9a-f-]{36}$'
CONTRACTS = {
    'inst_makeup.give_makeup': ('institute_giver_or_manager', 'control', 'per_student_set_unstarted_only'),
    'inst_makeup.cancel_makeup': ('institute_giver_or_manager', 'control', 'unset_unstarted_only'),
}
Uid = Annotated[str, Field(pattern=ID)]


class Makeup(Payload):
    student_ids: list[Uid] = Field(min_length=1, max_length=500)
    start_at: Optional[int] = Field(default=None, ge=0)
    start_window: int = Field(default=15, ge=1, le=720)
    due_at: Optional[int] = Field(default=None, ge=0)


class Cancel(Payload):
    student_ids: list[Uid] = Field(min_length=1, max_length=500)


MODELS = {'inst_makeup.give_makeup': Makeup, 'inst_makeup.cancel_makeup': Cancel}
AHEAD = 180 * 86400   # a makeup is within the next 6 months
LIMITS = {'inst_makeup.give_makeup': 32 * 1024, 'inst_makeup.cancel_makeup': 32 * 1024}


async def _release(iid, rid, u):
    await S.need_part('omr')
    _, m = await S.need(iid, u, S.STAFF)
    r = await W.releases.find_one({'id': rid, 'institute_id': iid, 'status': 'active', 'kind': {'$in': list(W.PAPER_KINDS)}}, {'_id': 0, 'questions': 0})
    if not r or not W._may_see(r, u, m, await W._taught(iid, u)):
        raise HTTPException(404, 'This DPP or test is not in your institute.')
    if m['role'] not in S.MANAGE and r['by'] != u['id']:
        raise HTTPException(403, 'Only the teacher who gave it (or a manager) gives a makeup.')
    return r


async def _unstarted(iid, r, ids):
    ids = list(dict.fromkeys(ids))
    inside = set(await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': {'$in': r['batch_ids']}, 'status': 'active', 'user_id': {'$in': ids}}))
    if inside != set(ids):
        raise HTTPException(404, 'One of these students is not in the batches it was given to.')
    if await attempts.find_one({'institute_release_id': r['id'], 'user_id': {'$in': ids}}, {'_id': 1}):
        raise HTTPException(409, 'One of these students has already started it, so it stays as it is.')
    return ids


@router.post('')
async def give_makeup(body: Makeup, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    r = await _release(iid, rid, u)
    ids = await _unstarted(iid, r, body.student_ids)
    t = await database_now()
    if (body.start_at if r['kind'] == 'test' else body.due_at or 0) > t + AHEAD:
        raise HTTPException(422, 'Keep a makeup within the next 6 months.')
    if r['kind'] == 'test':
        if body.start_at is None or body.start_at < max(t - 300, r['last_start_at']):
            raise HTTPException(422, f"Give a start time after the batch's start closed ({W.at_text(r['last_start_at'])} IST) and from now on.")
        last = body.start_at + body.start_window * 60
        win = {'start_at': body.start_at, 'last_start_at': last, 'end_at': last + r['minutes'] * 60}
        what = f"starts {W.at_text(body.start_at)} IST, {r['minutes']} minutes"
    else:
        if body.due_at is None or body.due_at < max(t + 600, r['due_at'] + 60):
            raise HTTPException(422, 'Give a due time later than the batch\'s and at least 10 minutes from now.')
        win = {'due_at': body.due_at}
        what = f"due {W.at_text(body.due_at)} IST"
    win.update(given_at=t, by=u['id'])
    await W.releases.update_one({'id': rid}, {'$set': {f'makeup.{i}': win for i in ids}})
    await S.log(iid, u, 'makeup given', f"{r['title']}: {len(ids)} students, {what}")
    late = W.opens(r) < win.get('end_at', win.get('due_at'))
    return {'message': f"Makeup given to {len(ids)} student{'s' if len(ids) != 1 else ''}: {what}."
            + (' Answers open to the batch before the makeup ends, so tell the batch not to share them.' if late else '')}


@router.post('/cancel')
async def cancel_makeup(body: Cancel, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    r = await _release(iid, rid, u)
    ids = [i for i in await _unstarted(iid, r, body.student_ids) if i in (r.get('makeup') or {})]
    if not ids:
        raise HTTPException(422, 'None of these students has a makeup.')
    await W.releases.update_one({'id': rid}, {'$unset': {f'makeup.{i}': '' for i in ids}})
    await S.log(iid, u, 'makeup cancelled', f"{r['title']}: {len(ids)} students")
    return {'message': f"Makeup cancelled for {len(ids)} student{'s' if len(ids) != 1 else ''}."}
