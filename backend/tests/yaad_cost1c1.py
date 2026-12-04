"""TEST-ONLY pocket 1C.1 (4 Dec): Matched > Yaad shows per section the cards, the readings reused from AITS, the cards still to read and
their AI calls (pictures included), and the finish date at Yaad's daily limit; opening it spends nothing and starts nothing. Isolated test
DB (kept), stand-in AI (bank327's, must stay unused). Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_cost1c1.py
"""
import asyncio
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import bank_match as BM  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

DB = H.TDB


def J(r):
    return r.json().get('data', r.json()) if r.status_code == 200 else None


def on(n):
    return (datetime.now(UTC).date() + timedelta(days=n)).isoformat()


async def main():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    own, _ = await mkstaff('owner', 'cost1c1')
    stu = client()
    await B.fixtures()
    await own.post('/api/admin/matched/yaad/sync')
    all_ = [c async for c in DB.tejas_yaad_cards.find({'gone': {'$ne': True}})]
    unread = [c for c in all_ if c['read']['state'] == 'unread']
    reused = [c for c in all_ if c['read'].get('reused') == 'aits']
    check('setup: known numbers (cards, one AITS reading reused, cards to read)', len(all_) >= 8 and len(reused) == 1 and len(unread) >= 6,
          (len(all_), len(reused), len(unread)))
    pic, pic_done = unread[0]['_id'], unread[1]['_id']
    await DB.tejas_yaad_cards.update_many({'_id': {'$in': [pic, pic_done]}}, {'$set': {'pictures': True}})
    await DB.tejas_yaad_cards.update_one({'_id': pic_done}, {'$set': {'figure': {'text': 'x', 'figure': 'a ray diagram', 'options': []}}})
    await DB.tejas_yaad_cards.update_one({'_id': unread[2]['_id']}, {'$set': {'read.state': 'failed'}})
    left = len(unread) - 1

    d = J(await own.get('/api/admin/matched/yaad'))
    c = d['cost']
    check('cards still to read (a stopped card is not counted)', c['left'] == left, (c['left'], left))
    check('picture readings: only the card whose picture is not read yet', c['figures'] == 1, c['figures'])
    check('expected AI calls = one read per card left + one picture reading', c['calls'] == left + 1, c['calls'])
    check('readings reused from AITS: 1', c['reused'] == 1, c['reused'])
    check('the daily limit starts at 600', c['a_day'] == 600 and c['today_left'] == 600, c)
    check('at 600 a day it all finishes today', c['days'] == 0 and c['finish'] == on(0), c)

    rows = {r['section']: r for r in d['sections']}
    check('per section: AITS shows its reused reading', rows['AITS']['reused'] == 1, rows['AITS'])
    sums = {s: sum(1 for x in all_ if s in x['sections'] and x['_id'] != unread[2]['_id'] and x['read']['state'] == 'unread') for s in rows}
    check('per section: cards still to read are exact', all(rows[s]['left'] == sums[s] for s in rows), {s: (rows[s]['left'], sums[s]) for s in rows})
    p_sec = set(next(x for x in all_ if x['_id'] == pic)['sections'])
    check('per section: calls = cards left + their pictures', all(rows[s]['calls'] == rows[s]['left'] + (1 if s in p_sec else 0) for s in rows))
    check('per section: cards and reads as before', all(rows[s]['cards'] == sum(1 for x in all_ if s in x['sections']) for s in rows))

    calls = left + 1
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'calls_a_day': 2}})
    await DB.tejas_yaad_daily.update_one({'_id': datetime.now(UTC).date().isoformat()}, {'$set': {'calls': 1}}, upsert=True)
    c = J(await own.get('/api/admin/matched/yaad'))['cost']
    want = -(-(calls - 1) // 2)
    check(f'limit 2, 1 used today: {calls} calls finish in {want} more days', c['today_left'] == 1 and c['days'] == want and c['finish'] == on(want), c)
    await DB.tejas_yaad_daily.update_one({'_id': datetime.now(UTC).date().isoformat()}, {'$set': {'calls': 9}})
    c = J(await own.get('/api/admin/matched/yaad'))['cost']
    check('limit already used up today: the rest starts tomorrow', c['today_left'] == 0 and c['days'] == -(-calls // 2), c)

    await DB.tejas_yaad_cards.update_many({'read.state': 'unread'}, {'$set': {'read.state': 'done'}})
    c = J(await own.get('/api/admin/matched/yaad'))['cost']
    check('nothing left: no calls, no finish date', c['calls'] == 0 and c['finish'] is None, c)

    check('opening the tab spent nothing and started nothing', not B.SENT and not BM._state['running']
          and not await DB.tejas_matched_locks.find_one({'_id': 'bank', 'until': {'$gt': time.time()}}))
    check('signed out: it cannot be opened', (await stu.get('/api/admin/matched/yaad')).status_code in (401, 403))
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
            kept.write(f'{H.TEST_DB} yaad_cost1c1 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
