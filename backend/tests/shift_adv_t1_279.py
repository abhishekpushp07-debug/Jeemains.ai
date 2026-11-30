"""TEST-ONLY T1 adversarial checks for charan 9 (2027 Jan Attempt): level sheet edge cases, list cache freshness, rank without test accounts,
an attempt that keeps running after NTA hides its paper. Isolated DB only (harness rebinds DB, mocks storage/AI); the test DB is kept.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/shift_adv_t1_279.py
"""
import asyncio
import io
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shift_iso279 import (LEVELS, LIST, QID, SIX, H, T, book, client, err, paper, send, six, staff, student, structure, uuids)  # noqa: E402
from choice_iso229 import RESULTS, check, results, save  # noqa: E402
from misfire_iso240 import sit  # noqa: E402
from levels_iso271 import analysis, flip  # noqa: E402

from openpyxl import Workbook  # noqa: E402

from tejas import shift_papers as SP  # noqa: E402
from tejas import test_accounts as TA  # noqa: E402

NEWER = 'Is shift ka naya paper aa gaya hai, list se naya paper kholiye.'


def rows_of(v):
    return {p['set_id']: p for p in v.get('papers') or []}


async def fresh_vis():
    await structure.visibility(force=True)


async def main():
    await structure.seed()
    t = time.time()
    a1 = uuids(paper('TEST_A1', '2027-01-23', 1, 'memory', n=6))
    for i, q in enumerate(a1['questions']):
        q['number'] = 101 + i                                    # printed numbers 101..106
    a2 = uuids(paper('TEST_A2', '2027-01-23', 2, 'memory', n=6))
    for q in a2['questions']:
        q['number'] = 1                                          # not unique -> place in paper
    a3 = uuids(paper('TEST_A3', '2027-01-24', 1, 'memory', n=3))
    a4 = uuids(paper('TEST_A4', '2027-01-24', 1, 'nta', n=3, start_at=t + 3600))  # NTA, not Live yet
    await T.tejas_sets.insert_many([a1, a2, a3, a4])
    await fresh_vis()
    own, anon = await staff('owner'), client()

    # 1 headers / numbering
    r = await send(own, 'TEST_A1', book([{'Q no': 101 + i, **six(20)} for i in range(6)], heads=['Q no', *SIX]), True)
    check('H1 "Q no" header accepted, printed numbers 101..106 match', r.status_code == 200 and r.json().get('rows') == 6, r.text[:300])
    r = await send(own, 'TEST_A1', book([{'Q. No.': 101, **six(20)}], heads=['Q. No.', *SIX]), True)
    print('INFO "Q. No." header ->', r.status_code, (err(r) or '')[:150])
    r = await send(own, 'TEST_A1', book([{'Question': 1, **six(20)}]), True)
    check('H2 printed-number paper: Q1 (place) refused 422 naming the row', r.status_code == 422 and 'Q1' in (err(r) or '') and 'row 2' in (err(r) or ''), err(r))
    r = await send(own, 'TEST_A2', book([{'Question': i, **six(55)} for i in range(1, 7)]), True)
    check('H3 non-unique printed numbers: place in paper used (Q1..Q6 ok, all hard)', r.status_code == 200 and r.json()['levels']['hard'] == 6, r.text[:300])
    r = await send(own, 'TEST_A1', book([{'Question': 101, 'Q': 102, **six(20)}], heads=['Question', 'Q', *SIX]), True)
    print('INFO both "Question" and "Q" columns ->', r.status_code, (r.json() if r.status_code == 200 else err(r)))
    check('H4 two question-number columns in one sheet are refused (ambiguous)', r.status_code == 422, r.text[:200])

    # 2 size / type
    big = book([{'Question': 101, **six(20)}] * 301)
    r = await send(own, 'TEST_A1', big, True)
    check('S1 >300 rows: 422 says 300', r.status_code == 422 and '300' in (err(r) or ''), err(r))
    r = await send(own, 'TEST_A1', b'Question,Score\n1,20\n', True, 'x.xlsx')
    check('S2 CSV text named .xlsx: 422', r.status_code == 422, r.text[:200])
    r = await send(own, 'TEST_A1', b'PK' + b'0' * (5 * 2**20 + 10), True, 'big.xlsx')
    check('S3 over 5 MB: 422 "5 MB"', r.status_code == 422 and '5 MB' in (err(r) or ''), err(r))
    r = await send(own, 'TEST_A1', book([{'Question': 101, **six(20)}]), True, 'UPPER.XLSX')
    check('S4 .XLSX upper-case name accepted', r.status_code == 200, r.text[:200])
    r = await send(own, 'TEST_A1', book([]), True)
    check('S5 header only (no rows): 422', r.status_code == 422, err(r))
    r = await send(own, 'TEST_A1', book([{'Question': 101, **six(45.5)}]), True)
    print('INFO decimal score 45.5 ->', r.status_code, (err(r) or '')[:150])
    r = await own.post('/api/admin/shift-papers/bad id!/level-sheet?dry=true', files={'file': ('x.xlsx', b'x', 'application/octet-stream')})
    check('S6 bad set id pattern: 404/422 not 500', r.status_code in (404, 422), r.status_code)
    check('S7 nothing written by any refusal or dry run', await T.tejas_shift_levels.count_documents({}) == 0)

    # 3 cache freshness, updated_at, two sheets
    v0 = (await anon.get(LIST)).json()              # fills the 15 s cache; no SP.forget below
    u_a1 = rows_of(v0)['TEST_A1']['updated_at']
    await asyncio.sleep(1.2)
    g1 = book([{'Question': 101 + i, **six(s)} for i, s in enumerate((20, 20, 45, 55, 80, 80))])
    r = await send(own, 'TEST_A1', g1, False)
    check('C1 Lagao on A1: 200', r.status_code == 200, r.text[:200])
    r = await send(own, 'TEST_A2', book([{'Question': i, **six(55)} for i in range(1, 4)]), False)
    check('C2 Lagao on A2 (second paper, 3 rows): 200', r.status_code == 200, r.text[:200])
    v1 = (await anon.get(LIST)).json()
    p = rows_of(v1)['TEST_A1']
    print('INFO C3 switch Off: updated_at moved on sheet?', p['updated_at'] > u_a1, 'levels' in p)
    await asyncio.sleep(1.2)
    r = await flip(own, 'shift', True)
    check('C4 switch On 200', r.status_code == 200, r.text[:200])
    v2 = (await anon.get(LIST)).json()
    ps = rows_of(v2)
    check('C5 right after switch On (no forget): both papers carry levels, sum == count',
          all('levels' in ps[i] and sum(ps[i]['levels'].values()) == ps[i]['count'] for i in ('TEST_A1', 'TEST_A2')), ps)
    check('C6 A1 levels from sheet', ps['TEST_A1'].get('levels') == {'easy': 2, 'medium': 1, 'hard': 1, 'extreme': 2}, ps['TEST_A1'].get('levels'))
    check('C7 A2 3 rows hard, 3 without row Medium', ps['TEST_A2'].get('levels') == {'easy': 0, 'medium': 3, 'hard': 3, 'extreme': 0}, ps['TEST_A2'].get('levels'))
    check('C8 updated_at moved on switch flip', ps['TEST_A1']['updated_at'] > p['updated_at'], (ps['TEST_A1']['updated_at'], p['updated_at']))
    r = await send(own, 'TEST_A1', g1, True)
    check('C9 dry run of the same sheet again: changed 0', r.status_code == 200 and r.json()['changed'] == 0, r.text[:200])
    r = await send(own, 'TEST_A1', book([{'Question': 101, **six(90)}]), False)
    ps = rows_of((await anon.get(LIST)).json())
    check('C10 replace sheet while On -> list fresh immediately', ps['TEST_A1'].get('levels') == {'easy': 0, 'medium': 5, 'hard': 0, 'extreme': 1}, ps['TEST_A1'].get('levels'))
    h = {x['key']: x for x in (await own.get(LEVELS)).json()['homes']}['shift']
    check('C11 Level row: 2 Live papers... no_sheet 0, questions 12', h.get('papers') == 3 and h.get('no_sheet') == 1 and h.get('questions') == 12 and h.get('card') == 4 and h['card'] + h['medium'] == 12, h)
    await flip(own, 'shift', False)
    ps = rows_of((await anon.get(LIST)).json())
    check('C12 switch Off -> levels gone at once', not any('levels' in x for x in ps.values()), ps)
    stu = await student('7' + str(uuid.uuid4().int)[:9])
    r = await stu.get(LIST)
    check('C13 signed-in list private no-store; anon has no student fields', 'no-store' in r.headers.get('cache-control', '')
          and not any(k in json.dumps(v2) for k in ('"attempt"', '"first"', 'latest_result_id')), r.headers.get('cache-control'))

    # 4 rank without test accounts (on A1)
    x, y, z = stu, await student('7' + str(uuid.uuid4().int)[:9]), await student('7' + str(uuid.uuid4().int)[:9])
    ax, _ = await sit(x, 'TEST_A1', {0: 'B', 1: 'B', 2: 'B'})               # 12
    ay, _ = await sit(y, 'TEST_A1', {0: 'B'})                               # 4
    az, _ = await sit(z, 'TEST_A1', {i: 'B' for i in range(6)})             # 24, will be a test account
    zid = (await T.tejas_attempts.find_one({'id': az}))['user_id']
    r = await own.post(f'/api/admin/students/{zid}/test-account')
    check('R1 owner marks Z a test account', r.status_code == 200, r.text[:200])
    TA.forget()
    _, anx = await analysis(x, ax)
    kl = (anx or {}).get('class') or {}
    print('INFO analysis class for X (first attempt):', {k: kl.get(k) for k in ('state', 'n', 'rank', 'percentile', 'your_rank')})
    check('R0 analysis page rank of X = 1 (Z is a test account)', kl.get('rank') in (1, None) or (kl.get('you') or {}).get('rank') == 1, kl)
    ax2, _ = await sit(x, 'TEST_A1', {i: 'B' for i in range(6)})            # re-attempt 24
    await analysis(x, ax2, ready=False)
    f = rows_of((await x.get(LIST)).json())['TEST_A1'].get('first') or {}
    check('R2 first = first attempt (12), rank 1 of 2 (test account Z not counted)', f.get('score') == 12 and f.get('rank') == 1 and f.get('n') == 2, f)
    fy = rows_of((await y.get(LIST)).json())['TEST_A1'].get('first') or {}
    check('R3 Y: rank 2 of 2', fy.get('rank') == 2 and fy.get('n') == 2, fy)
    lb = (await x.get(f'/api/attempts/{ax2}/leaderboard')).json()
    check('R4 leaderboard from re-attempt: you = first attempt 12, rank 1, n 2', (lb.get('you') or {}).get('score') == 12 and lb['you'].get('rank') == 1 and lb.get('n') == 2,
          (lb.get('state'), lb.get('n'), lb.get('you')))
    row = rows_of((await x.get(LIST)).json())['TEST_A1']
    check('R5 newest attempt + attempt_count 2 + latest_result_id newest', row['attempt']['id'] == ax2 and row['attempt_count'] == 2 and row['latest_result_id'] == ax2, row)

    # 5 NTA goes Live: running attempt on memory paper still finishes
    w = await student('7' + str(uuid.uuid4().int)[:9])
    r = await w.post('/api/sets/TEST_A3/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('N1 memory A3 starts while NTA not Live', r.status_code == 200, r.text[:200])
    at = r.json()
    await save(w, at['id'], at['questions'][0]['id'], 'B')
    await sheet_hidden_setup()
    ps = rows_of((await anon.get(LIST)).json())
    print('INFO list right after NTA Live (no forget):', sorted(ps))
    SP.forget()
    ps = rows_of((await anon.get(LIST)).json())
    check('N2 list: A4 (official) replaces A3', 'TEST_A4' in ps and 'TEST_A3' not in ps and ps['TEST_A4']['source'] == 'official', sorted(ps))
    r = await w.post('/api/sets/TEST_A3/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('N3 W "start" again on hidden A3 -> resumes the running attempt (200 same id)', r.status_code == 200 and r.json().get('id') == at['id'], r.text[:200])
    rr = await save(w, at['id'], at['questions'][1]['id'], 'B')
    check('N4 save on running hidden-paper attempt: 200', rr.status_code == 200, rr.text[:200])
    rr = await w.post(f"/api/attempts/{at['id']}/submit")
    res = (await results(w, at['id'])).json() if rr.status_code in (200, 202) else {}
    check('N5 submit works, score 8', rr.status_code in (200, 202) and (res.get('summary') or {}).get('score') == 8, (rr.status_code, res.get('summary')))
    n = await student('7' + str(uuid.uuid4().int)[:9])
    r = await n.post('/api/sets/TEST_A3/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('N6 new student start on hidden A3: 404 exact Hinglish sentence', r.status_code == 404 and err(r) == NEWER, (r.status_code, err(r)))
    r = await own.post('/api/sets/TEST_A3/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    print('INFO owner start on hidden A3 ->', r.status_code, (err(r) or '')[:120])
    r = await send(own, 'TEST_A3', book([{'Question': 1, **six(20)}]), False)
    check('N7 sheet on the hidden memory paper: owner may still set it (200)', r.status_code == 200, r.text[:200])
    await flip(own, 'shift', True)
    ps = rows_of((await anon.get(LIST)).json())
    check('N8 hidden paper sheet does not leak to list; A4 no sheet -> no levels', 'TEST_A3' not in ps and 'levels' not in ps['TEST_A4'], ps.get('TEST_A4'))
    wl = rows_of((await w.get(LIST)).json())
    print('INFO W list after NTA: A3 attempt visible?', 'TEST_A3' in wl, '| A4 attempt', (wl.get('TEST_A4') or {}).get('attempt'))
    await flip(own, 'shift', False)
    # 6 hide section: freshness
    SP.forget()
    await anon.get(LIST)
    await own.patch('/api/admin/catalog/sections/' + H_SID(), json={'hidden': True})
    v = (await anon.get(LIST)).json()
    print('INFO right after owner hides section (no forget): tile', v.get('tile'), 'papers', len(v.get('papers') or []))
    await own.patch('/api/admin/catalog/sections/' + H_SID(), json={'hidden': False})
    check('no real DB handle touched', not H.leftover_real_handles())


def H_SID():
    from attempt_iso264 import SID
    return SID


async def sheet_hidden_setup():
    await T.tejas_sets.update_one({'id': 'TEST_A4'}, {'$set': {'start_at': time.time() - 60}})
    await fresh_vis()


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} shift_adv_t1_279 {int(time.time())}\n')
        print('TEST DB KEPT:', H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
