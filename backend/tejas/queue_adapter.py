"""Phase 100 K (REQ-578): the job-queue adapter. MongoDB (tejas_jobs) is the queue today and stays the source of truth: every job, its
lease and its atomic claim live there. Where QUEUE_URL is set (a Redis-protocol managed queue, redis:// or rediss://), a new job's id is
also pushed as a wake-up, and the grade sweeper pops wake-ups instead of only polling, so grade / regrade / report jobs start at once.
A lost or doubled wake-up is harmless: run_job's atomic claim lets one process take a job, and the Mongo sweep is still the safety net.
QUEUE_URL not set → no I/O at all (today). Any error → 30 s pause on the queue, jobs flow through the Mongo path; the Infra card says fallback."""
import asyncio
import hashlib
import logging
import os
import time

log = logging.getLogger('tejas.queue')
WAKE_KINDS = ('grade', 'regrade', 'report')
PAUSE = 30
TIMEOUT = 0.15
_q = {'client': None, 'paused_until': 0.0, 'ns': ''}
stats = {'pushed': 0, 'popped': 0, 'errors': 0}


async def start():
    url = os.environ.get('QUEUE_URL', '').strip()
    if not url.startswith(('redis://', 'rediss://')) or _q['client'] is not None:
        return
    import redis.asyncio as aioredis

    from .db import db
    _q['client'] = aioredis.from_url(url, decode_responses=True, socket_timeout=2.5, socket_connect_timeout=TIMEOUT)
    _q['ns'] = 'nlq:' + hashlib.sha256(db.name.encode()).hexdigest()[:12]
    _q['paused_until'] = 0.0


async def close():
    c, _q['client'] = _q['client'], None
    if c is not None:
        await c.aclose()


def _key(kind):
    return f"{_q['ns']}:{kind}"


def _failed(e):
    stats['errors'] += 1
    _q['paused_until'] = time.monotonic() + PAUSE
    log.warning('queue: wake-ups paused for %ss (%s); MongoDB sweep carries the jobs', PAUSE, type(e).__name__)


def usable():
    return _q['client'] is not None and time.monotonic() >= _q['paused_until']


async def notify(job_id, kind):
    """Called after a job is stored. No-op unless QUEUE_URL is set and healthy."""
    if kind not in WAKE_KINDS or not usable():
        return
    try:
        await asyncio.wait_for(_q['client'].lpush(_key(kind), job_id), TIMEOUT)
        stats['pushed'] += 1
    except Exception as e:  # noqa: BLE001
        _failed(e)


async def wait(seconds, run):
    """The sweeper's pause between rounds. Today: asyncio.sleep. With a queue: block on wake-ups up to `seconds` and run what arrives."""
    if not usable():
        await asyncio.sleep(seconds)
        return 0
    try:
        got = await asyncio.wait_for(_q['client'].brpop([_key(k) for k in WAKE_KINDS], timeout=seconds), seconds + 2)   # Redis 6+: fractional seconds
    except Exception as e:  # noqa: BLE001
        _failed(e)
        await asyncio.sleep(seconds)
        return 0
    if not got:
        return 0
    stats['popped'] += 1
    await run(got[1], drain=False)
    return 1


async def probe():
    """The Infra card's look: one PING so a dead queue shows as fallback at once."""
    if usable():
        try:
            await asyncio.wait_for(_q['client'].ping(), TIMEOUT)
        except Exception as e:  # noqa: BLE001
            _failed(e)


def state():
    if not os.environ.get('QUEUE_URL', '').strip():
        return {'piece': 'queue', 'env': ['QUEUE_URL'], 'status': 'not set', 'kind': 'mongo', 'note': 'jobs live in MongoDB (tejas_jobs) today'}
    status = 'connected' if usable() else 'fallback'
    return {'piece': 'queue', 'env': ['QUEUE_URL'], 'status': status, 'kind': 'redis wake-ups + MongoDB', 'errors': stats['errors'], 'hits': stats['popped'],
            'note': 'MongoDB stays the queue of record; wake-ups only make jobs start sooner'}
