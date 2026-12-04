"""TEST-ONLY plan Phase 3 (4 Dec): Score 200 upload size rule = the main upload machine's (100 MB), refused at the start with its sentence.
Before: up to 120 MB was taken, then the machine's second cut refused every item ("Use a PDF within 100 MB.") after the whole dry run.
Isolated test DB (kept). Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t200_limit_p3.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t200_iso306 import RESULTS, A, H, check, staff  # noqa: E402
from tejas import book_pdf  # noqa: E402
from tejas import t200_store as S  # noqa: E402

SHA = 'ab' * 32


async def main():
    own = await staff('owner')
    check('the Score 200 limit is the main machine\'s limit', S.MAX == book_pdf.LIMIT == 100 * 2**20)
    r = await own.post(A + '/files', json={'series': 'bloodline', 'role': 'pdf', 'filename': 'TEST_big.pdf', 'size': 105 * 2**20, 'sha256': SHA})
    body = r.text
    check('a 105 MB PDF is refused at the start with the Hinglish sentence (not a bare 422)', r.status_code in (400, 409, 422) and '100 MB tak' in body, (r.status_code, body[:200]))
    r = await own.post(A + '/files', json={'series': 'bloodline', 'role': 'pdf', 'filename': 'TEST_edge.pdf', 'size': 100 * 2**20, 'sha256': 'cd' * 32})
    check('exactly 100 MB is taken (its upload opens, 25 parts of 4 MB)', r.status_code == 200 and r.json().get('parts') == 25, r.text[:200])
    r = await own.post(A + '/files', json={'series': 'bloodline', 'role': 'pdf', 'filename': 'TEST_zero.pdf', 'size': 0, 'sha256': 'ef' * 32})
    check('an empty file is still refused', r.status_code == 422, r.status_code)
    await S.col('files').insert_one({'_id': 'TEST_old120', 'series': 'bloodline', 'role': 'pdf', 'state': 'kept', 'size': 110 * 2**20})
    try:
        await S.start_import('bloodline', 'TEST_old120', None, 'TEST_owner')
        refused = None
    except ValueError as e:
        refused = str(e)
    check('a 110 MB file kept under the old 120 MB rule is refused before any dry run', refused and '100 MB tak' in refused, refused)
    check('...and no dry run was queued for it', await S.col('imports').count_documents({'pdf': 'TEST_old120'}) == 0)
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
            kept.write(f'{H.TEST_DB} t200_limit_p3 {int(time.time())}\n')
        f = [x for x in RESULTS if not x[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')

asyncio.run(run())
