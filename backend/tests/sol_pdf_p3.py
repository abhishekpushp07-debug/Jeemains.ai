"""TEST-ONLY plan Phase 3 (4 Dec): "Solution dekha" in the analysis and its PDF. Isolated test DB (kept), storage in memory, no AI.
Paper A: Q1 and Q3 solutions opened during the paper; paper B: none. The analysis of A carries solution_seen (count, minutes) and a mark on
Q1 / Q3; the PDF of A says it on the cover and marks Q1 / Q3 with "S" in Qs by Qs. Paper B's analysis and PDF are exactly as before.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/sol_pdf_p3.py
"""
import asyncio
import sys
import time
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import solution326 as SOL  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, drain, mkstaff, upload  # noqa: E402
from hc_label_book324 import book_pdf  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
J, K = SOL.J, SOL.K
OUT = Path('/root/p2/solpdf')


async def done(stu, aid):
    for _ in range(40):
        r = SOL.J(await stu.get(f'/api/attempts/{aid}/results'))
        if r.get('status') == 'completed' and r.get('summary'):
            return r
        await drain(100000)
        await asyncio.sleep(.2)
    return {}


async def analysis(stu, aid):
    for _ in range(40):
        r = await stu.get(f'/api/attempts/{aid}/analysis')
        if r.status_code == 200:
            return J(r)
        await drain(100000)
        await asyncio.sleep(.3)
    return {}


def words(pdf):
    with fitz.open(stream=pdf, filetype='pdf') as d:
        return ' '.join(' '.join(p.get_text().split()) for p in d)


async def main():
    async def no_ai(*a, **k):
        raise AssertionError('no AI here')
    R.ASK[0] = no_ai
    await structure.seed()
    own, _ = await mkstaff('owner', 'solpdf3')
    b = await upload(own, book_pdf(), 'TEST_SOLPDF book', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(60):
        await drain(100000)
        if (await DB.tejas_books.find_one({'_id': b['id']}))['state'] in ('published', 'failed'):
            break
    await own.put(SOL.ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': J(await own.get(SOL.ADMIN))['revision']})
    stu, _ = await SOL.signup('student')

    a = await SOL.paper(stu)
    aid, qs = a['id'], [q['id'] for q in a['questions']]
    check('paper A started with 3 questions, Solution offered (never saved = Everyone)', len(qs) == 3 and (a.get('solution') or {}).get('offered') is not False, a.get('solution'))
    await SOL.save(stu, aid, qs[0], 'A', 0)
    await SOL.save(stu, aid, qs[1], 'C', 0)
    for q in (qs[0], qs[2]):
        r = await stu.post(f'/api/attempts/{aid}/solution/open', json={'question_id': q, 'request_key': K()})
        await asyncio.sleep(1.1)
        c = await stu.post(f'/api/attempts/{aid}/solution/close', json={'question_id': q})
        check(f'Q{qs.index(q) + 1} solution opened and closed', r.status_code == 200 and c.status_code == 200, (r.text[:120], c.text[:120]))
    r = await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    check('paper A submitted', r.status_code in (200, 202), r.text[:150])
    res = await done(stu, aid)
    check('result of A: 2 solutions seen (the results page already said so)', (res.get('solution_seen') or {}).get('count') == 2, res.get('solution_seen'))

    b2 = await SOL.paper(stu)
    bid, bqs = b2['id'], [q['id'] for q in b2['questions']]
    await SOL.save(stu, bid, bqs[0], 'B', 0)
    await stu.post(f'/api/attempts/{bid}/submit', json={'manual': True})
    await done(stu, bid)

    an = await analysis(stu, aid)
    rows = {q['id']: q for q in an.get('questions') or []}
    seen = an.get('solution_seen') or {}
    check('analysis of A: solution_seen count 2 with its seconds', seen.get('count') == 2 and seen.get('seconds', 0) >= 2, seen)
    check('analysis of A: Q1 and Q3 marked, each with its seconds; Q2 not', rows[qs[0]].get('solution_seen') and rows[qs[2]].get('solution_seen')
          and rows[qs[0]].get('solution_seconds', 0) >= 1 and rows[qs[2]].get('solution_seconds', 0) >= 1 and 'solution_seen' not in rows[qs[1]],
          [(rows[q].get('solution_seen'), rows[q].get('solution_seconds')) for q in qs])
    bn = await analysis(stu, bid)
    check('analysis of B (no solution seen): no solution_seen anywhere, exactly as before', bn and 'solution_seen' not in bn
          and not any('solution_seen' in q or 'solution_seconds' in q for q in bn.get('questions') or []))

    OUT.mkdir(parents=True, exist_ok=True)
    pa, pb = await stu.get(f'/api/attempts/{aid}/analysis/report.pdf'), await stu.get(f'/api/attempts/{bid}/analysis/report.pdf')
    check('both analysis PDFs download', pa.status_code == pb.status_code == 200 and pa.content[:4] == pb.content[:4] == b'%PDF', (pa.status_code, pb.status_code))
    (OUT / 'with_solution.pdf').write_bytes(pa.content)
    (OUT / 'without_solution.pdf').write_bytes(pb.content)
    ta, tb = words(pa.content), words(pb.content)
    n1, n3 = rows[qs[0]]['number'], rows[qs[2]]['number']
    check('PDF of A, cover: "Solution dekha: paper ke dauraan 2 sawaalon ka solution dekha"', 'Solution dekha: paper ke dauraan 2 sawaalon ka solution dekha' in ta, ta[:300])
    check('PDF of A, Qs by Qs: the legend and Q1 / Q3 marked with S', 'S = paper ke dauraan solution dekha.' in ta and f'{n1} S' in ta and f'{n3} S' in ta)
    check('PDF of B: no Solution line, no legend, no S mark', 'Solution dekha' not in tb and 'S = paper ke dauraan' not in tb and f"{rows[qs[1]]['number']} S" not in tb)
    again = await stu.get(f'/api/attempts/{aid}/analysis/report.pdf')
    check('PDF of A is kept: the second download is the same file', again.content == pa.content)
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
            kept.write(f'{H.TEST_DB} sol_pdf_p3 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
