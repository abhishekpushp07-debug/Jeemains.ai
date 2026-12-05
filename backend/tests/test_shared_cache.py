"""The optional shared copy (shared_cache.py) behind MetadataCache: off without REDIS_URL, shared between servers with
it, never trusted for a copy that would not read back the same, never for a student's own key, and never able to break
or slow a request when Redis fails. Uses fakeredis (no server, no network)."""
import asyncio
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fakeredis = pytest.importorskip("fakeredis")

import metadata_cache as mc  # noqa: E402
import shared_cache  # noqa: E402


def run(coro):
    return asyncio.new_event_loop().run_until_complete(coro)


@pytest.fixture
def fake(monkeypatch):
    server = fakeredis.FakeServer()
    client = fakeredis.aioredis.FakeRedis(server=server)
    monkeypatch.setattr(shared_cache, "_client", client)
    monkeypatch.setattr(shared_cache, "_made", True)
    monkeypatch.setattr(shared_cache, "_down_until", 0.0)
    shared_cache.stats.clear()
    yield client


def counting(value):
    calls = {"n": 0}

    async def load():
        calls["n"] += 1
        return value
    return load, calls


def test_off_without_url(monkeypatch):
    monkeypatch.delenv("REDIS_URL", raising=False)
    monkeypatch.setattr(shared_cache, "_client", None)
    monkeypatch.setattr(shared_cache, "_made", False)
    assert shared_cache._redis() is None
    cache = mc.MetadataCache(shared="t")
    load, calls = counting({"a": 1})
    assert run(cache.get_or_load("k", load)) == ({"a": 1}, "MISS")
    assert calls["n"] == 1


def test_second_server_reads_the_shared_copy(fake):
    one, two = mc.MetadataCache(shared="t"), mc.MetadataCache(shared="t")
    load, calls = counting({"rows": [1, 2, 3], "name": "Physics ⚛"})
    assert run(one.get_or_load("index", load, ttl=60)) == ({"rows": [1, 2, 3], "name": "Physics ⚛"}, "MISS")
    assert run(two.get_or_load("index", load, ttl=60)) == ({"rows": [1, 2, 3], "name": "Physics ⚛"}, "HIT-SHARED")
    assert calls["n"] == 1  # the source was read once for both servers
    assert run(two.get_or_load("index", load, ttl=60))[1] == "HIT-MEMORY"
    left = run(fake.ttl(shared_cache.namespace() + "t:index"))
    assert 0 < left <= 60


def test_private_and_odd_copies_stay_in_memory(fake):
    cache = mc.MetadataCache(shared="t")
    for key, value in (("mine:sid123", {"x": 1}), ("tuple", {"x": (1, 2)}), ("numkey", {1: "a"})):
        load, _ = counting(value)
        run(cache.get_or_load(key, load))
    keys = run(fake.keys("*"))
    assert keys == []  # nothing personal, nothing that would read back different


def test_unnamed_cache_never_shares(fake):
    cache = mc.MetadataCache()
    load, _ = counting({"a": 1})
    run(cache.get_or_load("k", load))
    assert run(fake.keys("*")) == []


def test_invalidate_drops_the_shared_copy(fake):
    one, two = mc.MetadataCache(shared="t"), mc.MetadataCache(shared="t")
    load, calls = counting({"v": 1})
    run(one.get_or_load("store:a", load))
    run(one.get_or_load("store:b", load))
    run(one.get_or_load("other", load))
    run(one.invalidate_prefix("store"))
    names = sorted(k.decode() for k in run(fake.keys("*")))
    assert names == [shared_cache.namespace() + "t:other"]
    assert run(two.get_or_load("store:a", load))[1] == "MISS"


def test_namespace_separates_preview_and_live(monkeypatch):
    monkeypatch.setenv("DB_NAME", "x")
    monkeypatch.setenv("MONGO_URL", "mongodb://localhost:27017")
    own = shared_cache.namespace()
    monkeypatch.setenv("MONGO_URL", "mongodb+srv://user:pw@cluster.example.net/db")
    live = shared_cache.namespace()
    assert own != live and own.startswith("jl:v1:own:") and live.startswith("jl:v1:live:")


class Broken:
    def pipeline(self, **_):
        raise ConnectionError("down")

    async def set(self, *a, **k):
        raise ConnectionError("down")


def test_broken_redis_never_breaks_and_pauses(monkeypatch):
    monkeypatch.setattr(shared_cache, "_client", Broken())
    monkeypatch.setattr(shared_cache, "_made", True)
    monkeypatch.setattr(shared_cache, "_down_until", 0.0)
    shared_cache.stats.clear()
    cache = mc.MetadataCache(shared="t")
    load, calls = counting({"a": 1})
    assert run(cache.get_or_load("k", load)) == ({"a": 1}, "MISS")
    assert shared_cache.stats["errors"] == 1
    assert shared_cache._redis() is None  # paused: the next loads do not wait on it
    cache2 = mc.MetadataCache(shared="t")
    assert run(cache2.get_or_load("k", load))[1] == "MISS"
    assert shared_cache.stats["errors"] == 1 and calls["n"] == 2


class Slow:
    def pipeline(self, **_):
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    def get(self, *_):
        pass

    def pttl(self, *_):
        pass

    async def execute(self):
        await asyncio.sleep(5)


def test_slow_redis_costs_at_most_the_timeout(monkeypatch):
    import time
    monkeypatch.setattr(shared_cache, "_client", Slow())
    monkeypatch.setattr(shared_cache, "_made", True)
    monkeypatch.setattr(shared_cache, "_down_until", 0.0)
    cache = mc.MetadataCache(shared="t")
    load, _ = counting({"a": 1})
    t0 = time.monotonic()
    assert run(cache.get_or_load("k", load))[0] == {"a": 1}
    assert time.monotonic() - t0 < shared_cache.TIMEOUT + 0.5


def test_one_slow_answer_is_a_miss_many_in_a_row_pause(monkeypatch):
    monkeypatch.setattr(shared_cache, "_client", Slow())
    monkeypatch.setattr(shared_cache, "_made", True)
    monkeypatch.setattr(shared_cache, "_down_until", 0.0)
    monkeypatch.setattr(shared_cache, "_slow", 0)
    monkeypatch.setattr(shared_cache, "TIMEOUT", 0.02)
    shared_cache.stats.clear()
    assert run(shared_cache.get("k")) is None
    assert shared_cache._redis() is not None and shared_cache.stats["errors"] == 0  # a burst: not paused
    for _ in range(shared_cache.SLOW_IN_A_ROW - 1):
        run(shared_cache.get("k"))
    assert shared_cache._redis() is None and shared_cache.stats["errors"] == 1  # Redis itself slow: paused


def test_url_makes_a_blocking_pool(monkeypatch):
    monkeypatch.setenv("REDIS_URL", "rediss://default:secret@example.invalid:12345/0")
    monkeypatch.setattr(shared_cache, "_client", None)
    monkeypatch.setattr(shared_cache, "_made", False)
    monkeypatch.setattr(shared_cache, "_down_until", 0.0)
    from redis.asyncio import BlockingConnectionPool
    client = shared_cache._redis()
    assert isinstance(client.connection_pool, BlockingConnectionPool)
    assert client.connection_pool.max_connections == shared_cache.POOL
    run(shared_cache.close())


def test_bad_json_in_shared_copy_reads_the_source(fake):
    run(fake.set(shared_cache.namespace() + "t:k", b"{not json", ex=60))
    cache = mc.MetadataCache(shared="t")
    load, calls = counting({"a": 1})
    assert run(cache.get_or_load("k", load)) == ({"a": 1}, "MISS")
    assert calls["n"] == 1
    assert json.loads(run(fake.get(shared_cache.namespace() + "t:k"))) == {"a": 1}
