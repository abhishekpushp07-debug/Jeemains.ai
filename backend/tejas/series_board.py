"""All India series: the whole-series leaderboard (GET /api/series/all-india-jee/leaderboard, signed in; ?q= a name or a Rank).
Counts only live attempts of days whose result is out, and a student's first attempt of a day. Rank by the total of those days: equal
totals share a rank, and the one who finished his last counted day first is listed first (the day leaderboard's rule). Names and totals
only, one handle a student for the whole series, never a phone number. Staff are never counted; a test account only by itself.
Served from a saved table, made again when a day's result opens or the counted attempts change (looked at once a minute), when a score
is fixed, and at least once an hour. Old rows are never deleted: a row of an older table is simply not read."""
import re
import time
import uuid
from fastapi import APIRouter, BackgroundTasks, Depends, Query
from pymongo import UpdateOne
from pymongo.errors import DuplicateKeyError
from . import test_accounts
from .analysis import num, pct
from .auth import current
from .class_stats import handle as handle_of, learner
from .db import attempts, db, now
from .live_series import SERIES_ID
from .names import names_for

router = APIRouter(prefix='/api/series/all-india-jee', tags=['All India series'])
board, meta = db.tejas_series_board, db.tejas_series_board_meta
LIVE = {'series_id': SERIES_ID, 'mode': 'series_live', 'status': 'completed', 'grading_status': 'ready'}
CHECK, STALE, LEASE, TOP = 60, 3600, 300, 50
ORDER = [('total', -1), ('last_at', 1), ('_id', 1)]
ROW = {'_id': 1, 'handle': 1, 'total': 1, 'days': 1, 'attempted': 1, 'correct': 1, 'secs': 1, 'last_at': 1}
CONTRACTS = {'series_board.leaderboard': ('signed_in_series_totals_names_only_no_phone', 'normal', 'read')}
MODELS = {}
_seen = {}
TOP_TTL = 15   # speed plan (5 Dec): the top 50 with their ranks, names and the row count are shared for 15 s (the leaderboard may be 15 s old);
# kept inside _seen so a fixed score / a new table (_seen.clear()) drops it at once


async def touch():
    """A score was fixed: the next read makes the table again."""
    await meta.update_one({'_id': SERIES_ID}, {'$set': {'dirty': True}})
    _seen.clear()


async def build(t):
    staff = await db.tejas_users.distinct('id')
    match = {'$match': {**LIVE, 'competition_end': {'$lte': t}, 'user_id': {'$nin': staff}}}
    first = [match, {'$sort': {'submitted_at': 1}},
             {'$group': {'_id': {'u': '$user_id', 'd': '$series_date'}, 'score': {'$first': '$summary.score'}, 'at': {'$first': '$submitted_at'},
                         'correct': {'$first': '$summary.correct'}, 'attempted': {'$first': '$summary.attempted'}, 'secs': {'$first': '$summary.total_seconds'}}},
             {'$group': {'_id': '$_id.u', 'total': {'$sum': '$score'}, 'days': {'$sum': 1}, 'last_at': {'$max': '$at'},
                         'correct': {'$sum': '$correct'}, 'attempted': {'$sum': '$attempted'}, 'secs': {'$sum': '$secs'}}}]
    gen, ops, n = uuid.uuid4().hex, [], 0
    async for r in attempts.aggregate(first, allowDiskUse=True):
        ops.append(UpdateOne({'_id': r['_id']}, {'$set': {'gen': gen, 'handle': handle_of(SERIES_ID, r['_id']), 'total': num(r['total']), 'days': r['days'],
                                                          'last_at': r['last_at'], 'correct': r['correct'] or 0, 'attempted': r['attempted'] or 0,
                                                          'secs': round(r['secs'] or 0)}}, upsert=True))
        n += 1
        if len(ops) >= 1000:
            await board.bulk_write(ops, ordered=False)
            ops = []
    if ops:
        await board.bulk_write(ops, ordered=False)
    days = await attempts.aggregate([match, {'$group': {'_id': '$series_date', 'max': {'$max': '$summary.maximum'}}}]).to_list(None)
    nxt = await attempts.find_one({'series_id': SERIES_ID, 'mode': 'series_live', 'competition_end': {'$gt': t}}, {'_id': 0, 'competition_end': 1}, sort=[('competition_end', 1)])
    doc = {'gen': gen, 'count': await attempts.count_documents({**LIVE, 'competition_end': {'$lte': t}}), 'at': t, 'n': n, 'days_counted': len(days),
           'maximum': num(sum(d['max'] or 0 for d in days)), 'release_at': (nxt or {}).get('competition_end'), 'dirty': False}
    await meta.update_one({'_id': SERIES_ID}, {'$set': doc}, upsert=True)
    _seen.clear()
    return doc


async def remake(t):
    """One server makes the table at a time; the others keep serving the last one."""
    lock = 'lock:' + SERIES_ID
    try:
        got = await meta.find_one_and_update({'_id': lock, '$or': [{'until': {'$lt': t}}, {'until': {'$exists': False}}]}, {'$set': {'until': t + LEASE}}, upsert=True)
    except DuplicateKeyError:
        return None
    if got and got.get('until', 0) >= t:
        return None
    try:
        return await build(t)
    finally:
        await meta.update_one({'_id': lock}, {'$set': {'until': 0}})


async def table(bg):
    """The saved table, looked at once a minute; made at once only when there is none yet."""
    t = now()
    m = await meta.find_one({'_id': SERIES_ID})
    hit = _seen.get('ok')
    if m and hit and hit > time.monotonic() and not m.get('dirty'):
        return m
    old = not m or m.get('dirty') or t - m.get('at', 0) > STALE or (m.get('release_at') and t >= m['release_at']) \
        or m.get('count') != await attempts.count_documents({**LIVE, 'competition_end': {'$lte': t}})
    if not old:
        _seen['ok'] = time.monotonic() + CHECK
        return m
    if not m or not m.get('gen') or not m.get('n'):   # no table yet, or an empty one: made now (cheap: nothing was counted before)
        return await remake(t) or await meta.find_one({'_id': SERIES_ID})
    bg.add_task(remake, t)
    return m


def view(r, names, rank, me):
    name = names.get(r['_id'])
    return {'rank': rank, 'name': name or learner(r['handle']), 'named': bool(name), 'handle': r['handle'], 'score': r['total'], 'days': r['days'],
            'attempted': r['attempted'], 'accuracy': pct(r['correct'], r['attempted']), 'time': r['secs'], 'is_you': r['_id'] == me}


async def shared_top(m, base):
    """The part every student of one table sees alike (same hidden test accounts): read from the DB at most once per 15 s per server."""
    key = (m['gen'], tuple(base.get('_id', {}).get('$nin', ())))
    tops = _seen.setdefault('top', {})
    hit = tops.get(key)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    rows = await board.find(base, ROW).sort(ORDER).limit(TOP).to_list(TOP)
    ranks = {}
    for r in rows:
        if r['total'] not in ranks:
            ranks[r['total']] = 1 + await board.count_documents({**base, 'total': {'$gt': r['total']}})
    value = (rows, ranks, await names_for([r['_id'] for r in rows]), await board.count_documents(base))
    if len(tops) >= 64:
        tops.clear()
    tops[key] = (time.monotonic() + TOP_TTL, value)
    return value


@router.get('/leaderboard')
async def leaderboard(bg: BackgroundTasks, q: str = Query('', max_length=20), u=Depends(current)):
    """Top 50, the students around you, and a search by name or Rank. Names and totals only."""
    from .live_day import refuse
    await refuse('board')   # Phase 98 G: "Board baad mein" (Off: nothing changes)
    m, term = await table(bg), ' '.join(q.split()).lower()
    if not m or not m.get('gen') or not m.get('n'):
        return {'state': 'none', 'n': 0, 'days_counted': 0, 'maximum': 0, 'rows': [], 'around': [], 'found': [], 'query': term, 'you': None,
                'release_at': (m or {}).get('release_at')}
    hidden = await test_accounts.others(u['id'])
    base = {'gen': m['gen'], **({'_id': {'$nin': hidden}} if hidden else {})}
    top, top_ranks, top_names, n = await shared_top(m, base)
    ranks = dict(top_ranks)

    async def rank(total):
        if total not in ranks:
            ranks[total] = 1 + await board.count_documents({**base, 'total': {'$gt': total}})
        return ranks[total]
    mine = await board.find_one({'gen': m['gen'], '_id': u['id']}, ROW)
    around = []
    if mine:
        s, t, me = mine['total'], mine['last_at'], mine['_id']
        above = await board.find({**base, '$or': [{'total': {'$gt': s}}, {'total': s, 'last_at': {'$lt': t}}, {'total': s, 'last_at': t, '_id': {'$lt': me}}]}, ROW) \
            .sort([('total', 1), ('last_at', -1), ('_id', -1)]).limit(5).to_list(5)
        below = await board.find({**base, '$or': [{'total': {'$lt': s}}, {'total': s, 'last_at': {'$gt': t}}, {'total': s, 'last_at': t, '_id': {'$gt': me}}]}, ROW) \
            .sort(ORDER).limit(5).to_list(5)
        around = above[::-1] + [mine] + below
    found = []
    if term.isdigit() and len(term) <= 6 and int(term) >= 1:
        found = await board.find(base, ROW).sort(ORDER).skip(int(term) - 1).limit(1).to_list(1)
    elif term:
        code = re.fullmatch(r'(?:learner\s*)?([0-9a-f]{2,16})', term)
        if code:
            found = await board.find({**base, 'handle': {'$regex': '^' + code.group(1)}}, ROW).limit(20).to_list(20)
        named = await db.tejas_phone_profiles.distinct('id', {'display_key': {'$regex': '^' + re.escape(term)}})
        if named:
            found += await board.find({**base, '_id': {'$in': named[:500], **({'$nin': hidden} if hidden else {})}}, ROW).sort(ORDER).limit(20).to_list(20)
        found = list({r['_id']: r for r in found}.values())   # a Learner code and a name can both match one student
    names = {**top_names, **await names_for([r['_id'] for r in around + found])}
    out = lambda items: [view(r, names, ranks[r['total']], u['id']) for r in items]   # noqa: E731
    for r in around + found:
        await rank(r['total'])
    return {'state': 'ready', 'n': n, 'title': 'All India Test Series · Poori series', 'days_counted': m['days_counted'],
            'maximum': m['maximum'], 'rows': out(top), 'around': out(around), 'found': out(found), 'query': term,
            'you': view(mine, names, ranks[mine['total']], u['id']) if mine else None, 'updated_at': m['at'], 'release_at': m.get('release_at')}


from . import series_const as _SC  # noqa: E402
_SC.alias(router)   # NeetLive: /api/series/all-india-neet/… beside the kept all-india-jee routes
