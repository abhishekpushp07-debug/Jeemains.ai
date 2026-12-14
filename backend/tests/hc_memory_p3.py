"""TEST-ONLY plan Phase 3 (4 Dec): High Chance memory (which list questions a student had, and when) kept per student and brought up to
date from the attempts started since, instead of reading every mock again. Isolated test DB (kept), direct inserts, no AI.
Each step compares hc_cw.seen_all with the old way (read every High Chance mock and its attempts).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_memory_p3.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import DB, H, RESULTS, check  # noqa: E402
from tejas import hc_cw as CW  # noqa: E402


async def old_way(uid):
    mine = {p['id']: [i['hc_id'] for i in p.get('items') or []]
            async for p in DB.tejas_choice_papers.find({'user_id': uid, 'test_kind': 'high_chance'}, {'_id': 0, 'id': 1, 'items.hc_id': 1})}
    started = {}
    async for r in DB.tejas_attempts.aggregate([{'$match': {'user_id': uid, 'set_id': {'$in': list(mine)}}}, {'$group': {'_id': '$set_id', 'at': {'$max': '$started_at'}}}]):
        started[r['_id']] = r['at']
    out = {}
    for pid, got in mine.items():
        at = started.get(pid)
        for h in got if at is not None else []:
            out[h] = max(out.get(h, 0), at)
    return out


async def mock(uid, n=75, pool=6000, kind='high_chance'):
    pid = 'TEST_hc_' + uuid.uuid4().hex[:12]
    items = [{'hc_id': f'TEST_h{(hash(pid) + k * 7919) % pool}', 'token': f't{k}'} for k in range(n)]
    await DB.tejas_choice_papers.insert_one({'id': pid, 'user_id': uid, 'test_kind': kind, 'items': items, 'created_at': time.time()})
    return pid


async def start(uid, pid, at, mode='practice'):
    await DB.tejas_attempts.insert_one({'id': 'TEST_a_' + uuid.uuid4().hex[:12], 'user_id': uid, 'set_id': pid, 'started_at': at, 'mode': mode,
                                        'start_key': 'TEST' + uuid.uuid4().hex})


async def same(name, uid):
    a, b = await CW.seen_all(uid), await old_way(uid)
    check(name, a == b, (len(a), len(b), [k for k in set(a) | set(b) if a.get(k) != b.get(k)][:3]))
    return a


class Counting:
    def __init__(self, col):
        self.col, self.n = col, 0

    def find(self, *a, **k):
        self.n += 1
        return self.col.find(*a, **k)


async def main():
    t0 = time.time() - 30 * 86400
    u, other = 'TEST_u_' + uuid.uuid4().hex[:8], 'TEST_u_' + uuid.uuid4().hex[:8]
    check('nothing started yet: empty, nothing written', await CW.seen_all(u) == {} and not await DB.tejas_hc_memory.find_one({'_id': u}))
    p = [await mock(u) for _ in range(6)]
    for k, pid in enumerate(p[:4]):
        await start(u, pid, t0 + k * 3600)
    never = p[5]
    await same('first count: the same as reading every mock (a mock made and never started does not count)', u)
    mem = await DB.tejas_hc_memory.find_one({'_id': u})
    check('the memory keeps ids and times only, up to the newest start', set(mem) <= {'_id', 'seen', 'upto', 'at', 'recent', 'n', 's', 'full_at'} and mem['upto'] == t0 + 3 * 3600)
    check('... and nothing of the never-started mock', not ({i['hc_id'] for i in (await DB.tejas_choice_papers.find_one({'id': never}))['items']}
                                                           - {i['hc_id'] for pid in p[:4] for i in (await DB.tejas_choice_papers.find_one({'id': pid}))['items']})
          & {h for h, _ in mem['seen']})

    await start(u, p[4], time.time())               # an old mock started only now
    await same('an old mock started today counts with today\'s time', u)
    await start(u, p[0], time.time(), mode='retry')  # a Mistake retry of the first one
    await same('a retry of an old mock moves its questions to the new time', u)
    up = (await DB.tejas_hc_memory.find_one({'_id': u}))['upto']
    await start(u, p[1], up - 60)                    # written a little late, with a time just before the last count
    await same('a start written a minute late is not missed', u)

    cp = Counting(CW.papers)
    CW.papers = cp
    at0 = (await DB.tejas_hc_memory.find_one({'_id': u}))['at']
    try:
        a = await CW.seen_all(u)
    finally:
        CW.papers = cp.col
    check('nothing new: no mock is read again and nothing is written', cp.n == 0 and (await DB.tejas_hc_memory.find_one({'_id': u}))['at'] == at0 and a == await old_way(u), cp.n)

    old = await mock(u)
    await start(u, old, t0 - 86400)                  # an older start coming in afterwards (a restore or a move of data)
    await same('an attempt with an old time added afterwards is counted (everything counted again once)', u)
    gone = (await DB.tejas_attempts.find_one({'set_id': old}))['id']
    await DB.tejas_attempts.delete_one({'id': gone})   # TEST data in the isolated DB only
    await same('an attempt that went away no longer counts, as with the old way', u)

    q = [await mock(other) for _ in range(3)]
    await start(other, q[0], time.time())
    await DB.tejas_choice_papers.insert_one({'id': 'TEST_cs_' + uuid.uuid4().hex[:8], 'user_id': u, 'test_kind': 'choice', 'items': [{'hc_id': 'TEST_zzz'}]})
    await start(u, (await DB.tejas_choice_papers.find_one({'user_id': u, 'test_kind': 'choice'}))['id'], time.time())
    a = await same('another kind of paper (Student Choice) never counts', u)
    check('another student\'s mocks never mix in', 'TEST_zzz' not in a and await same('the other student\'s own count', other) is not None)

    new = [await mock(u) for _ in range(5)]
    for k, pid in enumerate(new):
        await start(u, pid, time.time() + k)
    got = await asyncio.gather(*[CW.seen_all(u) for _ in range(5)])
    ref = await old_way(u)
    check('five reads at once after new starts: every answer right', all(g == ref for g in got))
    await same('... and the memory right afterwards', u)

    big = 'TEST_u_' + uuid.uuid4().hex[:8]
    ids = []

    async def grow(n):
        for _ in range(n):
            ids.append(await mock(big))
            await start(big, ids[-1], t0 + len(ids) * 60)

    async def timed(fn, k=5):
        s = time.perf_counter()
        for _ in range(k):
            r = await fn(big)
        return (time.perf_counter() - s) / k, r

    await grow(300)
    await CW.seen_all(big)
    later3, a = await timed(CW.seen_all)
    old3, b = await timed(old_way)
    check('300 mocks: the same answer', a == b)
    await grow(300)
    await CW.seen_all(big)
    later6, a = await timed(CW.seen_all)
    old6, b = await timed(old_way)
    print(f'TIMES later read: {later3 * 1000:.1f} ms at 300 mocks, {later6 * 1000:.1f} ms at 600; old way {old3 * 1000:.0f} ms, {old6 * 1000:.0f} ms', flush=True)
    check('600 mocks: the same answer, and the later read is faster than the old way', a == b and later6 < old6, (round(later6 * 1000, 1), round(old6 * 1000)))
    check('history doubled: the later read does not grow with it (the old way does)', later6 < later3 * 1.6 + 0.002 and old6 > old3 * 1.4, (later3, later6, old3, old6))
    await start(big, ids[0], time.time())
    s = time.perf_counter()
    a = await CW.seen_all(big)
    one = time.perf_counter() - s
    check('one new start on 600 mocks: right, and faster than the old way', a == await old_way(big) and one < old6, round(one * 1000, 1))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} hc_memory_p3 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
