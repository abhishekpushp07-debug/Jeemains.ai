"""TEST-ONLY iteration 307: the real release pair on an isolated DB (dropped afterwards). Bloodline = PDF + Bloodline_Final_DNA.xlsx,
Wing Fire = PDF + Wing_Fire_Source_Text.txt. Dry run -> Lagao -> crop job -> crop pass + Live on all 24 -> 5 samples on every recipe.
Prints the release checks, note kinds and each recipe's sample result / shortage.
Run: cd /app/backend && bash tests/runners/solo.sh python tests/t200_dna307.py bloodline   (or wingfire)
"""
import asyncio
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t200_iso306 import RESULTS, SRC, A, H, T, check, staff, upload, wait  # noqa: E402

SERIES = sys.argv[1] if len(sys.argv) > 1 else 'bloodline'
FILES = {'bloodline': ('Bloodline_Question_Bank.pdf', 'xlsx', 'Bloodline_Final_DNA.xlsx'),
         'wingfire': ('Wing_Fire_Question_Bank.pdf', 'text', 'Wing_Fire_Source_Text.txt')}


async def main():
    assert not H.leftover_real_handles()
    from tejas import structure
    await H.tdbmod.indexes()
    await structure.seed()
    own = await staff('owner')
    pdf_name, role, meta_name = FILES[SERIES]
    pdf, r = await upload(own, SERIES, 'pdf', SRC / pdf_name)
    check('PDF kept', r.status_code == 200, r.text[:200])
    meta, r = await upload(own, SERIES, role, SRC / meta_name)
    check(f'{meta_name} kept with 1800 items', r.status_code == 200 and r.json().get('items') == 1800, r.text[:300])
    iid = (await own.post(A + '/imports', json={'series': SERIES, 'pdf': pdf, 'meta': meta})).json()['id']
    v = (await wait(lambda: own.get(f'{A}/imports/{iid}'), lambda r: r.json()['state'] in ('ready', 'failed'), 300)).json()
    sm = (v.get('report') or {}).get('summary') or {}
    check('dry run ready', v['state'] == 'ready', v.get('say'))
    print('summary', {k: sm.get(k) for k in ('matched', 'held', 'unresolved', 'supplied', 'credited', 'bands', 'reasons', 'notes', 'mock_issues')})
    for c in sm.get('checks') or []:
        print('  check', 'OK ' if c['ok'] else 'NO ', c['name'], '::', str(c['value'])[:200])
    held = (await own.get(f'{A}/imports/{iid}', params={'status': 'held'})).json()
    print('held', held['items_total'], [(x['qid'], [str(r)[:120] for r in x['reasons']]) for x in held['items']][:10])
    noted = (await own.get(f'{A}/imports/{iid}', params={'status': 'noted'})).json()
    kinds = Counter(n['kind'] for x in noted['items'] for n in x.get('notes') or [])
    print('noted', noted['items_total'], 'kinds on first page', dict(kinds), [(x['qid'], [str(n)[:120] for n in x['notes']]) for x in noted['items']][:4])
    check('apply', (await own.post(f'{A}/imports/{iid}/apply')).status_code == 200)
    st = await wait(lambda: own.get(A), lambda r: (r.json()['series'][SERIES]['crop'] or {}).get('state') in ('done', 'failed'), 400, 3)
    crop = st.json()['series'][SERIES]['crop']
    check('crop job done 1800/1800', crop.get('state') == 'done' and crop.get('done') == 1800, crop)
    rows = await T.tejas_t200_items.find({'series': SERIES}, {'route': 1, 'seconds': 1, 'hist': 1}).to_list(None)
    print('items with route', sum(1 for x in rows if x.get('route')), 'with seconds', sum(1 for x in rows if x.get('seconds')),
          'with 2025 count', sum(1 for x in rows if (x.get('hist') or {}).get('y2025', [None])[0] is not None))
    for m in range(1, 25):
        await own.post(f'{A}/{SERIES}/mocks/{m}/crop-check', json={'ok': True, 'note': 'TEST'})
        await own.post(f'{A}/{SERIES}/mocks/{m}/live', json={'on': True})
    bad = []
    for m in range(1, 25):
        r = await own.post(f'{A}/{SERIES}/mocks/{m}/samples')
        d = r.json() if r.status_code == 200 else {}
        papers = d.get('papers') or d.get('samples') or []
        ok = sum(1 for p in papers if p.get('ok'))
        if r.status_code != 200 or ok < 5:
            bad.append((m, r.status_code, ok, str(d.get('shortage') or r.text)[:300]))
        print(f'  recipe {m:02d}: status {r.status_code}, samples ok {ok}/{len(papers)}', '' if ok == 5 else str(d)[:300])
    check('all 24 recipes give 5 valid samples', not bad, bad)
    f = [x for x in RESULTS if not x[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


async def run():
    try:
        await main()
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # this run's throw-away DB only
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
