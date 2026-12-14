"""TEST-ONLY (speed plan, Phase 1): tejas/shared_cache.py against a stand-in Redis REST server on 127.0.0.1 (real sockets, so the 150 ms
timeout is real): healthy, never answering, 401 bad token, quota error, 500, garbage; plus single flight, cancel, load errors, entry age,
plain-JSON rule, back-off, namespace, throw-away DB bypass and secret-free logs. No MongoDB query, no real Redis, no customer data.
Run: cd /app/backend && python -u tests/perf/shared_cache_standin.py
"""
import asyncio
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
load_dotenv(Path(__file__).resolve().parents[2] / '.env')   # never overrides what is already set; no query is ever sent
from tejas import db as tdb  # noqa: E402
from tejas import shared_cache as C  # noqa: E402

RESULTS = []
TOKEN = 'TEST-standin-token-not-real'


def check(name, ok, info=''):
    RESULTS.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  :: {str(info)[:300]}'), flush=True)


class Stand:
    """A tiny Redis REST look-alike. mode: ok | silent | 401 | quota | 500 | garbage"""

    def __init__(self):
        self.mode, self.store, self.hits, self.seen_auth = 'ok', {}, 0, set()

    async def handle(self, reader, writer):
        self.hits += 1
        try:
            head = await reader.readuntil(b'\r\n\r\n')
            size = next((int(line.split(b':')[1]) for line in head.split(b'\r\n') if line.lower().startswith(b'content-length')), 0)
            self.seen_auth.update(line.split(b':', 1)[1].strip().decode() for line in head.split(b'\r\n') if line.lower().startswith(b'authorization'))
            body = json.loads(await reader.readexactly(size)) if size else []
            if self.mode == 'silent':
                await asyncio.sleep(5)
                return
            status, out = 200, None
            if self.mode == '401':
                status, out = 401, {'error': 'WRONGPASS invalid or missing auth token'}
            elif self.mode == 'quota':
                out = {'error': 'ERR max daily request limit exceeded. Limit: 10000, Usage: 10000.'}
            elif self.mode == '500':
                status, out = 500, {'error': 'internal'}
            elif self.mode == 'garbage':
                out = 'not json at all'
            else:
                cmd = [str(x) for x in body]
                if cmd[0] == 'SET':
                    self.store[cmd[1]] = (cmd[2], time.time() + int(cmd[4]) if len(cmd) > 4 and cmd[3] == 'EX' else None)
                    out = {'result': 'OK'}
                elif cmd[0] == 'GET':
                    v = self.store.get(cmd[1])
                    out = {'result': v[0] if v and (v[1] is None or v[1] > time.time()) else None}
                else:
                    out = {'result': 'PONG'}
            raw = out.encode() if isinstance(out, str) else json.dumps(out).encode()
            writer.write(b'HTTP/1.1 %d X\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n' % (status, len(raw)) + raw)
            await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError):
            pass
        finally:
            writer.close()


def reset(url=None):
    C._mem.clear()
    C._flight.clear()
    C.stats.update(memory=0, redis=0, loads=0, redis_errors=0)
    C._redis.update(paused_until=0.0, pause=C.PAUSE)
    if url is not None:
        C._redis.update(url=url, http=httpx.AsyncClient(timeout=C.TIMEOUT, headers={'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/json'}))


async def settle():
    await asyncio.sleep(0.05)
    await asyncio.gather(*list(C._bg), return_exceptions=True)


async def main():
    stand = Stand()
    server = await asyncio.start_server(stand.handle, '127.0.0.1', 0)
    url = 'http://127.0.0.1:%d' % server.sockets[0].getsockname()[1]
    logs = []
    handler = logging.Handler()
    handler.emit = lambda r: logs.append(r.getMessage())
    C.log.addHandler(handler)
    calls = {'n': 0}

    def loader(value, delay=0.0):
        async def load():
            calls['n'] += 1
            await asyncio.sleep(delay)
            return value
        return load

    # A. no Redis at all: memory only
    reset()
    C._redis['http'] = None
    calls['n'] = 0
    a = await C.read('k-a', 0.3, loader({'x': 1}))
    b = await C.read('k-a', 0.3, loader({'x': 2}))
    check('no Redis: first read loads MongoDB, second within ttl is the same copy from memory', a == {'x': 1} and b == {'x': 1} and calls['n'] == 1 and C.stats['memory'] == 1, (a, b, calls, C.stats))
    await asyncio.sleep(0.35)
    c = await C.read('k-a', 0.3, loader({'x': 3}))
    check('no Redis: after the ttl the next read loads again (never older than ttl)', c == {'x': 3} and calls['n'] == 2, (c, calls))

    # B. single flight
    reset()
    C._redis['http'] = None
    calls['n'] = 0
    got = await asyncio.gather(*[C.read('k-b', 10, loader([1, 2, 3], 0.1)) for _ in range(20)])
    check('single flight: 20 students at once -> one MongoDB read, all get it', calls['n'] == 1 and all(g == [1, 2, 3] for g in got), calls)

    # C. the first student leaves mid-way: the others still get the value
    reset()
    C._redis['http'] = None
    calls['n'] = 0
    first = asyncio.ensure_future(C.read('k-c', 10, loader('v', 0.2)))
    await asyncio.sleep(0.02)
    second = asyncio.ensure_future(C.read('k-c', 10, loader('other', 0.2)))
    await asyncio.sleep(0.02)
    first.cancel()
    v2 = await second
    check('cancel: a leaving student does not cancel the read for the one waiting', v2 == 'v' and calls['n'] == 1 and first.cancelled(), (v2, calls))

    # D. MongoDB error: every waiter sees it, nothing cached, next read retries
    reset()
    C._redis['http'] = None

    async def broken():
        await asyncio.sleep(0.05)
        raise RuntimeError('TEST mongo down')
    outs = await asyncio.gather(*[C.read('k-d', 10, broken) for _ in range(3)], return_exceptions=True)
    ok = await C.read('k-d', 10, loader('back'))
    check('load error: all waiters get the error, nothing is cached, the next read succeeds', all(isinstance(o, RuntimeError) for o in outs) and ok == 'back', outs)

    # E. healthy stand-in Redis: one server loads, a second server reads Redis
    reset(url)
    stand.mode, stand.store = 'ok', {}
    calls['n'] = 0
    v = await C.read('k-e', 10, loader({'rows': [{'id': 'TEST-1', 'n': 2.5, 'ok': True, 'none': None}]}))
    await settle()
    key = next(iter(stand.store), '')
    raw, exp = stand.store.get(key, (None, 0))
    check('healthy Redis: MongoDB read once, value written with EX = ttl', calls['n'] == 1 and raw and 9 <= exp - time.time() <= 10.5, (calls, stand.store))
    check('namespace: key is jl:<12 hex>:k-e, carries no secret', key.startswith('jl:') and key.endswith(':k-e') and len(key.split(':')[1]) == 12 and TOKEN not in key, key)
    C._mem.clear()   # as a second server with an empty memory
    w = await C.read('k-e', 10, loader({'rows': 'WRONG'}))
    check('second server: same value from Redis, no MongoDB read', w == v and calls['n'] == 1 and C.stats['redis'] == 1, (w, calls, C.stats))
    check('bearer token sent only in the Authorization header', stand.seen_auth == {'Bearer ' + TOKEN}, stand.seen_auth)

    # F. an entry born longer ago than the ttl is not used, even if Redis still holds it
    stand.store[key] = (json.dumps([time.time() - 11, {'rows': 'OLD'}]), time.time() + 100)
    C._mem.clear()
    x = await C.read('k-e', 10, loader({'rows': 'FRESH'}))
    check('entry age: a copy older than the ttl is ignored -> MongoDB', x == {'rows': 'FRESH'} and calls['n'] == 2, x)

    # G. not plain JSON: memory only
    before = len(stand.store)
    d = await C.read('k-g', 10, loader({'at': datetime(2026, 12, 5)}))
    await settle()
    d2 = await C.read('k-g', 10, loader('WRONG'))
    check('not plain JSON (datetime): never sent to Redis, memory still serves it', len(stand.store) == before and d == d2 and isinstance(d['at'], datetime), stand.store.keys())

    # H. Redis never answers: the student waits at most ~150 ms once, then Redis is skipped
    reset(url)
    stand.mode = 'silent'
    t = time.perf_counter()
    s1 = await C.read('k-h1', 10, loader('mongo'))
    slow = (time.perf_counter() - t) * 1000
    hits = stand.hits
    t = time.perf_counter()
    s2 = await C.read('k-h2', 10, loader('mongo2'))
    fast = (time.perf_counter() - t) * 1000
    check('Redis silent: MongoDB answers within the 150 ms cap (+ a little)', s1 == 'mongo' and slow < 400, f'{slow:.0f} ms')
    check('Redis silent: then skipped (no new call, no wait) for the pause', s2 == 'mongo2' and stand.hits == hits and fast < 60 and C._redis['paused_until'] - time.monotonic() > 25, f'{fast:.0f} ms hits {stand.hits}/{hits}')

    # I-K. bad token, quota, 500, garbage -> MongoDB, no error to the student
    for mode in ('401', 'quota', '500', 'garbage'):
        reset(url)
        stand.mode = mode
        r = await C.read('k-' + mode, 10, loader('from-mongo-' + mode))
        check(f'Redis {mode}: the student gets the MongoDB value, Redis paused', r == 'from-mongo-' + mode and C.stats['redis_errors'] >= 1 and C._redis['paused_until'] > time.monotonic(), (r, C.stats))

    # L. back-off doubles while failing, one success resets it
    reset(url)
    stand.mode = '500'
    pauses = []
    for _ in range(3):
        C._redis['paused_until'] = 0.0
        await C._command(['GET', 'x'])
        pauses.append(C._redis['pause'])
    stand.mode = 'ok'
    C._redis['paused_until'] = 0.0
    await C._command(['PING'])
    check('back-off: 30 -> 60 -> 120 -> 240 s while failing, back to 30 after a success', pauses == [60, 120, 240] and C._redis['pause'] == 30, (pauses, C._redis['pause']))
    check('logs: never the token or the Redis address', logs and not any(TOKEN in m or url in m for m in logs), logs[:3])

    # M. a throw-away test database is never cached
    real = tdb.db

    class Fake:
        name = 'tejas_isolated_standin'
    tdb.db = Fake()
    try:
        reset()
        calls['n'] = 0
        await C.read('k-m', 10, loader(1))
        await C.read('k-m', 10, loader(2))
        check('throw-away tejas_isolated_* DB: every read goes to MongoDB, nothing kept', calls['n'] == 2 and not C._mem, (calls, C._mem))
        ns_test = C._namespace()
    finally:
        tdb.db = real
    check('namespace differs per database (preview / live / tests never meet)', ns_test != C._namespace(), (ns_test, C._namespace()))

    C.log.removeHandler(handler)
    server.close()
    print(f'TOTAL {len(RESULTS)} PASS {sum(RESULTS)} FAIL {len(RESULTS) - sum(RESULTS)}', flush=True)


asyncio.run(main())
