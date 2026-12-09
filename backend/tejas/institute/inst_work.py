"""Run Your Institute, pocket 8a: giving work to batches, the four ways. Notes (a Drive file to download), Worksheet (a Drive PDF to print,
which students mark done), DPP (an auto-graded paper with a due date, untimed unless the teacher sets a time) and Timed test (start time,
a start window, duration, the server's clock). A DPP or test is played by JeeLive's own player: attempts.py opens it through
start_parts/paper_page/preflight below, with its frozen copy of the paper's questions. Its attempts carry institute_id, so My Tests,
history, Dream College, Misfire, ranks and the in-paper Solution button all leave them out; a student takes each once.
Answers and solutions open at the time the teacher picked (sealed until then; the score shows at once), then ranks open: batch rank
and institute rank, inside this institute only. Staff see every student of the batches, question by question, and export it."""
import asyncio
import io
import re
from collections import OrderedDict
from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import Field

from ..canonical import database_now
from ..content import valid_rules
from ..db import SafeIndexes, attempts, db, now, uid
from ..papers import Paper, unique_refs
from ..request_contracts import Payload
from . import inst_drive as D
from . import inst_papers as PA
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}', tags=['Run Your Institute'])
releases = db.tejas_inst_releases
marks = db.tejas_inst_worksheet_done
ledgers = db.tejas_ledgers
ID = r'^[0-9a-f-]{36}$'
EXAM = 'Institute test'
FAR = 4102444800  # 1 Jan 2100: "when the teacher releases them"
IST = timezone(timedelta(hours=5, minutes=30))
LABEL = {'notes': 'Notes', 'worksheet': 'Worksheet', 'dpp': 'DPP', 'test': 'Timed test'}
SOLUTIONS = {'dpp': ('after_submit', 'after_due', 'by_hand'), 'test': ('after_close', 'at_time', 'by_hand')}
PAPER_KINDS = ('dpp', 'test')
NOT_SHARED = 'This is not given to your batch.'
_STAFF = 'institute_staff_teacher_own_batches'
_MEMBER = 'institute_student_own_batches'
CONTRACTS = {
    'inst_work.give': (_STAFF, 'control', 'frozen_copy_once'),
    'inst_work.given': (_STAFF, 'normal', 'read'),
    'inst_work.given_one': (_STAFF, 'normal', 'read'),
    'inst_work.export': (_STAFF, 'normal', 'read'),
    'inst_work.solutions_now': (_STAFF, 'control', 'idempotent_release'),
    'inst_work.take_back': (_STAFF, 'control', 'soft_withdraw_before_attempts'),
    'inst_work.my_work': (_MEMBER, 'normal', 'read_closes_expired'),
    'inst_work.my_one': (_MEMBER, 'normal', 'read'),
    'inst_work.mark_done': (_MEMBER, 'control', 'idempotent_set'),
}
Bid = Annotated[str, Field(pattern=ID)]


class Give(Payload):
    kind: Literal['notes', 'worksheet', 'dpp', 'test']
    title: str = Field(min_length=2, max_length=120)
    note: str = Field(default='', max_length=500)
    batch_ids: list[Bid] = Field(min_length=1, max_length=20)
    file_id: Optional[str] = Field(default=None, pattern=ID)
    paper_id: Optional[str] = Field(default=None, pattern=ID)
    due_at: Optional[int] = Field(default=None, ge=0)
    start_at: Optional[int] = Field(default=None, ge=0)
    start_window: int = Field(default=15, ge=1, le=720)
    minutes: int = Field(default=0, ge=0, le=600)
    correct: float = Field(default=4, gt=0, le=100)
    wrong: float = Field(default=-1, ge=-100, le=0)
    solutions: Optional[Literal['after_submit', 'after_due', 'by_hand', 'after_close', 'at_time']] = None
    release_at: Optional[int] = Field(default=None, ge=0)


class Done(Payload):
    done: bool


MODELS = {'inst_work.give': Give, 'inst_work.mark_done': Done}
LIMITS = {'inst_work.give': 8 * 1024}


def at_text(t):
    d = datetime.fromtimestamp(t, IST)
    return f"{d.day} {d:%b}, {d.hour % 12 or 12}:{d:%M} {'am' if d.hour < 12 else 'pm'}"


def for_student(r, user_id):
    """The release as one student sees it: a makeup window (or later due time) given to him alone replaces the batch's."""
    mk = (r.get('makeup') or {}).get(user_id)
    return {**r, **{k: mk[k] for k in ('start_at', 'last_start_at', 'end_at', 'due_at') if k in mk}} if mk else r


def opens(r):
    """When answers, solutions and ranks open for this release (0: as soon as each student submits)."""
    if r.get('released_at'):
        return r['released_at']
    return {'after_submit': 0, 'after_due': r.get('due_at'), 'after_close': r.get('end_at'), 'at_time': r.get('release_at'), 'by_hand': FAR}.get(r.get('solutions'), 0) or 0


def _public(r, names=None):
    out = {k: r.get(k) for k in ('id', 'kind', 'title', 'note', 'batch_ids', 'created_at', 'due_at', 'start_at', 'last_start_at', 'end_at', 'minutes',
                                 'count', 'maximum', 'solutions', 'release_at', 'released_at', 'status', 'paper_id', 'paper_title')}
    out['file'] = r.get('file')
    out['opens_at'] = opens(r) if r['kind'] in PAPER_KINDS else None
    out['rules'] = {k: r['rules'][k] for k in ('correct', 'wrong')} if r.get('rules') else None
    if names is not None:
        out['batches'] = [names.get(b, 'Batch') for b in r['batch_ids']]
    return out


async def _batch_names(iid):
    return {b['id']: b['name'] async for b in T.batches.find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})}


async def _taught(iid, u):
    return set(await T.assignments.distinct('batch_id', {'institute_id': iid, 'teacher_ids': u['id']}))


def _may_see(r, u, m, taught):
    return m['role'] in S.MANAGE or r['by'] == u['id'] or bool(set(r['batch_ids']) & taught)


# ------------------------------------------------------------------ giving work (staff)

@router.post('/releases')
async def give(body: Give, iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    t = await database_now()
    ids = list(dict.fromkeys(body.batch_ids))
    if await T.batches.count_documents({'institute_id': iid, 'id': {'$in': ids}, 'status': 'active'}) != len(ids):
        raise HTTPException(404, 'One of these batches is not in your institute.')
    if m['role'] == 'teacher' and set(ids) - await _taught(iid, u):
        raise HTTPException(403, 'A teacher gives work only to the batches he teaches.')
    doc = {'id': uid(), 'institute_id': iid, 'kind': body.kind, 'title': S.text(body.title), 'note': S.text(body.note), 'batch_ids': ids,
           'status': 'active', 'by': u['id'], 'created_at': t, 'revision': 1}
    if body.kind in ('notes', 'worksheet'):
        f = await D.items.find_one({'id': body.file_id or '', 'institute_id': iid, 'kind': 'file', 'status': 'active', 'state': 'ready'}, {'_id': 0})
        if not f:
            raise HTTPException(404, 'Choose a file from your Drive.')
        if body.kind == 'worksheet' and f['ext'] != 'pdf':
            raise HTTPException(422, 'A worksheet is a PDF that students print.')
        doc['file'] = {'id': f['id'], 'name': f['name'], 'ext': f['ext'], 'size': f['size']}
        await D.items.update_one({'id': f['id']}, {'$addToSet': {'batch_ids': {'$each': ids}}})
    else:
        p = await PA.papers.find_one({'id': body.paper_id or '', 'institute_id': iid, 'status': 'active'}, {'_id': 0})
        if not p:
            raise HTTPException(404, 'Choose a paper of your institute.')
        why = PA.problems(p)
        if why:
            raise HTTPException(409, 'This paper is not ready: ' + why[0])
        sol = body.solutions or SOLUTIONS[body.kind][0]
        if sol not in SOLUTIONS[body.kind]:
            raise HTTPException(422, 'Choose when solutions show.')
        if body.kind == 'dpp':
            if not body.due_at or body.due_at < t + 600:
                raise HTTPException(422, 'Give a due time at least 10 minutes from now.')
            doc.update(due_at=body.due_at)
        else:
            if not body.minutes:
                raise HTTPException(422, 'Give the test its duration in minutes.')
            if body.start_at is None or body.start_at < t - 300:
                raise HTTPException(422, 'Give a start time from now on.')
            last = body.start_at + body.start_window * 60
            doc.update(start_at=body.start_at, last_start_at=last, end_at=last + body.minutes * 60)
            if sol == 'at_time' and (not body.release_at or body.release_at < doc['end_at']):
                raise HTTPException(422, f"Show solutions after the test closes ({at_text(doc['end_at'])} IST) or later.")
        questions = [{k: v for k, v in q.items() if k not in ('input', 'flag', 'pdf', 'pdf_labels')} for q in p['questions']]
        doc.update(paper_id=p['id'], paper_title=p['title'], questions=questions, count=len(questions), minutes=body.minutes,
                   maximum=len(questions) * body.correct, solutions=sol, release_at=body.release_at if sol == 'at_time' else None,
                   rules=valid_rules({'minutes': body.minutes, 'correct': body.correct, 'wrong': body.wrong, 'skipped': 0}))
        await PA.papers.update_one({'id': p['id']}, {'$inc': {'released': 1}})
    await releases.insert_one(dict(doc))
    await S.log(iid, u, 'work given', f"{LABEL[body.kind]}: {doc['title']}")
    names = await _batch_names(iid)
    return {'item': _public(doc, names), 'message': f"{LABEL[body.kind]} given to {', '.join(names.get(b, 'Batch') for b in ids)}."}


async def _counts(iid, rows):
    ids = [r['id'] for r in rows if r['kind'] in PAPER_KINDS]
    done = {x['_id']: x['n'] async for x in attempts.aggregate([{'$match': {'institute_release_id': {'$in': ids}, 'status': 'completed'}},
                                                                {'$group': {'_id': '$institute_release_id', 'n': {'$sum': 1}}}])} if ids else {}
    ticked = {x['_id']: x['n'] async for x in marks.aggregate([{'$match': {'release_id': {'$in': [r['id'] for r in rows if r['kind'] == 'worksheet']}, 'done': True}},
                                                               {'$group': {'_id': '$release_id', 'n': {'$sum': 1}}}])}
    out = {}
    for r in rows:
        out[r['id']] = {'students': await PE.enrol.count_documents({'institute_id': iid, 'batch_id': {'$in': r['batch_ids']}, 'status': 'active'}),
                        'done': done.get(r['id'], 0) if r['kind'] in PAPER_KINDS else ticked.get(r['id'], 0)}
    return out


@router.get('/releases')
async def given(iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    taught = await _taught(iid, u)
    rows = [r for r in await releases.find({'institute_id': iid, 'status': 'active'}, {'_id': 0, 'questions': 0}).sort('created_at', -1).to_list(300)
            if _may_see(r, u, m, taught)]
    names, counts = await _batch_names(iid), await _counts(iid, rows)
    return {'items': [{**_public(r, names), **counts[r['id']], 'mine': r['by'] == u['id']} for r in rows], 'server_now': await database_now()}


async def _given(iid, rid, u, m):
    r = await releases.find_one({'id': rid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not r or not _may_see(r, u, m, await _taught(iid, u)):
        raise HTTPException(404, 'This work is not in your institute.')
    return r


def ranks_of(rows):
    """{attempt id: (institute rank, batch rank)} from graded attempts; equal scores share a rank."""
    out, by_batch = {}, {}
    for a in rows:
        by_batch.setdefault(a.get('institute_batch_id'), []).append(a['summary']['score'])
    scores = [a['summary']['score'] for a in rows]
    for a in rows:
        s = a['summary']['score']
        out[a['id']] = (1 + sum(x > s for x in scores), 1 + sum(x > s for x in by_batch[a.get('institute_batch_id')]))
    return out


async def _attempts_of(r, fields=None):
    return await attempts.find({'institute_release_id': r['id'], 'mode': {'$ne': 'preview'}},
                               {'_id': 0, 'id': 1, 'user_id': 1, 'status': 1, 'summary': 1, 'grading_status': 1, 'submitted_at': 1, 'started_at': 1,
                                'institute_batch_id': 1, 'deadline': 1, **(fields or {})}).to_list(5000)


def _graded(a):
    return a['status'] == 'completed' and a.get('grading_status') == 'ready' and a.get('summary')


async def _table(iid, r):
    """Every student of the release's batches (and anyone who took it and has since moved), with status, score and ranks."""
    names_b = await _batch_names(iid)
    roster = {e['user_id']: e['batch_id'] async for e in PE.enrol.find({'institute_id': iid, 'batch_id': {'$in': r['batch_ids']}, 'status': 'active'},
                                                                       {'_id': 0, 'user_id': 1, 'batch_id': 1})}
    rows, ticks = [], {}
    if r['kind'] in PAPER_KINDS:
        rows = await _attempts_of(r)
    elif r['kind'] == 'worksheet':
        ticks = {x['user_id']: x['at'] async for x in marks.find({'release_id': r['id'], 'done': True}, {'_id': 0, 'user_id': 1, 'at': 1})}
    mine = {a['user_id']: a for a in rows}
    graded = [a for a in rows if _graded(a)]
    rank = ranks_of(graded)
    people = await S.names(set(roster) | set(mine), iid)
    out = []
    for user_id in set(roster) | set(mine):
        a, bid = mine.get(user_id), (mine.get(user_id) or {}).get('institute_batch_id') or roster.get(user_id)
        row = {'id': user_id, 'name': people.get(user_id, 'Student'), 'batch': names_b.get(bid, ''), 'in_batch': user_id in roster}
        if r['kind'] in PAPER_KINDS:
            mine_r = for_student(r, user_id)
            if mine_r is not r:
                row['makeup'] = {k: mine_r.get(k) for k in ('start_at', 'end_at', 'due_at')}
            row['status'] = 'not_started' if not a else 'in_progress' if a['status'] == 'active' else 'submitted' if _graded(a) else 'grading'
            if a and a['status'] == 'completed':
                row['submitted_at'] = a.get('submitted_at')
                row['late'] = r['kind'] == 'dpp' and (a.get('submitted_at') or 0) > mine_r['due_at']
            if a and _graded(a):
                s = a['summary']
                row.update(score=s['score'], maximum=s['maximum'], correct=s.get('correct'), incorrect=s.get('incorrect'), skipped=s.get('skipped'),
                           rank=rank[a['id']][0], batch_rank=rank[a['id']][1])
        elif r['kind'] == 'worksheet':
            row['status'] = 'done' if user_id in ticks else 'not_done'
        out.append(row)
    out.sort(key=lambda x: (x.get('rank') or 10 ** 6, x['status'], x['name'].lower()))
    return out, graded


async def _questions(r, graded):
    counts = {q['id']: {'correct': 0, 'incorrect': 0, 'skipped': 0} for q in r['questions']}
    async for led in ledgers.find({'id': {'$in': [a['id'] for a in graded]}}, {'_id': 0, 'rows.id': 1, 'rows.outcome': 1}):
        for row in led['rows']:
            c = counts.get(row['id'])
            if c is not None and row['outcome'] in c:
                c[row['outcome']] += 1
    n = len(graded)
    return [{'number': q['number'], 'subject': q.get('subject', ''), 'answer': q['answer'], 'type': q['type'], **counts[q['id']],
             **({k + '_pct': round(counts[q['id']][k] * 100 / n) for k in ('correct', 'incorrect', 'skipped')} if n else {})} for q in r['questions']]


@router.get('/releases/{rid}')
async def given_one(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    r = await _given(iid, rid, u, m)
    rows, graded = await _table(iid, r)
    out = {'item': _public(r, await _batch_names(iid)), 'students': rows, 'server_now': await database_now(),
           'can_change': m['role'] in S.MANAGE or r['by'] == u['id']}
    if r['kind'] in PAPER_KINDS:
        out['questions'] = await _questions(r, graded)
        scores = [a['summary']['score'] for a in graded]
        out['stats'] = {'submitted': len(graded), 'average': round(sum(scores) / len(scores), 2) if scores else None, 'top': max(scores) if scores else None}
    return out


def _sheet(r, rows, questions):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = 'Results'
    head = ['Rank', 'Batch rank', 'Name', 'Batch', 'Status', 'Score', 'Out of', 'Correct', 'Wrong', 'Skipped', 'Submitted (IST)', 'Late'] \
        if r['kind'] in PAPER_KINDS else ['Name', 'Batch', 'Status']
    ws.append(head)
    for row in rows:
        if r['kind'] in PAPER_KINDS:
            ws.append([row.get('rank'), row.get('batch_rank'), row['name'], row['batch'], row['status'].replace('_', ' '), row.get('score'),
                       row.get('maximum'), row.get('correct'), row.get('incorrect'), row.get('skipped'),
                       at_text(row['submitted_at']) if row.get('submitted_at') else '', 'Yes' if row.get('late') else ''])
        else:
            ws.append([row['name'], row['batch'], row['status'].replace('_', ' ')])
    for c in ws[1]:
        c.font = Font(bold=True)
    if questions:
        qs = wb.create_sheet('Questions')
        qs.append(['Question', 'Subject', 'Answer', 'Correct', 'Wrong', 'Skipped', 'Correct %'])
        for q in questions:
            qs.append([q['number'], q['subject'], q['answer'], q['correct'], q['incorrect'], q['skipped'], q.get('correct_pct')])
        for c in qs[1]:
            c.font = Font(bold=True)
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


@router.get('/releases/{rid}/export')
async def export(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    r = await _given(iid, rid, u, m)
    rows, graded = await _table(iid, r)
    questions = await _questions(r, graded) if r['kind'] in PAPER_KINDS else []
    raw = await asyncio.to_thread(_sheet, r, rows, questions)
    safe = re.sub(r'[^A-Za-z0-9 ._()-]', '_', r['title'])[:80] or 'results'
    return Response(raw, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename="{safe} results.xlsx"', 'Cache-Control': 'private, no-store'})


@router.post('/releases/{rid}/solutions-now')
async def solutions_now(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    r = await _given(iid, rid, u, m)
    if m['role'] not in S.MANAGE and r['by'] != u['id']:
        raise HTTPException(403, 'Only the teacher who gave it (or a manager) shows its solutions.')
    if r['kind'] not in PAPER_KINDS:
        raise HTTPException(422, 'Notes and worksheets have no solutions to show.')
    t = await database_now()
    if r['kind'] == 'test' and t < r['end_at']:
        raise HTTPException(409, f"The test is still running. Solutions can show after it closes at {at_text(r['end_at'])} IST.")
    if opens(r) <= t:
        return {'message': 'Solutions are already open.'}
    await releases.update_one({'id': rid}, {'$set': {'released_at': t}})
    await attempts.update_many({'institute_release_id': rid, 'competition_end': {'$gt': t}}, {'$set': {'competition_end': t}})
    await S.log(iid, u, 'solutions shown', r['title'])
    return {'message': 'Solutions and ranks are open to the students now.'}


@router.post('/releases/{rid}/take-back')
async def take_back(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    r = await _given(iid, rid, u, m)
    if m['role'] not in S.MANAGE and r['by'] != u['id']:
        raise HTTPException(403, 'Only the teacher who gave it (or a manager) takes it back.')
    if r['kind'] in PAPER_KINDS and await attempts.find_one({'institute_release_id': rid}, {'_id': 1}):
        raise HTTPException(409, 'Students have started this, so it stays with their results.')
    await releases.update_one({'id': rid, 'status': 'active'}, {'$set': {'status': 'withdrawn', 'withdrawn_at': now(), 'withdrawn_by': u['id']}})
    await S.log(iid, u, 'work taken back', r['title'])
    return {'message': f'"{r["title"]}" taken back.' + (' The file stays shared in the Drive; change that in the Drive.' if r.get('file') else '')}


# ------------------------------------------------------------------ a student's work

async def _my_batches(iid, u):
    return await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': u['id'], 'status': 'active'})


def _state(r, a, t):
    if a and (a['status'] == 'completed' or (a.get('deadline') and t >= a['deadline'])):
        return 'done'
    if a:
        return 'in_progress'
    if r['kind'] == 'test':
        return 'upcoming' if t < r['start_at'] else 'open' if t <= r['last_start_at'] else 'missed'
    return 'open' if t <= r['due_at'] else 'missed'


def _mine(r, a, t, ticked=None):
    out = _public(r)
    if r['kind'] in PAPER_KINDS:
        out['state'] = _state(r, a, t)
        out['attempt_id'] = a['id'] if a else None
        out['answers_open'] = opens(r) <= t
        if a and _graded(a):
            out['score'] = {k: a['summary'].get(k) for k in ('score', 'maximum', 'correct', 'incorrect', 'skipped', 'percentage')}
        out['late'] = bool(r['kind'] == 'dpp' and a and a['status'] == 'completed' and (a.get('submitted_at') or 0) > r['due_at'])
    elif r['kind'] == 'worksheet':
        out['done'] = bool(ticked)
    return out


ORDER = {'in_progress': 0, 'open': 1, 'upcoming': 2, None: 3, 'done': 4, 'missed': 5}


@router.get('/work')
async def my_work(iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u)
    if m['role'] != 'student':
        return {'staff': True, 'items': []}
    mine = await _my_batches(iid, u)
    rows = await releases.find({'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': mine}}, {'_id': 0, 'questions': 0}).sort('created_at', -1).to_list(300)
    ids = [r['id'] for r in rows]
    tries = {a['institute_release_id']: a for a in await attempts.find(
        {'user_id': u['id'], 'institute_release_id': {'$in': ids}},
        {'_id': 0, 'id': 1, 'institute_release_id': 1, 'status': 1, 'summary': 1, 'grading_status': 1, 'submitted_at': 1, 'deadline': 1}).to_list(300)}
    ticks = set(await marks.distinct('release_id', {'user_id': u['id'], 'release_id': {'$in': ids}, 'done': True}))
    t = await database_now()
    items = [_mine(for_student(r, u['id']), tries.get(r['id']), t, r['id'] in ticks) for r in rows]
    items.sort(key=lambda x: (ORDER.get(x.get('state'), 3), -(x['created_at'] or 0)))
    return {'items': items, 'server_now': t}


@router.get('/work/{rid}')
async def my_one(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u)
    r = await releases.find_one({'id': rid, 'institute_id': iid, 'status': 'active', 'batch_ids': {'$in': await _my_batches(iid, u)}}, {'_id': 0, 'questions': 0})
    if not r or m['role'] != 'student':
        raise HTTPException(404, NOT_SHARED)
    t = await database_now()
    a = await attempts.find_one({'user_id': u['id'], 'institute_release_id': rid},
                                {'_id': 0, 'id': 1, 'status': 1, 'summary': 1, 'grading_status': 1, 'submitted_at': 1, 'deadline': 1, 'institute_batch_id': 1})
    ticked = r['kind'] == 'worksheet' and bool(await marks.find_one({'release_id': rid, 'user_id': u['id'], 'done': True}, {'_id': 1}))
    out = _mine(for_student(r, u['id']), a, t, ticked)
    if r['kind'] in PAPER_KINDS and a and _graded(a) and out['answers_open']:
        graded = [x for x in await _attempts_of(r) if _graded(x)]
        rk = ranks_of(graded).get(a['id'])
        if rk:
            out['ranks'] = {'institute': {'rank': rk[0], 'of': len(graded)},
                            'batch': {'rank': rk[1], 'of': sum(1 for x in graded if x.get('institute_batch_id') == a.get('institute_batch_id'))}}
    return out


@router.post('/work/{rid}/done')
async def mark_done(body: Done, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u)
    r = await releases.find_one({'id': rid, 'institute_id': iid, 'status': 'active', 'kind': 'worksheet', 'batch_ids': {'$in': await _my_batches(iid, u)}}, {'_id': 1})
    if not r or m['role'] != 'student':
        raise HTTPException(404, NOT_SHARED)
    await marks.update_one({'_id': f'{rid}:{u["id"]}'}, {'$set': {'release_id': rid, 'user_id': u['id'], 'institute_id': iid, 'done': body.done, 'at': now()}}, upsert=True)
    return {'done': body.done, 'message': 'Marked done.' if body.done else 'Marked not done.'}


# ------------------------------------------------------------------ what attempts.py asks (the player)

_entries = OrderedDict()


async def _release(id):
    if not isinstance(id, str) or not re.fullmatch(ID, id):
        return None
    return await releases.find_one({'id': id, 'kind': {'$in': list(PAPER_KINDS)}}, {'_id': 0, 'questions': 0})


async def _student(r, u):
    """(institute, batch id) when this account may take the release; 404 for everyone else (the paper's existence is never told)."""
    if not u or u.get('access_type') != 'unverified_phone' or not await S.open_for(u) or r['status'] != 'active':
        raise HTTPException(404, NOT_SHARED)
    inst = await S.institutes.find_one({'id': r['institute_id']}, {'_id': 0})
    if not inst or inst.get('status') == 'deleted':
        raise HTTPException(404, NOT_SHARED)
    if inst['status'] == 'suspended':
        raise HTTPException(423, S.PAUSED)
    m = await S.members.find_one({'institute_id': inst['id'], 'user_id': u['id'], 'status': 'active'}, {'_id': 0, 'role': 1})
    if m and m['role'] != 'student':
        raise HTTPException(403, 'Staff check a paper in its editor. Only students take it.')
    e = m and await PE.enrol.find_one({'institute_id': inst['id'], 'user_id': u['id'], 'status': 'active', 'batch_id': {'$in': r['batch_ids']}}, {'_id': 0, 'batch_id': 1})
    if not e:
        raise HTTPException(404, NOT_SHARED)
    return inst, e['batch_id']


def _guard(r, t):
    if r['kind'] == 'test':
        if t < r['start_at']:
            raise HTTPException(409, f"This test opens at {at_text(r['start_at'])} IST.")
        if t > r['last_start_at']:
            raise HTTPException(409, f"Starting closed at {at_text(r['last_start_at'])} IST, so that every student gets the full {r['minutes']} minutes.")
    elif t > r['due_at']:
        raise HTTPException(409, f"This DPP was due at {at_text(r['due_at'])} IST.")


async def _entry(r):
    key = (r['id'], r.get('revision', 1))
    hit = _entries.get(key)
    if hit is None:
        doc = await releases.find_one({'id': r['id']}, {'_id': 0, 'questions': 1})
        hit = Paper(doc['questions'], unique_refs(doc['questions']))
        _entries[key] = hit
        while len(_entries) > 64:
            _entries.popitem(last=False)
    _entries.move_to_end(key)
    return hit


def _header(r, inst, batch_id):
    stamp = {'test_kind': 'institute', 'institute_id': r['institute_id'], 'institute_release_id': r['id'], 'institute_batch_id': batch_id, 'institute_kind': r['kind']}
    o = opens(r)
    if r['kind'] == 'test':
        stamp['competition_end'] = max(r['end_at'], o)
    elif o:
        stamp['competition_end'] = o
    h = {'id': r['id'], 'title': r['title'], 'exam': EXAM, 'status': 'published', 'audience': 'all', 'rules': r['rules'], 'version': 1,
         'revision': r.get('revision', 1), 'test_kind': 'institute', 'year': '', 'rights_report': False, 'attribution': '',
         'source': f"{inst['name']} · {LABEL[r['kind']]}", 'created_at': r['created_at'], 'institute_attempt': stamp}
    if r['kind'] == 'test':
        h.update(competition=True, start_at=r['start_at'], last_start_at=r['last_start_at'], end_at=r['end_at'])
    return h


async def start_parts(id, u):
    """(header with _database_now, Paper) for POST /api/sets/{id}/start, or (None, None) when id is no institute paper."""
    r = await _release(id)
    if not r:
        return None, None
    inst, batch_id = await _student(r, u)
    r = for_student(r, u['id'])
    t = await database_now()
    if await attempts.find_one({'user_id': u['id'], 'institute_release_id': id, 'status': 'completed'}, {'_id': 1}):
        raise HTTPException(409, 'You have done this already. Open your result in your institute.')
    if not await attempts.find_one({'user_id': u['id'], 'institute_release_id': id, 'status': 'active'}, {'_id': 1}):
        _guard(r, t)
    return {**_header(r, inst, batch_id), '_database_now': t}, await _entry(r)


async def paper_page(id, u):
    """GET /api/my/sets/{id} for an institute paper, or None when id is no institute paper."""
    r = await _release(id)
    if not r:
        return None
    inst, batch_id = await _student(r, u)
    r = for_student(r, u['id'])
    blank = dict.fromkeys(('full_length', 'mock_number', 'series_id', 'series_date', 'series_window', 'pyq_year', 'chapter_book_id', 'chapter_number',
                           'chapter_subject', 'solution_kind', 'live_enabled', 'catalog_section_id', 'catalog_path'))
    h = _header(r, inst, batch_id)
    return {**blank, **{k: h[k] for k in ('id', 'title', 'exam', 'status', 'rules', 'version', 'test_kind', 'source', 'created_at')},
            'count': r['count'], 'approved_count': r['count'], 'maximum': r['maximum'], 'institute_id': r['institute_id'],
            'start_at': r.get('start_at'), 'end_at': r.get('end_at'), 'due_at': r.get('due_at')}


async def preflight(id, u, data):
    r = await _release(id)
    if not r:
        return None
    await _student(r, u)
    r = for_student(r, u['id'])
    t = await database_now()
    if not await attempts.find_one({'user_id': u['id'], 'institute_release_id': id, 'status': 'active'}, {'_id': 1}):
        _guard(r, t)
    return {'ok': True, 'message': 'Connection checked. No attempt or timer has started.', 'server_now': t}


async def indexes():
    i = SafeIndexes(releases)
    await i.create_index('id', unique=True)
    await i.create_index([('institute_id', 1), ('status', 1), ('batch_ids', 1), ('created_at', -1)])
    await SafeIndexes(marks).create_index([('release_id', 1), ('user_id', 1)])
    await SafeIndexes(attempts).create_index([('institute_release_id', 1), ('user_id', 1), ('status', 1)], name='institute_release_attempts',
                                             partialFilterExpression={'institute_release_id': {'$exists': True}})
