"""TEST-ONLY pocket 1D.1 (4 Dec): Matched > Poora database opens from each shift's saved summary; a change (the worker, a claim taken away,
the limits, a Matched setting, Yaad refreshed or a card read) builds it again; opening one shift always builds it fresh; the list and the
opened shift always show the same numbers. Isolated test DB (kept), stand-in AI (bank327's), no real AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/bank_list1d1.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, mkstaff  # noqa: E402
from tejas import bank_match as BM  # noqa: E402
from tejas import bank_view as BV  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

DB = H.TDB
ADM = '/api/admin/matched'
KEYS = ('read', 'checked', 'matched', 'red', 'green', 'asked')
BUILDS = [0]
_build = BV.build


async def counted(*a, **k):
    BUILDS[0] += 1
    return await _build(*a, **k)


async def same(own, why):
    BUILDS[0] = 0
    row = next(s for s in B.J(await own.get(ADM + '/bank'))['shifts'] if s['set_id'] == 'TEST_real')
    built = BUILDS[0]
    v = B.J(await own.get(ADM + '/bank/TEST_real'))
    ok = all(row[k] == v[k] for k in KEYS) and [c['ok'] for c in row['checks']] == [c['ok'] for c in v['checks']]
    check(f'{why}: the list and the opened shift show the same numbers', ok, ({k: row[k] for k in KEYS}, {k: v[k] for k in KEYS}))
    return built


async def main():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    BV.build = counted
    own, _ = await mkstaff('owner', 'list1d1')
    await B.fixtures()
    await own.post(ADM + '/yaad/sync')
    await own.put(ADM + '/yaad/limits', json={'low': 2, 'high': 3})
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    for _ in range(4):
        await B.drain()
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': False}})
    check('setup: the real shift matched', B.J(await own.get(ADM + '/bank/TEST_real'))['matched'] >= 1)

    check('first list: built once, then saved', await same(own, 'first list') <= 1)
    check('the list again with nothing changed: no shift built (opens at once)', await same(own, 'nothing changed') == 0)
    BUILDS[0] = 0
    await own.get(ADM + '/bank/TEST_real')
    await own.get(ADM + '/bank/TEST_real')
    check('opening one shift always builds it fresh', BUILDS[0] == 2)

    await BM.touched('TEST_real')
    check('the worker touched the shift: the list builds it again', await same(own, 'after the worker') == 1)
    v = B.J(await own.get(ADM + '/bank/TEST_real'))
    m = next(x for x in v['rows'] if x['nearest'])
    await own.post(ADM + '/bank/TEST_real/remove', json={'real': m['real'], 'card': m['nearest'][0]['card'], 'on': True})
    check('a match taken away ("Hatao"): saved at once, no extra build in the list', await same(own, 'after "Hatao"') == 0)
    await own.put(ADM + '/yaad/limits', json={'low': 1, 'high': 2})
    check('the limits changed: built again', await same(own, 'after the limits') == 1)
    st = await DB.tejas_matched_settings.find_one({'_id': 'settings'}) or {}
    await DB.tejas_matched_settings.update_one({'_id': 'settings'}, {'$set': {'updated_at': time.time() + 1, 'revision': st.get('revision', 0)}}, upsert=True)
    check('a Matched setting changed: built again', await same(own, 'after a Matched setting') == 1)
    await DB.tejas_matched_settings.update_one({'_id': 'settings'}, {'$set': {'updated_at': 1}})
    await own.post(ADM + '/yaad/sync')
    check('Yaad refreshed: built again', await same(own, 'after Taaza karo') == 1)
    await DB.tejas_yaad_cards.update_one({'read.state': 'done'}, {'$set': {'read.state': 'unread'}})
    check('a Yaad card\'s reading changed: built again', await same(own, 'after a card read') == 1)
    await DB.tejas_matched_reals.update_one({'_id': 'TEST_real:r4q'}, {'$unset': {'read': ''}})
    check('a real question\'s reading changed: built again', await same(own, 'after a real read') == 1)
    check('... and then saved again', await same(own, 'settled') == 0)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        BV.build = _build
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} bank_list1d1 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
