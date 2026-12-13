"""Phase 94: answer saves at scale. This is additive; the one-answer save (answers.save_answer) is unchanged.

POST /api/attempts/{id}/answers/batch is served only where the site's `batch_save` is on (NeetLive). Elsewhere it returns 404, and the client
keeps the one-answer save.
- One batch carries a device's changed answers (coalesced ≤ 2 s, or on question change / page hide / submit).
- The batch_id is the idempotency key: the same batch twice is applied once (its receipt lives in command_receipts, which no view shows).
- Each answer's `revision` is its per-question sequence. A batch answer is applied only when its revision is NEWER than the stored one,
  so an older batch arriving late never overwrites a newer answer.
- The write is one update, with no read of the attempt first. The attempt's fixed facts (owner, pack, question types) are cached per
  process after the first batch. Status, deadline, opening second, save-history limit and Solution locks are checked inside the update's
  own filter.
- Anything unusual (a bonus-rule paper, an open or locked Solution, an ended paper, the paper not open yet) gets the one-answer save's
  own words via a 409. The client then falls back to the one-answer save, so the existing rules and messages decide.
The stored answer is the same shape, field for field, as the one-answer save writes. Grading reads it unchanged.
"""
from collections import OrderedDict
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument
from .auth import current, owner
from .db import attempts
from .idempotency import fingerprint
from .runtime import MAX_ANSWER_COMMANDS
from .canonical import EPOCH_NOW, clocked_one
from tejas_core import normalize_answer
from .timeline_models import Batch
from .contracts import EnvelopeResponse

router = APIRouter(prefix='/api', tags=['Acknowledged answers'])
MAX_BATCH = 200
ENDED = 'The attempt has ended. Late drafts are not accepted or scored.'


class BatchAnswer(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    question_id: str = Field(min_length=36, max_length=36)
    value: str = Field(default='', max_length=30)
    marked: bool = False
    confidence: float | None = Field(default=None, ge=0, le=1, allow_inf_nan=False)
    revision: int = Field(ge=1, le=MAX_ANSWER_COMMANDS + 1)
    request_id: str = Field(min_length=8, max_length=100)


class AnswerBatch(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    batch_id: str = Field(min_length=8, max_length=100)
    answers: list[BatchAnswer] = Field(min_length=1, max_length=MAX_BATCH)
    timeline: Batch | None = None


class DeviceAnswer(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    value: str = Field(default='', max_length=30)
    marked: bool = False
    revision: int | None = None
    request_id: str | None = Field(default=None, max_length=100)


class DeviceLog(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    answers: dict[str, DeviceAnswer] = Field(max_length=400)


CONTRACTS = {'answer_batch.save_batch': ('attempt_owner_active_deadline', 'live', 'batch_id_receipt_newer_revision_wins'),
             'answer_batch.answer_audit': ('owner_read_only_answer_audit', 'normal', 'read')}
MODELS = {'answer_batch.save_batch': AnswerBatch, 'answer_batch.answer_audit': DeviceLog}

_rate = {}
BUSY = 'Saving is busy for a moment. Your answers are kept on this device and will be sent shortly.'


def rate_wait(uid, t):
    """J: at most SITE['batch_limit'] batch requests a minute per student, in each process (None: no budget). 0 = allowed, else seconds to wait."""
    from .exam_site import SITE
    limit = SITE.get('batch_limit')
    if not limit:
        return 0
    q = [x for x in _rate.get(uid, ()) if x > t - 60]
    if len(q) >= limit:
        _rate[uid] = q
        return max(1, int(q[0] + 60 - t) + 1)
    q.append(t); _rate[uid] = q
    if len(_rate) > 200000:
        for k in [k for k, v in _rate.items() if not v or v[-1] < t - 60]:
            _rate.pop(k, None)
    return 0


_meta = OrderedDict()
META_MAX = 50000
STATS = {'meta_reads': 0, 'fast': 0, 'duplicate': 0, 'fallback': 0}


async def fixed_facts(id, user_id):
    """The attempt's facts that never change after the start: owner, pack, bonus rule, and question types when there is no pack."""
    m = _meta.get(id)
    if m is not None:
        _meta.move_to_end(id)
        return m if m['user_id'] == user_id else None
    STATS['meta_reads'] += 1
    a = await attempts.find_one({'id': id}, {'_id': 0, 'user_id': 1, 'pack_id': 1, 'rules.bonus_rule': 1, 'response_schema': 1})
    if not a:
        return None
    schema = None
    if not a.get('pack_id'):
        schema = a.get('response_schema')
        if not schema:
            full = await attempts.find_one({'id': id}, {'_id': 0, 'questions.id': 1, 'questions.type': 1, 'questions.options': 1})
            schema = {q['id']: q for q in (full or {}).get('questions', [])}
        schema = {k: {'type': v.get('type'), 'options': v.get('options')} for k, v in schema.items()}
    m = {'user_id': a['user_id'], 'pack_id': a.get('pack_id'), 'bonus': bool((a.get('rules') or {}).get('bonus_rule')), 'schema': schema}
    _meta[id] = m
    while len(_meta) > META_MAX:
        _meta.popitem(last=False)
    return m if m['user_id'] == user_id else None


async def kinds(m):
    if m['schema'] is not None:
        return m['schema']
    from .packs import entry_for
    return (await entry_for(m['pack_id'])).by_id


def stage_for(i, qid, body):
    """The one-answer save's update, for one answer, applied only when its revision is newer than the stored one."""
    w = f'$_nlb{i}'
    return [
        {'$set': {f'_nlb{i}': {'$lt': [{'$ifNull': [f'$answers.{qid}.revision', 0]}, body['revision']]}}},
        {'$set': {'server_seq': {'$cond': [w, {'$add': [{'$ifNull': ['$server_seq', 0]}, 1]}, '$server_seq']},
                  'command_count': {'$cond': [w, {'$add': [{'$ifNull': ['$command_count', 0]}, 1]}, '$command_count']}}},
        {'$set': {f'answers.{qid}': {'$cond': [w, {'$mergeObjects': [{'$literal': body}, {'accepted_at': EPOCH_NOW, 'server_seq': '$server_seq'}]},
                                               f'$answers.{qid}']},
                  'visited': {'$cond': [w, {'$setUnion': [{'$ifNull': ['$visited', []]}, [qid]]}, '$visited']}}},
        {'$set': {f'first_answers.{qid}': {'$cond': [
            {'$and': [w, {'$ne': [f'$answers.{qid}.normalized_value', '']}]},
            {'$ifNull': [f'$first_answers.{qid}', f'$answers.{qid}']},
            {'$ifNull': [f'$first_answers.{qid}', '$$REMOVE']}]}}},
        {'$set': {'confidence_changed_questions': {'$cond': [w, {'$cond': [
            {'$and': [{'$ne': [{'$ifNull': [f'$first_answers.{qid}.confidence', None]}, None]},
                      {'$ne': [f'$first_answers.{qid}.normalized_value', f'$answers.{qid}.normalized_value']}]},
            {'$setUnion': [{'$ifNull': ['$confidence_changed_questions', []]}, [qid]]},
            {'$ifNull': ['$confidence_changed_questions', []]}]}, '$confidence_changed_questions']}}},
    ]


def reply(batch_id, qids, doc, applied, server_now, duplicate):
    return {'batch_id': batch_id, 'answers': {q: (doc.get('answers') or {}).get(q) for q in qids}, 'applied': applied,
            'server_now': server_now, 'deadline': doc.get('deadline'), 'duplicate': duplicate}


@router.post('/attempts/{id}/answers/batch')
async def save_batch(id: str, data: AnswerBatch, request: Request, u=Depends(current)):
    from .exam_site import SITE
    if not SITE.get('batch_save') or request.headers.get('x-nl-batch') != '1':   # opt-in: the site's switch AND the client's header
        raise HTTPException(404, 'Not found.')
    import time as _t
    wait = rate_wait(u['id'], _t.time())
    if wait:   # the device keeps every answer and sends them after Retry-After (with jitter)
        raise HTTPException(429, BUSY, headers={'Retry-After': str(wait)})
    m = await fixed_facts(id, u['id'])
    if not m:
        raise HTTPException(404, 'Attempt not found.')
    if m['bonus']:
        raise HTTPException(409, 'Save these answers one by one.')   # the bonus rules live in the one-answer save
    latest = {}
    for x in data.answers:   # one answer per question: the newest revision in the batch
        if x.question_id not in latest or x.revision > latest[x.question_id].revision:
            latest[x.question_id] = x
    types = await kinds(m)
    bodies = []
    for qid, x in latest.items():
        try:
            UUID(qid)
        except ValueError:
            raise HTTPException(404, 'Question not found.')
        q = types.get(qid)
        if not q:
            raise HTTPException(404, 'Question does not belong to this attempt.')
        try:
            value = normalize_answer(x.value, q['type'])
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        if value and q['type'] == 'mcq' and value not in q['options']:
            raise HTTPException(400, 'Choose an available option.')
        body = x.model_dump(exclude_none=True, exclude={'question_id'})
        bodies.append((qid, {**body, 'normalized_value': value}))
    qids = [q for q, _ in bodies]
    key = fingerprint({'batch_id': data.batch_id})
    payload = fingerprint(data.model_dump(exclude_none=True, exclude={'timeline'}))
    guard = {'id': id, 'user_id': u['id'], 'status': 'active', f'command_receipts.{key}': {'$exists': False},
             'live_solution.locked': {'$nin': qids},
             '$expr': {'$and': [
                 {'$or': [{'$eq': ['$deadline', 0]}, {'$gt': ['$deadline', EPOCH_NOW]}]},
                 {'$lte': [{'$ifNull': ['$ready_until', 0]}, EPOCH_NOW]},
                 {'$lte': [{'$add': [{'$ifNull': ['$command_count', 0]}, len(bodies)]}, MAX_ANSWER_COMMANDS]},
                 {'$or': [{'$eq': [{'$ifNull': ['$live_solution.open', None]}, None]}, {'$lte': ['$live_solution.open.until', EPOCH_NOW]}]}]}}
    stages = [s for i, (qid, body) in enumerate(bodies) for s in stage_for(i, qid, body)]
    stages.append({'$set': {f'command_receipts.{key}': {'payload_hash': {'$literal': payload}, 'at': EPOCH_NOW,
                                                        'applied': {'$filter': {'input': [{'$cond': [f'$_nlb{i}', qid, None]} for i, (qid, _) in enumerate(bodies)],
                                                                                'cond': {'$ne': ['$$this', None]}}}}}})
    stages.append({'$unset': [f'_nlb{i}' for i in range(len(bodies))]})
    projection = {'_id': 0, 'deadline': 1, f'command_receipts.{key}': 1, **{f'answers.{q}': 1 for q in qids}}
    if data.timeline:
        projection.update(status=1, started_at=1, ready_until=1, submitted_at=1, response_schema=1)
    doc = await attempts.find_one_and_update(guard, stages, projection=projection, return_document=ReturnDocument.AFTER)
    if not doc:
        return await not_applied(id, u, data, key, payload, qids)
    STATS['fast'] += 1
    receipt = doc['command_receipts'][key]
    out = reply(data.batch_id, qids, doc, receipt['applied'], receipt['at'], False)
    if not data.timeline:
        return out
    try:   # the answers are already saved; a time record that cannot be stored never fails the save
        from .timeline import accept
        cursor = await accept(id, u['id'], data.timeline, doc, receipt['at'])
    except Exception:  # noqa: BLE001
        cursor = None
    return EnvelopeResponse({**out, 'timeline_cursor': cursor})


async def not_applied(id, u, data, key, payload, qids):
    """The filter refused. Only now is the attempt read: a repeated batch gets its first answer back, and anything else gets the existing words."""
    a = await clocked_one(attempts, {'id': id, 'user_id': u['id']},
                          {'_id': 0, 'status': 1, 'deadline': 1, 'ready_until': 1, f'command_receipts.{key}': 1, **{f'answers.{q}': 1 for q in qids}})
    if not a:
        raise HTTPException(404, 'Attempt not found.')
    t = a['_database_now']
    receipt = (a.get('command_receipts') or {}).get(key)
    if receipt:
        if receipt.get('payload_hash') != payload:
            raise HTTPException(409, 'This save identifier was already used for different content or revision.')
        STATS['duplicate'] += 1
        return reply(data.batch_id, qids, a, receipt.get('applied', []), t, True)
    STATS['fallback'] += 1
    if a['status'] != 'active' or (a.get('deadline') and t >= a['deadline']):
        if a['status'] == 'active':
            from .attempts import finalize
            await finalize(id, 'time_limit')
        raise HTTPException(409, ENDED)
    if a.get('ready_until', 0) > t:
        raise HTTPException(409, 'Your paper opens in a few seconds. Answers are saved once it opens.', headers={'Retry-After': '2'})
    raise HTTPException(409, 'Save these answers one by one.')   # an open / locked Solution or the save-history limit: the one-answer save says which


@router.post('/owner/answer-audit/{attempt_id}')
async def answer_audit(attempt_id: str, data: DeviceLog, u=Depends(owner)):
    """W (owner only, read only): a device's answer log beside the server copy. Lists every question where they differ."""
    a = await attempts.find_one({'id': attempt_id}, {'_id': 0, 'id': 1, 'status': 1, 'answers': 1, 'set_id': 1, 'title': 1})
    if not a:
        raise HTTPException(404, 'Attempt not found.')
    server = a.get('answers') or {}
    rows = []
    for qid in sorted(set(server) | set(data.answers)):
        d, s = data.answers.get(qid), server.get(qid)
        dv, sv = ((d.value if d else '') or '').strip().upper(), ((s or {}).get('normalized_value') or (s or {}).get('value') or '').strip().upper()
        dm, sm = bool(d and d.marked), bool((s or {}).get('marked'))
        if dv != sv or dm != sm:
            rows.append({'question_id': qid, 'device': {'value': dv, 'marked': dm, 'revision': d.revision if d else None},
                         'server': {'value': sv, 'marked': sm, 'revision': (s or {}).get('revision')},
                         'kind': 'missing_on_server' if d and not s else 'only_on_server' if s and not d else 'different'})
    return {'attempt_id': attempt_id, 'status': a.get('status'), 'title': a.get('title'), 'device_answers': len(data.answers),
            'server_answers': len(server), 'differences': len(rows), 'rows': rows}
