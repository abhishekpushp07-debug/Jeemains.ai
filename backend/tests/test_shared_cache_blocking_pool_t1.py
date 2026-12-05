"""T1 probe (iteration 191): shared_cache with the REAL redis.asyncio.BlockingConnectionPool (what _redis() builds when
REDIS_URL is set). redis-py 7.x raises redis.exceptions.ConnectionError("No connection available.") when the pool wait
times out (not MaxConnectionsError); shared_cache relies on its own asyncio.wait_for(TIMEOUT) firing first. Also a
silent TCP server (Redis that never answers) to see whether socket_timeout (redis TimeoutError -> instant pause) or the
outer wait_for (busy) wins. Local only: fakeredis + a 127.0.0.1 socket, no network Redis."""
import asyncio
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fakeredis = pytest.importorskip("fakeredis")

import shared_cache  # noqa: E402
from redis import asyncio as aioredis  # noqa: E402


def _reset(monkeypatch, client):
    monkeypatch.setattr(shared_cache, "_client", client)
    monkeypatch.setattr(shared_cache, "_made", True)
    monkeypatch.setattr(shared_cache, "_down_until", 0.0)
    monkeypatch.setattr(shared_cache, "_slow", 0)
    shared_cache.stats.clear()


# Real BlockingConnectionPool, every connection held by a burst: the 21st read is a miss, nothing paused
def test_blocking_pool_exhausted_is_busy_not_pause(monkeypatch):
    async def main():
        server = fakeredis.FakeServer()
        pool = aioredis.BlockingConnectionPool(connection_class=fakeredis.aioredis.FakeConnection, server=server,
                                               max_connections=shared_cache.POOL, timeout=shared_cache.TIMEOUT)
        client = aioredis.Redis(connection_pool=pool)
        _reset(monkeypatch, client)
        await client.set(shared_cache.namespace() + "rf:k", b"1", ex=60)
        held = [await pool.get_connection() for _ in range(shared_cache.POOL)]
        got = [await shared_cache.get("rf:k") for _ in range(3)]
        for c in held:
            await pool.release(c)
        after = await shared_cache.get("rf:k")
        return got, after
    got, after = asyncio.new_event_loop().run_until_complete(main())
    print("stats", dict(shared_cache.stats))
    assert got == [None, None, None]
    assert shared_cache.stats["errors"] == 0, f"pool wait timeout paused the shared copy: {dict(shared_cache.stats)}"
    assert after is not None


# Redis that accepts but never answers (one slow answer): must be a busy miss, not an instant 30 s pause
def test_silent_server_single_slow_answer_is_busy(monkeypatch):
    async def main():
        async def handler(reader, writer):
            try:
                await asyncio.sleep(5)
            except BaseException:
                pass
        srv = await asyncio.start_server(handler, "127.0.0.1", 0)
        port = srv.sockets[0].getsockname()[1]
        T = shared_cache.TIMEOUT
        pool = aioredis.BlockingConnectionPool.from_url(f"redis://127.0.0.1:{port}/0", max_connections=shared_cache.POOL,
                                                        timeout=T, socket_connect_timeout=T, socket_timeout=T)
        client = aioredis.Redis(connection_pool=pool)
        outcomes = []
        for _ in range(8):
            _reset(monkeypatch, client)
            await shared_cache.get("rf:k")
            outcomes.append("busy" if shared_cache.stats["errors"] == 0 else "paused")
        await client.aclose()
        srv.close()
        return outcomes
    outcomes = asyncio.new_event_loop().run_until_complete(main())
    print("outcomes", outcomes)
    assert all(o == "busy" for o in outcomes), f"single slow answer paused the shared copy: {outcomes}"
