"""Speed plan (5 Dec): a short-lived read-through cache for PUBLIC data every student reads alike (owner-set catalogues, schedules).
Never personal data and never an authorization boundary. Order: this server's memory -> the shared Upstash Redis (optional) -> MongoDB,
the source of truth. An entry is never older than its ttl anywhere (its birth time travels with it), each server reads MongoDB once
per key at a time (single flight), and Redis trouble of any kind (not set up, slower than 150 ms, bad token, quota, odd reply) quietly
means "ask MongoDB"; after a failure Redis is left alone for 30 s and it is never retried inside a request.
Values must be plain JSON (dict/list/str/number/bool/None); anything else stays in memory only. Callers must not change them.
Redis keys carry a namespace made from the database actually in use, so preview, live and throw-away test databases never meet."""
import asyncio
import hashlib
import json
import logging
import os
import time

import httpx

log = logging.getLogger('tejas.shared_cache')
TIMEOUT = httpx.Timeout(0.15)
PAUSE, LONGEST = 30, 600   # after a failure Redis is left alone 30 s, doubling while it keeps failing (10 min at most); one success resets it
_mem = {}
_flight = {}
_bg = set()
_redis = {'http': None, 'url': '', 'paused_until': 0.0, 'pause': PAUSE, 'native': None, 'last_error_at': 0.0}
stats = {'memory': 0, 'redis': 0, 'loads': 0, 'redis_errors': 0}


async def start():
    """Server start (lifespan) only: throw-away test harnesses never reach the real Redis."""
    url, token = os.environ.get('UPSTASH_REDIS_REST_URL', '').rstrip('/'), os.environ.get('UPSTASH_REDIS_REST_TOKEN', '')
    if url.startswith('https://') and token:
        _redis.update(url=url, http=httpx.AsyncClient(timeout=TIMEOUT, headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/json'},
                                                      limits=httpx.Limits(max_connections=32, max_keepalive_connections=16)))
    elif os.environ.get('REDIS_URL', '').startswith(('redis://', 'rediss://')):
        use_native(os.environ['REDIS_URL'])


def use_native(url):
    """Phase 100 D: a plain Redis (REDIS_URL, redis:// or rediss://) through the same commands, the same 150 ms rule and fallback."""
    import redis.asyncio as aioredis
    _redis.update(native=aioredis.from_url(url, decode_responses=True, socket_timeout=0.15, socket_connect_timeout=0.15, max_connections=32),
                  paused_until=0.0, pause=PAUSE)


def state():
    """For the Infra card: which shared cache is set up and whether it is answering (never the URL or token)."""
    kind = 'upstash' if _redis['http'] else 'redis' if _redis['native'] else None
    if not kind:
        return {'piece': 'shared_cache', 'env': ['REDIS_URL', 'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN'], 'status': 'not set', 'kind': None}
    left = _redis['paused_until'] - time.monotonic()
    return {'piece': 'shared_cache', 'env': ['REDIS_URL', 'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN'], 'kind': kind,
            'status': 'fallback' if left > 0 else 'connected', 'fallback_for_s': max(0, round(left)), 'errors': stats['redis_errors'],
            'hits': stats['redis'], 'memory_hits': stats['memory'], 'loads': stats['loads']}


async def close():
    if _redis['native']:
        await _redis['native'].aclose()
        _redis['native'] = None
    if _redis['http']:
        await _redis['http'].aclose()
        _redis['http'] = None


def _namespace():
    from .db import db
    # CACHE_PREFIX names this site's cache space (NeetLive: nl); unset = JeeLive's own 'jl'
    return (os.environ.get('CACHE_PREFIX', '').strip() or 'jl') + ':' + hashlib.sha256((os.environ.get('MONGO_URL', '') + '|' + db.name).encode()).hexdigest()[:12] + ':'


def _throwaway():
    """A tejas_isolated_* test database is never cached: its suites change data and read it back at once."""
    from .db import db
    return db.name.startswith('tejas_isolated_')


async def probe():
    """The Infra card's look: one PING (150 ms) so a Redis that died is shown as fallback at once, not at the next cache miss."""
    if _redis['http'] or _redis['native']:
        await _command(['PING'])


async def _command(cmd):
    http, native = _redis['http'], _redis['native']
    if not (http or native) or time.monotonic() < _redis['paused_until']:
        return None
    try:
        if native:
            out = await asyncio.wait_for(native.execute_command(*cmd), 0.15)
            _redis['pause'] = PAUSE
            return out
        r = await asyncio.wait_for(http.post(_redis['url'], json=cmd), 0.15)   # 150 ms for the whole call, connect included
        body = r.json() if 200 <= r.status_code < 300 else None
        if isinstance(body, dict) and 'error' not in body:
            _redis['pause'] = PAUSE
            return body.get('result')
        reason = f'http {r.status_code}' if body is None else 'redis error reply'
    except Exception as exc:  # noqa: BLE001  any trouble -> MongoDB; never the token, URL or reply text in the log
        reason = type(exc).__name__
    stats['redis_errors'] += 1
    _redis['last_error_at'] = time.time()
    pause = _redis['pause']
    _redis.update(paused_until=time.monotonic() + pause, pause=min(LONGEST, pause * 2))
    log.warning('shared cache: Redis skipped for %ss (%s); MongoDB answers meanwhile', pause, reason)
    return None


async def _redis_get(key, ttl, t):
    raw = await _command(['GET', _namespace() + key])
    try:
        born, value = json.loads(raw) if isinstance(raw, str) else (None, None)
        return (born, value) if isinstance(born, (int, float)) and 0 <= t - born < ttl else None
    except (ValueError, TypeError):
        return None


def _redis_put(key, born, value, ttl):
    try:
        raw = json.dumps([born, value], separators=(',', ':'), allow_nan=False)
    except (TypeError, ValueError):
        return
    task = asyncio.get_running_loop().create_task(_command(['SET', _namespace() + key, raw, 'EX', max(1, int(ttl))]))
    _bg.add(task)
    task.add_done_callback(_bg.discard)


async def _fill(key, ttl, load):
    t = time.time()
    got = await _redis_get(key, ttl, t)
    if got:
        stats['redis'] += 1
    else:
        got = (t, await load())
        stats['loads'] += 1
        _redis_put(key, got[0], got[1], ttl)
    if len(_mem) >= 512:
        _mem.clear()
    _mem[key] = got
    return got[1]


def _landed(key, task):
    if _flight.get(key) is task:
        del _flight[key]
    if not task.cancelled():
        task.exception()


async def read(key, ttl, load):
    """The value for key, at most ttl seconds old; load() is the MongoDB read used when no fresh copy exists. The read runs on its own,
    so a student who leaves mid-way never cancels it for the others waiting on the same key."""
    if _throwaway():
        return await load()
    hit = _mem.get(key)
    if hit and time.time() - hit[0] < ttl:
        stats['memory'] += 1
        return hit[1]
    task = _flight.get(key)
    if task is None:
        task = _flight[key] = asyncio.get_running_loop().create_task(_fill(key, ttl, load))
        task.add_done_callback(lambda done: _landed(key, done))
    return await asyncio.shield(task)


def forget(key=None):
    """This server forgets now (an owner change made here); other servers catch up within the ttl."""
    if key is None:
        _mem.clear()
    else:
        _mem.pop(key, None)
