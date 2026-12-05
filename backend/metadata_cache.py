"""Bounded in-process cache, ONLY for explicitly public RF metadata (catalog, card pools).

No auth/authority, student information, answers, wallets or academic responses.
The source loader remains authoritative; errors/timeouts are never cached.
"""
import asyncio
from collections import Counter, OrderedDict
import json
import time

import shared_cache

# The budget must hold every subject's card pool at once: when it was smaller than the pools of a PCM Mixed round, each
# new round pushed one pool out and read thousands of cards from the database again (tools/db_audit.py shows it).
BUDGET_BYTES, MAX_ENTRY_BYTES, MAX_ENTRIES, MAX_FLIGHTS = 24 * 1024 * 1024, 2 * 1024 * 1024, 64, 64
PRIVATE = ("mine:",)  # a student's own copy: kept in this server's memory only, never in the shared copy


class MetadataCache:
    """A copy past its time keeps answering for one more `ttl` while a single reload runs in the background, so after the
    first load no request waits for the database (a PCM round used to wait ~100 ms for three pools every 2 minutes).
    `shared`: this cache's name in the optional shared copy (shared_cache.py, off without REDIS_URL); None = memory only.
    A load first looks there, so many servers read the source once between them."""
    def __init__(self, *, disabled=False, shared=None):
        self.disabled = disabled
        self.shared = shared
        self.stats = Counter()
        self._l1, self._flights = OrderedDict(), {}
        self._bytes, self._epoch = 0, 0

    def _remember(self, key, value, raw, ttl):
        if len(raw) > MAX_ENTRY_BYTES:
            return
        if key in self._l1:
            self._bytes -= self._l1.pop(key)[2]
        weight = len(raw) * 3  # conservative JSON-to-object memory estimate
        self._l1[key] = (time.monotonic() + ttl, value, weight, ttl)
        self._bytes += weight
        while self._bytes > BUDGET_BYTES or len(self._l1) > MAX_ENTRIES:
            self._bytes -= self._l1.popitem(last=False)[1][2]

    async def get(self, key):
        entry = self._l1.get(key)
        if entry and entry[0] > time.monotonic():
            self._l1.move_to_end(key)
            self.stats['memory_hits'] += 1
            return entry[1], 'HIT-MEMORY'
        return None

    async def get_or_load(self, key, loader, ttl=60):
        if self.disabled:
            return await loader(), 'BYPASS'
        hit = await self.get(key)
        if hit is not None:
            return hit
        entry = self._l1.get(key)
        if entry and entry[0] + entry[3] > time.monotonic():  # past its time, still within the grace: answer, reload once behind
            self._l1.move_to_end(key)
            if key not in self._flights and len(self._flights) < MAX_FLIGHTS:
                self._start(key, loader, ttl)
            self.stats['stale_hits'] += 1
            return entry[1], 'HIT-STALE'
        if entry:
            self._bytes -= self._l1.pop(key)[2]
        pending = self._flights.get(key)
        if pending:
            self.stats['coalesced'] += 1
            return (await asyncio.shield(pending))[0], 'COALESCED'
        if len(self._flights) >= MAX_FLIGHTS:
            return await loader(), 'BYPASS'
        return await asyncio.shield(self._start(key, loader, ttl))

    def _start(self, key, loader, ttl):
        task = asyncio.create_task(self._load(key, loader, ttl, self._epoch))
        self._flights[key] = task

        def release(done):
            if self._flights.get(key) is done:
                self._flights.pop(key, None)
            if not done.cancelled():
                done.exception()  # also consume a failed loader if all callers disconnected
        task.add_done_callback(release)
        return task

    async def _load(self, key, loader, ttl, epoch):
        skey = f"{self.shared}:{key}" if self.shared and not key.startswith(PRIVATE) else None
        got = await shared_cache.get(skey) if skey else None
        if got:
            try:
                value = json.loads(got[0])
            except ValueError:
                value = None
            if value is not None:
                self.stats['shared_hits'] += 1
                if epoch == self._epoch:
                    self._remember(key, value, got[0], min(ttl, max(1.0, got[1])))  # no longer than the shared copy has left
                return value, 'HIT-SHARED'
        value = await loader()  # never catch/cache source exceptions
        self.stats['source_loads'] += 1
        try:
            raw = json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()
        except (TypeError, ValueError):
            return value, 'BYPASS'
        if epoch == self._epoch and value is not None:
            self._remember(key, value, raw, ttl)
            if skey and json.loads(raw) == value:  # only a copy that reads back exactly the same (no tuples, no number keys)
                await shared_cache.put(skey, raw, ttl)
        return value, 'MISS'

    async def invalidate_prefix(self, prefix):
        self._epoch += 1
        for key in list(self._l1):
            if key.startswith(prefix):
                self._bytes -= self._l1.pop(key)[2]
        for key in list(self._flights):
            if key.startswith(prefix):
                self._flights.pop(key, None)
        if self.shared:
            await shared_cache.drop_prefix(f"{self.shared}:{prefix}")

    async def close(self):
        self._l1.clear()
        await shared_cache.close()  # the server is stopping: its connection to the shared copy goes too


metadata_cache = MetadataCache(shared="rf")
