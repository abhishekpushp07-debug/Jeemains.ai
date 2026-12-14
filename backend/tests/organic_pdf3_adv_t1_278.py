"""TEST-ONLY (testing agent T1, Phase 2 QA): variation of tests/organic_pdf_iso278.py with THREE chapters in one "Organic Mix 2" PDF:
Q1-Q4 "CH 20 / Haloalkanes and Haloarenes", Q5-Q8 "CH 21 / Alcohols, Phenols and Ethers" (a chapter name with a comma), Q9-Q16 keep
"CH 08 / Redox Reactions". Isolated DB (kept, appended to /root/p2/kept_test_dbs.txt); storage in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/organic_pdf3_adv_t1_278.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import organic_pdf_iso278 as O  # noqa: E402
from organic_pdf_iso278 import H, J, RESULTS, check, mkstaff, drain, REAL, run_book, student, graded, fitz, structure, CN, swap, go_live  # noqa: E402

C20, C21, C08 = 'Haloalkanes and Haloarenes', 'Alcohols, Phenols and Ethers', 'Redox Reactions'
WANT = [C20] * 4 + [C21] * 4 + [C08] * 8


def mix3():
    src = fitz.open(REAL)
    doc = fitz.open()
    doc.insert_pdf(src, from_page=706, to_page=738)
    doc.insert_pdf(src, from_page=2522, to_page=2526)
    done = [swap(doc, i, 'CH 08 / Redox Reactions', f'CH 20 / {C20}') for i in range(4)] + [swap(doc, i, 'CH 08 / Redox Reactions', f'CH 21 / {C21}') for i in range(4, 8)]
    assert all(done), done
    key = next(i for i in range(len(doc)) if 'Chapter answer key' in doc[i].get_text())
    swap(doc, key, 'Redox Reactions', 'Organic Mix 2')
    doc.set_toc([[1, 'Organic Mix 2', 1], [2, 'Questions', 1], [2, 'Answer key', 17], [2, 'Solutions', 18],
                 [1, '24 Miscellaneous', 34], [2, 'Questions', 34], [2, 'Answer key', 36], [2, 'Solutions', 37]])
    raw = doc.tobytes(garbage=3, deflate=True)
    doc.close()
    src.close()
    return raw + b'\n%' + uuid.uuid4().hex.encode()


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    await structure.seed()
    own, _ = await mkstaff('owner', 'c278t1')
    bid, rows, _, _ = await run_book(own, 'jee-main:chapters', mix3(), 'TEST_ORGANIC_MIX3')
    om = next((m for m in rows if (m.get('chapter') or {}).get('title') == 'Organic Mix 2'), None)
    check('3-chapter upload: Draft "Organic Mix 2", ready, 16 questions', om and om['state'] == 'ready' and len(om['questions']) == 16,
          [(m['label'], (m.get('chapter') or {}).get('title'), m['state'], len(m['questions']), m['issues'][:2]) for m in rows])
    if not om:
        return
    own_ch = CN.own_chapters(om['questions'])
    order = [own_ch.get(q['id']) for q in om['questions']]
    check('3-chapter upload: per-question chapter in Draft, incl. comma name', order == WANT, order)
    s = await go_live(own, bid, om['_id'])
    topics = [q.get('topic') for q in s['questions']]
    check('3-chapter Live: title "Organic Mix 2", chapter_mix, each question its own chapter', s['title'].startswith('Organic Mix 2') and s.get('chapter_mix') is True and topics == WANT,
          (s['title'], s.get('chapter_mix'), topics))
    stu = await student()
    r = await stu.post(f"/api/sets/{s['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:300]
    a = J(r)
    check('3-chapter start: no answers/solutions in started questions', not any(k in q for q in a['questions'] for k in ('answer', 'correct_answer', 'solution')),
          list(a['questions'][0].keys()))
    await stu.post(f"/api/attempts/{a['id']}/submit")
    await graded(stu, a['id'])
    an = None
    for _ in range(40):
        rr = await stu.get(f"/api/attempts/{a['id']}/analysis")
        an = J(rr) if rr.status_code == 200 else None
        if an and (an.get('class') or {}).get('state') == 'ready':
            break
        await drain(1000)
        await asyncio.sleep(.3)
    names = sorted({c['name'] for g in (an or {}).get('performance', {}).get('subjects', []) for c in g.get('chapters') or []})
    check('3-chapter analysis: three chapter rows, never "Organic Mix 2"', names == sorted({C20, C21, C08}), names)
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} organic_pdf3_adv_t1_278 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [n for n, ok in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
