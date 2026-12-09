"""Run Your Institute, pocket 5: flexible scheduling when a teacher is away. A teacher (or a manager) marks leave for a day, a few days or
one class; every affected class is listed at once and stays "uncovered" until someone fixes it with one tap: a substitute (free teachers
of the same subject first), a swap (with another class of the batch, or with a same-subject teacher), a reschedule (the free-slot finder
shows times when batch, teacher and room are all free) or a cancel with a reason (timetable pocket). Every fix is clash-checked under the
timetable lock, written to the change log, and tells the batch and teachers with an automatic notice."""
from datetime import date, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_notices as N
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT

router = APIRouter(prefix='/api/institutes/{iid}/cover', tags=['Run Your Institute'])
leaves = db.tejas_inst_leaves
attendance = db.tejas_inst_attendance   # read only here (inst_today owns it): a class with attendance saved is part of the record
ID, DAY, HM = TT.ID, TT.DAY, TT.HM
DAY_START, DAY_END, STEP = 7 * 60, 21 * 60, 30
LEAVE_DAYS = 60
SLOT_DAYS = 7
SLOTS_PER_DAY = 12
SWAP_DAYS = 7
_MANAGE = 'institute_owner_or_manager_own_institute_only'
CONTRACTS = {
    'inst_cover.add_leave': ('institute_staff_teacher_own_leave_only', 'control', 'affected_classes_marked_uncovered'),
    'inst_cover.list_leaves': ('institute_staff_teacher_own_leave_only', 'normal', 'read'),
    'inst_cover.withdraw_leave': ('institute_staff_teacher_own_leave_only', 'control', 'uncovered_classes_back_to_teacher'),
    'inst_cover.uncovered': (_MANAGE, 'normal', 'read'),
    'inst_cover.substitutes': (_MANAGE, 'normal', 'read'),
    'inst_cover.substitute': (_MANAGE, 'control', 'clash_checked_under_institute_lock'),
    'inst_cover.swaps': (_MANAGE, 'normal', 'read'),
    'inst_cover.swap': (_MANAGE, 'control', 'clash_checked_under_institute_lock'),
    'inst_cover.slots': (_MANAGE, 'normal', 'read'),
    'inst_cover.reschedule': (_MANAGE, 'control', 'clash_checked_under_institute_lock'),
}


class Leave(Payload):
    teacher_id: Optional[str] = Field(default=None, pattern=ID)
    from_date: Optional[str] = Field(default=None, pattern=DAY)
    to_date: Optional[str] = Field(default=None, pattern=DAY)
    class_id: Optional[str] = Field(default=None, pattern=ID)
    reason: str = Field(default='', max_length=200)


class Sub(Payload):
    teacher_id: str = Field(pattern=ID)


class Swap(Payload):
    other_id: str = Field(pattern=ID)
    kind: Literal['time', 'teacher']


class Move(Payload):
    date: str = Field(pattern=DAY)
    start: str = Field(pattern=HM)
    room_id: Optional[str] = Field(default=None, pattern=ID)


MODELS = {'inst_cover.add_leave': Leave, 'inst_cover.substitute': Sub, 'inst_cover.swap': Swap, 'inst_cover.reschedule': Move}


def _span(a, b):
    x = TT.day_text(a)
    return x if a == b else f'{x} to {TT.day_text(b)}'


async def away_days(iid, teacher_ids, first, last):
    """{teacher: {dates}} of whole-day leave between two dates."""
    out = {}
    async for lv in leaves.find({'institute_id': iid, 'teacher_id': {'$in': list(teacher_ids)}, 'status': 'active', 'class_id': None,
                                 'from_date': {'$lte': last}, 'to_date': {'$gte': first}}, {'_id': 0}):
        d, end = date.fromisoformat(max(lv['from_date'], first)), date.fromisoformat(min(lv['to_date'], last))
        while d <= end:
            out.setdefault(lv['teacher_id'], set()).add(d.isoformat()); d += timedelta(days=1)
    return out


async def _staff(iid, user_id):
    if not await S.members.find_one({'institute_id': iid, 'user_id': user_id, 'status': 'active', 'role': {'$in': list(S.STAFF)}}, {'_id': 1}):
        raise HTTPException(422, 'Pick a teacher who is staff of this institute.')


async def _open(iid, rid):
    c = await TT.classes.find_one({'id': rid, 'institute_id': iid, 'status': 'scheduled'}, {'_id': 0})
    if not c:
        raise HTTPException(404, 'This class is not on the timetable (or it is cancelled).')
    if TT.begun(c):
        raise HTTPException(409, 'This class has already begun, so it stays as it was.')
    return c


def _absent(c):
    return c.get('absent_teacher_id') or c['teacher_id']


def _overlap(a, b):
    return a['date'] == b['date'] and a['start'] < b['end'] and b['start'] < a['end']


def _free(rows, cand, skip):
    """No class in rows (other than skip) uses cand's teacher, batch or room at an overlapping time."""
    for e in rows:
        if e['id'] in skip or not _overlap(e, cand):
            continue
        if e['teacher_id'] == cand['teacher_id'] or e['batch_id'] == cand['batch_id'] or (cand.get('room_id') and e.get('room_id') == cand['room_id']):
            return False
    return True


async def _window(iid, first, last):
    rows = await TT.classes.find({'institute_id': iid, 'status': 'scheduled', 'date': {'$gte': first, '$lte': last}}, {'_id': 0}).to_list(20000)
    holidays = await TT.holiday_days(iid, first, last)
    return [r for r in rows if not TT.hidden_by_holiday(r, holidays)], holidays


# ---- leave
@router.post('/leaves')
async def add_leave(body: Leave, iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    t = body.teacher_id or u['id']
    if m['role'] == 'teacher' and t != u['id']:
        raise HTTPException(403, 'A teacher marks only his own leave.')
    await _staff(iid, t)
    today = TT.ist_now().date()
    if body.class_id:
        c = await _open(iid, body.class_id)
        if c['teacher_id'] != t:
            raise HTTPException(404, 'This class is not taken by this teacher.')
        first = last = c['date']
        affected = [c]
    else:
        if not body.from_date:
            raise HTTPException(422, 'Pick the first day of leave.')
        f = TT._day(body.from_date, 'The first day')
        lst = TT._day(body.to_date, 'The last day') if body.to_date else f
        if f < today:
            raise HTTPException(422, 'Leave cannot start in the past.')
        if lst < f or (lst - f).days >= LEAVE_DAYS:
            raise HTTPException(422, f'The last day must be on or after the first, within {LEAVE_DAYS} days.')
        first, last = f.isoformat(), lst.isoformat()
        rows, holidays = await _window(iid, first, last)
        affected = sorted((r for r in rows if r['teacher_id'] == t and not TT.begun(r)), key=lambda r: (r['date'], r['start']))
    taken = set(await attendance.distinct('class_id', {'class_id': {'$in': [c['id'] for c in affected]}})) if affected else set()
    if body.class_id and taken:
        raise HTTPException(409, 'Attendance for this class is already saved, so it stays as it was.')
    affected = [c for c in affected if not c.get('uncovered') and c['id'] not in taken]
    reason = S.text(body.reason)
    lid = uid()
    await leaves.insert_one({'id': lid, 'institute_id': iid, 'teacher_id': t, 'from_date': first, 'to_date': last, 'class_id': body.class_id,
                             'reason': reason, 'status': 'active', 'at': now(), 'by': u['id']})
    ids = [c['id'] for c in affected]
    if ids:
        await TT.classes.update_many({'id': {'$in': ids}, 'status': 'scheduled'}, {'$set': {'uncovered': True, 'leave_id': lid, 'absent_teacher_id': t}})
        managers = await S.members.distinct('user_id', {'institute_id': iid, 'status': 'active', 'role': {'$in': list(S.MANAGE)}})
        name = (await S.names([t], iid)).get(t, 'A teacher')
        await N.auto(iid, u, f'{name} is on leave: {len(ids)} class{"es need" if len(ids) > 1 else " needs"} cover',
                     _span(first, last) + (f'. {reason}' if reason else ''), [], [*managers, t], ids)
    await TT.note(iid, u, 'leave marked', ids, f'{first} to {last}')
    for c in affected:
        c['uncovered'] = True
    return {'id': lid, 'affected': await TT.views(iid, affected),
            'message': f'Leave saved. {len(ids)} class{"es need" if len(ids) != 1 else " needs"} cover.' if ids else 'Leave saved. No classes fall in it.'}


@router.get('/leaves')
async def list_leaves(iid: str = S.IID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    since = (TT.ist_now().date() - timedelta(days=7)).isoformat()
    find = {'institute_id': iid, 'status': 'active', 'to_date': {'$gte': since}}
    if m['role'] == 'teacher':
        find['teacher_id'] = u['id']
    rows = await leaves.find(find, {'_id': 0}).sort('from_date', 1).to_list(500)
    who = await S.names({r['teacher_id'] for r in rows}, iid)
    open_ = {}
    async for c in TT.classes.find({'institute_id': iid, 'leave_id': {'$in': [r['id'] for r in rows]}, 'uncovered': True, 'status': 'scheduled'},
                                   {'_id': 0, 'leave_id': 1}):
        open_[c['leave_id']] = open_.get(c['leave_id'], 0) + 1
    return {'items': [{'id': r['id'], 'teacher': {'id': r['teacher_id'], 'name': who.get(r['teacher_id'], 'Teacher')}, 'from_date': r['from_date'],
                       'to_date': r['to_date'], 'one_class': bool(r.get('class_id')), 'reason': r.get('reason', ''), 'uncovered': open_.get(r['id'], 0),
                       'can_withdraw': m['role'] in S.MANAGE or r['teacher_id'] == u['id']} for r in rows],
            'can_manage': m['role'] in S.MANAGE}


@router.post('/leaves/{rid}/withdraw')
async def withdraw_leave(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    _, m = await S.need(iid, u, S.STAFF)
    find = {'id': rid, 'institute_id': iid, 'status': 'active'}
    if m['role'] == 'teacher':
        find['teacher_id'] = u['id']
    lv = await leaves.find_one_and_update(find, {'$set': {'status': 'withdrawn', 'withdrawn_at': now(), 'withdrawn_by': u['id']}})
    if not lv:
        raise HTTPException(404, 'This leave is not here.')
    back = [c['id'] for c in await TT.classes.find({'institute_id': iid, 'leave_id': rid, 'uncovered': True, 'status': 'scheduled'},
                                                    {'_id': 0, 'id': 1, 'date': 1, 'start': 1}).to_list(2000) if not TT.begun(c)]
    await TT.classes.update_many({'id': {'$in': back}}, {'$unset': {'uncovered': '', 'leave_id': '', 'absent_teacher_id': ''}})
    await TT.note(iid, u, 'leave withdrawn', back)
    return {'message': f'Leave withdrawn. {len(back)} class{"es" if len(back) != 1 else ""} back with the teacher.'}


@router.get('/uncovered')
async def uncovered(iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    rows = await TT.classes.find({'institute_id': iid, 'uncovered': True, 'status': 'scheduled', 'date': {'$gte': TT.ist_now().date().isoformat()}},
                                 {'_id': 0}).sort([('date', 1), ('start', 1)]).to_list(2000)
    rows = [r for r in rows if not TT.begun(r)]
    return {'items': await TT.views(iid, rows), 'today': TT.ist_now().date().isoformat()}


# ---- substitute
@router.get('/classes/{rid}/substitutes')
async def substitutes(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    c = await _open(iid, rid)
    rows, _ = await _window(iid, c['date'], c['date'])
    staff = await S.members.find({'institute_id': iid, 'status': 'active', 'role': {'$in': list(S.STAFF)}}, {'_id': 0, 'user_id': 1}).to_list(2000)
    ids = [s['user_id'] for s in staff if s['user_id'] not in (c['teacher_id'], _absent(c))]
    away = await away_days(iid, ids, c['date'], c['date'])
    subject = set(await T.assignments.distinct('teacher_ids', {'institute_id': iid, 'subject_id': c['subject_id']}))
    batch = set(await T.assignments.distinct('teacher_ids', {'institute_id': iid, 'subject_id': c['subject_id'], 'batch_id': c['batch_id']}))
    who = await S.names(ids, iid)
    out = []
    for t in ids:
        if c['date'] in away.get(t, ()):
            continue
        mine = [e for e in rows if e['teacher_id'] == t and e['id'] != rid]
        if any(_overlap(e, c) for e in mine):
            continue
        out.append({'id': t, 'name': who.get(t, 'Teacher'), 'teaches_subject': t in subject, 'teaches_batch': t in batch, 'classes_that_day': len(mine)})
    out.sort(key=lambda x: (not x['teaches_batch'], not x['teaches_subject'], x['classes_that_day'], x['name'].lower()))
    return {'items': out[:30], 'class': (await TT.views(iid, [c]))[0]}


@router.post('/classes/{rid}/substitute')
async def substitute(body: Sub, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    await _staff(iid, body.teacher_id)
    async with TT.timetable_lock(iid):
        c = await _open(iid, rid)
        if body.teacher_id == c['teacher_id'] and not c.get('uncovered'):
            raise HTTPException(409, 'This teacher already takes this class.')
        if c['date'] in (await away_days(iid, [body.teacher_id], c['date'], c['date'])).get(body.teacher_id, ()):
            raise HTTPException(409, 'This teacher is on leave that day.')
        new = {**c, 'teacher_id': body.teacher_id}
        await TT._refuse_clashes(iid, [new], skip=[rid])
        was = c.get('substitute_for') or _absent(c)
        change = {'teacher_id': body.teacher_id, 'covered_by': u['id'], 'covered_at': now()}
        if body.teacher_id != was:
            change['substitute_for'] = was
        await TT.classes.update_one({'id': rid, 'status': 'scheduled'}, {'$set': change, '$unset': {'uncovered': ''}})
        await TT.note(iid, u, 'substitute', [rid], body.teacher_id)
    n = await TT.names_of(iid, new)
    old = (await S.names([was], iid)).get(was, 'the teacher')
    await TT.tell(iid, u, new, f"{n['what']} on {TT.day_text(c['date'])}: {n['teacher']} takes it",
                  f"{TT.when(c)}, instead of {old}." if body.teacher_id != was else f'{TT.when(c)}.', [was])
    return {'message': f"{n['teacher']} takes this class. The batch is told."}


# ---- swap
@router.get('/classes/{rid}/swaps')
async def swaps(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    c = await _open(iid, rid)
    first = TT.ist_now().date().isoformat()
    last = (date.fromisoformat(c['date']) + timedelta(days=SWAP_DAYS)).isoformat()
    rows, _ = await _window(iid, first, last)
    away = await away_days(iid, {r['teacher_id'] for r in rows} | {_absent(c)}, first, last)
    times, teachers = [], []
    for o in rows:
        if o['id'] == rid or o.get('uncovered') or TT.begun(o):
            continue
        if o['batch_id'] == c['batch_id']:
            a, b = _swap_time(c, o)
            if a['date'] not in away.get(a['teacher_id'], ()) and b['date'] not in away.get(b['teacher_id'], ()) \
                    and _free(rows, a, {rid, o['id']}) and _free(rows, b, {rid, o['id']}) and not _overlap(a, b):
                times.append(o)
        elif o['subject_id'] == c['subject_id'] and o['teacher_id'] != _absent(c):
            a, b = _swap_teacher(c, o)
            if a['date'] not in away.get(a['teacher_id'], ()) and b['date'] not in away.get(b['teacher_id'], ()) \
                    and _free(rows, a, {rid, o['id']}) and _free(rows, b, {rid, o['id']}):
                teachers.append(o)
    return {'time': await TT.views(iid, times[:20]), 'teacher': await TT.views(iid, teachers[:20])}


def _swap_time(c, o):
    """c moves to o's slot (day, start, room) and o to c's; each keeps its own length."""
    a = {**c, 'date': o['date'], 'start': o['start'], 'end': o['start'] + c['end'] - c['start'], 'room_id': o.get('room_id'), 'teacher_id': _absent(c)}
    b = {**o, 'date': c['date'], 'start': c['start'], 'end': c['start'] + o['end'] - o['start'], 'room_id': c.get('room_id')}
    return a, b


def _swap_teacher(c, o):
    """o's teacher takes c, and c's own teacher takes o."""
    return {**c, 'teacher_id': o['teacher_id']}, {**o, 'teacher_id': _absent(c)}


@router.post('/classes/{rid}/swap')
async def swap(body: Swap, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    async with TT.timetable_lock(iid):
        c = await _open(iid, rid)
        o = await _open(iid, body.other_id)
        if o['id'] == rid or o.get('uncovered'):
            raise HTTPException(409, 'Pick another class that has its teacher.')
        if body.kind == 'time':
            if o['batch_id'] != c['batch_id']:
                raise HTTPException(422, 'Swap times only between classes of the same batch.')
            a, b = _swap_time(c, o)
            if TT.begun(a) or TT.begun(b) or _overlap(a, b):
                raise HTTPException(409, 'These two classes cannot swap times.')
        else:
            if o['subject_id'] != c['subject_id'] or o['teacher_id'] == _absent(c):
                raise HTTPException(422, 'Swap teachers only with a class of the same subject taken by another teacher.')
            a, b = _swap_teacher(c, o)
        for x in (a, b):
            if x['date'] in (await away_days(iid, [x['teacher_id']], x['date'], x['date'])).get(x['teacher_id'], ()):
                raise HTTPException(409, f"{(await S.names([x['teacher_id']], iid)).get(x['teacher_id'], 'A teacher')} is on leave on {TT.day_text(x['date'])}.")
        await TT._refuse_clashes(iid, [a, b], skip=[rid, o['id']])
        for x, before in ((a, c), (b, o)):
            change = {k: x[k] for k in ('date', 'start', 'end', 'room_id', 'teacher_id')}
            change.update({'edited': True, 'changed_at': now(), 'changed_by': u['id']})
            if x['date'] != before['date']:
                change['orig_date'] = before.get('orig_date') or before['date']
            if x['teacher_id'] != before['teacher_id'] or before.get('uncovered'):
                if x['teacher_id'] != (before.get('substitute_for') or _absent(before)):
                    change['substitute_for'] = before.get('substitute_for') or _absent(before)
            await TT.classes.update_one({'id': before['id'], 'status': 'scheduled'}, {'$set': change, '$unset': {'uncovered': ''}})
        await TT.note(iid, u, 'swap ' + body.kind, [rid, o['id']])
    for x, before in ((a, c), (b, o)):
        n = await TT.names_of(iid, x)
        await TT.tell(iid, u, x, f"{n['what']} on {TT.day_text(before['date'])} has changed", f"Now {TT.when(x)}, with {n['with']}.", [before['teacher_id']])
    return {'message': 'Swapped. Both batches are told.'}


# ---- reschedule
@router.get('/classes/{rid}/slots')
async def slots(iid: str = S.IID, rid: str = S.RID, start: Optional[str] = Query(None, pattern=DAY), u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    c = await _open(iid, rid)
    today = TT.ist_now().date()
    first = max(TT._day(start), today) if start else today
    last = first + timedelta(days=SLOT_DAYS - 1)
    rows, holidays = await _window(iid, first.isoformat(), last.isoformat())
    teacher = _absent(c)
    away = (await away_days(iid, [teacher], first.isoformat(), last.isoformat())).get(teacher, set())
    rooms = await T.rooms.find({'institute_id': iid, 'status': 'active'}, {'_id': 0, 'id': 1, 'name': 1}).sort('name_key', 1).to_list(500)
    length = c['end'] - c['start']
    out = []
    d = first
    while d <= last:
        day = d.isoformat(); d += timedelta(days=1)
        if day in holidays or day in away:
            continue
        n = 0
        for s in range(DAY_START, DAY_END - length + 1, STEP):
            cand = {**c, 'date': day, 'start': s, 'end': s + length, 'teacher_id': teacher}
            if TT.begun(cand) or (day == c['date'] and s == c['start']):
                continue
            if not _free(rows, {**cand, 'room_id': None}, {rid}):
                continue
            room = None
            if c.get('room_id'):
                for r in sorted(rooms, key=lambda r: r['id'] != c['room_id']):
                    if _free(rows, {**cand, 'room_id': r['id']}, {rid}):
                        room = r; break
                if not room:
                    continue
            out.append({'date': day, 'start': TT.hm(s), 'end': TT.hm(s + length), 'room': room})
            n += 1
            if n >= SLOTS_PER_DAY:
                break
    return {'items': out, 'next_start': (last + timedelta(days=1)).isoformat(), 'class': (await TT.views(iid, [c]))[0]}


@router.post('/classes/{rid}/reschedule')
async def reschedule(body: Move, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    TT._day(body.date)
    async with TT.timetable_lock(iid):
        c = await _open(iid, rid)
        s = TT.minutes(body.start)
        teacher = _absent(c) if c.get('uncovered') else c['teacher_id']
        room = body.room_id or c.get('room_id')
        if room and room != c.get('room_id'):
            await T._active('rooms', iid, room)
        new = {**c, 'date': body.date, 'start': s, 'end': s + c['end'] - c['start'], 'room_id': room, 'teacher_id': teacher}
        if TT.begun(new) or new['end'] > 24 * 60:
            raise HTTPException(422, 'Pick a time still to come today or later.')
        if body.date in (await away_days(iid, [teacher], body.date, body.date)).get(teacher, ()):
            raise HTTPException(409, 'The teacher is on leave that day.')
        await TT._refuse_clashes(iid, [new], skip=[rid])
        change = {k: new[k] for k in ('date', 'start', 'end', 'room_id', 'teacher_id')}
        change.update({'edited': True, 'changed_at': now(), 'changed_by': u['id']})
        if body.date != c['date']:
            change['orig_date'] = c.get('orig_date') or c['date']
        await TT.classes.update_one({'id': rid, 'status': 'scheduled'}, {'$set': change, '$unset': {'uncovered': ''}})
        await TT.note(iid, u, 'rescheduled', [rid], f'{body.date} {body.start}')
    n = await TT.names_of(iid, new)
    await TT.tell(iid, u, new, f"{n['what']} on {TT.day_text(c['date'])} moves", f"Now {TT.when(new)}, with {n['with']}.")
    return {'message': f'Moved to {TT.when(new)}. The batch is told.'}


async def indexes():
    lv = SafeIndexes(leaves)
    await lv.create_index('id', unique=True)
    await lv.create_index([('institute_id', 1), ('teacher_id', 1), ('status', 1), ('from_date', 1)])
    await SafeIndexes(TT.classes).create_index([('institute_id', 1), ('uncovered', 1), ('date', 1)], sparse=True)
