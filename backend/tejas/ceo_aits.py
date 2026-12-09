"""JLive Command feed, AITS day by day: every day of the live series, one day's summary, its full learner list (100 a page, no cap)
and a private search (the term is sent in the body, never in the address). Ranks are exactly the ones students see."""
import re
from datetime import datetime, timedelta
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import Field, field_validator
from .ceo import DATE, cached, day_of
from .db import attempts, db, now
from .live_series import FIRST, IST, SERIES_ID, TOTAL, phase, set_window, window
from .request_contracts import Payload
from . import ceo_feed as F

router = APIRouter(prefix='/api/ceo/v1/aits', tags=['JLive Command feed (read-only)'])
DAYS = [(FIRST + timedelta(days=i)).isoformat() for i in range(TOTAL)]
STATE = {'upcoming': 'upcoming', 'live': 'open', 'start_closed': 'open', 'ended': 'closed', 'archive': 'closed'}
SORTS = {'rank': [('summary.score', -1), ('submitted_at', 1), ('id', 1)], 'newest': [('started_at', -1), ('id', 1)]}
STATUS = {'in_progress': {'status': 'active'}, 'submitted': {'status': 'completed', 'grading_status': {'$nin': ['ready', 'failed']}},
          'graded': {'status': 'completed', 'grading_status': 'ready'}, 'grading_failed': {'status': 'completed', 'grading_status': 'failed'}}


def ist(ts):
    return datetime.fromtimestamp(ts, IST).isoformat(timespec='seconds') if ts else None


async def paper_of(d):
    return await db.tejas_sets.find_one({'series_id': SERIES_ID, 'series_date': d}, {'_id': 0, 'id': 1, 'title': 1, 'status': 1, 'revision': 1,
                                                                                      'version': 1, 'series_window': 1, 'series_date': 1})


def day_view(i, d, s, t):
    w = set_window(s) if s else window(d)
    ready = bool(s and s.get('status') == 'published')
    p = phase(d, t, w)
    return {'day': i + 1, 'date': d, 'future': d > day_of(t).isoformat(),
            'paper': {'set_id': s['id'], 'title': s.get('title'), 'version': s.get('version'), 'revision': s.get('revision'), 'published': ready} if s else None,
            'opens_at_utc': F.utc(w['opens_at']), 'last_start_at_utc': F.utc(w['last_start_at']), 'closes_at_utc': F.utc(w['closes_at']),
            'opens_at_ist': ist(w['opens_at']), 'last_start_at_ist': ist(w['last_start_at']), 'closes_at_ist': ist(w['closes_at']),
            'state': STATE[p] if ready else 'paper_not_ready', 'new_starts_open': ready and p == 'live'}


def the_day(d):
    if d not in DAYS:
        raise HTTPException(404, 'This date is not a day of the All India series.')
    return d


def base(d, out):
    return {**F.SCOPE, 'series_id': SERIES_ID, 'series_date': d, 'mode': 'series_live', 'parent_attempt': None, 'user_id': {'$nin': out}}


@router.get('/runs')
async def runs(_=Depends(F.feed)):
    t = now()
    papers = {s['series_date']: s async for s in db.tejas_sets.find({'series_id': SERIES_ID, 'series_date': {'$in': DAYS}},
              {'_id': 0, 'id': 1, 'title': 1, 'status': 1, 'revision': 1, 'version': 1, 'series_window': 1, 'series_date': 1})}
    return F.envelope({'series_id': SERIES_ID, 'title': 'All India JEE Mains Test Series', 'timezone': 'Asia/Kolkata', 'first_date': DAYS[0],
                       'last_date': DAYS[-1], 'today': day_of(t).isoformat(), 'days': [day_view(i, d, papers.get(d), t) for i, d in enumerate(DAYS)]},
                      coverage=DAYS[0])


async def _summary(d):
    t, out = now(), await F.outside()
    s = await paper_of(d)
    view = day_view(DAYS.index(d), d, s, t)
    if view['future']:
        return {**view, 'evidence': 'not_available', 'reason': 'This day is in the future.'}
    g = {'_id': None, 'people': {'$addToSet': '$user_id'}, 'attempts': {'$sum': 1}}
    for name, cond in (('submitted', {'$eq': ['$status', 'completed']}),
                       ('ready', {'$and': [{'$eq': ['$status', 'completed']}, {'$eq': ['$grading_status', 'ready']}]}),
                       ('failed', {'$and': [{'$eq': ['$status', 'completed']}, {'$eq': ['$grading_status', 'failed']}]})):
        g[name] = {'$addToSet': {'$cond': [cond, '$user_id', '$$REMOVE']}}
    r = (await attempts.aggregate([{'$match': base(d, out)}, {'$group': g}]).to_list(1) or [None])[0]
    started, submitted = len((r or {}).get('people', [])), len((r or {}).get('submitted', []))
    ready, failed = len((r or {}).get('ready', [])), len((r or {}).get('failed', []))
    table, ranked = await F.rank_table(s['id']) if s else ({}, 0)
    final = bool(s) and await F.settled(s['id'], (set_window(s) or {}).get('closes_at'))
    pending = submitted - ready - failed
    evidence = 'no_one_yet' if not started else 'catching_up' if pending else 'live'
    return {**view, 'evidence': evidence, 'started': started, 'submitted': submitted, 'in_progress': started - submitted,
            'grading': {'pending': pending, 'failed': failed, 'ready': ready}, 'ranked': ranked,
            'rank_state': 'final' if final and ranked else 'provisional' if ranked else 'not_ranked',
            'rank_note': None if final or not ranked else
            (f'{failed} live attempt(s) failed grading; the ranks become final once they are graded again.' if failed
             else 'Ranks become final once the day has closed and every live attempt is graded.'),
            'absent': None, 'absent_reason': 'The series has no list of who was expected, so nobody is counted as absent.',
            'counting_rule': 'Real students on the live day\'s paper only. Practice after the day, retakes, staff, test accounts, TEST_ names, '
                             'CEO_EXCLUDE_PHONES, owner previews and coaching tests stay out.'}


@router.get('/runs/{date}/summary')
async def summary(date: str = Path(pattern=DATE), _=Depends(F.feed)):
    d = the_day(date)
    data = await cached('feed_day:' + d, lambda: _summary(d), 20)
    return F.envelope(data, coverage=DAYS[0], state='unavailable' if data['evidence'] == 'not_available' else 'partial' if data['evidence'] == 'catching_up' else 'live')


async def page_of(match, sort, page):
    total = await attempts.count_documents(match)
    skip = (page - 1) * F.PAGE
    if sort == 'name':
        found = await attempts.aggregate([{'$match': match}, {'$project': F.ROW},
            {'$lookup': {'from': 'tejas_phone_profiles', 'localField': 'user_id', 'foreignField': 'id', 'as': 'p'}},
            {'$addFields': {'_n': {'$toLower': {'$ifNull': [{'$arrayElemAt': ['$p.display_name', 0]}, {'$ifNull': [{'$arrayElemAt': ['$p.name', 0]}, '']}]}}}},
            {'$sort': {'_n': 1, 'id': 1}}, {'$skip': skip}, {'$limit': F.PAGE}, {'$project': {'p': 0, '_n': 0}}]).to_list(F.PAGE)
    else:
        found = await attempts.find(match, F.ROW).sort(SORTS[sort]).skip(skip).limit(F.PAGE).to_list(F.PAGE)
    return {'total': total, 'page': page, 'pages': max(1, -(-total // F.PAGE)), 'page_size': F.PAGE, 'items': await F.rows_for(found)}


@router.get('/runs/{date}/participants')
async def participants(date: str = Path(pattern=DATE), page: int = Query(1, ge=1, le=100000), sort: Literal['rank', 'newest', 'name'] = 'rank',
                       status: Literal['all', 'in_progress', 'submitted', 'graded', 'grading_failed'] = 'all', _=Depends(F.feed)):
    d = the_day(date)
    match = {**base(d, await F.outside()), **STATUS.get(status, {})}
    return F.envelope({'date': d, 'sort': sort, 'status': status, **await page_of(match, sort, page)}, coverage=DAYS[0])


class Search(Payload):
    q: str = Field(min_length=1, max_length=60)
    page: int = Field(1, ge=1, le=1000)

    @field_validator('q')
    @classmethod
    def not_blank(cls, v):
        v = ' '.join(v.split())
        if not v:
            raise ValueError('Type a name, a phone number or a rank.')
        return v


def rank_wanted(q):
    m = re.fullmatch(r'(?:#|rank\s*)?(\d{1,6})', q.strip().lower())
    return int(m.group(1)) if m else None


async def who(q):
    """Student ids by phone digits (7 or more) or by name (any part, any case)."""
    digits = re.sub(r'\D', '', q)
    if len(digits) >= 7 and not re.search(r'[A-Za-z]', q):
        match = {'phone': {'$regex': re.escape(digits[-10:])}}
    else:
        term = re.escape(' '.join(q.split()))
        match = {'$or': [{'display_name': {'$regex': term, '$options': 'i'}}, {'name': {'$regex': term, '$options': 'i'}}]}
    return await F.profiles.distinct('id', match)


@router.post('/runs/{date}/participants/search')
async def search(data: Search, date: str = Path(pattern=DATE), _=Depends(F.feed)):
    d = the_day(date)
    match = base(d, await F.outside())
    n, by, note = rank_wanted(data.q), 'name_or_phone', None
    if n is not None and len(re.sub(r'\D', '', data.q)) < 7:
        by = 'rank'
        s = await paper_of(d)
        table, _ = await F.rank_table(s['id']) if s else ({}, 0)
        scores = [score for score, r in table.items() if r == n]
        match.update({'set_id': (s or {}).get('id'), 'status': 'completed', 'grading_status': 'ready', 'summary.score': {'$in': scores}})
        if not scores:
            note = f'No one holds rank {n}: equal scores share a rank and the next rank is skipped.'
    else:
        ids = await who(data.q)
        match['user_id'] = {'$in': [i for i in ids if i not in set(match['user_id']['$nin'])][:5000]}
    result = await page_of(match, 'rank', data.page)
    return F.envelope({'date': d, 'searched_by': by, 'note': note, **result}, coverage=DAYS[0])


CONTRACTS = {f'ceo_aits.{n}': F._R for n in ('runs', 'summary', 'participants', 'search')}
MODELS = {'ceo_aits.search': Search}
