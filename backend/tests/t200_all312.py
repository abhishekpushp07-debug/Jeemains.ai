"""TEST-ONLY iteration 312: Score 200 "sab ek saath" bar on the real Bloodline PDF: crop check Pass for all (only mocks whose
only wait is the crop check; a held item stops its mock), samples for every passed mock, Live for the chosen mocks (each through the
same gate as one Live), with validation, owner-only access, audit rows and the single buttons unchanged.
Isolated DB (kept, never dropped; name in /root/p2/kept_test_dbs.txt); storage mocked in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t200_all312.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, err, staff, student  # noqa: E402
from t200_iso306 import SRC, A, upload, wait  # noqa: E402

B = A + '/bloodline'


async def mocks(own):
    return {m['mock']: m for m in (await own.get(B + '/mocks')).json()['mocks']}


async def setup(own):
    pdf, r = await upload(own, 'bloodline', 'pdf', SRC / 'Bloodline_Question_Bank.pdf')
    check('Bloodline PDF kept', r.status_code == 200, r.text[:200])
    iid = (await own.post(A + '/imports', json={'series': 'bloodline', 'pdf': pdf})).json()['id']
    v = (await wait(lambda: own.get(f'{A}/imports/{iid}'), lambda r: r.json()['state'] in ('ready', 'failed'), 240)).json()
    check('dry run ready', v['state'] == 'ready', v.get('say'))
    check('Lagao', (await own.post(f'{A}/imports/{iid}/apply')).status_code == 200)
    ov = await wait(lambda: own.get(A), lambda r: (r.json()['series']['bloodline']['crop'] or {}).get('state') in ('done', 'failed'), 280, 3)
    crop = ov.json()['series']['bloodline']['crop']
    check('crop job done', crop.get('state') == 'done' and crop.get('done') == crop.get('total') == 1800, crop)


async def main():
    assert not H.leftover_real_handles()
    own = await staff('owner')
    riya = await student('9' + str(uuid.uuid4().int)[:9])
    for path, body in (('crop-pass', {}), ('samples', None), ('live', {'mocks': [1]})):
        r = await riya.post(f'{B}/all/{path}', json=body)
        check(f'student refused: all/{path} (403)', r.status_code == 403, r.status_code)
    r = await own.post(f'{A}/wingfire/all/crop-pass', json={})
    check('series without a PDF: 409', r.status_code == 409 and 'PDF' in (err(r) or ''), (r.status_code, err(r)))
    for bad in ({'mocks': []}, {'mocks': [0]}, {'mocks': [25]}, {'mocks': [1], 'x': 1}, {}):
        r = await own.post(f'{B}/all/live', json=bad)
        check(f'Live list refused: {bad} (422)', r.status_code == 422, r.status_code)
    r = await own.post(f'{B}/all/crop-pass', json={'note': 'x' * 501})
    check('note over 500 refused (422)', r.status_code == 422, r.status_code)

    await setup(own)
    r = await own.post(f'{B}/all/samples')
    check('samples before any Pass refused (422)', r.status_code == 422, r.text[:150])
    q3 = (await own.get(f'{B}/mocks/3')).json()['items'][4]['qid']
    r = await own.post(f'{B}/items/{q3}/hold', json={'on': True, 'why': 'TEST hold 312'})
    check('hold one item in mock 3', r.status_code == 200, r.text[:150])

    t0 = time.time()
    r = await own.post(f'{B}/all/crop-pass', json={'note': 'TEST sab pass'})
    g = r.json()
    print('crop-pass-all seconds', round(time.time() - t0, 1), g.get('message'))
    check('Crop Pass for all: 23 passed, mock 3 stopped by its held item', r.status_code == 200 and g['passed'] == [m for m in range(1, 25) if m != 3]
          and [x['mock'] for x in g['skipped']] == [3] and 'held' in g['skipped'][0]['why'] and g['already'] == [], g)
    check('message tells the count and why', g['message'].startswith('23 mock ka crop check Pass.') and 'Mock 03' in g['message'], g['message'])
    ms = await mocks(own)
    rows = {m['mock']: m async for m in T.tejas_t200_mocks.find({'series': 'bloodline'})}
    check('each Pass is bound to its own pictures (fp) and logged as "all"', all(rows[n]['crop_pass']['fp'] == rows[n]['fp'] and rows[n]['crop_pass'].get('all')
          and rows[n]['crop_log'][-1]['ok'] for n in g['passed']) and not ms[3]['crop_passed'], [rows[n].get('crop_pass', {}).get('fp') == rows[n]['fp'] for n in (1, 2)])
    check('23 ready for Live, mock 3 not', sum(m['ready'] for m in ms.values()) == 23 and not ms[3]['ready'], [n for n, m in ms.items() if not m['ready']])
    n_audit = await T.tejas_audits.count_documents({'action': 'Score 200 crop check', 'detail': 'pass (sab ek saath)'})
    check('one audit row per passed mock', n_audit == 23, n_audit)
    r = await own.post(f'{B}/all/crop-pass', json={})
    g2 = r.json()
    check('again: nothing new, 23 already, mock 3 still stopped', g2['passed'] == [] and len(g2['already']) == 23 and [x['mock'] for x in g2['skipped']] == [3], g2)
    check('nothing went Live by Pass alone', not any(m['status'] == 'live' for m in (await mocks(own)).values()))

    t0 = time.time()
    r = await own.post(f'{B}/all/samples')
    s = r.json()
    secs = round(time.time() - t0, 1)
    print('samples-all seconds', secs, s.get('message'))
    check('samples for every passed mock (23), never for mock 3', r.status_code == 200 and [x['mock'] for x in s['made']] == [m for m in range(1, 25) if m != 3], [x['mock'] for x in s.get('made', [])])
    check('each passed mock has its samples saved; none issued to students', await T.tejas_t200_samples.count_documents({'series': 'bloodline'}) == 23
          and await T.tejas_t200_issued.count_documents({}) == 0)
    print('samples ok per mock', [(x['mock'], x['ok'], x['shortage'][:1]) for x in s['made']])
    rec = (await own.get(f'{B}/recipes')).json()
    check('Recipe aur Samples shows the made samples', sum(1 for m in rec['mocks'] if m['samples_at']) == 23, [m['samples_ok'] for m in rec['mocks']])

    r = await own.post(f'{B}/all/live', json={'mocks': [3, 1, 2, 2]})
    lv = r.json()
    check('Live chosen [3,1,2,2]: 1 and 2 Live, 3 told why', r.status_code == 200 and [x['mock'] for x in lv['live']] == [1, 2]
          and [x['mock'] for x in lv['skipped']] == [3] and 'Live nahi ho sakta' in lv['skipped'][0]['why'], lv)
    p1 = await T.tejas_choice_papers.find_one({'id': 's200-bl-01-r1'}, {'open': 1, 'count': 1})
    check('their papers open with 75 questions', p1 and p1['open'] is True and p1['count'] == 75 and lv['live'][0]['paper_id'] == 's200-bl-01-r1', p1)
    r = await own.post(f'{B}/all/live', json={'mocks': [1, 4, 5]})
    lv2 = r.json()
    check('again with [1,4,5]: 1 already Live, 4 and 5 go Live', lv2['already'] == [1] and [x['mock'] for x in lv2['live']] == [4, 5] and lv2['skipped'] == [], lv2)
    ms = await mocks(own)
    check('Live now 1,2,4,5 only', sorted(n for n, m in ms.items() if m['status'] == 'live') == [1, 2, 4, 5])
    r = await own.post(f'{B}/mocks/4/live', json={'on': False})
    check('single "Wapas lo" still works', r.status_code == 200 and (await mocks(own))[4]['status'] == 'draft')
    r = await own.post(f'{B}/mocks/6/live', json={'on': True})
    check('single "Live karo" still works', r.status_code == 200 and r.json()['paper_id'] == 's200-bl-06-r1', r.text[:150])

    await own.post(f'{B}/items/{q3}/hold', json={'on': False, 'why': ''})
    g3 = (await own.post(f'{B}/all/crop-pass', json={})).json()
    check('hold taken off: mock 3 now passes in one tap', g3['passed'] == [3], g3)
    lv3 = (await own.post(f'{B}/all/live', json={'mocks': list(range(1, 25))})).json()
    check('Sab chuno -> Live: every other mock goes Live, already-Live ones listed', len(lv3['live']) + len(lv3['already']) == 24 and lv3['skipped'] == []
          and sorted(lv3['already']) == [1, 2, 5, 6], (len(lv3['live']), lv3['already'], lv3['skipped']))
    check('all 24 Live', all(m['status'] == 'live' for m in (await mocks(own)).values()))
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
            kept.write(f'{H.TEST_DB} t200_all312 {int(time.time())}\n')
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
