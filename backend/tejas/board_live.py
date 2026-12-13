"""Phase 96 (NeetLive `board_live`): the paper's board kept up to date on each graded attempt, never recomputed on a read.
- tejas_board_counts: one row per (class, score): how many entries of the class have that score. Each class entry carries `counted` (the score
  it is counted under); a change of `counted` and the count move together, one atomic step per entry, so a retry or a race never counts twice.
- tejas_board_meta: per class {v: changes so far, ready: every entry counted}. A class that is not ready is read the old way.
- Places: 1 + the number of better scores (ties share a place), test accounts taken out, the viewer put back if he is one (the G5 rules).
- A key correction: the moved attempts keep their old row until the regrade ends; boards read the old class meanwhile, then switch at once.
Flag off (JeeLive, old builds): nothing here runs and every board reads exactly as before."""
from .live_counters import HITS
import asyncio, time
from pymongo import ReturnDocument
from .db import db, now
from .exam_site import SITE
from . import test_accounts

counts = db.tejas_board_counts
meta = db.tejas_board_meta
entries = db.tejas_class_entries
TTL = 2.0
_snap = {}      # (cid, v) -> {'hist', 'n_all', 'tests'}
_regrading = {}  # set_id -> (until, bool)
_building = set()


def on():
    return bool(SITE.get('board_live'))


async def indexes():
    await counts.create_index([('cid', 1), ('s', -1)])
    await entries.create_index([('cohort_id', 1), ('counted', 1)])


def forget(cid):
    for k in [k for k in _snap if k[0] == cid]:
        _snap.pop(k, None)


async def _inc(cid, score, by):
    forget(cid)
    await counts.update_one({'_id': f'{cid}|{score!r}'}, {'$inc': {'c': by}, '$setOnInsert': {'cid': cid, 's': score}}, upsert=True)


async def _bump(cids):
    for cid in set(cids):
        forget(cid)
        await meta.update_one({'_id': cid}, {'$inc': {'v': 1}, '$set': {'at': now()}}, upsert=True)


async def count(key):
    """After an entry write: move its count to its stored score (no-op when already there)."""
    if not on():
        return
    before = await entries.find_one_and_update({'_id': key, '$expr': {'$ne': [{'$ifNull': ['$counted', None]}, '$score']}},
                                               [{'$set': {'counted': '$score'}}], projection={'counted': 1, 'score': 1, 'cohort_id': 1},
                                               return_document=ReturnDocument.BEFORE)
    if not before:
        return
    cid = before['cohort_id']
    if before.get('counted') is not None:
        await _inc(cid, before['counted'], -1)
    await _inc(cid, before['score'], 1)
    was = await meta.find_one_and_update({'_id': cid}, {'$inc': {'v': 1}, '$set': {'at': now()}}, upsert=True, return_document=ReturnDocument.BEFORE)
    if was is None and await entries.count_documents({'cohort_id': cid}, limit=2) == 1:
        await meta.update_one({'_id': cid, 'ready': {'$exists': False}}, {'$set': {'ready': True, 'built_at': now()}})   # a new class: its first entry is counted


async def drop(query):
    """Delete entries one by one, taking each counted score out of its class."""
    gone = []
    while True:
        e = await entries.find_one_and_delete(query, projection={'counted': 1, 'cohort_id': 1})
        if not e:
            break
        if e.get('counted') is not None:
            await _inc(e['cohort_id'], e['counted'], -1)
        gone.append(e['cohort_id'])
    await _bump(gone)
    return len(gone)


async def regrading(set_id):
    """Is a key-correction regrade of this paper queued or running? (checked at most once a second per process)"""
    hit = _regrading.get(set_id)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    busy = bool(await db.tejas_jobs.find_one({'kind': 'regrade', 'set_id': set_id, 'status': {'$in': ['queued', 'running']}, 'board_switched': {'$ne': True}}, {'_id': 1}))
    _regrading[set_id] = (time.monotonic() + 1.0, busy)
    return busy


async def finish_regrade(job, set_id):
    """The regrade is done: every board of the paper switches to the new class at once (the job says so), and a moment later
    the moved attempts leave their old class."""
    if not on():
        return 0
    await db.tejas_jobs.update_one({'id': job['id']}, {'$set': {'board_switched': True}})
    _regrading.pop(set_id, None)
    await asyncio.sleep(1.2)   # every process has re-read the switch (its check lives 1 s)
    n = 0
    async for a in db.tejas_attempts.find({'set_id': set_id, 'class_prev': {'$exists': True}}, {'_id': 0, 'id': 1, 'class_indexed': 1}):
        n += await drop({'attempt_id': a['id'], 'cohort_id': {'$ne': a.get('class_indexed')}})
        await db.tejas_attempts.update_one({'id': a['id']}, {'$unset': {'class_prev': ''}})
    return n


async def build(cid):
    """Count every entry of the class not counted yet (old classes, or after a clean-up), then mark it ready. Safe to run at any time."""
    async for e in entries.find({'cohort_id': cid, '$expr': {'$ne': [{'$ifNull': ['$counted', None]}, '$score']}}, {'_id': 1}):
        await count(e['_id'])
    await meta.update_one({'_id': cid}, {'$set': {'ready': True, 'built_at': now()}, '$setOnInsert': {'v': 0}}, upsert=True)
    forget(cid)


async def snapshot(cid):
    """Live counts of the class (per process, kept while nothing changed): None while the class is not counted yet."""
    last = next((v for k, v in _snap.items() if k[0] == cid), None)
    if last and last['until'] > time.monotonic():
        HITS['board_hit'] += 1
        return last   # Phase 101: the same counts for 2 s (TTL) in this process, no meta read; a count change here forgets it at once
    m = await meta.find_one({'_id': cid}, {'_id': 0, 'v': 1, 'ready': 1})
    if not m or not m.get('ready'):
        return None
    key = (cid, m.get('v', 0))
    hit = _snap.get(key)
    if hit and hit['until'] > time.monotonic():
        hit['checked'] = time.monotonic()
        HITS['board_hit'] += 1
        return hit
    HITS['board_miss'] += 1
    hist = {}
    async for r in counts.find({'cid': cid, 'c': {'$gt': 0}}, {'_id': 0, 's': 1, 'c': 1}):
        hist[r['s']] = hist.get(r['s'], 0) + r['c']
    tids = await test_accounts.ids()
    tests = {e['user_id']: e['score'] async for e in entries.find({'cohort_id': cid, 'user_id': {'$in': list(tids)}}, {'_id': 0, 'user_id': 1, 'score': 1})} if tids else {}
    snap = {'v': key[1], 'hist': hist, 'n_all': sum(hist.values()), 'tests': tests, 'tids': sorted(tids), 'until': time.monotonic() + TTL, 'checked': time.monotonic()}
    for k in [k for k in _snap if k[0] == cid]:
        _snap.pop(k, None)
    _snap[key] = snap
    return snap


def overlay(stats, snap):
    """The class statistics with n and scores from the live counts, test accounts left out (as a fresh rebuild would leave them)."""
    hist = dict(snap['hist'])
    for s in snap['tests'].values():
        hist[s] = hist.get(s, 0) - 1
    hist = {s: c for s, c in hist.items() if c > 0}
    return {**(stats or {}), 'n': sum(hist.values()), 'scores': sorted([s, c] for s, c in hist.items()), 'left_out': snap['tids']}


async def live_stats(cid, stats):
    """overlay() when the flag is on and the class is counted; else the stats unchanged (the old way)."""
    if not on() or not cid:
        return stats
    snap = await snapshot(cid)
    if snap is None:
        if cid not in _building:   # count it in the background (once per process at a time); this read stays on the old way
            _building.add(cid)
            asyncio.get_running_loop().create_task(_build_bg(cid))
        return stats
    return overlay(stats, snap)


async def _build_bg(cid):
    try:
        await build(cid)
    finally:
        _building.discard(cid)


def version(cid):
    """The counts version this process read last for the class (None: not counted yet)."""
    return next((k[1] for k in _snap if k[0] == cid), None)


_rows = {}


async def cached(key, fetch):
    """Rows of the board shared by every viewer (the top 50 for the same test-account set), kept while the class is unchanged."""
    v = version(key[0]) if on() else None
    if v is None:
        return await fetch()
    k = (key, v)
    hit = _rows.get(k)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    rows = await fetch()
    for old in [x for x in _rows if x[0] == key]:
        _rows.pop(old, None)
    _rows[k] = (time.monotonic() + TTL, rows)
    return rows


from fastapi import APIRouter, Depends  # noqa: E402
from .auth import owner  # noqa: E402

router = APIRouter(prefix='/api/admin/boards', tags=['Boards'])
CONTRACTS = {'board_live.check': ('owner_read_only_board_check', 'normal', 'read')}


@router.get('/{set_id}/check')
async def check(set_id: str, u=Depends(owner)):
    """N (owner only, read-only): each class of this paper, the live board against a fresh count of its entries. Nothing is written."""
    from .analysis import rank_at
    tids = set(await test_accounts.ids())
    out, total = [], 0
    async for st in db.tejas_class_stats.find({'set_id': set_id}, {'_id': 1, 'n': 1, 'scores': 1, 'computed_at': 1, 'dirty': 1}):
        cid = st['_id']
        truth, uncounted, scores = {}, 0, []
        async for e in entries.find({'cohort_id': cid}, {'_id': 0, 'user_id': 1, 'score': 1, 'counted': 1}):
            uncounted += e.get('counted') != e['score']
            if e['user_id'] not in tids:
                truth[e['score']] = truth.get(e['score'], 0) + 1
                scores.append(e['score'])
        m = await meta.find_one({'_id': cid}, {'_id': 0}) or {}
        hist = {}
        async for r in counts.find({'cid': cid, 'c': {'$gt': 0}}, {'_id': 0, 's': 1, 'c': 1}):
            hist[r['s']] = hist.get(r['s'], 0) + r['c']
        tests = {e['user_id']: e['score'] async for e in entries.find({'cohort_id': cid, 'user_id': {'$in': list(tids)}}, {'_id': 0, 'user_id': 1, 'score': 1})} if tids else {}
        live = overlay({}, {'hist': hist, 'tests': tests, 'tids': sorted(tids)})
        want = {'n': sum(truth.values()), 'scores': sorted([s, c] for s, c in truth.items())}
        diffs = []
        if live['n'] != want['n']:
            diffs.append({'what': 'n', 'live': live['n'], 'entries': want['n']})
        for s in sorted(set(hist) | set(truth) | {x for x, _ in live['scores']}):
            lc, tc = dict(map(tuple, live['scores'])).get(s, 0), truth.get(s, 0)
            if lc != tc:
                diffs.append({'what': 'count', 'score': s, 'live': lc, 'entries': tc})
        places = sum(1 for s in set(scores) if rank_at(live, s).get('rank') != rank_at(want, s).get('rank'))
        if places:
            diffs.append({'what': 'places', 'scores_with_a_different_place': places})
        if uncounted and m.get('ready'):
            diffs.append({'what': 'uncounted entries', 'count': uncounted})
        total += len(diffs)
        out.append({'class': cid, 'ready': bool(m.get('ready')), 'version': m.get('v', 0), 'students': want['n'], 'differences': diffs,
                    'class_stats_built_at': st.get('computed_at'), 'class_stats_n': st.get('n')})
    return {'set_id': set_id, 'classes': out, 'differences': total, 'read_only': True}
