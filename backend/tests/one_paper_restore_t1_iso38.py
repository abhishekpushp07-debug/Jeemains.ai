"""TEST-ONLY (T1 probe, iteration 397): NEET 2027 one-paper section — does Library restore (or a stale lock) let a second paper in?
Disposable DB; storage mocked; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/one_paper_restore_t1_iso38.py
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
    own, _ = await mkstaff('owner', 'own38r')
    r1 = await write(own, 1)
    check('first paper in', r1.status_code == 200, r1.text[:200])
    a = r1.json()['id']
    sr = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': a}], 'to': 'library'}); await drain(100)
    check('first paper to Library', sr.status_code == 200, sr.text[:200])
    await DB.tejas_one_paper.update_many({}, {'$inc': {'at': -300}})
    r2 = await write(own, 2)
    check('second paper takes the freed section', r2.status_code == 200, r2.text[:200])
    rr = await own.post('/api/admin/library/restore', json={'ids': [a]}); await drain(100)
    n = await papers()
    check('PROBE restore of the old paper while another holds the section: refused or count stays 1',
          rr.status_code == 409 or n == 1, (rr.status_code, rr.text[:200], 'papers', n))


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
