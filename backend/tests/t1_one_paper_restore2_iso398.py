"""TEST-ONLY (T1 probe, iteration 398: two papers of one section in one restore; lock follows the restored paper): NEET 2027 one-paper section — does Library restore (or a stale lock) let a second paper in?
Disposable DB; storage mocked; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/t1_one_paper_restore2_iso398.py
"""
import asyncio, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, drain  # noqa: E402
from tejas import structure  # noqa: E402
from one_paper_lock_iso38 import write, papers, SEC  # noqa: E402

DB = H.TDB


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own38s')
    ids = []
    for i in (1, 2):
        r = await write(own, i)
        check(f'paper {i} in', r.status_code == 200, r.text[:200])
        ids.append(r.json()['id'])
        sr = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': ids[-1]}], 'to': 'library'}); await drain(100)
        check(f'paper {i} to Library', sr.status_code == 200, sr.text[:200])
        await DB.tejas_one_paper.update_many({}, {'$inc': {'at': -300}})
    check('both archived, section empty', await papers() == 0, await papers())
    rr = await own.post('/api/admin/library/restore', json={'ids': ids}); await drain(100)
    check('restore both papers of one section together -> 409', rr.status_code == 409, (rr.status_code, rr.text[:200]))
    check('nothing restored after the 409', await papers() == 0 and await DB.tejas_sets.count_documents({'id': {'$in': ids}, 'archived': True}) == 2, await papers())
    rr = await own.post('/api/admin/library/restore', json={'ids': [ids[0]]}); await drain(100)
    check('restore one alone -> 200, one paper', rr.status_code == 200 and await papers() == 1, (rr.status_code, rr.text[:200]))
    lock = await DB.tejas_one_paper.find_one({'_id': SEC}) or {}
    check('lock now names the restored paper', lock.get('holder') == ids[0], lock)
    rr = await own.post('/api/admin/library/restore', json={'ids': [ids[1]]}); await drain(100)
    check('restore the other while the first holds -> 409, still one', rr.status_code == 409 and await papers() == 1, (rr.status_code, rr.text[:200]))
    r3 = await write(own, 3)
    check('a new written paper is refused while the restored one holds', r3.status_code == 409, (r3.status_code, r3.text[:200]))
    check('still exactly one paper', await papers() == 1, await papers())


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
