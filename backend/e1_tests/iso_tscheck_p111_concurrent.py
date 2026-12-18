"""TEST-ONLY (E1 tester, Phase 111): concurrent launch apply on a disposable DB -> switches turned On exactly once.
Run: cd /app/backend && bash /root/p2/solo.sh python -u e1_tests/iso_tscheck_p111_concurrent.py"""
import asyncio, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tests'))
from book_publishing_iso170 import H  # noqa: E402
from tejas import launch_switches as L, structure  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402


async def main():
    ok = False
    try:
        H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
        SITE['launch_switches'] = True
        res = await asyncio.gather(*[L.apply_once() for _ in range(6)], return_exceptions=True)
        lists = [r for r in res if isinstance(r, list)]
        nonempty = [r for r in lists if r]
        from tejas import db as TDB
        n_audit = await TDB.audits.count_documents({'action': 'Launch switch On (one time)', 'actor': L.BY})
        ok = len(nonempty) == 1 and n_audit == len(L.ON)
        print(('PASS' if ok else 'FAIL'), 'concurrent apply once:', [len(r) if isinstance(r, list) else repr(r)[:80] for r in res], 'audits', n_audit, flush=True)
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, 'RESULT', 'PASS' if ok else 'FAIL', flush=True)

asyncio.run(main())
