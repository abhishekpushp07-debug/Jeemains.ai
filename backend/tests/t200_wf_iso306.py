"""TEST-ONLY iteration 306b: Score 200 Wing Fire on the real supplied PDF + source text: dry run report (every release check),
Lagao, crop job, crop check, Live, a student's start with pieces, a weightage paper. Throw-away isolated DB; storage mocked; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t200_wf_iso306.py
"""
import asyncio
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t200_iso306 import A, SRC, H, RESULTS, T, check, staff, student, upload, wait  # noqa: E402

from tejas import t200_papers as P  # noqa: E402
from tejas.t200_engine import check_paper  # noqa: E402


async def main():
    own = await staff('owner')
    riya = await student('9' + str(uuid.uuid4().int)[:9])
    pdf, r = await upload(own, 'wingfire', 'pdf', SRC / 'Wing_Fire_Question_Bank.pdf')
    check('Wing Fire PDF kept', r.status_code == 200 and r.json()['state'] == 'kept', r.text[:200])
    txt, r = await upload(own, 'wingfire', 'text', SRC / 'Wing_Fire_Source_Text.txt')
    check('Wing Fire text kept with 1,800 records', r.status_code == 200 and r.json()['state'] == 'kept', r.text[:200])
    r = await own.post(A + '/imports', json={'series': 'wingfire', 'pdf': pdf})
    check('Wing Fire without its text refused', r.status_code == 422, r.text[:200])
    iid = (await own.post(A + '/imports', json={'series': 'wingfire', 'pdf': pdf, 'meta': txt})).json()['id']
    v = (await wait(lambda: own.get(f'{A}/imports/{iid}'), lambda r: r.json()['state'] in ('ready', 'failed'), 240)).json()
    sm = (v.get('report') or {}).get('summary') or {}
    print('summary', {k: sm.get(k) for k in ('matched', 'held', 'unresolved', 'supplied', 'credited', 'bands', 'reasons', 'notes', 'mock_issues', 'tables')}, v['report'].get('tables'))
    for c in sm.get('checks') or []:
        check('release check: ' + c['name'], c['ok'], c['value'])
    held = (await own.get(f'{A}/imports/{iid}', params={'status': 'held'})).json()
    print('held sample', [(x['qid'], x['reasons'][:1]) for x in held['items'][:8]])
    r = await own.post(f'{A}/imports/{iid}/apply')
    check('Lagao', r.status_code == 200, r.text[:200])
    ov = await wait(lambda: own.get(A), lambda r: (r.json()['series']['wingfire']['crop'] or {}).get('state') in ('done', 'failed'), 280, 3)
    crop = ov.json()['series']['wingfire']['crop']
    check('crop job done', crop.get('state') == 'done' and crop['done'] == crop['total'], crop)
    for m in range(1, 25):
        await own.post(f'{A}/wingfire/mocks/{m}/crop-check', json={'ok': True, 'note': 'TEST'})
    ms = (await own.get(f'{A}/wingfire/mocks')).json()['mocks']
    print('blocked', [(m['mock'], m['blocked']) for m in ms if m['blocked']][:6])
    ready = [m['mock'] for m in ms if m['ready']]
    check('mocks ready after crop check', len(ready) >= 1, ready)
    mk = ready[0]
    r = await own.post(f'{A}/wingfire/mocks/{mk}/live', json={'on': True})
    pid = r.json().get('paper_id')
    check('Live', r.status_code == 200 and pid == f's200-wf-{mk:02d}-r1', r.text[:200])
    s = await own.post(f'{A}/wingfire/mocks/{mk}/samples')
    oks = [x for x in s.json()['papers'] if x.get('ok') and not x['check']]
    check('5 samples pass the re-check', len(oks) == 5, [x.get('shortage') for x in s.json()['papers']][:2] or s.json().get('shortage'))
    await own.put(f'{A}/wingfire/switches', json={'live': True, 'weightage_on': True})
    r = await riya.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('student starts Wing Fire original', r.status_code == 200 and r.json()['count'] == 75 and r.json()['test_kind'] == 'score200', r.text[:200])
    r = await riya.post('/api/score200/wingfire/weightage', json={'mock': mk})
    check('Wing Fire weightage paper', r.status_code == 200, r.text[:300])
    if r.status_code == 200:
        wp = await T.tejas_choice_papers.find_one({'id': r.json()['paper_id']})
        m = await T.tejas_t200_mocks.find_one({'_id': f'wingfire:{mk}'})
        rows = [await T.tejas_t200_items.find_one({'_id': f'wingfire:{P.qid_of(q)}'}) for q in wp['questions']]
        check('weightage obeys recipe incl. one per route', check_paper(m['recipe'], rows) == [], check_paper(m['recipe'], rows))
        print('student summary', r.json()['summary'])
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
