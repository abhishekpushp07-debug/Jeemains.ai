"""TEST-ONLY pocket 1B.4 (4 Dec): once a night at about 2:30 AM India time the 15-minute upkeep refreshes Yaad: newly published questions
come in, hidden ones leave matching, no reading is lost, no AI is called, a second run the same night does nothing. Isolated test DB (kept),
stand-in AI (bank327's, must stay unused). Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_night1b4.py
"""
import asyncio
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402  (its fixtures and stand-in AI; importing it does not run its main)
from book_publishing_iso170 import H, RESULTS, check, mkstaff  # noqa: E402
from tejas import jobs  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402
from tejas import yaad_sync as YS  # noqa: E402

DB = H.TDB
NEW = 'A spring of constant 200 N/m is compressed by 5 cm. Find the stored energy'


def ist(day, hh, mm):
    return datetime(2026, 12, day, hh, mm, tzinfo=YS.IST).timestamp()


async def live():
    return {c['_id']: c async for c in DB.tejas_yaad_cards.find({'gone': {'$ne': True}}, {'text': 1, 'read': 1, 'locations.set_id': 1})}


async def main():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    own, _ = await mkstaff('owner', 'night1b4')
    await B.fixtures()
    check('never brought in by the owner: the night refresh does nothing (Yaad never starts by itself)',
          await YS.nightly(ist(5, 2, 40)) is False and await DB.tejas_yaad_cards.count_documents({}) == 0)

    await own.post('/api/admin/matched/yaad/sync')
    first = await YR.next_card()
    await YR.read_card(first, {})
    sent, before = len(B.SENT), await live()
    synced = (await DB.tejas_yaad_settings.find_one({'_id': 'yaad'}))['synced_at']
    check('setup: Yaad brought in, one card read', first['_id'] in before and before[first['_id']]['read']['state'] == 'done')

    await DB.tejas_sets.insert_one({'id': 'TEST_new', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter', 'title': 'Springs 1',
                                    'published_at': B.BEFORE, 'questions': [B.q('n1', 1, NEW, ['0.25 J', '0.5 J', '1 J', '2 J'], 'A')]})
    await DB.tejas_sets.update_one({'id': 'TEST_pyq1'}, {'$set': {'title': 'TEST JEE Main 2025 · 22 Jan S1'}})   # turned TEST
    await DB.tejas_sets.update_one({'id': 'TEST_late'}, {'$set': {'archived': True}})   # deleted
    for at, why in ((ist(5, 2, 10), '2:10 AM'), (ist(5, 5, 5), '5:05 AM'), (ist(5, 14, 0), '2 PM')):
        check(f'outside the night window ({why}): nothing happens', await YS.nightly(at) is False)
    check('... and nothing changed', (await DB.tejas_yaad_settings.find_one({'_id': 'yaad'}))['synced_at'] == synced)

    check('2:35 AM India time: the refresh runs', await YS.nightly(ist(5, 2, 35)) is True)
    after = await live()
    added = [k for k in after if k not in before]
    check('one card added: the newly published question', len(added) == 1 and after[added[0]]['text'] == NEW and after[added[0]]['read']['state'] == 'unread',
          [after[k]['text'][:40] for k in added])
    left = [k for k in before if k not in after]
    gone_sets = {s for k in left for s in [x['set_id'] for x in before[k].get('locations') or []]}
    check('questions only in the TEST and deleted sets leave matching (no places, marked gone)', left and gone_sets <= {'TEST_pyq1', 'TEST_late'}, gone_sets)
    gone = [c async for c in DB.tejas_yaad_cards.find({'_id': {'$in': left}}, {'locations': 1, 'gone': 1})]
    check('... kept as records, never deleted', len(gone) == len(left) and all(c['gone'] and not c['locations'] for c in gone))
    check('no reading lost: the card read before is still read', after[first['_id']]['read']['state'] == 'done'
          and after[first['_id']]['read'].get('fingerprint') == before[first['_id']]['read'].get('fingerprint'))
    check('the refresh made no AI call', len(B.SENT) == sent, len(B.SENT) - sent)

    s1 = (await DB.tejas_yaad_settings.find_one({'_id': 'yaad'}))['synced_at']
    check('a second run the same night (2:50 AM) does nothing', await YS.nightly(ist(5, 2, 50)) is False
          and (await DB.tejas_yaad_settings.find_one({'_id': 'yaad'}))['synced_at'] == s1)
    wins = await asyncio.gather(*[YS.nightly(ist(6, 2, 31)) for _ in range(4)])
    check('next night: four upkeep runs at once (two servers) give exactly one refresh', sum(1 for w in wins if w) == 1, wins)

    keep = YS.sync

    async def broken():
        raise RuntimeError('TEST: sync broken')
    YS.sync = broken
    try:
        check('the refresh fails one night: it says so, never raises', await YS.nightly(ist(7, 2, 45)) is False)
    finally:
        YS.sync = keep
    check('... and the next upkeep run of that night tries again', await YS.nightly(ist(7, 3, 0)) is True)

    called = []

    async def seen(at=None):
        called.append(at)
    YS.nightly = seen
    try:
        await jobs.maintenance()
        await asyncio.sleep(0.3)
    finally:
        YS.nightly = keep_night
    check('the 15-minute upkeep starts the night refresh beside its run', len(called) == 1, called)

    async def bad(at=None):
        raise RuntimeError('TEST: nightly broken')
    YS.nightly = bad
    try:
        await DB.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_run': 1}})
        await jobs.maintenance()
        await asyncio.sleep(0.3)
    finally:
        YS.nightly = keep_night
    m = await DB.tejas_operations.find_one({'id': 'maintenance'})
    check('fenced: a broken night refresh does not stop the upkeep (its record is written)', m['last_run'] > 1, m.get('last_run'))
    check('no real DB handle touched', not H.leftover_real_handles())


keep_night = YS.nightly


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} yaad_night1b4 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
