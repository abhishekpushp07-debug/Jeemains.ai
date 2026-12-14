"""TEST-ONLY iteration 278b (charan 8, the real upload): "Organic Mix 1" through Master > JEE Main > Chapter-wise > Upload PDF, the usual
way (upload -> Draft -> Live). The PDF is chapter 8 of the owner's chemistry book with its heading made "Organic Mix 1" and Q1-Q8 printing
"CH 20 / Haloalkanes and Haloarenes" under their address (Q9-Q16 keep "CH 08 / Redox Reactions"): a test of two chapters.
Checks: the Draft's chapter is "Organic Mix 1"; the Live test is "Organic Mix 1" with chapter_mix; each question carries the chapter
printed under its address; a student's analysis counts each question under its own chapter; the plain chapter 8 upload stays one chapter.
The real app in an isolated test DB (kept; its name written to /root/p2/kept_test_dbs.txt); storage in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/organic_pdf_iso278.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from question_records_iso254 import H, BM, DB, J, RESULTS, check, mkstaff, drain  # noqa: E402
from book_speed211 import REAL, chapter8, run_book  # noqa: E402
from source_hidden248 import student, graded  # noqa: E402

import fitz  # noqa: E402

from tejas import structure  # noqa: E402
from tejas import chapter_name as CN  # noqa: E402

NEW = 'Haloalkanes and Haloarenes'


def swap(doc, page, old, new):
    """TEST: the printed words of one line changed in the page's own drawing, in place (so the PDF reader reads them where they stand)."""
    a, b = old.encode().hex().encode(), new.encode().hex().encode()
    for x in doc[page].get_contents():
        s = doc.xref_stream(x)
        if a in s:
            doc.update_stream(x, s.replace(a, b))
            return True
    return False


def organic_mix():
    """Chapter 8 of the owner's book as a two-chapter "Organic Mix 1": Q1-Q8 print chapter 20 under their address, the key says Organic Mix 1."""
    src = fitz.open(REAL)
    doc = fitz.open()
    doc.insert_pdf(src, from_page=706, to_page=738)
    doc.insert_pdf(src, from_page=2522, to_page=2526)
    done = [swap(doc, i, 'CH 08 / Redox Reactions', f'CH 20 / {NEW}') for i in range(8)]
    assert all(done), done
    key = next(i for i in range(len(doc)) if 'Chapter answer key' in doc[i].get_text())
    swap(doc, key, 'Redox Reactions', 'Organic Mix 1')
    doc.set_toc([[1, 'Organic Mix 1', 1], [2, 'Questions', 1], [2, 'Answer key', 17], [2, 'Solutions', 18],
                 [1, '24 Miscellaneous', 34], [2, 'Questions', 34], [2, 'Answer key', 36], [2, 'Solutions', 37]])
    raw = doc.tobytes(garbage=3, deflate=True)
    doc.close()
    src.close()
    return raw + b'\n%' + uuid.uuid4().hex.encode()


async def go_live(own, bid, mid):
    v = J(await own.get(f'/api/admin/books/{bid}'))
    r = await own.post(f'/api/admin/books/{bid}/control', json={'revision': v.get('revision', 0), 'action': 'publish_ready', 'mock_id': mid})
    assert r.status_code == 200, r.text[:300]
    for _ in range(60):
        await drain(100000)
        m = await BM.find_one({'_id': mid}, {'set_id': 1, 'state': 1})
        if m.get('set_id') and m.get('state') == 'published':
            return await DB.tejas_sets.find_one({'id': m['set_id']})
        await asyncio.sleep(1)
    raise AssertionError(('not live', m))


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes()
    await structure.seed()
    own, _ = await mkstaff('owner', 'c278')
    t = time.time()
    bid, rows, _, _ = await run_book(own, 'jee-main:chapters', organic_mix(), 'TEST_ORGANIC_MIX')
    print(f'  organic mix upload: {time.time() - t:.0f} s', flush=True)
    om = next((m for m in rows if (m.get('chapter') or {}).get('title') == 'Organic Mix 1'), None)
    check('upload: the Draft is a chapter test named by the PDF heading, "Organic Mix 1", ready, 16 questions', om and om['state'] == 'ready' and len(om['questions']) == 16
          and om['chapter']['subject'] == 'Chemistry', [(m['label'], (m.get('chapter') or {}).get('title'), m['state'], len(m['questions']), m['issues'][:2]) for m in rows])
    if not om:
        return
    own_ch = CN.own_chapters(om['questions'])
    check('upload: Q1-Q8 print chapter 20 under their address, Q9-Q16 chapter 8 (read from the PDF)', sorted(own_ch.values()) == sorted([NEW] * 8 + ['Redox Reactions'] * 8),
          sorted(set(own_ch.values())))
    s = await go_live(own, bid, om['_id'])
    topics = [q.get('topic') for q in s['questions']]
    check('Live: the test is "Organic Mix 1", a chapter test of several chapters (chapter_mix), Chemistry', s['title'].startswith('Organic Mix 1') and s['test_kind'] == 'chapter'
          and s.get('chapter_mix') is True and s['chapter_subject'] == 'Chemistry' and s['chapter_title'] == 'Organic Mix 1', {k: s.get(k) for k in ('title', 'test_kind', 'chapter_mix', 'chapter_title')})
    check('Live: each question carries the chapter printed under its address', topics == [NEW] * 8 + ['Redox Reactions'] * 8, topics)
    check('Live: the address line is not in the words students get', not any('Source:' in q['text'] for q in s['questions']), '')
    cat = J(await (await student()).get('/api/exam-navigation/jee-main/catalogue', params={'kind': 'chapters', 'per_page': 100}))
    row = next((x for x in cat.get('items') or [] if x['id'] == s['id']), {})
    check('Live: in the chapter-wise list as a line of its own, with no Class 11 / 12 by default', row.get('class_level', 'ABSENT') is None, row)
    stu = await student()
    r = await stu.post(f"/api/sets/{s['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    assert r.status_code == 200, r.text[:300]
    a = J(r)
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
    check('student: the analysis counts each question under its own chapter, never "Organic Mix 1"', an and sorted({q.get('topic') for q in an['questions']}) == sorted([NEW, 'Redox Reactions'])
          and names == sorted([NEW, 'Redox Reactions']), (names, an and [q.get('topic') for q in an['questions']][:3]))
    bid2, rows2, _, _ = await run_book(own, 'jee-main:chapters', chapter8(), 'TEST_CHEM_CH08')
    ch8 = next(m for m in rows2 if (m.get('chapter') or {}).get('number') == 8 or 'Redox' in ((m.get('chapter') or {}).get('title') or ''))
    s8 = await go_live(own, bid2, ch8['_id'])
    check('the plain chapter 8 upload stays one chapter: no question chapter of its own, no chapter_mix', 'chapter_mix' not in s8 and not any(q.get('topic') for q in s8['questions'])
          and CN.own_chapters(ch8['questions']) == {}, (s8.get('chapter_mix'), [q.get('topic') for q in s8['questions']][:3]))
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} organic_pdf_iso278 {int(time.time())}\n')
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
