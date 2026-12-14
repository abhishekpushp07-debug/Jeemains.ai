"""TEST-ONLY T1 adversarial (iteration 330): hc_cw.seen_all memory vs the old way in odd orders. Isolated DB, direct inserts, no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_memory_t1_p3.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import DB, H, RESULTS, check  # noqa: E402
from hc_memory_p3 import old_way, mock, start  # noqa: E402
from tejas import hc_cw as CW  # noqa: E402


async def same(name, uid, expect=True):
    a, b = await CW.seen_all(uid), await old_way(uid)
    check(name, (a == b) == expect, (len(a), len(b), sum(1 for k in set(a) | set(b) if a.get(k) != b.get(k))))


async def main():
    t0 = time.time() - 20 * 86400
    # 1. delete one attempt and an older start comes in, before the next read (count unchanged)
    u = 'TEST_u_' + uuid.uuid4().hex[:8]
    p = [await mock(u) for _ in range(5)]
    for k, pid in enumerate(p[:3]):
        await start(u, pid, t0 + k * 3600)
    await same('baseline', u)
    await DB.tejas_attempts.delete_one({'user_id': u, 'set_id': p[2]})
    await start(u, p[3], t0 - 86400)   # older than upto - SKEW
    await same('delete + older start between reads (count unchanged): equals old way', u)
    # 2. an existing attempt's started_at moved later (same doc, e.g. a restart of the same attempt)
    u2 = 'TEST_u_' + uuid.uuid4().hex[:8]
    q = [await mock(u2) for _ in range(3)]
    for k, pid in enumerate(q):
        await start(u2, pid, t0 + k * 3600)
    await same('baseline 2', u2)
    await DB.tejas_attempts.update_one({'user_id': u2, 'set_id': q[0]}, {'$set': {'started_at': time.time()}})
    await same('started_at of an old attempt moved to now: equals old way', u2)
    await DB.tejas_attempts.update_one({'user_id': u2, 'set_id': q[0]}, {'$set': {'started_at': t0 - 5000}})
    await same('started_at moved back to older: equals old way', u2)
    # 3. a High Chance mock's items change after it was counted
    u3 = 'TEST_u_' + uuid.uuid4().hex[:8]
    r = await mock(u3)
    await start(u3, r, t0)
    await same('baseline 3', u3)
    await DB.tejas_choice_papers.update_one({'id': r}, {'$set': {'items': [{'hc_id': 'TEST_hnew', 'token': 't0'}]}})
    # a made paper is frozen (no code writes its items); if it ever were, the once-a-day full count puts it right
    await same('mock items changed after count: differs until the daily full count', u3, expect=False)
    await DB.tejas_hc_memory.update_one({'_id': u3}, {'$set': {'full_at': 0}})
    await same('...and after the daily full count: equals old way', u3)
    # 4. a start with the same (set, time) as a counted one inside the window
    u4 = 'TEST_u_' + uuid.uuid4().hex[:8]
    s = await mock(u4)
    tt = time.time()
    await start(u4, s, tt)
    await same('baseline 4', u4)
    await start(u4, s, tt)
    await same('duplicate (set, time) start: equals old way', u4)
    n1 = (await DB.tejas_hc_memory.find_one({'_id': u4}))['n']
    check('duplicate start: memory n follows the real count', n1 == await DB.tejas_attempts.count_documents({'user_id': u4, 'started_at': {'$gt': 0}}), n1)
    # 5. 10 reads at once while starts are written
    u5 = 'TEST_u_' + uuid.uuid4().hex[:8]
    m5 = [await mock(u5) for _ in range(8)]

    async def writer():
        for k, pid in enumerate(m5):
            await start(u5, pid, time.time() - k)
            await asyncio.sleep(0)
    await asyncio.gather(writer(), *[CW.seen_all(u5) for _ in range(10)])
    await same('concurrent reads + writes, then one read: equals old way', u5)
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
            kept.write(f'{H.TEST_DB} hc_memory_t1_p3 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
