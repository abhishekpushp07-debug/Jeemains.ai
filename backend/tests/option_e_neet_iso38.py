"""TEST-ONLY Phase 38b: the NEET fix form takes options (A)–(D) only. Saving a question fix with an option E is refused (422); A–D saves.
Red before the fix: the E label was accepted (200). Disposable DB; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/option_e_neet_iso38.py
"""
import asyncio, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from reader_neet_iso33 import read  # noqa: E402
from tejas import structure  # noqa: E402


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own38e')
    r = await read(own, 'base', 'TEST NEET option E'); bid = r['b']['id']; m = r['mocks'][0]; q = m['questions'][3]
    body = lambda labels, rev: {'revision': rev, 'question_id': q['id'], 'response_type': 'mcq', 'option_labels': labels, 'answer': 'A', 'complete': True, 'confirmed': True}
    x = await own.post(f"/api/admin/books/{bid}/mocks/{m['_id']}/fix", json=body(list('ABCDE'), m['revision']))
    check('NEET fix with an option E is refused (422) with the (A)–(D) reason', x.status_code == 422 and 'Option E' in x.text, (x.status_code, x.text[:160]))
    row = await H.TDB.tejas_book_mocks.find_one({'_id': m['_id']})
    check('nothing changed (same revision)', row['revision'] == m['revision'])
    y = await own.post(f"/api/admin/books/{bid}/mocks/{m['_id']}/fix", json=body(list('ABCD'), m['revision']))
    check('A–D saves (200)', y.status_code == 200, (y.status_code, y.text[:160]))
    check('no AI call', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
