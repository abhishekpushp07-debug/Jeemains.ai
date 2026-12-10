"""Run Your Institute, Phase 3 (plan 10 Dec 2026, pocket 5): a chapter's watch list, behind the same Super Admin switch "video". For one
chapter of the lecture course, every student of its batches: how many of its lectures he has watched, whether he is done, part way or
has not started, and where he paused. Least watched first. A teacher sees only the batches he teaches, a manager the whole institute,
a student nobody's. "Remind" sends an in-app notice (Notices) to the students still behind, each at most once a chapter a day.
Reads inst_online's lectures and views; writes only its own reminder record and the notice."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_courses as C
from . import inst_notices as NO
from . import inst_online as OL
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT
from . import inst_work as W

router = APIRouter(prefix='/api/institutes/{iid}/online', tags=['Run Your Institute'])
reminds = db.tejas_inst_lecture_reminds
PAUSED_AT = 30     # seconds played before a lecture counts as "paused here"
STUDENTS_MAX = 3000
CONTRACTS = {
    'inst_watch.watch_list': (OL._STAFF, 'normal', 'read'),
    'inst_watch.remind': ('institute_staff_teacher_own_batches_only', 'control', 'once_a_chapter_a_day_per_student'),
}


class Remind(Payload):
    subject: str = Field(pattern=C.SUBJ)
    chapter: str = Field(default='', max_length=80)


MODELS = {'inst_watch.remind': Remind}


def _student(sid, bs, rows, seen, names, bn):
    due = [r for r in rows if bs & set(r['batch_ids'])]
    vs = [(r, seen.get((sid, r['id']))) for r in due]
    watched = sum(1 for _, v in vs if v and v.get('watched_at'))
    paused = max(((r, v) for r, v in vs if v and not v.get('watched_at') and (v.get('at') or 0) >= PAUSED_AT),
                 key=lambda x: x[1].get('last_at') or 0, default=None)
    return {'id': sid, 'name': names.get(sid, 'Student'), 'batches': sorted(bn.get(b, 'Batch') for b in bs), 'watched': watched, 'total': len(due),
            'state': 'done' if watched == len(due) else 'partial' if any(v for _, v in vs) else 'not_started',
            'paused': {'lecture_id': paused[0]['id'], 'title': paused[0]['title'], 'at': paused[1]['at'], 'length': paused[1].get('length')} if paused else None}


async def _list(iid, u, subject, chapter):
    """(member, subject, chapter name, students least watched first) for this staff member's own reach."""
    _, m = await OL._on(iid, u, S.STAFF)
    subs = await C._subjects(iid)
    known = {s['id'] for s in subs}
    subject = subject if subject in known else 'none'
    fields = {'_id': 0, 'id': 1, 'title': 1, 'chapter': 1, 'pos': 1, 'created_at': 1, 'batch_ids': 1, 'by': 1}
    rows = sorted((r for r in await C._rows(iid, u, m, known, subject, fields) if C.key(r.get('chapter')) == C.key(chapter)), key=C.order)
    if not rows:
        raise HTTPException(404, 'This chapter has no lectures for you.')
    batches = {b for r in rows for b in r['batch_ids']}
    if m['role'] == 'teacher':
        batches &= await W._taught(iid, u)
    mine = {}
    async for e in PE.enrol.find({'institute_id': iid, 'batch_id': {'$in': list(batches)}, 'status': 'active'}, {'_id': 0, 'batch_id': 1, 'user_id': 1}):
        mine.setdefault(e['user_id'], set()).add(e['batch_id'])
        if len(mine) > STUDENTS_MAX:
            raise HTTPException(413, f'More than {STUDENTS_MAX} students in these batches.')
    seen = {}
    if mine:
        async for v in OL.views.find({'lecture_id': {'$in': [r['id'] for r in rows]}, 'user_id': {'$in': list(mine)}},
                                     {'_id': 0, 'lecture_id': 1, 'user_id': 1, 'watched_at': 1, 'at': 1, 'length': 1, 'last_at': 1}):
            seen[(v['user_id'], v['lecture_id'])] = v
    names = await S.names(mine, iid)
    bn = {b['id']: b['name'] for b in await T.batches.find({'institute_id': iid, 'id': {'$in': list(batches)}}, {'_id': 0, 'id': 1, 'name': 1}).to_list(len(batches) or 1)}
    out = [_student(sid, bs, rows, seen, names, bn) for sid, bs in mine.items()]
    out.sort(key=lambda s: (s['watched'] / s['total'], s['watched'], s['name'].lower()))
    name = S.text(min(rows, key=lambda r: r['created_at']).get('chapter')) or C.OTHER
    return m, subject, name, out


def _day():
    return TT.ist_now().date().isoformat()


def _key(iid, subject, chapter):
    return {'institute_id': iid, 'subject': subject, 'chapter_key': C.key(chapter), 'day': _day()}


@router.get('/course/chapter/students')
async def watch_list(iid: str = S.IID, subject: str = Query(..., pattern=C.SUBJ), chapter: str = Query('', max_length=80),
                     only: Literal['all', 'incomplete'] = 'all', u=Depends(S.account)):
    """A chapter's students, least watched first (staff only; a teacher's own batches)."""
    _, subject, name, out = await _list(iid, u, subject, chapter)
    counts = {k: sum(1 for s in out if s['state'] == k) for k in ('done', 'partial', 'not_started')}
    done_today = set((await reminds.find_one(_key(iid, subject, chapter), {'_id': 0, 'student_ids': 1}) or {}).get('student_ids') or [])
    behind = [s['id'] for s in out if s['state'] != 'done']
    for s in out:
        s['reminded_today'] = s['id'] in done_today
    return {'chapter': {'key': C.key(chapter), 'name': name}, 'counts': {'students': len(out), **counts},
            'students': [s for s in out if only == 'all' or s['state'] != 'done'], 'only': only,
            'can_remind': sum(1 for i in behind if i not in done_today)}


@router.post('/course/chapter/remind')
async def remind(body: Remind, iid: str = S.IID, u=Depends(S.account)):
    """An in-app notice to this chapter's students still behind (in this member's reach), each at most once a chapter a day."""
    _, subject, name, out = await _list(iid, u, body.subject, body.chapter)
    behind = [s['id'] for s in out if s['state'] != 'done']
    if not behind:
        raise HTTPException(409, 'Every student here has watched all of this chapter.')
    k = _key(iid, subject, body.chapter)
    change = {'$addToSet': {'student_ids': {'$each': behind}}, '$setOnInsert': {'id': uid(), 'created_at': now()}}
    try:
        before = await reminds.find_one_and_update(k, change, upsert=True, return_document=ReturnDocument.BEFORE)
    except DuplicateKeyError:
        before = await reminds.find_one_and_update(k, change, return_document=ReturnDocument.BEFORE)
    sent = sorted(set(behind) - set((before or {}).get('student_ids') or []))
    if not sent:
        raise HTTPException(409, 'They were all reminded about this chapter today. You can remind them again tomorrow.')
    who = (await S.names([u['id']], iid)).get(u['id'], 'Your teacher')
    try:
        await NO.notices.insert_one({'id': uid(), 'institute_id': iid, 'kind': 'reminder', 'audience': 'batches', 'batch_ids': [], 'user_ids': sent,
                                     'title': f'Reminder: finish "{name}"'[:100],
                                     'body': f'{who} reminded you that some lectures of "{name}" are still not watched. Open Lectures to continue where you stopped.',
                                     'at': now(), 'by': u['id'], 'status': 'active'})
    except Exception:
        await reminds.update_one(k, {'$pull': {'student_ids': {'$in': sent}}})   # not sent: they can be reminded again today
        raise
    await reminds.update_one(k, {'$push': {'sent': {'by': u['id'], 'at': now(), 'n': len(sent)}}})
    await S.log(iid, u, 'lecture reminder', f'{name}: {len(sent)} students')
    return {'sent': len(sent), 'message': f"Reminder sent to {len(sent)} student{'' if len(sent) == 1 else 's'}."}


async def indexes():
    await SafeIndexes(reminds).create_index([('institute_id', 1), ('subject', 1), ('chapter_key', 1), ('day', 1)], unique=True)
