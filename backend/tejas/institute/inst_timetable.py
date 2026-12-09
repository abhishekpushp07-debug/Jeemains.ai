"""Run Your Institute, pocket 4: the timetable. Weekly repeating classes and one-off classes, each saved as its own dated class so a class
can be changed alone. Every save is checked for clashes (same teacher, batch or room at the same time) under one lock per institute, and a
clash comes back with the fix (free rooms, free teachers) before anything is saved. Editing: only this class, this and future classes, or
the whole series; a class that has already begun never changes. Holidays hide the repeating classes on those days (read time), so adding or
removing a holiday needs no rewrite here. All dates and times are India time (IST)."""
import asyncio
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_notices as N
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S

router = APIRouter(prefix='/api/institutes/{iid}/timetable', tags=['Run Your Institute'])
series = db.tejas_inst_series
classes = db.tejas_inst_classes
changes = db.tejas_inst_changes
locks = db.tejas_inst_locks
IST = timezone(timedelta(hours=5, minutes=30))
ID = r'^[0-9a-f-]{36}$'
DAY = r'^\d{4}-\d{2}-\d{2}$'
HM = r'^([01]\d|2[0-3]):[0-5]\d$'
SERIES_DAYS = 400
CLASS_MINUTES = 8 * 60
_READ = 'institute_member_reads_own_batches_or_all_if_staff'
_MANAGE = 'institute_owner_or_manager_own_institute_only'
CONTRACTS = {
    'inst_timetable.week': (_READ, 'normal', 'read'),
    'inst_timetable.add_series': (_MANAGE, 'control', 'clash_checked_under_institute_lock'),
    'inst_timetable.add_once': (_MANAGE, 'control', 'clash_checked_under_institute_lock'),
    'inst_timetable.edit': (_MANAGE, 'control', 'clash_checked_under_institute_lock_past_never_changes'),
    'inst_timetable.cancel': (_MANAGE, 'control', 'idempotent_cancel_logged'),
    'inst_timetable.restore': (_MANAGE, 'control', 'clash_checked_restore'),
    'inst_timetable.end_series': (_MANAGE, 'control', 'future_classes_removed_past_kept'),
}


class Slot(Payload):
    batch_id: str = Field(pattern=ID)
    subject_id: str = Field(pattern=ID)
    teacher_id: str = Field(pattern=ID)
    room_id: Optional[str] = Field(default=None, pattern=ID)
    start: str = Field(pattern=HM)
    end: str = Field(pattern=HM)
    dry_run: bool = False


class NewSeries(Slot):
    weekdays: list[Literal[0, 1, 2, 3, 4, 5, 6]] = Field(min_length=1, max_length=7)
    from_date: str = Field(pattern=DAY)
    until: Optional[str] = Field(default=None, pattern=DAY)


class NewOnce(Slot):
    date: str = Field(pattern=DAY)


class Edit(Payload):
    scope: Literal['one', 'future', 'series']
    teacher_id: Optional[str] = Field(default=None, pattern=ID)
    room_id: Optional[str] = Field(default=None, pattern=ID)
    no_room: bool = False
    subject_id: Optional[str] = Field(default=None, pattern=ID)
    start: Optional[str] = Field(default=None, pattern=HM)
    end: Optional[str] = Field(default=None, pattern=HM)
    date: Optional[str] = Field(default=None, pattern=DAY)
    dry_run: bool = False


class Reason(Payload):
    reason: str = Field(min_length=3, max_length=200)


MODELS = {'inst_timetable.add_series': NewSeries, 'inst_timetable.add_once': NewOnce, 'inst_timetable.edit': Edit, 'inst_timetable.cancel': Reason}


def ist_now():
    return datetime.now(IST)


def minutes(hm):
    h, m = hm.split(':')
    return int(h) * 60 + int(m)


def hm(mins):
    return f'{mins // 60:02d}:{mins % 60:02d}'


def t12(mins):
    h, m = divmod(mins, 60)
    return f'{(h % 12) or 12}:{m:02d} {"am" if h < 12 else "pm"}'


def day_text(d):
    x = date.fromisoformat(d)
    return f'{x:%a} {x.day} {x:%b}'


def when(c):
    return f"{day_text(c['date'])}, {t12(c['start'])} to {t12(c['end'])}"


async def names_of(iid, c):
    """Subject, batch, teacher and room names of one class, for notices."""
    out = {}
    for kind, key in (('subjects', 'subject_id'), ('batches', 'batch_id'), ('rooms', 'room_id')):
        doc = c.get(key) and await T.coll(kind).find_one({'id': c[key], 'institute_id': iid}, {'_id': 0, 'name': 1})
        out[kind] = doc['name'] if doc else ''
    out['teacher'] = (await S.names([c['teacher_id']], iid)).get(c['teacher_id'], 'Teacher')
    out['what'] = f"{out['subjects']} ({out['batches']})"
    out['with'] = out['teacher'] + (f", {out['rooms']}" if out['rooms'] else '')
    return out


async def tell(iid, u, c, title, body, teachers=()):
    """The automatic notice of a timetable change: the class's batch and every teacher involved see it."""
    await N.auto(iid, u, title, body, [c['batch_id']], [c['teacher_id'], *teachers], [c['id']])


def _day(value, what='The date'):
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise HTTPException(422, f'{what} is not a real date.') from None


def begun(c):
    """True once a class has started (India time): it is then part of the record and never changes."""
    t = ist_now()
    today = t.date().isoformat()
    return c['date'] < today or (c['date'] == today and c['start'] <= t.hour * 60 + t.minute)


def _times(start, end):
    s, e = minutes(start), minutes(end)
    if not s < e or e - s > CLASS_MINUTES:
        raise HTTPException(422, 'A class must end after it starts, and last at most 8 hours.')
    return s, e


@asynccontextmanager
async def timetable_lock(iid):
    """One timetable change at a time per institute, so two saves can never both pass the clash check."""
    key, me = f'{iid}:timetable', uid()
    for _ in range(60):
        try:
            await locks.find_one_and_update({'_id': key, 'until': {'$lt': now()}}, {'$set': {'until': now() + 20, 'by': me}}, upsert=True)
            break
        except DuplicateKeyError:
            await asyncio.sleep(0.1)
    else:
        raise HTTPException(503, 'Another timetable change is being saved. Please try again.', headers={'Retry-After': '2'})
    try:
        yield
    finally:
        await locks.update_one({'_id': key, 'by': me}, {'$set': {'until': 0}})


async def holiday_days(iid, first, last):
    out = set()
    async for h in T.calendar.find({'institute_id': iid, 'kind': 'holiday', 'status': 'active', 'start': {'$lte': last}, 'end': {'$gte': first}},
                                   {'_id': 0, 'start': 1, 'end': 1}):
        d, end = date.fromisoformat(max(h['start'], first)), date.fromisoformat(min(h['end'], last))
        while d <= end:
            out.add(d.isoformat()); d += timedelta(days=1)
    return out


def hidden_by_holiday(c, holidays):
    return bool(c.get('series_id')) and not c.get('edited') and c['date'] in holidays


async def find_clashes(iid, cands, skip=()):
    """Every candidate that meets a scheduled class of the same teacher, batch or room at an overlapping time on the same day."""
    if not cands:
        return []
    days = sorted({c['date'] for c in cands})
    ors = [{'teacher_id': {'$in': list({c['teacher_id'] for c in cands})}}, {'batch_id': {'$in': list({c['batch_id'] for c in cands})}}]
    rooms = list({c['room_id'] for c in cands if c.get('room_id')})
    if rooms:
        ors.append({'room_id': {'$in': rooms}})
    rows = await classes.find({'institute_id': iid, 'date': {'$in': days}, 'status': 'scheduled', 'id': {'$nin': list(skip)}, '$or': ors},
                              {'_id': 0}).to_list(50000)
    holidays = await holiday_days(iid, days[0], days[-1])
    by_day = {}
    for r in rows:
        if not hidden_by_holiday(r, holidays):
            by_day.setdefault(r['date'], []).append(r)
    out = []
    for c in cands:
        for e in by_day.get(c['date'], []):
            if e['start'] < c['end'] and c['start'] < e['end']:
                what = [k[:-3] for k in ('teacher_id', 'batch_id', 'room_id') if c.get(k) and c.get(k) == e.get(k)]
                if what:
                    out.append({'date': c['date'], 'start': hm(c['start']), 'end': hm(c['end']), 'what': what,
                                'with': {'id': e['id'], 'start': hm(e['start']), 'end': hm(e['end']), 'batch_id': e['batch_id'],
                                         'subject_id': e['subject_id'], 'teacher_id': e['teacher_id'], 'room_id': e.get('room_id')}})
    return out


async def free_fixes(iid, cands, skip=()):
    """For a clash: rooms and teachers free at every one of these times."""
    if not cands:
        return {}
    days = sorted({c['date'] for c in cands})
    rows = await classes.find({'institute_id': iid, 'date': {'$in': days}, 'status': 'scheduled', 'id': {'$nin': list(skip)}},
                              {'_id': 0, 'date': 1, 'start': 1, 'end': 1, 'teacher_id': 1, 'room_id': 1, 'series_id': 1, 'edited': 1}).to_list(50000)
    holidays = await holiday_days(iid, days[0], days[-1])
    busy_t, busy_r = set(), set()
    for c in cands:
        for e in rows:
            if e['date'] == c['date'] and e['start'] < c['end'] and c['start'] < e['end'] and not hidden_by_holiday(e, holidays):
                busy_t.add(e['teacher_id']); busy_r.add(e.get('room_id'))
    rooms = await T.rooms.find({'institute_id': iid, 'status': 'active', 'id': {'$nin': list(busy_r)}}, {'_id': 0, 'id': 1, 'name': 1}).to_list(50)
    subject = cands[0]['subject_id']
    assigned = set(await T.assignments.distinct('teacher_ids', {'institute_id': iid, 'subject_id': subject}))
    staff = await S.members.find({'institute_id': iid, 'status': 'active', 'role': {'$in': list(S.STAFF)}, 'user_id': {'$nin': list(busy_t)}},
                                 {'_id': 0, 'user_id': 1}).to_list(2000)
    who = await S.names([s['user_id'] for s in staff], iid)
    teachers = sorted(({'id': s['user_id'], 'name': who.get(s['user_id'], 'Member'), 'teaches_subject': s['user_id'] in assigned} for s in staff),
                      key=lambda t: (not t['teaches_subject'], t['name'].lower()))
    return {'rooms': rooms, 'teachers': teachers[:20]}


async def _refuse_clashes(iid, cands, skip=(), dry=False):
    found = await find_clashes(iid, cands, skip)
    if found:
        raise HTTPException(409, {'code': 'timetable_clash', 'message': f'{len(found)} clash{"es" if len(found) > 1 else ""} found. Nothing was saved.',
                                  'clashes': found[:50], 'clash_count': len(found), 'fixes': await free_fixes(iid, cands, skip)})
    if dry:
        return {'saved': False, 'clashes': [], 'classes': len(cands), 'message': f'No clashes in {len(cands)} classes.'}
    return None


async def _check_parts(iid, batch_id, subject_id, teacher_id, room_id):
    await T._active('batches', iid, batch_id)
    await T._active('subjects', iid, subject_id)
    if room_id:
        await T._active('rooms', iid, room_id)
    if not await S.members.find_one({'institute_id': iid, 'user_id': teacher_id, 'status': 'active', 'role': {'$in': list(S.STAFF)}}, {'_id': 1}):
        raise HTTPException(422, 'Pick a teacher who is staff of this institute.')


async def note(iid, u, what, class_ids, detail=''):
    """The change history every timetable change leaves (who, when, what); notices are made from it."""
    await changes.insert_one({'id': uid(), 'institute_id': iid, 'at': now(), 'by': u['id'], 'what': what, 'class_ids': list(class_ids)[:500],
                              'count': len(class_ids), 'detail': detail[:300]})


def _dates(weekdays, first, last):
    out = []
    for w in sorted(set(weekdays)):
        d = first + timedelta(days=(w - first.weekday()) % 7)
        while d <= last:
            out.append((w, d.isoformat())); d += timedelta(days=7)
    return out


def _class(iid, base, day, by, series_id=None):
    return {'id': uid(), 'institute_id': iid, 'series_id': series_id, 'date': day, 'start': base['start'], 'end': base['end'],
            'batch_id': base['batch_id'], 'subject_id': base['subject_id'], 'teacher_id': base['teacher_id'], 'room_id': base.get('room_id'),
            'status': 'scheduled', 'edited': False, 'created_at': now(), 'by': by}


async def _year_end(iid, first):
    y = await T.calendar.find_one({'institute_id': iid, 'kind': 'year'}, {'_id': 0, 'end': 1})
    end = date.fromisoformat(y['end']) if y and y['end'] > first.isoformat() else first + timedelta(days=180)
    return min(end, first + timedelta(days=SERIES_DAYS))


@router.post('/series')
async def add_series(body: NewSeries, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    s, e = _times(body.start, body.end)
    first = _day(body.from_date, 'The first day')
    if first < ist_now().date():
        raise HTTPException(422, 'The first day cannot be in the past.')
    last = _day(body.until, 'The last day') if body.until else await _year_end(iid, first)
    if last < first or (last - first).days > SERIES_DAYS:
        raise HTTPException(422, f'The last day must be after the first, within {SERIES_DAYS} days.')
    await _check_parts(iid, body.batch_id, body.subject_id, body.teacher_id, body.room_id)
    base = {'batch_id': body.batch_id, 'subject_id': body.subject_id, 'teacher_id': body.teacher_id, 'room_id': body.room_id, 'start': s, 'end': e}
    days = _dates(body.weekdays, first, last)
    if not days:
        raise HTTPException(422, 'No class falls between these dates on those days.')
    async with timetable_lock(iid):
        cands = [_class(iid, base, d, u['id']) for _, d in days]
        cands = [c for c in cands if not begun(c)]
        done = await _refuse_clashes(iid, cands, dry=body.dry_run)
        if done:
            return done
        made = []
        for w in sorted(set(body.weekdays)):
            sid = uid()
            await series.insert_one({**base, 'id': sid, 'institute_id': iid, 'weekday': w, 'from': first.isoformat(), 'until': last.isoformat(),
                                     'status': 'active', 'created_at': now(), 'by': u['id']})
            rows = [{**c, 'series_id': sid} for c in cands if date.fromisoformat(c['date']).weekday() == w]
            if rows:
                await classes.insert_many(rows)
            made += [r['id'] for r in rows]
        await note(iid, u, 'classes added', made, f'{len(made)} weekly classes')
    return {'saved': True, 'classes': len(made), 'message': f'{len(made)} classes added to the timetable.'}


@router.post('/once')
async def add_once(body: NewOnce, iid: str = S.IID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    s, e = _times(body.start, body.end)
    _day(body.date)
    await _check_parts(iid, body.batch_id, body.subject_id, body.teacher_id, body.room_id)
    c = _class(iid, {'batch_id': body.batch_id, 'subject_id': body.subject_id, 'teacher_id': body.teacher_id, 'room_id': body.room_id,
                     'start': s, 'end': e}, body.date, u['id'])
    c['edited'] = True  # placed on purpose: a holiday never hides it
    if begun(c):
        raise HTTPException(422, 'This time has already passed.')
    async with timetable_lock(iid):
        done = await _refuse_clashes(iid, [c], dry=body.dry_run)
        if done:
            return done
        await classes.insert_one(dict(c))
        await note(iid, u, 'extra class added', [c['id']], body.date)
    n = await names_of(iid, c)
    await tell(iid, u, c, f"Extra class: {n['what']}", f"{when(c)}, with {n['with']}.")
    return {'saved': True, 'id': c['id'], 'message': 'Class added.'}


async def _class_of(iid, cid):
    c = await classes.find_one({'id': cid, 'institute_id': iid, 'status': {'$in': ['scheduled', 'cancelled']}}, {'_id': 0})
    if not c:
        raise HTTPException(404, 'This class is not in your timetable.')
    return c


@router.patch('/classes/{rid}')
async def edit(body: Edit, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    c = await _class_of(iid, rid)
    if begun(c):
        raise HTTPException(409, 'This class has already begun, so it stays as it was.')
    if c['status'] != 'scheduled':
        raise HTTPException(409, 'Bring the class back first, then change it.')
    change = {k: getattr(body, k) for k in ('teacher_id', 'subject_id', 'room_id') if getattr(body, k)}
    if body.no_room:
        change['room_id'] = None
    if body.start or body.end:
        change['start'], change['end'] = _times(body.start or hm(c['start']), body.end or hm(c['end']))
    scope = body.scope if c.get('series_id') else 'one'
    if body.date:
        if scope != 'one':
            raise HTTPException(422, 'Move a single class to another day with "only this class".')
        _day(body.date); change['date'] = body.date
        if body.date != c['date']:
            change['orig_date'] = c.get('orig_date') or c['date']
    new = {**c, **change}
    await _check_parts(iid, new['batch_id'], new['subject_id'], new['teacher_id'], new.get('room_id'))
    if not change:
        return {'saved': False, 'message': 'Nothing changed.'}
    async with timetable_lock(iid):
        if scope == 'one':
            if begun(new):
                raise HTTPException(422, 'The new time has already passed.')
            done = await _refuse_clashes(iid, [new], skip=[rid], dry=body.dry_run)
            if done:
                return done
            await classes.update_one({'id': rid, 'institute_id': iid, 'status': 'scheduled'}, {'$set': {**change, 'edited': True, 'changed_at': now(), 'changed_by': u['id']}})
            await note(iid, u, 'class changed', [rid], ', '.join(sorted(change)))
            n = await names_of(iid, new)
            await tell(iid, u, new, f"{n['what']} on {day_text(c['date'])} has changed", f"Now {when(new)}, with {n['with']}.", [c['teacher_id']])
            return {'saved': True, 'classes': 1, 'message': 'This class is changed.'}
        return await _edit_series(iid, u, c, change, scope, body.dry_run)


def handled_alone(c):
    """A class someone already dealt with by itself (cancelled, moved, substituted, waiting for cover): a series change leaves it as it is."""
    return c['status'] == 'cancelled' or bool(c.get('edited') or c.get('substitute_for') or c.get('uncovered'))


async def _edit_series(iid, u, c, change, scope, dry):
    s = await series.find_one({'id': c['series_id'], 'institute_id': iid}, {'_id': 0})
    rows = await classes.find({'institute_id': iid, 'series_id': s['id'], 'status': {'$in': ['scheduled', 'cancelled']},
                               'date': {'$gte': c['date'] if scope == 'future' else ist_now().date().isoformat()}}, {'_id': 0}).to_list(1000)
    rows = [o for o in rows if not begun(o)]
    old = [o for o in rows if not handled_alone(o)]
    kept = [o for o in rows if handled_alone(o)]
    if not old:
        raise HTTPException(409, 'Every class of this series still to come was changed one by one. Change those one at a time.')
    first = min(o['date'] for o in rows)
    base = {**{k: s[k] for k in ('batch_id', 'subject_id', 'teacher_id', 'room_id', 'start', 'end')}, **change}
    cands = [_class(iid, base, d, u['id']) for _, d in _dates([s['weekday']], date.fromisoformat(first), date.fromisoformat(s['until']))]
    off = {o.get('orig_date') or o['date'] for o in kept}
    cands = [x for x in cands if not begun(x) and x['date'] not in off]
    skip = [o['id'] for o in old]
    done = await _refuse_clashes(iid, cands, skip=skip, dry=dry)
    if done:
        return done
    sid = uid()
    await series.insert_one({**s, **base, 'id': sid, 'from': first, 'parent_id': s['id'], 'created_at': now(), 'by': u['id']})
    cut = (date.fromisoformat(first) - timedelta(days=1)).isoformat()
    await series.update_one({'id': s['id']}, {'$set': {'until': cut, 'status': 'ended' if cut < s['from'] else 'active', 'split_to': sid}})
    await classes.update_many({'id': {'$in': skip}, 'status': 'scheduled'}, {'$set': {'status': 'removed', 'replaced_by_series': sid, 'removed_at': now()}})
    await classes.update_many({'id': {'$in': [k['id'] for k in kept]}}, {'$set': {'series_id': sid}})
    rows = [{**x, 'series_id': sid} for x in cands]
    if rows:
        await classes.insert_many(rows)
    await note(iid, u, 'classes changed', [r['id'] for r in rows], f'{len(rows)} classes from {first}: ' + ', '.join(sorted(change)))
    if rows:
        n = await names_of(iid, rows[0])
        await N.auto(iid, u, f"{n['what']}: weekly class changes from {day_text(rows[0]['date'])}",
                     f"Every {date.fromisoformat(rows[0]['date']):%A}, {t12(rows[0]['start'])} to {t12(rows[0]['end'])}, with {n['with']}.",
                     [s['batch_id']], [s['teacher_id'], base['teacher_id']], [r['id'] for r in rows[:50]])
    alone = f' {len(kept)} classes changed one by one earlier stay as they are.' if kept else ''
    return {'saved': True, 'classes': len(rows), 'kept': len(kept),
            'message': f'{len(rows)} classes changed from {first} on. Past classes stay as they were.{alone}'}


@router.post('/classes/{rid}/cancel')
async def cancel(body: Reason, iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    c = await _class_of(iid, rid)
    if begun(c):
        raise HTTPException(409, 'This class has already begun, so it stays as it was.')
    done = await classes.update_one({'id': rid, 'institute_id': iid, 'status': 'scheduled'},
                                    {'$set': {'status': 'cancelled', 'cancel_reason': S.text(body.reason), 'cancelled_at': now(), 'cancelled_by': u['id']}})
    if done.modified_count:
        await note(iid, u, 'class cancelled', [rid], S.text(body.reason))
        n = await names_of(iid, c)
        await tell(iid, u, c, f"{n['what']} on {day_text(c['date'])} is cancelled", f"{when(c)}. Reason: {S.text(body.reason)}")
    return {'message': 'Class cancelled. Its batch sees the reason.'}


@router.post('/classes/{rid}/restore')
async def restore(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    c = await _class_of(iid, rid)
    if c['status'] != 'cancelled' or begun(c):
        raise HTTPException(409, 'Only a cancelled class still to come can come back.')
    async with timetable_lock(iid):
        await _refuse_clashes(iid, [c], skip=[rid])
        await classes.update_one({'id': rid, 'status': 'cancelled'}, {'$set': {'status': 'scheduled', 'restored_at': now(), 'restored_by': u['id']},
                                                                   '$unset': {'cancel_reason': ''}})
        await note(iid, u, 'class back on', [rid])
    n = await names_of(iid, c)
    await tell(iid, u, c, f"{n['what']} on {day_text(c['date'])} is back on", f"{when(c)}, with {n['with']}.")
    return {'message': 'The class is back on.'}


@router.post('/series/{rid}/end')
async def end_series(iid: str = S.IID, rid: str = S.RID, u=Depends(S.account)):
    await S.need(iid, u, S.MANAGE)
    s = await series.find_one({'id': rid, 'institute_id': iid, 'status': 'active'}, {'_id': 0})
    if not s:
        raise HTTPException(404, 'This weekly class is not running.')
    async with timetable_lock(iid):
        ahead = [c['id'] for c in await classes.find({'institute_id': iid, 'series_id': rid, 'status': {'$in': ['scheduled', 'cancelled']}},
                                                     {'_id': 0, 'id': 1, 'date': 1, 'start': 1}).to_list(1000) if not begun(c)]
        await classes.update_many({'id': {'$in': ahead}}, {'$set': {'status': 'removed', 'removed_at': now(), 'removed_by': u['id']}})
        await series.update_one({'id': rid}, {'$set': {'status': 'ended', 'until': ist_now().date().isoformat(), 'ended_at': now(), 'ended_by': u['id']}})
        await note(iid, u, 'weekly class ended', ahead)
    if ahead:
        n = await names_of(iid, s)
        await N.auto(iid, u, f"{n['what']}: the weekly class on {['Mondays', 'Tuesdays', 'Wednesdays', 'Thursdays', 'Fridays', 'Saturdays', 'Sundays'][s['weekday']]} has ended",
                     f'{len(ahead)} classes still to come are taken off the timetable.', [s['batch_id']], [s['teacher_id']], ahead[:50])
    return {'message': f'Weekly class ended. {len(ahead)} classes to come are taken off; past classes stay.'}


@router.get('/week')
async def week(iid: str = S.IID, start: str = Query(pattern=DAY), batch: Optional[str] = Query(None, pattern=ID),
               teacher: Optional[str] = Query(None, pattern=ID), room: Optional[str] = Query(None, pattern=ID), u=Depends(S.account)):
    _, m = await S.need(iid, u)
    if m['role'] == 'accounts':
        raise HTTPException(403, 'Accounts staff see fees only.')
    first = _day(start)
    days = [(first + timedelta(days=i)).isoformat() for i in range(7)]
    find = {'institute_id': iid, 'date': {'$in': days}, 'status': {'$in': ['scheduled', 'cancelled']}}
    if m['role'] == 'student':
        mine = await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': u['id'], 'status': 'active'})
        find['batch_id'] = {'$in': [b for b in mine if not batch or b == batch]}
    elif batch:
        find['batch_id'] = batch
    if teacher and m['role'] != 'student':
        find['teacher_id'] = teacher
    if room and m['role'] != 'student':
        find['room_id'] = room
    rows = await classes.find(find, {'_id': 0}).sort([('date', 1), ('start', 1)]).to_list(5000)
    holidays = await holiday_days(iid, days[0], days[-1])
    hol_names = await T.calendar.find({'institute_id': iid, 'kind': 'holiday', 'status': 'active', 'start': {'$lte': days[-1]}, 'end': {'$gte': days[0]}},
                                      {'_id': 0, 'name': 1, 'start': 1, 'end': 1}).to_list(50)
    out = await views(iid, rows, holidays)
    return {'days': days, 'today': ist_now().date().isoformat(), 'classes': out, 'holidays': hol_names, 'can_manage': m['role'] in S.MANAGE}


async def views(iid, rows, holidays=frozenset()):
    """Classes as screens show them: names instead of ids, and the state of the day (scheduled, cancelled, holiday)."""
    names = {}
    for kind, key in (('batches', 'batch_id'), ('subjects', 'subject_id'), ('rooms', 'room_id')):
        ids = list({r.get(key) for r in rows if r.get(key)})
        names[kind] = {x['id']: x['name'] for x in await T.coll(kind).find({'institute_id': iid, 'id': {'$in': ids}}, {'_id': 0, 'id': 1, 'name': 1}).to_list(len(ids) or 1)}
    who = await S.names({r['teacher_id'] for r in rows} | {r.get('substitute_for') for r in rows}, iid)
    out = []
    for r in rows:
        state = 'holiday' if r['status'] == 'scheduled' and hidden_by_holiday(r, holidays) else r['status']
        out.append({'id': r['id'], 'series_id': r.get('series_id'), 'date': r['date'], 'start': hm(r['start']), 'end': hm(r['end']), 'state': state,
                    'edited': bool(r.get('edited') and r.get('series_id')), 'cancel_reason': r.get('cancel_reason'), 'begun': begun(r),
                    'uncovered': bool(r.get('uncovered')), 'substitute': bool(r.get('substitute_for')),
                    'instead_of': who.get(r['substitute_for']) if r.get('substitute_for') else None,
                    'marked': bool(r.get('attendance_at')), 'attendance_count': r.get('attendance_count'), 'topic': r.get('topic') or '',
                    'files': r.get('files', []),
                    'batch': {'id': r['batch_id'], 'name': names['batches'].get(r['batch_id'], '')},
                    'subject': {'id': r['subject_id'], 'name': names['subjects'].get(r['subject_id'], '')},
                    'teacher': {'id': r['teacher_id'], 'name': who.get(r['teacher_id'], 'Teacher')},
                    'room': {'id': r.get('room_id'), 'name': names['rooms'].get(r.get('room_id'), '')} if r.get('room_id') else None})
    return out


async def indexes():
    c = SafeIndexes(classes)
    await c.create_index('id', unique=True)
    await c.create_index([('institute_id', 1), ('date', 1), ('status', 1), ('start', 1)])
    await c.create_index([('institute_id', 1), ('teacher_id', 1), ('date', 1)])
    await c.create_index([('institute_id', 1), ('batch_id', 1), ('date', 1)])
    await c.create_index([('institute_id', 1), ('room_id', 1), ('date', 1)], sparse=True)
    await c.create_index([('institute_id', 1), ('series_id', 1), ('date', 1)])
    s = SafeIndexes(series)
    await s.create_index('id', unique=True)
    await s.create_index([('institute_id', 1), ('batch_id', 1), ('status', 1)])
    await SafeIndexes(changes).create_index([('institute_id', 1), ('at', -1)])
