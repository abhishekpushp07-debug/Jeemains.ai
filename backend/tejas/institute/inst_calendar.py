"""Run Your Institute, Phase 2 pocket 6b: calendar export (Super Admin switch "workload"). A member downloads his classes as an .ics file,
or makes a private subscribe link that Google Calendar, iPhone or Outlook refresh by themselves. The link holds a random secret; only its
hash is stored, so it is shown once; making a new link stops the old one, and "Stop" ends it. "My classes": a student's batches, or the
classes a staff member teaches. "All classes": the owner, managers, counsellor and front desk. From 14 days back to 90 days ahead, holidays
as all-day events, cancelled classes marked cancelled. The feed shows class times, subjects, batches, teachers and rooms; nothing else."""
import hashlib
import secrets
from datetime import date, datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response

from ..db import SafeIndexes, db, now, uid
from ..request_contracts import Payload
from . import inst_people as PE
from . import inst_setup as T
from . import inst_store as S
from . import inst_timetable as TT

router = APIRouter(tags=['Run Your Institute'])
feeds = db.tejas_inst_cal_feeds
_MEMBER = 'institute_member_own_calendar_scope_checked'
CONTRACTS = {
    'inst_calendar.calendar_state': (_MEMBER, 'normal', 'read'),
    'inst_calendar.make_link': (_MEMBER, 'control', 'replaces_own_previous_link'),
    'inst_calendar.stop_link': (_MEMBER, 'control', 'soft_stop_own_link'),
    'inst_calendar.calendar_file': (_MEMBER, 'normal', 'read'),
    'inst_calendar.feed': ('public_secret_link_own_schedule_only', 'normal', 'read'),
}
ROLES = ('owner', 'manager', 'teacher', 'student', 'counsellor', 'front_desk')
BACK, AHEAD, MAX_EVENTS = 14, 90, 4000
TOKEN = r'^[A-Za-z0-9_-]{40,60}$'
Scope = Literal['mine', 'all']


class Link(Payload):
    scope: Scope = 'mine'


MODELS = {'inst_calendar.make_link': Link}


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


async def _member(iid, u):
    await S.need_part('workload')
    return await S.need(iid, u, ROLES)


def _check_scope(m, scope):
    if scope == 'all' and m['role'] not in S.OFFICE:
        raise HTTPException(403, 'All classes are for the owner, managers, counsellor and front desk. Choose My classes.')


# ------------------------------------------------------------------ building the .ics

def _esc(v):
    return (v or '').replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\r', '').replace('\n', '\\n')


def _fold(line):
    out, cur, size = [], '', 0
    for ch in line:
        n = len(ch.encode())
        if size + n > 74:
            out.append(cur); cur, size = ' ', 1
        cur += ch; size += n
    return '\r\n'.join(out + [cur])


def _utc(day, mins):
    d = date.fromisoformat(day)
    return (datetime(d.year, d.month, d.day, tzinfo=TT.IST) + timedelta(minutes=mins)).astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')


async def build(inst, m, user_id, scope):
    iid, today = inst['id'], TT.ist_now().date()
    a, z = (today - timedelta(days=BACK)).isoformat(), (today + timedelta(days=AHEAD)).isoformat()
    q = {'institute_id': iid, 'date': {'$gte': a, '$lte': z}, 'status': {'$in': ['scheduled', 'cancelled']}}
    if scope == 'mine':
        if m['role'] == 'student':
            q['batch_id'] = {'$in': await PE.enrol.distinct('batch_id', {'institute_id': iid, 'user_id': user_id, 'status': 'active'})}
        else:
            q['teacher_id'] = user_id
    rows = await TT.classes.find(q, {'_id': 0}).sort([('date', 1), ('start', 1)]).to_list(MAX_EVENTS)
    holidays = await TT.holiday_days(iid, a, z)
    names = {k: {x['id']: x['name'] async for x in getattr(T, k).find({'institute_id': iid}, {'_id': 0, 'id': 1, 'name': 1})} for k in ('subjects', 'batches', 'rooms')}
    teachers = await S.names([c['teacher_id'] for c in rows], iid)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    who = 'my classes' if scope == 'mine' else 'all classes'
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//JeeLive.ai//Run Your Institute//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
             f"X-WR-CALNAME:{_esc(inst['name'])} ({who})", 'X-WR-TIMEZONE:Asia/Kolkata', 'REFRESH-INTERVAL;VALUE=DURATION:PT6H', 'X-PUBLISHED-TTL:PT6H']
    for c in rows:
        if TT.hidden_by_holiday(c, holidays):
            continue
        subject, batch = names['subjects'].get(c['subject_id'], 'Class'), names['batches'].get(c['batch_id'], 'Batch')
        gone = c['status'] == 'cancelled'
        desc = f"Teacher: {teachers.get(c['teacher_id'], 'Teacher')}" + (f"\nTopic: {c['topic']}" if c.get('topic') else '') + (
            f"\nCancelled: {c.get('cancel_reason') or ''}" if gone else '')
        lines += ['BEGIN:VEVENT', f"UID:{c['id']}@jeelive.ai", f'DTSTAMP:{stamp}', f"DTSTART:{_utc(c['date'], c['start'])}", f"DTEND:{_utc(c['date'], c['end'])}",
                  f"SUMMARY:{'Cancelled: ' if gone else ''}{_esc(subject)} · {_esc(batch)}", f'DESCRIPTION:{_esc(desc)}']
        if names['rooms'].get(c.get('room_id')):
            lines.append(f"LOCATION:{_esc(names['rooms'][c['room_id']])}")
        lines += ['STATUS:CANCELLED' if gone else 'STATUS:CONFIRMED', 'END:VEVENT']
    async for h in T.calendar.find({'institute_id': iid, 'kind': 'holiday', 'status': 'active', 'start': {'$lte': z}, 'end': {'$gte': a}}, {'_id': 0}):
        after = (date.fromisoformat(h['end']) + timedelta(days=1)).strftime('%Y%m%d')
        lines += ['BEGIN:VEVENT', f"UID:holiday-{h.get('id') or h['start']}@jeelive.ai", f'DTSTAMP:{stamp}', f"DTSTART;VALUE=DATE:{h['start'].replace('-', '')}",
                  f'DTEND;VALUE=DATE:{after}', f"SUMMARY:Holiday: {_esc(h.get('name') or 'Holiday')}", 'TRANSP:TRANSPARENT', 'END:VEVENT']
    lines.append('END:VCALENDAR')
    return ('\r\n'.join(_fold(x) for x in lines) + '\r\n').encode()


def _ics(raw, name):
    safe = ''.join(ch if ch.isalnum() or ch in ' ._()-' else '_' for ch in name)[:80]
    return Response(raw, media_type='text/calendar; charset=utf-8', headers={'Content-Disposition': f'attachment; filename="{safe}.ics"', 'Cache-Control': 'private, no-store'})


# ------------------------------------------------------------------ routes

@router.get('/api/institutes/{iid}/calendar')
async def calendar_state(iid: str = S.IID, u=Depends(S.account)):
    _, m = await _member(iid, u)
    f = await feeds.find_one({'institute_id': iid, 'user_id': u['id'], 'status': 'active'}, {'_id': 0, 'scope': 1, 'created_at': 1})
    return {'link': f, 'can_all': m['role'] in S.OFFICE}


@router.post('/api/institutes/{iid}/calendar/link')
async def make_link(body: Link, iid: str = S.IID, u=Depends(S.account)):
    _, m = await _member(iid, u)
    _check_scope(m, body.scope)
    token, t = secrets.token_urlsafe(36), now()
    await feeds.update_many({'institute_id': iid, 'user_id': u['id'], 'status': 'active'}, {'$set': {'status': 'replaced', 'ended_at': t}})
    await feeds.insert_one({'id': uid(), 'institute_id': iid, 'user_id': u['id'], 'scope': body.scope, 'token_hash': _hash(token), 'status': 'active', 'created_at': t})
    return {'path': f'/api/calendar/{token}.ics', 'scope': body.scope, 'message': 'Your private calendar link is ready. Any older link has stopped.'}


@router.post('/api/institutes/{iid}/calendar/stop')
async def stop_link(iid: str = S.IID, u=Depends(S.account)):
    await _member(iid, u)
    r = await feeds.update_many({'institute_id': iid, 'user_id': u['id'], 'status': 'active'}, {'$set': {'status': 'stopped', 'ended_at': now()}})
    if not r.modified_count:
        raise HTTPException(409, 'You have no calendar link to stop.')
    return {'message': 'Stopped. Calendars using that link get nothing new.'}


@router.get('/api/institutes/{iid}/calendar/file.ics')
async def calendar_file(iid: str = S.IID, scope: Scope = Query('mine'), u=Depends(S.account)):
    inst, m = await _member(iid, u)
    _check_scope(m, scope)
    return _ics(await build(inst, m, u['id'], scope), f"{inst['name']} classes")


@router.api_route('/api/calendar/{token}.ics', methods=['GET', 'HEAD'])
async def feed(token: str = Path(pattern=TOKEN)):
    """The subscribe link: works only while the link, the membership, the institute and the switch are all still on."""
    s = await S.settings()
    f = s['parts']['workload'] and await feeds.find_one({'token_hash': _hash(token), 'status': 'active'}, {'_id': 0})
    f = f and await S.open_for({'id': f['user_id']}) and f
    inst = f and await S.institutes.find_one({'id': f['institute_id'], 'status': 'active'}, {'_id': 0})
    m = inst and await S.members.find_one({'institute_id': f['institute_id'], 'user_id': f['user_id'], 'status': 'active'}, {'_id': 0})
    if not m or m['role'] not in ROLES or (m['role'] in S.OFFICE_ROLES and not s['parts']['roles']) or (f['scope'] == 'all' and m['role'] not in S.OFFICE):
        raise HTTPException(404, 'This calendar link is not open.')
    return _ics(await build(inst, m, f['user_id'], f['scope']), f"{inst['name']} classes")


async def indexes():
    f = SafeIndexes(feeds)
    await f.create_index('token_hash', unique=True)
    await f.create_index([('institute_id', 1), ('user_id', 1), ('status', 1)])
