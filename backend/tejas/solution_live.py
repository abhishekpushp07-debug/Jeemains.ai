"""Solution button during a JEE Main paper (Phase 6, pocket 2): the doors. Rules and clock in solution_rules.py.
Student: GET /api/attempts/{id}/solution (the paper's solution state), POST .../solution/open (locks that answer, stops the paper clock by
moving its end time; the same request key again gives the same result), POST .../solution/close (gives back the unused time),
GET .../solution/{qid} (one question's solution, only while it is open). Owner: GET /api/admin/solution and PUT .../switches.
Every answer carries the new end time (deadline) and server_now."""
import hashlib

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

from . import one_solution
from . import solution_rules as S
from .auth import current, owner
from .canonical import EPOCH_NOW, clocked_one
from .db import attempts, audit, now

router = APIRouter(prefix='/api', tags=['Solution during a paper'])
_STU = 'attempt_owner_active_deadline'
CONTRACTS = {
    'solution_live.state': ('attempt_owner', 'live', 'read_with_expiry_side_effect'),
    'solution_live.open_solution': (_STU, 'live', 'request_key_idempotent_version_CAS'),
    'solution_live.close_solution': (_STU, 'live', 'version_CAS_idempotent'),
    'solution_live.content_of': ('attempt_owner_open_solution_only', 'live', 'read'),
    'solution_live.owner_view': ('owner_only_solution_switches', 'normal', 'read'),
    'solution_live.owner_switches': ('owner_only_solution_switches', 'control', 'revision_checked_update_audited'),
}
HEAD = {k: 1 for k in ('id', 'user_id', 'set_id', 'title', 'exam', 'mode', 'test_kind', 'series_id', 'test_pass', 'competition_end', 'rules',
                       'status', 'deadline', 'ready_until', 'pack_id', 'live_solution', 'submitted_at', 'reason', 'bonus_unlocked_at')}
HEAD['_id'] = 0
UUID_RE = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'


class Open(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    question_id: str = Field(pattern=UUID_RE)
    request_key: str = Field(min_length=8, max_length=100)


class Close(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    question_id: str = Field(pattern=UUID_RE)


class Switches(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    switches: dict[str, str]
    expected_revision: int = Field(ge=0, le=10**9)


MODELS = {'solution_live.open_solution': Open, 'solution_live.close_solution': Close, 'solution_live.owner_switches': Switches}


async def load(id, u):
    """The attempt's header with database time; a paper whose time is up is submitted first (today's rule)."""
    a = await clocked_one(attempts, {'id': id, 'user_id': u['id']}, HEAD)
    if not a:
        raise HTTPException(404, 'Attempt not found.')
    if a['status'] == 'active' and a.get('deadline') and a['_database_now'] >= a['deadline']:
        from .attempts import finalize
        await finalize(id, 'time_limit', projection=HEAD)
        a = await clocked_one(attempts, {'id': id, 'user_id': u['id']}, HEAD)
    return a, a['_database_now']


async def questions_of(a):
    if a.get('pack_id'):
        from .packs import unpack
        return await unpack(a['pack_id'])
    doc = await attempts.find_one({'id': a['id']}, {'_id': 0, 'questions': 1})
    return (doc or {}).get('questions', [])


async def question_of(a, qid):
    if a.get('pack_id'):
        from .packs import question
        q = await question(a['pack_id'], qid)
    else:
        doc = await attempts.find_one({'id': a['id']}, {'_id': 0, 'questions': {'$elemMatch': {'id': qid}}})
        q = next(iter((doc or {}).get('questions', [])), None)
    if not q or (q.get('bonus') and not a.get('bonus_unlocked_at')):
        S.refuse('unknown_question', question_id=qid, deadline=a.get('deadline'), server_now=now())
    return q


def _guard(a, sol):
    g = {'id': a['id'], 'user_id': a['user_id'], 'status': 'active'}
    g.update({'live_solution.version': sol['version']} if sol.get('version') else {'live_solution': {'$exists': False}})
    return g


def _closed(sol, o, t, why):
    """The database change that writes down a closed sheet (closed by the student, by its own time, or by the switch)."""
    used, deadline = S.closing(o, t)
    q = o['qid']
    change = {'$set': {'live_solution.open': None, f'live_solution.used.{q}': round((sol.get('used') or {}).get(q, 0) + used, 3),
                       'live_solution.spent': round(sol.get('spent', 0) + used, 3)},
              '$inc': {'live_solution.version': 1},
              '$push': {'live_solution.events': {'qid': q, 'opened_at': o['opened_at'], 'closed_at': min(t, o.get('until') or t), 'seconds': round(used, 1),
                                                 'why': why}}}
    if deadline is not None:
        change['$set']['deadline'] = deadline
    return change, used


async def settle(a, t, offered):
    """Writes down a sheet whose time ran out (its end time already stands), or one the switch closed (its unused time comes back)."""
    sol = a.get('live_solution') or {}
    o = sol.get('open')
    if not o or a['status'] != 'active':
        return a
    ran_out = o.get('until') is not None and o['until'] <= t
    if not ran_out and offered:
        return a
    change, _ = _closed(sol, o, t, ('total' if o.get('ends_paper') else 'ten_minutes') if ran_out else 'switch_off')
    if ran_out:
        change['$set'].pop('deadline', None)   # the end time already counts the whole sheet
    await attempts.update_one(_guard(a, sol), change)
    return (await load(a['id'], {'id': a['user_id']}))[0]


def content(a, q, hide=False):
    """One question's solution as the result page gives it: the correct answer, the written or picture solution, the saved AI solution
    (left out when `hide`, the owner's "Sirf mera hal dikhao", and the question has its own)."""
    refs = q.get('s_refs') or []
    written = (q.get('solution') or '') if q.get('solution_kind') != 'answer_key_only' else ''
    return {'question_id': q['id'], 'type': q.get('type'), 'answer': q.get('answer'), 'source_option_labels': q.get('source_option_labels') or {},
            'solution': written, 'solution_kind': q.get('solution_kind') or ('written' if written else 'picture' if refs else 'ai'),
            'render_mode': q.get('render_mode'), 'solution_asset_count': len(refs),
            'pictures': [f"/api/attempts/{a['id']}/questions/{q['id']}/asset/solution/{i}" for i in range(len(refs))],
            'ai_solution': None if hide and one_solution.own(q) else q.get('ai_solution') or None}


async def state_of(a, u, t):
    offered, why, _ = await S.offer(a, u['id'])
    a = await settle(a, t, offered)
    return a, S.block(a, await questions_of(a) if offered else [], offered, why, t)


async def attach(a, u):
    """The "solution" block GET /attempts/{id} carries (A1), and the end time after a sheet closed on this read."""
    t = a.get('_database_now') or now()
    offered, why, _ = await S.offer(a, u['id'])
    b = await settle(a, t, offered) if (a.get('live_solution') or {}).get('open') else a
    return S.block(b, a.get('questions', []) if offered else [], offered, why, t), b.get('deadline', a.get('deadline'))


@router.get('/attempts/{id}/solution')
async def state(id: str, u=Depends(current)):
    """The paper's solution state (A3.4): the same block GET /attempts/{id} carries, with the end time."""
    a, t = await load(id, u)
    a, b = await state_of(a, u, t)
    return {'solution': b, 'status': a['status'], 'deadline': a.get('deadline'), 'server_now': t}


@router.post('/attempts/{id}/solution/open')
async def open_solution(id: str, body: Open, u=Depends(current)):
    """Opens one question's solution: locks its saved answer, stops the paper clock (by moving the end time), counts its 10 minutes."""
    a, t = await load(id, u)
    qid, sol = body.question_id, a.get('live_solution') or {}
    rk = hashlib.sha256(body.request_key.encode()).hexdigest()[:32]
    seen = (sol.get('receipts') or {}).get(rk)
    if seen and seen != qid:
        raise HTTPException(409, {'code': 'request_key_reused', 'message': 'Yeh request key kisi aur sawaal ke liye use ho chuki hai.', 'deadline': a.get('deadline'), 'server_now': t})
    if a['status'] != 'active':
        S.refuse('submitted', deadline=a.get('deadline'), server_now=t)
    if a.get('ready_until', 0) > t:
        S.refuse('not_ready', deadline=a.get('deadline'), server_now=t)
    offered, why, kind = await S.offer(a, u['id'])
    if not offered:
        S.refuse('switch_off' if why == 'switch_off' else 'not_in_paper', reason=why, deadline=a.get('deadline'), server_now=t)
    a = await settle(a, t, True)
    sol = a.get('live_solution') or {}
    q = await question_of(a, qid)
    o = S.active(sol, t)
    if o and o['qid'] == qid:   # already open (the same press again, or another tab): the same sheet
        a, b = await state_of(a, u, t)
        return {'solution': content(a, q, await one_solution.on()), 'state': b, 'deadline': a['deadline'], 'server_now': t, 'duplicate': True}
    if seen:   # the same request key after that sheet closed: nothing new opens
        a, b = await state_of(a, u, t)
        return {'solution': None, 'state': b, 'deadline': a['deadline'], 'server_now': t, 'duplicate': True}
    if o:
        S.refuse('solution_open', open_question_id=o['qid'], deadline=a['deadline'], server_now=t)
    if not S.has_solution(q):
        S.refuse('no_solution', question_id=qid, deadline=a['deadline'], server_now=t)
    plan = S.opening(a, qid, t)
    if isinstance(plan, str):
        S.refuse(plan, question_id=qid, deadline=a['deadline'], server_now=t)
    opened = {'qid': qid, 'opened_at': t, 'until': plan['until'], 'paper_left': plan['paper_left'], 'ends_paper': plan['ends_paper'], 'kind': kind}
    change = {'$set': {'live_solution.open': opened, 'live_solution.version': sol.get('version', 0) + 1, f'live_solution.receipts.{rk}': qid},
              '$addToSet': {'live_solution.locked': qid}}
    if plan['until'] is not None:
        change['$set']['deadline'] = plan['deadline']
        change['$push'] = {'live_solution.past_deadlines': {'$each': [a['deadline']], '$slice': -20}}   # an old phone may still count to it
    guard = {**_guard(a, sol), 'deadline': a['deadline'], '$expr': {'$or': [{'$eq': ['$deadline', 0]}, {'$gt': ['$deadline', EPOCH_NOW]}]}}
    done = await attempts.update_one(guard, change)
    if not done.modified_count:
        S.refuse('changed', deadline=a['deadline'], server_now=t)
    await S.log_open({**a, 'number': q.get('number')}, qid, kind, t)
    a, b = await state_of((await load(id, u))[0], u, t)
    return {'solution': content(a, q, await one_solution.on()), 'state': b, 'deadline': a['deadline'], 'server_now': t, 'duplicate': False}


@router.post('/attempts/{id}/solution/close')
async def close_solution(id: str, body: Close, u=Depends(current)):
    """Closes the open solution: the unused time comes back to the paper; that question's minutes so far are counted."""
    a, t = await load(id, u)
    sol = a.get('live_solution') or {}
    o = S.active(sol, t)
    closed, seconds = False, 0
    if a['status'] == 'active' and o and o['qid'] == body.question_id:
        change, seconds = _closed(sol, o, t, 'closed')
        closed = bool((await attempts.update_one(_guard(a, sol), change)).modified_count)
        a = (await load(id, u))[0]
    a, b = await state_of(a, u, t)
    return {'closed': closed, 'seconds': round(seconds, 1), 'state': b, 'status': a['status'], 'deadline': a.get('deadline'), 'server_now': t}


@router.get('/attempts/{id}/solution/{qid}')
async def content_of(id: str, qid: str, u=Depends(current)):
    """One question's solution, only while that question's sheet is open (or in an owner preview)."""
    a, t = await load(id, u)
    o = S.active(a.get('live_solution'), t)
    if a['status'] != 'active':
        S.refuse('submitted', deadline=a.get('deadline'), server_now=t)
    if a.get('mode') != 'preview' and not (o and o['qid'] == qid):
        S.refuse('closed', question_id=qid, deadline=a.get('deadline'), server_now=t)
    return {'solution': content(a, await question_of(a, qid), await one_solution.on()), 'deadline': a.get('deadline'), 'server_now': t}


@router.get('/admin/solution')
async def owner_view(u=Depends(owner)):
    """The owner's Solution page: each kind's switch with its sentence, today's and all opens, the most opened questions."""
    sw = await S.switches()
    today = S.today_start()
    by_kind = {r['_id']: r['n'] async for r in S.OPENS.aggregate([{'$group': {'_id': '$kind', 'n': {'$sum': 1}}}])}
    top = [{'question_id': r['_id']['q'], 'set_id': r['_id']['s'], 'title': r['title'], 'number': r.get('number'), 'opens': r['n']}
           async for r in S.OPENS.aggregate([{'$group': {'_id': {'q': '$question_id', 's': '$set_id'}, 'n': {'$sum': 1}, 'title': {'$first': '$title'},
                                                         'number': {'$first': '$number'}}}, {'$sort': {'n': -1}}, {'$limit': 10}])]
    return {'kinds': [{'key': k, 'label': v, 'state': sw['switches'][k], 'opens': by_kind.get(k, 0)} for k, v in S.KINDS.items()],
            'states': list(S.STATES), 'opens_today': await S.OPENS.count_documents({'at': {'$gte': today}}),
            'opens_total': await S.OPENS.estimated_document_count(), 'top': top, 'revision': sw['revision'], 'updated_at': sw['updated_at'],
            'rules': {'per_question_seconds': S.PER_QUESTION, 'total_hours': S.TOTAL_HOURS}}


@router.put('/admin/solution/switches')
async def owner_switches(body: Switches, u=Depends(owner)):
    """Sets the switches (only the kinds named change). Off closes any open solution at its next touch, with its unused time given back."""
    bad = {k: v for k, v in body.switches.items() if k not in S.KINDS or v not in S.STATES}
    if bad or not body.switches:
        raise HTTPException(422, 'Har switch off, test ya all hona chahiye, aur sirf jaane-pehchaane papers ke liye.')
    try:   # only the named kinds are written, so a stale cache in another worker can never write old values back
        done = await S.SETTINGS.update_one({'_id': 'jee-main', 'revision': body.expected_revision} if body.expected_revision else
                                           {'_id': 'jee-main', '$or': [{'revision': 0}, {'revision': {'$exists': False}}]},
                                           {'$set': {**{f'switches.{k}': v for k, v in body.switches.items()}, 'updated_at': now(), 'updated_by': u['id']},
                                            '$inc': {'revision': 1}},
                                           upsert=not body.expected_revision)
    except DuplicateKeyError:
        done = None
    if not done or not (done.modified_count or done.upserted_id):
        raise HTTPException(409, 'Yeh page purana ho gaya. Reload karke dobara kijiye.')
    S.forget()
    await audit(u['id'], 'Solution switches', 'solution:jee-main', ', '.join(f'{k}={v}' for k, v in body.switches.items())[:300])
    return await owner_view(u)
