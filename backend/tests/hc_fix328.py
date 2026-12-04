"""TEST-ONLY iteration 328: High Chance "Theek karo" fill and the owner's AI pages a day. Isolated test DB (kept), storage in memory, no AI.
The label book holds PHY-004 (key D, its printed solution says A); the owner fills it on his page and it joins the Physics list.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_fix328.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, drain, mkstaff, upload  # noqa: E402
from hc_label_book324 import book_pdf  # noqa: E402
from solution326 import ADMIN, DB, J, signup  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import hc_switch  # noqa: E402
from tejas import structure  # noqa: E402


def row_of(d, bid):
    return next((b for s in d['subjects'] for b in s['books'] if b['id'] == bid), None)


async def main():
    async def no_ai(*a, **k):
        raise AssertionError('no AI here')
    R.ASK[0] = no_ai
    await structure.seed()
    own, _ = await mkstaff('owner', 'fix328')
    b = await upload(own, book_pdf(), 'TEST_FIX328 book', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(60):
        await drain(100000)
        if (await DB.tejas_books.find_one({'_id': b['id']}))['state'] in ('published', 'failed'):
            break
    d = J(await own.get(ADMIN))
    r = row_of(d, b['id'])
    fix = r['whole_fix']
    check('owner page: PHY-004 in "Theek karo" with its id, type, chapter and fixable', [(x.get('label'), x['type'], x['fixable'], x['chapter']) for x in fix]
          == [('PHY-004', 'mcq', True, 'Laws of Motion')] and fix[0]['id'].startswith(b['id'] + ':') and r['held'] == 1, fix)
    check('owner page carries the official units for the chapter list', len(d['units']['Physics']) == 20 and len(d['units']['Mathematics']) == 14, {k: len(v) for k, v in d['units'].items()})
    h = await DB.tejas_hc_held.find_one({'_id': fix[0]['id']})
    check('the held row now keeps what a fix needs: type, 4 options, solution boxes, full text', h['type'] == 'mcq' and len(h['options']) == 4 and h['solutions']
          and h['full_text'], {k: h.get(k) for k in ('type', 'options', 'solutions')})
    before = await DB.tejas_hc_items.count_documents({'subject': 'Physics', 'removed': False})
    url = f"{ADMIN}/held/{fix[0]['id']}/fix"
    x1 = await own.post(url, json={'answer': 'E', 'chapter': 'Laws of Motion', 'expected_revision': d['revision']})
    x2 = await own.post(url, json={'answer': 'D', 'chapter': 'Newton ke niyam', 'expected_revision': d['revision']})
    x3 = await own.post(url, json={'answer': 'D', 'chapter': 'Laws of Motion', 'expected_revision': d['revision'] + 5})
    stu, _ = await signup('student')
    x4 = await stu.post(url, json={'answer': 'D', 'chapter': 'Laws of Motion', 'expected_revision': d['revision']})
    check('refused: wrong answer 422, chapter not in the syllabus 422, a stale page 409, a student 401/403',
          (x1.status_code, x2.status_code, x3.status_code) == (422, 422, 409) and x4.status_code in (401, 403), (x1.text[:120], x2.text[:120], x3.status_code, x4.status_code))
    ok = await own.post(url, json={'answer': 'd', 'chapter': 'Laws of Motion', 'expected_revision': d['revision']})
    check('fix: 200 with a plain message', ok.status_code == 200 and 'list mein jud gaya' in J(ok).get('message', ''), ok.text[:200])
    it = await DB.tejas_hc_items.find_one({'import_id': b['id'], 'source_label': 'PHY-004'})
    q = (it or {}).get('question') or {}
    check('PHY-004 is in the Physics list: answer D, chapter Laws of Motion, its question and solution pictures, last position',
          it and q['answer'] == 'D' and it['chapter'] == 'Laws of Motion' and len(q['q_refs']) == 1 and len(q['s_refs']) == 1 and q['type'] == 'mcq'
          and len(q['options']) == 4 and await DB.tejas_hc_items.count_documents({'subject': 'Physics', 'removed': False}) == before + 1, it and {k: q.get(k) for k in ('answer', 'q_refs')})
    h = await DB.tejas_hc_held.find_one({'_id': fix[0]['id']})
    d2 = J(ok)
    check('the held row stays, marked fixed (nothing deleted); the owner page no longer lists it', h and h.get('fixed_at') and h.get('item_id') == it['id']
          and row_of(d2, b['id'])['whole_fix'] == [] and row_of(d2, b['id'])['held'] == 0, h and {k: h.get(k) for k in ('fixed_at', 'item_id')})
    again = await own.post(url, json={'answer': 'D', 'chapter': 'Laws of Motion', 'expected_revision': d2['revision']})
    check('a second fix of the same row: 409', again.status_code == 409, again.text[:150])
    from tejas import hc_label as HL, hc_whole as HW
    from tejas.book_store import lock_book, original, unlock
    from tejas.hc_label_read import understand
    book, token = await lock_book(b['id'])
    try:
        source = await original(book)
        _, qs = understand(await HL.pages_of(book, source), 'Physics')
        added, _ = await HW.keep(book, token, source, 'Physics', qs)
    finally:
        await unlock(book, token)
    h2 = await DB.tejas_hc_held.find_one({'_id': fix[0]['id']})
    check('the reader running again over the same PDF: nothing added twice, the fixed row stays fixed', added == 0 and h2.get('fixed_at')
          and await DB.tejas_hc_items.count_documents({'import_id': b['id']}) == 4, (added, h2.get('fixed_at')))
    check('written in the audit trail', await DB.tejas_audits.count_documents({'action': 'High chance question fixed'}) == 1)

    check('AI pages a day: 600 until the owner sets it', d['ai_pages']['limit'] == 600 and await hc_switch.ai_pages() == 600, d['ai_pages'])
    p1 = await own.put(f'{ADMIN}/ai-pages', json={'pages': 450, 'expected_revision': d2['revision']})
    p2 = await own.put(f'{ADMIN}/ai-pages', json={'pages': 0, 'expected_revision': J(p1).get('revision', 0)})
    p3 = await stu.put(f'{ADMIN}/ai-pages', json={'pages': 900, 'expected_revision': J(p1).get('revision', 0)})
    check('owner sets 450: the page shows it and the reader uses it; 0 is refused 422; a student cannot', p1.status_code == 200 and J(p1)['ai_pages']['limit'] == 450
          and await hc_switch.ai_pages() == 450 and p2.status_code == 422 and p3.status_code in (401, 403), (p1.text[:150], p2.status_code, p3.status_code))
    day = time.strftime('%Y-%m-%d', time.gmtime())
    await DB.tejas_hc_ai_daily.update_one({'_id': day}, {'$set': {'pages': 450}}, upsert=True)
    check('today\'s allowance: at 450 pages read, no more today', await R.take_page(await hc_switch.ai_pages()) is False)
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
            kept.write(f'{H.TEST_DB} hc_fix328 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
