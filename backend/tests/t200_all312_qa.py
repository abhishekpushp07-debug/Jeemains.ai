"""TEST-ONLY iteration 312 QA add-on: staff (reviewer) refused on the 3 "sab ek saath" routes, Live audit rows, racing taps
(two crop-pass-all at once, two all/live at once) give no double Live paper, and a Live mock is 'already' for crop-pass-all.
Isolated DB (kept, never dropped; name in /root/p2/kept_test_dbs.txt); storage mocked in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t200_all312_qa.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, staff  # noqa: E402
from t200_all312 import B, mocks, setup  # noqa: E402


async def main():
    assert not H.leftover_real_handles()
    own, rev = await staff('owner'), await staff('reviewer')
    # Owner only: reviewer staff refused
    for path, body in (('crop-pass', {}), ('samples', None), ('live', {'mocks': [1]})):
        r = await rev.post(f'{B}/all/{path}', json=body)
        check(f'reviewer refused: all/{path} (403)', r.status_code == 403, r.status_code)
    await setup(own)

    # Racing crop-pass-all taps
    a, b = await asyncio.gather(own.post(f'{B}/all/crop-pass', json={}), own.post(f'{B}/all/crop-pass', json={}))
    ga, gb = a.json(), b.json()
    print('race crop-pass', len(ga['passed']), len(ga['already']), len(gb['passed']), len(gb['already']))
    n_audit = await T.tejas_audits.count_documents({'action': 'Score 200 crop check', 'detail': 'pass (sab ek saath)'})
    check('two racing crop-pass-all: all 24 passed once in total, 24 audit rows', a.status_code == b.status_code == 200
          and len(ga['passed']) + len(gb['passed']) == 24 and n_audit == 24, (len(ga['passed']), len(gb['passed']), n_audit))
    check('nothing Live after crop pass', not any(m['status'] == 'live' for m in (await mocks(own)).values()))

    # Racing all/live taps on the same list
    a, b = await asyncio.gather(own.post(f'{B}/all/live', json={'mocks': [1, 2, 3]}), own.post(f'{B}/all/live', json={'mocks': [1, 2, 3]}))
    la, lb = a.json(), b.json()
    print('race live', la.get('message'), '|', lb.get('message'))
    live_audit = await T.tejas_audits.count_documents({'action': 'Score 200 mock live'})
    n_papers = await T.tejas_choice_papers.count_documents({'test_kind': 'score200', 'score200.kind': 'original'})
    check('two racing all/live: mocks 1-3 Live, one paper each', a.status_code == b.status_code == 200 and n_papers == 3, n_papers)
    check('racing all/live: one audit row per Live mock (3)', live_audit == 3, live_audit)

    # Live mock is "already" for crop-pass-all; single Wapas lo keeps crop pass
    g = (await own.post(f'{B}/all/crop-pass', json={})).json()
    check('again: 24 already, none passed', g['passed'] == [] and len(g['already']) == 24, g['message'])
    r = await own.post(f'{B}/mocks/2/live', json={'on': False})
    ms = await mocks(own)
    check('Wapas lo -> draft, still crop passed and ready', r.status_code == 200 and ms[2]['status'] == 'draft' and ms[2]['crop_passed'] and ms[2]['ready'])
    lv = (await own.post(f'{B}/all/live', json={'mocks': [2]})).json()
    check('Live again via all/live reuses the same paper r1', [x['paper_id'] for x in lv['live']] == ['s200-bl-02-r1'], lv)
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
            kept.write(f'{H.TEST_DB} t200_all312_qa {int(time.time())}\n')
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
