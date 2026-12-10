from datetime import datetime, timedelta
import re
from fastapi import APIRouter, Depends, HTTPException, Query
from .analysis import rank_at
from .analysis_rules import VERSION
from .auth import current
from .db import attempts, now
from .live_series import SERIES_ID, FIRST, LAST, TOTAL, IST, window
from . import class_stats, test_accounts

router = APIRouter(prefix='/api/series/all-india-jee', tags=['Personal series streak'])
CUPS = [(7, 'Bronze', 'First week'), (15, 'Silver', 'Finding rhythm'),
        (30, 'Gold', 'Going the distance'), (45, 'Diamond', 'Built on consistency'),
        (TOTAL, 'Champion', 'The complete journey')]


def streak_progress(completions, active, timestamp):
    today = datetime.fromtimestamp(timestamp, IST).date()
    dates = [(FIRST + timedelta(days=i)).isoformat() for i in range(TOTAL)]
    done = {}
    for row in completions:
        day, submitted = row['date'], row['submitted_at']
        if day in dates and window(day)['opens_at'] <= submitted <= min(timestamp, window(day)['closes_at']):
            done[day] = row['attempt_id']
    run = best = 0
    earned = {}
    for day in dates:
        run = run + 1 if day in done else 0
        best = max(best, run)
        if run in {n for n, _, _ in CUPS} and run not in earned:
            earned[run] = day
    anchor = min(today, LAST)
    if FIRST <= today <= LAST and today.isoformat() not in done:
        anchor -= timedelta(days=1)
    current_count = 0
    while anchor >= FIRST and anchor.isoformat() in done:
        current_count += 1
        anchor -= timedelta(days=1)
    by_day = {a['series_date']: a for a in active if a['series_date'] in dates}
    days = []
    for i, day in enumerate(dates):
        a = by_day.get(day)
        state = ('completed' if day in done else 'pending' if a and a['deadline'] <= timestamp
                 else 'in_progress' if a else 'missed' if day < today.isoformat()
                 else 'today' if day == today.isoformat() else 'upcoming')
        days.append({'day': i + 1, 'date': day, 'state': state,
                     'attempt_id': done.get(day) or (a or {}).get('id')})
    milestones = [{'days': n, 'title': title, 'subtitle': subtitle, 'earned': best >= n,
                   'earned_date': earned.get(n)} for n, title, subtitle in CUPS]
    next_cup = next((m for m in milestones if not m['earned']), None)
    today_day = next((d for d in days if d['date'] == today.isoformat()), None)
    next_refresh = datetime.combine(today + timedelta(days=1), datetime.min.time(), IST).timestamp()
    return {'series_id': SERIES_ID, 'server_now': timestamp, 'timezone': 'Asia/Kolkata',
            'first_date': FIRST.isoformat(), 'last_date': LAST.isoformat(), 'today': today.isoformat(),
            'stage': 'prelaunch' if today < FIRST else 'finished' if today > LAST else 'live',
            'total_days': TOTAL, 'completed_count': len(done), 'current_streak': current_count,
            'best_streak': best, 'today_state': (today_day or {}).get('state'), 'days': days,
            'milestones': milestones, 'next_milestone': next_cup, 'next_refresh_at': next_refresh,
            'policy': f'One finalized live test on its scheduled India-time day earns one day, regardless of score. Sealed automatic time-limit submissions count too. Archive practice and retries do not count. An unfinished current day does not break yesterday’s streak until midnight IST. Earned cups use your best consecutive-day streak and remain yours after a break. After {LAST.day} {LAST:%B}, the ending streak is preserved.'}


@router.get('/streak')
async def progress(u=Depends(current)):
    t = now()
    match = {'user_id': u['id'], 'series_id': SERIES_ID, 'mode': 'series_live',
             'series_date': {'$gte': FIRST.isoformat(), '$lte': LAST.isoformat()},
             'status': 'completed', 'submitted_at': {'$lte': t}, 'parent_attempt': None}
    rows = await attempts.aggregate([
        {'$match': match}, {'$sort': {'submitted_at': 1}},
        {'$group': {'_id': '$series_date', 'attempt_id': {'$first': '$id'}, 'submitted_at': {'$first': '$submitted_at'}}},
        {'$project': {'_id': 0, 'date': '$_id', 'attempt_id': 1, 'submitted_at': 1}},
        {'$limit': TOTAL},
    ]).to_list(TOTAL)
    active = await attempts.find({**match, 'status': 'active', 'submitted_at': None},
                                 {'_id': 0, 'id': 1, 'series_date': 1, 'deadline': 1}).limit(TOTAL).to_list(TOTAL)
    return {'user_id': u['id'], **streak_progress(rows, active, t)}


@router.get('/my-days')
async def my_days(u=Depends(current)):
    """Day by day in one answer: your Rank on each released live day whose leaderboard is ready (the day leaderboard's own numbers)."""
    t = now()
    if u.get('access_type') != 'unverified_phone':
        return {'series_id': SERIES_ID, 'days': [], 'updated_at': t}
    return {'series_id': SERIES_ID, 'days': await days_of(u['id'], await test_accounts.others(u['id']), t), 'updated_at': t}


async def days_of(uid, others, t):
    """One student's released live days whose leaderboard is ready, as the viewer sees them (the viewer's hidden test accounts left out)."""
    dates = [(FIRST + timedelta(days=i)).isoformat() for i in range(TOTAL)]
    rows = await attempts.find({'user_id': uid, 'series_id': SERIES_ID, 'mode': 'series_live', 'status': 'completed', 'series_date': {'$in': dates},
                                'competition_end': {'$lte': t}, 'parent_attempt': None},
                               {'_id': 0, 'id': 1, 'series_date': 1, 'set_id': 1, 'version': 1, 'pack_id': 1, 'rules': 1, 'mode': 1,
                                'class_indexed': 1, 'summary.maximum': 1}).sort('submitted_at', 1).limit(300).to_list(300)
    first = {}
    for a in rows:
        first.setdefault(a['series_date'], a)
    cids = {d: a.get('class_indexed') or class_stats.class_id(a) for d, a in first.items()}
    heads = {h['_id']: h async for h in class_stats.stats.find({'_id': {'$in': list(cids.values())}}, {'scores': 1, 'n': 1, 'computed_at': 1, 'rules_version': 1, 'left_out': 1})}
    mine = {e['cohort_id']: e async for e in class_stats.entries.find({'_id': {'$in': [c + ':' + uid for c in cids.values()]}},
                                                                      {'_id': 0, 'cohort_id': 1, 'attempt_id': 1, 'score': 1, 'updated_at': 1})}
    days = []
    for d in sorted(first):
        head, e = heads.get(cids[d]), mine.get(cids[d])
        if not head or not head.get('computed_at') or head.get('rules_version') != VERSION or not e or e['updated_at'] > head['computed_at']:
            continue   # this day's leaderboard is not ready for you yet
        hidden = await class_stats.still_in(head, cids[d], others) if others else []
        rank = rank_at(head, e['score']).get('rank')
        if not rank:
            continue
        days.append({'day': dates.index(d) + 1, 'date': d, 'attempt_id': e['attempt_id'], 'rank': rank - sum(1 for s in hidden if s > e['score']),
                     'n': head['n'] - len(hidden), 'score': e['score'], 'maximum': (first[d].get('summary') or {}).get('maximum')})
    return days


HANDLE = re.compile(r'[0-9a-f]{16}')
NOT_FOUND = 'Yeh dost poori series ke leaderboard mein nahi mila. Leaderboard mein naam dhoondo, phir Compare dabao.'


@router.get('/compare')
async def compare(friend: str = Query('', alias='with'), u=Depends(current)):
    """You and one student of the whole-series leaderboard (his handle there), day by day: each released live day's score and Rank.
    Names and numbers only: never a phone number, never his attempt."""
    from .names import names_for
    from .series_board import board, meta
    code, t = friend.strip().lower(), now()
    others = await test_accounts.others(u['id'])
    m = await meta.find_one({'_id': SERIES_ID}, {'gen': 1})
    row = await board.find_one({'gen': m['gen'], 'handle': code}, {'_id': 1, 'handle': 1}) if m and m.get('gen') and HANDLE.fullmatch(code) else None
    if not row or row['_id'] == u['id'] or row['_id'] in others:
        raise HTTPException(404, NOT_FOUND)
    mine = await days_of(u['id'], others, t) if u.get('access_type') == 'unverified_phone' else []
    theirs = await days_of(row['_id'], others, t)
    names = await names_for([u['id'], row['_id']])
    me = await board.find_one({'gen': m['gen'], '_id': u['id']}, {'handle': 1}) or {}
    side = lambda uid, h, days: {'handle': h, 'name': names.get(uid) or (class_stats.learner(h) if h else 'Aap'),   # noqa: E731
                                 'days': [{k: d[k] for k in ('day', 'date', 'rank', 'n', 'score', 'maximum')} for d in days]}
    return {'series_id': SERIES_ID, 'you': side(u['id'], me.get('handle'), mine), 'them': side(row['_id'], row['handle'], theirs), 'updated_at': t}


from . import series_const as _SC  # noqa: E402
_SC.alias(router)   # NeetLive: /api/series/all-india-neet/… beside the kept all-india-jee routes
