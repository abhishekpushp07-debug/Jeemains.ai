"""Phase 98 B–E (NeetLive `live_day`): cheap live-day numbers. Each process counts in memory per minute (requests, starts, saves,
submits, errors and slow requests per path, cache hits) and adds its counts to MongoDB at most once every 10 s (one $inc per minute
bucket). The dashboard sums the buckets of every process. Off (JeeLive): note() is never called and nothing is written."""
import asyncio, os, socket, time
from collections import Counter
from datetime import datetime, timezone

WORKER = f'{socket.gethostname()}:{os.getpid()}'
FLUSH_EVERY = 10.0
SLOW = 1.0
KEEP_SECONDS = 2 * 86400
ROUTES = {('POST', '/api/sets/{id}/start'): 'start', ('PUT', '/api/attempts/{id}/answers/{qid}'): 'save',
          ('POST', '/api/attempts/{id}/answers/batch'): 'save', ('POST', '/api/attempts/{id}/submit'): 'submit'}
HITS = Counter()      # cache hits / misses: pack, board, public (deltas are flushed with the minute)
GAUGE = Counter()     # things in flight now on this process (pdf)
_minutes = {}         # minute -> Counter
_state = {'flushed': time.monotonic(), 'task': None, 'hits': Counter()}


def coll():
    from .db import db
    return db.tejas_live_minutes


def note(scope, status, elapsed):
    route = scope.get('route')
    path = getattr(route, 'path', None) or 'other'
    m = int(time.time() // 60)
    c = _minutes.get(m)
    if c is None:
        c = _minutes[m] = Counter()
    c['req'] += 1
    kind = ROUTES.get((scope.get('method'), path))
    if kind and status < 400:
        c[kind] += 1
    if status >= 500:
        c['err|' + path] += 1
    if elapsed > SLOW:
        c['slow|' + path] += 1
    if time.monotonic() - _state['flushed'] >= FLUSH_EVERY and not _state['task']:
        _state['task'] = asyncio.get_running_loop().create_task(flush())


def busy(scope):
    note(scope, 503, 0)


async def flush():
    """Adds this process's counts to MongoDB. A failed write keeps the counts for the next try."""
    try:
        _state['flushed'] = time.monotonic()
        hits = +(HITS - _state['hits'])
        _state['hits'] = Counter(HITS)
        now_m = int(time.time() // 60)
        if hits:
            _minutes.setdefault(now_m, Counter()).update({'hit|' + k: v for k, v in hits.items()})
        taken = {m: _minutes.pop(m) for m in list(_minutes)}
        at = datetime.now(timezone.utc)
        try:
            for m, c in taken.items():
                inc = {k.replace('.', '_'): v for k, v in c.items() if v}
                if inc:
                    await coll().update_one({'_id': f'{m}:{WORKER}'}, {'$inc': inc, '$set': {'m': m, 'w': WORKER, 'at': at,
                                                                                            'gauge': dict(GAUGE)}}, upsert=True)
        except Exception:  # noqa: BLE001  the numbers come back next time
            for m, c in taken.items():
                _minutes.setdefault(m, Counter()).update(c)
            raise
    except Exception:  # noqa: BLE001
        pass
    finally:
        _state['task'] = None


async def flush_loop():
    """A quiet process still hands in its last counts within 10 s."""
    while True:
        await asyncio.sleep(FLUSH_EVERY)
        if not _state['task'] and (_minutes or HITS != _state['hits']):
            _state['task'] = asyncio.get_running_loop().create_task(flush())


async def ensure():
    await coll().create_index('at', expireAfterSeconds=KEEP_SECONDS)
    await coll().create_index('m')


async def read(minutes=5):
    """The last `minutes` whole and current minutes of every process, summed: per-minute numbers and per-path errors / slow."""
    await flush()
    now_m = int(time.time() // 60)
    first = now_m - minutes + 1
    per = {m: Counter() for m in range(first, now_m + 1)}
    gauges, seen = Counter(), set()
    async for d in coll().find({'m': {'$gte': first, '$lte': now_m}}, {'_id': 0}):
        per[d['m']].update({k: v for k, v in d.items() if isinstance(v, int) and k not in ('m',)})
        if d['m'] >= now_m - 1 and d['w'] not in seen:
            seen.add(d['w'])
            gauges.update(d.get('gauge') or {})
    total = Counter()
    for c in per.values():
        total.update(c)
    paths = {}
    for k, v in total.items():
        if '|' in k and k.split('|', 1)[0] in ('err', 'slow'):
            kind, path = k.split('|', 1)
            paths.setdefault(path, {'path': path, 'errors': 0, 'slow': 0})['errors' if kind == 'err' else 'slow'] += v
    hits = {}
    for name in ('pack', 'board', 'public'):
        h, mi = total.get(f'hit|{name}_hit', 0), total.get(f'hit|{name}_miss', 0)
        hits[name] = {'hits': h, 'misses': mi, 'rate': round(100 * h / (h + mi), 1) if h + mi else None}
    rows = [{'minute': m * 60, 'starts': c.get('start', 0), 'saves': c.get('save', 0), 'submits': c.get('submit', 0), 'requests': c.get('req', 0)}
            for m, c in sorted(per.items())]
    return {'minutes': rows, 'paths': sorted(paths.values(), key=lambda p: -(p['errors'] * 10 + p['slow']))[:20],
            'errors': sum(p['errors'] for p in paths.values()), 'slow': sum(p['slow'] for p in paths.values()),
            'cache': hits, 'workers': len(seen), 'pdf_in_flight': gauges.get('pdf', 0)}
