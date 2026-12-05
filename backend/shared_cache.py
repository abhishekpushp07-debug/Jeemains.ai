"""Optional shared copy (Redis, a separate hosted service) behind each server's own memory cache (metadata_cache.py).

Off unless the REDIS_URL secret is set; no Redis process runs in this container. With many servers, the public copies
that every student already shares inside one server (Rapid Fire lists, Matched, shift papers, High Chance and Choice
banks, question tags) are read from the source once for all servers instead of once per server, and a server that has
just started answers from the shared copy instead of the source.

It can never break or slow a request: no URL, an error or an answer slower than TIMEOUT counts as "not there" and the
source is read exactly as before; after an error the shared copy is not asked again for PAUSE seconds. Never a session,
a student's own data or a per-student key goes here (metadata_cache.PRIVATE). Keys carry the server's kind (the
workspace's preview or the live app) and its database name, so preview and live never read each other's copies."""
import asyncio
import logging
import os
import re
import time
from collections import Counter

import workspace

log = logging.getLogger(__name__)
TIMEOUT, PAUSE, POOL, SLOW_IN_A_ROW = 0.25, 30.0, 20, 5
stats = Counter()
_client, _made, _down_until, _slow = None, False, 0.0, 0


def namespace() -> str:
    return f"jl:v1:{'own' if workspace.own() else 'live'}:{os.environ.get('DB_NAME', '')}:"


def _redis():
    global _client, _made
    if not _made:
        _made = True
        url = os.environ.get("REDIS_URL", "").strip()
        if url:
            try:
                from redis import asyncio as aioredis
                # A burst waits (up to TIMEOUT) for a free connection instead of failing at the 21st.
                pool = aioredis.BlockingConnectionPool.from_url(url, max_connections=POOL, timeout=TIMEOUT, socket_connect_timeout=TIMEOUT,
                                                                socket_timeout=TIMEOUT, health_check_interval=30)
                _client = aioredis.Redis(connection_pool=pool)
            except Exception as exc:  # a bad URL = off, never a failed start
                log.warning("shared cache off: %s", type(exc).__name__)
    return _client if time.monotonic() >= _down_until else None


def _pause(exc):
    global _down_until, _slow
    _down_until, _slow = time.monotonic() + PAUSE, 0
    stats["errors"] += 1
    log.warning("shared cache paused for %ss: %s", PAUSE, type(exc).__name__)  # never the URL or a value


def _busy():
    """Every connection in use by a burst, or one slow answer: this read is a miss and nothing is paused. Only
    SLOW_IN_A_ROW of them in a row (Redis itself in trouble) pause it like an error."""
    global _slow
    _slow += 1
    stats["busy"] += 1
    if _slow >= SLOW_IN_A_ROW:
        _pause(TimeoutError("slow"))


def _fine():
    global _slow
    _slow = 0


def _failed(exc):
    from redis.exceptions import ConnectionError as RedisConnectionError, MaxConnectionsError, TimeoutError as RedisTimeout
    pool_full = isinstance(exc, RedisConnectionError) and "No connection available" in str(exc)  # BlockingConnectionPool
    if pool_full or isinstance(exc, (MaxConnectionsError, RedisTimeout, asyncio.TimeoutError)):
        _busy()
    else:
        _pause(exc)


async def get(key: str):
    """(raw JSON bytes, seconds it has left) or None."""
    client = _redis()
    if client is None:
        return None
    try:
        async with client.pipeline(transaction=False) as pipe:
            pipe.get(namespace() + key)
            pipe.pttl(namespace() + key)
            raw, left = await asyncio.wait_for(pipe.execute(), TIMEOUT)
    except Exception as exc:
        _failed(exc)
        return None
    _fine()
    if raw is None or not isinstance(left, int) or left <= 0:
        stats["misses"] += 1
        return None
    stats["hits"] += 1
    return raw, left / 1000


async def put(key: str, raw: bytes, ttl: float):
    client = _redis()
    if client is None:
        return
    try:
        await asyncio.wait_for(client.set(namespace() + key, raw, ex=max(1, int(ttl))), TIMEOUT)
        stats["puts"] += 1
        _fine()
    except Exception as exc:
        _failed(exc)


async def drop_prefix(prefix: str):
    """Forget every shared copy under `prefix` (an owner's change to a list); bounded to 2 s."""
    client = _redis()
    if client is None:
        return
    pattern = namespace() + re.sub(r"([*?\[\]\\])", r"\\\1", prefix) + "*"

    async def run():
        batch = []
        async for key in client.scan_iter(match=pattern, count=200):
            batch.append(key)
            if len(batch) >= 200:
                await client.unlink(*batch)
                batch = []
        if batch:
            await client.unlink(*batch)
    try:
        await asyncio.wait_for(run(), 2.0)
    except Exception as exc:
        _pause(exc)


async def close():
    global _client, _made
    if _client is not None:
        try:
            await _client.aclose()
        except Exception:
            pass
    _client, _made = None, False
