"""TEST-ONLY pockets 1C.2 + 1C.3 (4 Dec): Yaad's own daily AI limit inside Matched's allowance, AITS Matched always first, and the clean
stop: the limit or the AI balance running out stops Yaad with a clear message, no card is marked failed, and the 15-minute upkeep carries
on by itself the next day. Isolated test DB (kept), stand-in AI (bank327's), no real AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_limit1c2.py
(bank327's fixture AITS card now has the read_key / key pair every real attached card has: without it the card looked "AITS work waiting".)
"""
import asyncio
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import astra  # noqa: E402
from tejas import bank_match as BM  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402
from tejas.db import now  # noqa: E402

DB = H.TDB
TODAY = datetime.now(UTC).date().isoformat()


async def settle():
    for _ in range(400):
        await asyncio.sleep(0.05)
        if not BM._state['running']:
            return


async def run_worker():
    BM._state['running'] = False
    await BM.drain()


async def note():
    return ((await DB.tejas_yaad_settings.find_one({'_id': 'yaad'})) or {}).get('note', '')


async def states():
    return {x['_id']: x['n'] async for x in DB.tejas_yaad_cards.aggregate([{'$match': {'gone': {'$ne': True}}}, {'$group': {'_id': '$read.state', 'n': {'$sum': 1}}}])}


async def taken():
    return ((await DB.tejas_yaad_daily.find_one({'_id': TODAY})) or {}).get('taken', 0)


def reads():
    return sum(1 for t in B.SENT if '"question_text"' in t and '"families"' in t)


async def main():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    own, _ = await mkstaff('owner', 'limit1c2')
    await B.fixtures()
    await own.post('/api/admin/matched/yaad/sync')
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    start = await states()
    check('setup: Yaad On with cards to read', start.get('unread', 0) >= 6, start)

    # AITS first
    await DB.tejas_matched_cards.insert_one({'_id': 'M12Q06', 'link': {'state': 'attached', 'set_id': 'TEST_aits1', 'qid': 'a6', 'read_key': 'TEST_k6'}})
    await run_worker()
    check('AITS card waiting to be read: Yaad makes no call', not B.SENT, len(B.SENT))
    check('... says why on its tab', (await note()).startswith('AITS Matched pehle'), await note())
    check('... and no card is marked failed', await states() == start)
    await DB.tejas_matched_cards.update_one({'_id': 'M12Q06'}, {'$set': {'read': {'state': 'done', 'key': 'TEST_k6'}}})
    await DB.tejas_matched_reals.update_one({'_id': 'TEST_real:r1q'}, {'$set': {'stage': 'queued'}})
    await run_worker()
    check('AITS real-shift question waiting: Yaad makes no call', not B.SENT)
    await DB.tejas_matched_reals.update_one({'_id': 'TEST_real:r1q'}, {'$set': {'stage': 'done'}})
    await DB.tejas_matched_locks.update_one({'_id': 'ai'}, {'$set': {'until': now() + 120, 'token': 'other'}}, upsert=True)
    await run_worker()
    check('the AITS worker is running: Yaad makes no call', not B.SENT)
    await DB.tejas_matched_settings.update_one({'_id': 'settings'}, {'$set': {'ai_on': False}}, upsert=True)
    check('AITS Matched switched Off by the owner: Yaad is not held back by it', await YR.gate() is None)
    await DB.tejas_matched_settings.update_one({'_id': 'settings'}, {'$set': {'ai_on': True}})
    await DB.tejas_matched_locks.update_one({'_id': 'ai'}, {'$set': {'until': 0}})
    await DB.tejas_yaad_daily.update_many({}, {'$set': {'taken': 0, 'calls': 0}})   # the passing gate above took one call

    # Yaad's own daily limit, changed by the owner
    stu = client()
    check('signed out: the limit cannot be changed', (await stu.put('/api/admin/matched/yaad/limits', json={'low': 38, 'high': 51, 'calls_a_day': 3})).status_code in (401, 403))
    check('a limit of 0 is refused', (await own.put('/api/admin/matched/yaad/limits', json={'low': 38, 'high': 51, 'calls_a_day': 0})).status_code == 422)
    r = await own.put('/api/admin/matched/yaad/limits', json={'low': 38, 'high': 51})
    check('saving only the shift limits keeps the Yaad limit (600)', r.status_code == 200 and B.J(r)['calls_a_day'] == 600, r.text[:200])
    before_matched = (await DB.tejas_matched_ai_daily.find_one({'_id': TODAY}) or {}).get('used', 0)
    r = await own.put('/api/admin/matched/yaad/limits', json={'low': 38, 'high': 51, 'calls_a_day': 3})
    check('the owner sets Yaad to 3 calls a day', r.status_code == 200 and B.J(r)['calls_a_day'] == 3, r.text[:200])
    await settle()
    await run_worker()
    s = await states()
    check('limit reached: Yaad stopped after exactly 3 calls (shift matching and card reads together)', len(B.SENT) == 3 and await taken() == 3, (len(B.SENT), await taken()))
    check('... with a clear message', (await note()).startswith('Aaj ki Yaad seema (3 AI calls) poori'), await note())
    check('... the cards not read stay unread, none failed', s.get('unread') == start['unread'] - reads() and not s.get('failed'), (s, reads()))
    used = (await DB.tejas_matched_ai_daily.find_one({'_id': TODAY}) or {}).get('used', 0)
    st = await DB.tejas_matched_settings.find_one({'_id': 'settings'}) or {}
    check("inside Matched's allowance: its count went up by the same 3, its own limit unchanged", used - before_matched == 3 and 'ai_daily' not in st, (used, st))
    check('the 15-minute upkeep the same day: nothing is read (limit still reached)', await BM.resume() is True)
    await settle()
    check('... no call was made', len(B.SENT) == 3)

    await DB.tejas_yaad_daily.update_one({'_id': TODAY}, {'$set': {'taken': 0}})   # the next day (Matched's day turns at 5:30 AM India)
    check('next day: the upkeep starts Yaad again by itself', await BM.resume() is True)
    await settle()
    check('... and it makes its next 3 calls', len(B.SENT) == 6 and await taken() == 3 and (await states()).get('unread') == start['unread'] - reads(), len(B.SENT))

    # the AI balance runs out (1C.3)
    await DB.tejas_yaad_daily.update_one({'_id': TODAY}, {'$set': {'taken': 0}})
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'calls_a_day': 600}})

    def broke(system, text, images=()):
        B.SENT.append(text)
        raise astra.provider_failure(RuntimeError('Budget exceeded for this key'))
    YR.CALLS.update(opus=broke, figure=broke, second=broke)
    sent, s0 = len(B.SENT), await states()
    await run_worker()
    s = await states()
    check('balance over: Yaad stops after one try', len(B.SENT) == sent + 1, len(B.SENT) - sent)
    check('... with a clear message', 'balance' in (await note()).lower(), await note())
    check('... the card stays unread, none failed, no try counted', s == s0 and not s.get('failed')
          and await DB.tejas_yaad_cards.count_documents({'read.tries': {'$gt': 0}}) == 0, s)
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)   # balance added
    check('balance back: the upkeep carries on by itself', await BM.resume() is True)
    await settle()
    s = await states()
    check('... every card is read, none failed', not s.get('unread') and not s.get('failed'), s)

    v = B.J(await own.get('/api/admin/matched/yaad'))
    check('the Yaad tab shows the owner\'s limit and today\'s calls', v['cost']['a_day'] == 600 and v['cost']['today_left'] == 600 - await taken(), v['cost'])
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
            kept.write(f'{H.TEST_DB} yaad_limit1c2 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
