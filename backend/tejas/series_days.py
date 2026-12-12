"""The home series' days — ONE source of truth (Phase 55, root decision): a DB schedule seeded once from the LOCAL placeholders (series_const),
then changed only by the owner's date editor. Hub, streak, /my-days, insights, the Home banner words and the leaderboard days all read it here.
Placeholder dates show "TBC" until the owner's first save. After a day has opened (today and past) it is locked; every edit is audited."""
import re
import time as _time
from datetime import date, datetime
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from . import series_const as SC
from .auth import owner
from .canonical import database_now
from .db import audit, db, sets

router = APIRouter(prefix='/api', tags=['All India series days'])
schedule = db.tejas_series_schedule
history = db.tejas_series_date_audit
CLOSE, MINUTES = '23:59', 180
IST = ZoneInfo('Asia/Kolkata')
_seed = [(SC.FIRST.fromordinal(SC.FIRST.toordinal() + i)).isoformat() for i in range(SC.TOTAL)]
CUR = {'dates': _seed, 'placeholder': SC.PLACEHOLDER, 'open_time': '00:01', 'last_start': '20:59', 'close_time': CLOSE, 'version': 0, 'read_at': 0.0}


def dates():
    return list(CUR['dates'])


def first():
    return date.fromisoformat(CUR['dates'][0])


def last():
    return date.fromisoformat(CUR['dates'][-1])


def total():
    return len(CUR['dates'])


def day_no(iso):
    return CUR['dates'].index(iso) + 1 if iso in CUR['dates'] else None


def placeholder():
    return bool(CUR['placeholder'])


def times():
    return {k: CUR[k] for k in ('open_time', 'last_start', 'close_time')}


def words():
    """The date words the website shows (Home banner, explainer, hub); placeholder dates say so."""
    a, b = first(), last()
    span = f'{a.day} {a:%b} {a.year} – {b.day} {b:%b} {b.year}' if a.year != b.year else f'{a.day} {a:%b} – {b.day} {b:%b} {b.year}'
    return {'days': total(), 'dates': span + (' (dates to be confirmed)' if placeholder() else ''), 'start': f'{a.day} {a:%B %Y}',
            'start_short': f'{a.day} {a:%b}', 'dates_short': f'{a.day} {a:%b} – {b.day} {b:%b}', 'placeholder': placeholder()}


def _take(doc):
    CUR.update({k: doc[k] for k in ('dates', 'placeholder', 'open_time', 'last_start', 'close_time', 'version') if k in doc}, read_at=_time.monotonic())


async def load():
    """Start (and after every edit): the schedule from the DB, seeded once from the LOCAL placeholders."""
    await schedule.update_one({'_id': SC.ID}, {'$setOnInsert': {'dates': _seed, 'placeholder': SC.PLACEHOLDER, 'open_time': '00:01', 'last_start': '20:59',
                                                                'close_time': CLOSE, 'version': 1, 'seeded_from': 'site.json series'}}, upsert=True)
    _take(await schedule.find_one({'_id': SC.ID}))


async def fresh():
    """Every surface reads through this: at most 3 s old (one process edits it at once; another process catches up within 3 s)."""
    if _time.monotonic() - CUR['read_at'] > 3:
        doc = await schedule.find_one({'_id': SC.ID})
        if doc:
            _take(doc)
        else:
            await load()


def minutes_of(t):
    h, m = map(int, t.split(':'))
    return h * 60 + m


def last_start_for(close=CLOSE, minutes=MINUTES):
    m = minutes_of(close) - minutes
    return f'{m // 60:02d}:{m % 60:02d}'


class DatesIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    dates: list[str] = Field(min_length=1, max_length=120)
    last_start: str | None = Field(default=None, pattern=r'^\d{2}:\d{2}$')
    version: int | None = None   # the version the owner's screen was opened on: a stale save (another tab saved first) is refused


def _check(new, last_start):
    if not all(re.fullmatch(r'\d{4}-\d{2}-\d{2}', d or '') for d in new):
        raise HTTPException(422, 'Every day needs a real date (YYYY-MM-DD).')
    try:
        parsed = [date.fromisoformat(d) for d in new]
    except ValueError:
        raise HTTPException(422, 'Every day needs a real date (YYYY-MM-DD).') from None
    if any(b <= a for a, b in zip(parsed, parsed[1:])):
        raise HTTPException(422, 'Days must go forward: each date after the one before, no date twice.')
    if minutes_of(last_start) <= minutes_of(CUR['open_time']):
        raise HTTPException(422, 'The last start time must come after the opening time.')
    if minutes_of(last_start) + MINUTES > minutes_of(CLOSE):
        raise HTTPException(422, f'A start at {last_start} would run past the close ({CLOSE} IST): every starter keeps the full {MINUTES} minutes, so the last start is {last_start_for()} at the latest.')


async def _locks(old, t):
    from .live_series import window
    return {i: f'Day {i + 1} ({d}) has already opened, so its date is locked.' for i, d in enumerate(old) if t >= window(d)['opens_at']}


@router.get('/admin/master/series/{sid}/dates')
async def editor(sid: str, u=Depends(owner)):
    _home(sid)
    await fresh()
    t = await database_now()
    locks = await _locks(CUR['dates'], t)
    rows = await history.find({'series_id': SC.ID}, {'_id': 0}).sort([('at', -1), ('_id', -1)]).limit(50).to_list(50)
    return {'series_id': SC.ID, 'days': [{'day': i + 1, 'date': d, 'locked': i in locks, 'reason': locks.get(i)} for i, d in enumerate(CUR['dates'])],
            **times(), 'minutes': MINUTES, 'latest_start': last_start_for(), 'placeholder': placeholder(), 'words': words(), 'version': CUR['version'], 'audit': rows}


def _home(sid):
    if sid != SC.ID:
        raise HTTPException(404, 'This date editor is for the home All India series.')


@router.put('/admin/master/series/{sid}/dates')
async def save(sid: str, body: DatesIn, u=Depends(owner)):
    _home(sid)
    from .live_series import window
    from .series_admin import unassign_set, series_cfg
    await load()
    if body.version is not None and body.version != CUR['version']:
        raise HTTPException(409, 'These dates were changed in another window. Open the dates again to see the latest, then save.')
    old, new = dates(), list(body.dates)
    last_start = body.last_start or CUR['last_start']
    _check(new, last_start)
    t = await database_now()
    locks = await _locks(old, t)
    for i, reason in locks.items():
        if i >= len(new) or new[i] != old[i]:
            raise HTTPException(409, reason + ' Only future days can be edited after the series starts.')
    for i, d in enumerate(new):
        if i not in locks and t >= window(d)['opens_at']:
            raise HTTPException(409, f'Day {i + 1} cannot move to {d}: that day has already opened. Choose a future date.')
    changes = [{'day': i + 1, 'old': old[i] if i < len(old) else None, 'new': new[i] if i < len(new) else None}
               for i in range(max(len(old), len(new))) if (old[i] if i < len(old) else None) != (new[i] if i < len(new) else None)]
    cleared = placeholder()
    if not changes and last_start == CUR['last_start'] and not cleared:
        raise HTTPException(422, 'Nothing to change.')
    w_new = lambda d: window(d, {'open_time': CUR['open_time'], 'last_start': last_start, 'close_time': CLOSE})   # noqa: E731
    cfg = await series_cfg(sid)
    moved = 0
    plan = []   # read every paper first, then move each by its own id (a swap of days never collides)
    for c in changes:
        if not c['old']:
            continue
        for s in await sets.find({'series_id': sid, 'series_date': c['old']}, {'_id': 0, 'id': 1}).to_list(10):
            plan.append(('set', s['id'], c['new']))
        for m in await db.tejas_book_mocks.find({'series_id': sid, 'series_date': c['old'], 'set_id': None}, {'_id': 1}).to_list(10):
            plan.append(('mock', m['_id'], c['new']))
    for kind, key, day in plan:   # first the papers whose day is removed, then every moving paper to a unique holding value, then each to its day
        if kind == 'set' and not day:
            await unassign_set(cfg, key, u); moved += 1
    for kind, key, day in plan:   # (the unique day index never sees two papers on one date, whatever the order of the moves)
        if kind == 'set' and day:
            await sets.update_one({'id': key, 'series_id': sid}, {'$set': {'series_date': 'moving:' + key}})
        elif kind == 'mock':
            await db.tejas_book_mocks.update_one({'_id': key}, {'$set': {'series_date': 'moving:' + str(key)}})
    for kind, key, day in plan:
        if kind == 'set' and day:
            nw = w_new(day)
            await sets.update_one({'id': key, 'series_id': sid}, {'$set': {'series_date': day, 'series_window': nw, 'start_at': nw['opens_at'], 'end_at': nw['closes_at']}, '$inc': {'revision': 1}})
        elif kind == 'mock':
            await db.tejas_book_mocks.update_one({'_id': key}, {'$set': {'series_date': day, 'release_at': w_new(day)['opens_at'] if day else None,
                                                                          **({} if day else {'series_id': None, 'publish_requested': False})}, '$inc': {'revision': 1}})
    if last_start != CUR['last_start']:
        for s in await sets.find({'series_id': sid, 'series_date': {'$in': [d for i, d in enumerate(new) if i not in locks]}}, {'_id': 0, 'id': 1, 'series_date': 1}).to_list(None):
            nw = w_new(s['series_date'])
            await sets.update_one({'id': s['id']}, {'$set': {'series_window': nw, 'end_at': nw['closes_at']}, '$inc': {'revision': 1}})
    await schedule.update_one({'_id': SC.ID}, {'$set': {'dates': new, 'placeholder': False, 'last_start': last_start, 'updated_at': t, 'updated_by': u['id']}, '$inc': {'version': 1}})
    from .series_admin import series
    await series.update_one({'_id': sid}, {'$set': {'first_date': new[0], 'days': len(new), 'placeholder_dates': False, 'last_start': last_start}})
    entry = {'series_id': SC.ID, 'at': t, 'when': datetime.fromtimestamp(t, IST).isoformat(), 'by': u['id'], 'by_email': u.get('email'), 'changes': changes,
             'last_start': last_start, 'placeholder_cleared': cleared}
    await history.insert_one({**entry})
    await audit(u['id'], 'Series dates changed', sid, '; '.join(f"day {c['day']}: {c['old']} → {c['new']}" for c in changes) + (' (TBC cleared)' if cleared else ''))
    await load()
    return {'message': 'Dates saved.' + (' TBC is cleared.' if cleared else '') + (f' {moved} paper(s) lost their day.' if moved else ''),
            'changes': changes, 'placeholder': False, 'words': words(), 'version': CUR['version']}


@router.get('/series/all-india-jee/days')
async def public_days(response: Response):
    """The series' days and date words — public, the same for everyone (no personal data), cached briefly."""
    await fresh()
    response.headers['Cache-Control'] = 'public, max-age=30'
    return {'series_id': SC.ID, 'days': [{'day': i + 1, 'date': d} for i, d in enumerate(CUR['dates'])], **times(), 'words': words(),
            'placeholder': placeholder(), 'version': CUR['version']}


SC.alias(router)
