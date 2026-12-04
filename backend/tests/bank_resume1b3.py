"""TEST-ONLY pocket 1B.3 (4 Dec): after a restart, the 15-minute upkeep starts Yaad reading / whole-database matching again where it
stopped, only while the owner's Yaad switch is On, never twice, and never stopping the upkeep's other work. Isolated test DB (kept),
stand-in AI (bank327's), no real AI. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/bank_resume1b3.py
"""
import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402  (its fixtures and stand-in AI; importing it does not run its main)
from book_publishing_iso170 import H, RESULTS, check, mkstaff  # noqa: E402
from tejas import bank_match as BM  # noqa: E402
from tejas import jobs  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402
from tejas.db import now  # noqa: E402

DB = H.TDB


def reads():
    return sum(1 for t in B.SENT if '"question_text"' in t and '"families"' in t)


async def settle():
    for _ in range(300):
        await asyncio.sleep(0.05)
        if not BM._state['running']:
            return


async def main():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    own, _ = await mkstaff('owner', 'resume1b3')
    await B.fixtures()
    await own.post('/api/admin/matched/yaad/sync')
    unread = await DB.tejas_yaad_cards.count_documents({'read.state': 'unread', 'gone': {'$ne': True}})
    check('setup: Yaad synced with cards still to read', unread >= 3, unread)

    check('switch never pressed (Off): the upkeep starts nothing', await BM.resume() is False and not B.SENT)
    await jobs.maintenance()
    await settle()
    check('a whole upkeep run with Yaad Off: no AI call, its record written', not B.SENT and (await DB.tejas_operations.find_one({'id': 'maintenance'})) is not None)

    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}}, upsert=True)   # On, as before a restart
    first = await YR.next_card()
    await YR.read_card(first, {})   # one card was read before the server stopped
    before = reads()
    left = await DB.tejas_yaad_cards.count_documents({'read.state': 'unread', 'gone': {'$ne': True}})
    await DB.tejas_matched_locks.update_one({'_id': 'bank'}, {'$set': {'until': now() + 120, 'token': 'other'}}, upsert=True)
    check('another worker holds the lease: not started twice', await BM.resume() is False and reads() == before)
    await DB.tejas_matched_locks.update_one({'_id': 'bank'}, {'$set': {'until': 0}})
    BM._state['running'] = True
    check('a worker already running on this server: not started twice', await BM.resume() is False)
    BM._state['running'] = False

    await jobs.maintenance()   # the real 15-minute run after the "restart"
    await settle()
    done = await DB.tejas_yaad_cards.count_documents({'read.state': 'unread', 'gone': {'$ne': True}})
    check('the upkeep carried on from where it stopped: every card left is read, the one read before is not read again',
          done == 0 and reads() - before == left and len([t for t in B.SENT if json.loads(t).get('question_text', '').startswith(first['text'][:30])]) == 1,
          (done, reads() - before, left))
    real = await DB.tejas_bank_reals.count_documents({'paper': 'TEST_real', 'stage': 'done'})
    check('and the real paper\'s four questions were matched in the same run', real == 4, real)
    sent = len(B.SENT)
    check('nothing left: the next upkeep starts nothing and makes no AI call', await BM.resume() is False and len(B.SENT) == sent)

    await DB.tejas_yaad_cards.update_one({'_id': first['_id']}, {'$set': {'read.state': 'unread'}})
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': False}})
    check('work left but the owner pressed "Roko": nothing starts', await BM.resume() is False and len(B.SENT) == sent)

    async def broken():
        raise RuntimeError('TEST: Yaad resume broken')
    keep = BM.resume
    BM.resume = broken
    try:
        await DB.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_run': 1}})
        await jobs.maintenance()
    finally:
        BM.resume = keep
    m = await DB.tejas_operations.find_one({'id': 'maintenance'})
    lock = await DB.tejas_operations.find_one({'_id': 'maintenance-lock'})
    check('fenced: a broken Yaad resume does not stop the upkeep (its record is written, its lock freed)', m['last_run'] > 1 and lock['until'] == 0,
          (m.get('last_run'), lock))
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
            kept.write(f'{H.TEST_DB} bank_resume1b3 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
