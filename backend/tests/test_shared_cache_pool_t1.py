"""T1 probe (iteration 190): shared_cache under many concurrent loads. With POOL=20 a burst of >20 concurrent shared
reads makes redis-py's non-blocking ConnectionPool raise MaxConnectionsError, which shared_cache counts as an error and
pauses the shared copy for 30 s for the whole process. Fail-open (source still read) but defeats the shared copy under
a burst. Uses fakeredis only (no network)."""
import asyncio
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fakeredis = pytest.importorskip("fakeredis")

import shared_cache  # noqa: E402


def test_burst_over_pool_does_not_pause_shared_copy(monkeypatch):
    async def main():
        server = fakeredis.FakeServer()
        client = fakeredis.aioredis.FakeRedis(server=server, max_connections=shared_cache.POOL)
        monkeypatch.setattr(shared_cache, "_client", client)
        monkeypatch.setattr(shared_cache, "_made", True)
        monkeypatch.setattr(shared_cache, "_down_until", 0.0)
        shared_cache.stats.clear()
        await client.set(shared_cache.namespace() + "rf:k", b"1", ex=60)
        # 20 reads in flight at once (a real network Redis holds each connection for one round trip)
        held = [await client.connection_pool.get_connection() for _ in range(shared_cache.POOL)]
        got = await shared_cache.get("rf:k")  # the 21st concurrent read
        for c in held:
            await client.connection_pool.release(c)
        after = await shared_cache.get("rf:k")  # pool free again
        return got, after
    got, after = asyncio.new_event_loop().run_until_complete(main())
    errors = shared_cache.stats["errors"]
    print("errors", errors, "after", after)
    assert errors == 0 and after is not None, (
        f"21st concurrent read over a pool of {shared_cache.POOL}: MaxConnectionsError -> shared copy paused 30 s "
        f"(after={after})")
