"""Run Your Institute, pocket 6: Today screens and attendance.
Attendance: per class, one mark per student (present, absent, late, excused), saved as its own record so it stays where it happened
even if the student later moves batch or leaves. The class's teacher marks from 15 minutes before the start until the end of the next
day; the owner or a manager can mark or correct any class that has begun in the last 30 days. Cancelled and holiday classes never
count. Percent = (present + late) / (present + late + absent); excused is left out.
Today: one read per screen, by role (staff desk, teacher's classes, student's day). Later pockets add their own lines via EXTRA hooks."""
from datetime import date, datetime, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field

from ..db import SafeIndexes, db, now
from ..request_contracts import Payload
from . import inst_cover as CV
from . import inst_notices as N
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT

router = APIRouter(prefix='/api/institutes/{iid}', tags=['Run Your Institute'])
attendance = db.tejas_inst_attendance
ID = TT.ID
OPEN_BEFORE = 15
MANAGER_DAYS = 30
ROSTER_MAX = 1000
EXTRA = []  # later pockets: async (iid, u, m) -> {key: value} merged into /today (tests running now, DPPs due)
Mark = Literal['present', 'absent', 'late', 'excused']
CONTRACTS = {
    'inst_today.today': ('institute_member_reads_own_batches_or_all_if_staff', 'normal', 'read'),
    'inst_today.sheet': ('institute_class_teacher_or_manager', 'normal', 'read'),
    'inst_today.save_sheet': ('institute_class_teacher_or_manager', 'control', 'idempotent_upsert_per_student'),
    'inst_today.my_attendance': ('institute_member_reads_own_only', 'normal', 'read'),
    'inst_today.batch_attendance': ('institute_manager_or_teacher_of_batch', 'normal', 'read'),
}


class Sheet(Payload):
    marks: dict[str, Mark] = Field(max_length=ROSTER_MAX)
    topic: str = Field(default='', max_length=200)


MODELS = {'inst_today.save_sheet': Sheet}
LIMITS = {'inst_today.save_sheet': 96 * 1024}  # up to 1000 students' marks in one sheet


def _starts_at(c):
    d = date.fromisoformat(c['date'])
    return datetime(d.year, d.month, d.day, c['start'] // 60, c['start'] % 60, tzinfo=TT.IST)


def window(c, role, user_id):
    """None when this person may mark this class now, else the reason they may not."""
    t = TT.ist_now()
    if c['status'] != 'scheduled':
        return 'This class was cancelled, so it has no attendance.'
    if t < _starts_at(c) - timedelta(minutes=OPEN_BEFORE):
        return f'Attendance opens {OPEN_BEFORE} minutes before the class starts.'
    if role in S.MANAGE:
        return None if (t.date() - date.fromisoformat(c['date'])).days <= MANAGER_DAYS else f'Classes older than {MANAGER_DAYS} days are closed.'
    if c['teacher_id'] != user_id:
        return 'Only the teacher of this class (or a manager) marks it.'
    return None if (t.date() - date.fromisoformat(c['date'])).days <= 1 else 'The time to mark this class is over. Ask a manager to correct it.'


async def _class(iid, rid):
    c = await TT.classes.find_one({'id': rid, 'institute_id': iid, 'status': {'$in': ['scheduled', 'cancelled']}}, {'_id': 0})
    if not c:
        raise HTTPException(404, 'This class is not on the timetable.')
    return c


async def _roster(iid, c):
    """Students of the batch now, plus anyone already marked in this class (a student who moved or left stays in his record)."""
    now_in = await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': c['batch_id'], 'status': 'active'})
    marked = {a['user_id']: a['status'] for a in await attendance.find({'class_id': c['id']}, {'_id': 0, 'user_id': 1, 'status': 1}).to_list(ROSTER_MAX)}
    ids = list(dict.fromkeys([*now_in, *marked]))[:ROSTER_MAX]
    who = await S.names(ids, iid)
    rows = [{'id': i, 'name': who.get(i, 'Student'), 'mark': marked.get(i), 'in_batch': i in now_in} for i in ids]
    return sorted(rows, key=lambda r: (not r['in_batch'], r['name'].lower())), marked


async def _may_read(iid, u, m, c):
    if m['role'] in S.MANAGE or c['teacher_id'] == u['id']:
        return
    if m['role'] == 'teacher' and u['id'] in (await T.assignments.find_one({'institute_id': iid, 'batch_id': c['batch_id'], 'subject_id': c['subject_id']},
                                                                            {'_id': 0, 'teacher_ids': 1}) or {}).get('teacher_ids', []):
        return
    raise HTTPException(403, 'Only the teacher of this class (or a manager) sees its attendance.')


@router.get('/attendance/classes/{rid}')
async def sheet(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    c = await _class(iid, rid)
    await _may_read(iid, u, m, c)
    rows, marked = await _roster(iid, c)
    view = (await TT.views(iid, [c], await TT.holiday_days(iid, c['date'], c['date'])))[0]
    why = 'This day is a holiday.' if view['state'] == 'holiday' else window(c, m['role'], u['id'])
    return {'class': view, 'students': rows, 'saved': bool(marked), 'topic': c.get('topic', ''), 'can_mark': why is None, 'why_not': why}


@router.put('/attendance/classes/{rid}')
async def save_sheet(body: Sheet, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    c = await _class(iid, rid)
    why = window(c, m['role'], u['id'])
    if not why and TT.hidden_by_holiday(c, await TT.holiday_days(iid, c['date'], c['date'])):
        why = 'This day is a holiday.'
    if why:
        raise HTTPException(409, why)
    rows, _ = await _roster(iid, c)
    allowed = {r['id'] for r in rows}
    if not body.marks or not set(body.marks) <= allowed:
        raise HTTPException(422, 'Mark only students of this batch.')
    t = now()
    for user_id, mark in body.marks.items():
        await attendance.update_one({'class_id': rid, 'user_id': user_id},
                                    {'$set': {'status': mark, 'at': t, 'by': u['id']},
                                     '$setOnInsert': {'institute_id': iid, 'batch_id': c['batch_id'], 'subject_id': c['subject_id'], 'date': c['date']}},
                                    upsert=True)
    count = {k: list(body.marks.values()).count(k) for k in ('present', 'absent', 'late', 'excused')}
    first = not c.get('attendance_at')
    await TT.classes.update_one({'id': rid}, {'$set': {'attendance_at': t, 'attendance_by': u['id'], 'attendance_count': count, 'topic': S.text(body.topic)}})
    await TT.note(iid, u, 'attendance marked' if first else 'attendance corrected', [rid], f"{count['present']}P {count['absent']}A {count['late']}L {count['excused']}E")
    return {'count': count, 'message': f"Saved: {count['present']} present, {count['absent']} absent, {count['late']} late, {count['excused']} excused."}


def pct(c):
    base = c.get('present', 0) + c.get('late', 0) + c.get('absent', 0)
    return round(100 * (c.get('present', 0) + c.get('late', 0)) / base) if base else None


async def _summary(match, group):
    out = {}
    async for g in attendance.aggregate([{'$match': match}, {'$group': {'_id': {**group, 's': '$status'}, 'n': {'$sum': 1}}}]):
        key = tuple(g['_id'][k] for k in group)
        out.setdefault(key, {})[g['_id']['s']] = g['n']
    return out


@router.get('/attendance/me')
async def my_attendance(iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u)
    rows = await _summary({'institute_id': iid, 'user_id': u['id']}, {'b': '$batch_id', 'sub': '$subject_id'})
    names = {k: {x['id']: x['name'] for x in await T.coll(k).find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1}).to_list(T.MAX[k])} for k in ('batches', 'subjects')}
    total = {}
    items = []
    for (b, sub), c in sorted(rows.items()):
        for k, v in c.items():
            total[k] = total.get(k, 0) + v
        items.append({'batch': names['batches'].get(b, ''), 'subject': names['subjects'].get(sub, ''), 'counts': c, 'percent': pct(c)})
    return {'items': items, 'overall': pct(total), 'counts': total}


@router.get('/attendance/batches/{rid}')
async def batch_attendance(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF + ('counsellor',))
    await T._active('batches', iid, rid)
    if m['role'] == 'teacher' and not await T.assignments.find_one({'institute_id': iid, 'batch_id': rid, 'teacher_ids': u['id']}, {'_id': 1}):
        raise HTTPException(403, 'A teacher sees attendance of the batches he teaches.')
    rows = await _summary({'institute_id': iid, 'batch_id': rid}, {'u': '$user_id', 'sub': '$subject_id'})
    ids = list(dict.fromkeys([*await PE.enrol.distinct('user_id', {'institute_id': iid, 'batch_id': rid, 'status': 'active'}), *{k[0] for k in rows}]))
    who = await S.names(ids, iid)
    subjects = {x['id']: x['name'] for x in await T.subjects.find({'institute_id': iid, 'id': {'$in': list({k[1] for k in rows})}}, {'_id': 0, 'id': 1, 'name': 1}).to_list(100)}
    classes = await TT.classes.count_documents({'institute_id': iid, 'batch_id': rid, 'attendance_at': {'$exists': True}})
    out = []
    for i in ids:
        mine = {sub: c for (x, sub), c in rows.items() if x == i}
        total = {}
        for c in mine.values():
            for k, v in c.items():
                total[k] = total.get(k, 0) + v
        out.append({'id': i, 'name': who.get(i, 'Student'), 'percent': pct(total), 'counts': total,
                    'subjects': {subjects.get(sub, ''): pct(c) for sub, c in mine.items()}})
    out.sort(key=lambda r: (r['percent'] is None, r['percent'] if r['percent'] is not None else 0, r['name'].lower()))
    return {'items': out, 'subjects': sorted(subjects.values()), 'classes_marked': classes}


# ---- Today
async def _day_classes(iid, find, day):
    rows = await TT.classes.find({'institute_id': iid, 'date': day, 'status': {'$in': ['scheduled', 'cancelled']}, **find}, {'_id': 0}).sort('start', 1).to_list(2000)
    return await TT.views(iid, rows, await TT.holiday_days(iid, day, day))


async def _away_today(iid, day):
    rows = await CV.leaves.find({'institute_id': iid, 'status': 'active', 'from_date': {'$lte': day}, 'to_date': {'$gte': day}}, {'_id': 0}).to_list(500)
    who = await S.names({r['teacher_id'] for r in rows}, iid)
    return [{'id': r['teacher_id'], 'name': who.get(r['teacher_id'], 'Teacher'), 'one_class': bool(r.get('class_id'))} for r in rows]


@router.get('/today')
async def today(iid: str = S.IID, day: Optional[str] = Query(None, pattern=TT.DAY), u=Depends(S.account)):
    inst, m = await S.need(iid, u)
    d = day or TT.ist_now().date().isoformat()
    TT._day(d)
    role = m['role']
    out = {'date': d, 'today': TT.ist_now().date().isoformat(), 'role': role}
    if role == 'student':
        mine = await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': u['id'], 'status': 'active'})
        out['classes'] = await _day_classes(iid, {'batch_id': {'$in': mine}}, d)
        out['attendance'] = (await my_attendance(iid, u))
    elif role in S.OFFICE_ROLES:
        out['classes'] = []   # counsellor, front desk, accounts: their Today is notices and their own area's counts
    else:
        find = {} if role in S.MANAGE else {'teacher_id': u['id']}
        out['classes'] = await _day_classes(iid, find, d)
        for c in out['classes']:
            c['can_mark'] = c['state'] == 'scheduled' and _soon(c)
        if role == 'teacher':
            week = []
            for i in range(1, 7):
                nd = (date.fromisoformat(d) + timedelta(days=i)).isoformat()
                week.append({'date': nd, 'classes': await _day_classes(iid, {'teacher_id': u['id']}, nd)})
            out['week'] = week
        start = (date.fromisoformat(d) - timedelta(days=0 if role in S.MANAGE else 1)).isoformat()
        late = await TT.classes.find({'institute_id': iid, 'status': 'scheduled', 'attendance_at': {'$exists': False}, 'date': {'$gte': start, '$lte': d}, **find},
                                     {'_id': 0}).to_list(2000)
        holidays = await TT.holiday_days(iid, start, d)
        out['unmarked'] = await TT.views(iid, [c for c in late if TT.begun(c) and not TT.hidden_by_holiday(c, holidays)])
        if role in S.MANAGE:
            out['away'] = await _away_today(iid, d)
            out['uncovered'] = sum(1 for c in out['classes'] if c['uncovered'] and c['state'] == 'scheduled')
            out['uncovered_ahead'] = await TT.classes.count_documents({'institute_id': iid, 'uncovered': True, 'status': 'scheduled', 'date': {'$gte': out['today']}})
            out['setup'] = {'batches': await T.batches.count_documents({'institute_id': iid, 'status': 'active'}),
                            'classes': await TT.classes.count_documents({'institute_id': iid}),
                            'students': (inst.get('counts') or {}).get('students', 0), 'staff': (inst.get('counts') or {}).get('staff', 0)}
    out['notices'] = {'unread': await N.unread(iid, u, m),
                      'latest': [{k: n[k] for k in ('id', 'title', 'kind', 'at')} for n in await N.notices.find(await N._mine(iid, u, m), {'_id': 0}).sort('at', -1).limit(3).to_list(3)]}
    for hook in EXTRA:
        out.update(await hook(iid, u, m))
    return out


def _soon(c):
    return TT.ist_now() >= _starts_at({'date': c['date'], 'start': TT.minutes(c['start'])}) - timedelta(minutes=OPEN_BEFORE)


async def indexes():
    a = SafeIndexes(attendance)
    await a.create_index([('class_id', 1), ('user_id', 1)], unique=True)
    await a.create_index([('institute_id', 1), ('user_id', 1)])
    await a.create_index([('institute_id', 1), ('batch_id', 1), ('user_id', 1)])
