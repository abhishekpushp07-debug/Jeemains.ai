"""TEST-ONLY iteration 322 (Phase 5A pocket 2): High Chance "poori PDF, AI se" end to end with a stand-in AI (no paid AI).
Isolated test DB (kept), storage in memory. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_whole322.py
"""
import asyncio
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, client, drain, mkstaff, upload  # noqa: E402
import fitz  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
ADMIN = '/api/admin/high-chance/jee-main'
QUEUE = []


def J(r):
    try:
        return r.json() or {}
    except Exception:  # noqa: BLE001
        return {}


def pdf(pages):
    doc = fitz.open()
    for i in range(pages):
        doc.new_page().insert_text((60, 80), f'TEST 322 page {i + 1} ' + uuid.uuid4().hex[:6])
    raw = doc.tobytes()
    doc.close()
    return raw


def q(n, kind='mcq', answer='', y=.1, cont=False):
    return {'number': n, 'type': kind, 'text': f'TEST 322 question {n}', 'options': ['1 m', '2 m', '3 m', '4 m'] if kind == 'mcq' else [],
            'box': [.08, y, .92, y + .15], 'continues': cont, 'answer': answer}


BOOK = [{'kind': 'questions', 'heading': 'Chapter 3 Laws of Motion', 'continued_box': None, 'questions': [q(1), q(2, 'integer'), q(3, cont=True, y=.7)],
         'keys': [], 'solutions': []},
        {'kind': 'questions', 'heading': '', 'continued_box': [.08, .05, .92, .2], 'questions': [q(4, answer='(c)', y=.3), q(5)], 'keys': [], 'solutions': []},
        {'kind': 'answer_key', 'heading': '', 'continued_box': None, 'questions': [], 'keys': [{'number': 1, 'answer': '(2)'}, {'number': 2, 'answer': '12'},
         {'number': 3, 'answer': 'A'}, {'number': 4, 'answer': 'C'}], 'solutions': [{'number': 1, 'box': [.05, .5, .95, .7]}]}]


async def fake(system, text, images, schema):
    if schema is R.Units:
        return {'units': [0] * len(text.splitlines())}
    return QUEUE.pop(0)


async def until(bid, states=('published', 'failed'), rounds=40):
    for _ in range(rounds):
        await drain(100000)
        b = await DB.tejas_books.find_one({'_id': bid})
        if b['state'] in states:
            return b
        await asyncio.sleep(.3)
    return b


async def doors(own):
    raw = pdf(1)
    base = {'filename': 'TEST_w.pdf', 'title': 'TEST_w', 'sha256': __import__('hashlib').sha256(raw).hexdigest(), 'size': len(raw), 'rights_confirmed': True}
    a = await own.post('/api/admin/books', json={**base, 'section_id': 'jee-main:mocks', 'hc_whole': True})
    b = await own.post('/api/admin/books', json={**base, 'section_id': 'jee-main:chapters', 'high_chance': 'Physics', 'hc_whole': True})
    check('"poori" only for High Chance, and only one way (other uses 422, nothing made)', a.status_code == b.status_code == 422
          and await DB.tejas_books.count_documents({}) == 0, (a.status_code, b.status_code))


async def whole(own, stu):
    QUEUE[:] = [dict(p) for p in BOOK]
    b = await upload(own, pdf(3), 'TEST_HC Physics poori', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True)
    row = await DB.tejas_books.find_one({'_id': b['id']})
    check('upload: High Chance Physics, its own place "whole", marked poori', row['payload'].get('hc_whole') is True
          and row['payload']['destination']['section_id'] == 'high-chance:physics:whole', row['payload'].get('destination'))
    await own.post(f"/api/admin/books/{b['id']}/complete")
    bk = await until(b['id'])
    p = bk['payload']
    print('STATE', bk['state'], p.get('message'), flush=True)
    check('every page read by AI and kept (3 of 3), the book done', bk['state'] == 'published' and p.get('hc_read') == 3
          and await DB.tejas_hc_pages.count_documents({'book_id': b['id']}) == 3, (bk['state'], p.get('message')))
    check('the main reader and cutter never ran for it (no machine pages, no machine mocks)', await DB.tejas_book_pages.count_documents({'book_id': b['id']}) == 0
          and await DB.tejas_book_mocks.count_documents({'book_id': b['id']}) == 0)
    items = await DB.tejas_hc_items.find({'import_id': b['id']}).sort('position', 1).to_list(20)
    check('4 usable questions in the Physics list, in book order, chapter "Laws of Motion" from the printed heading',
          [i['source_number'] for i in items] == [1, 2, 3, 4] and all(i['chapter'] == 'Laws of Motion' and i['subject'] == 'Physics' and i['removed'] is False for i in items),
          [(i['source_number'], i['chapter']) for i in items])
    qs = [i['question'] for i in items]
    check('keys joined: (2) -> B, numerical 12, A, C', [x['answer'] for x in qs] == ['B', '12', 'A', 'C'], [x['answer'] for x in qs])
    check('question 3 ran onto page 2: two picture pieces; question 1 has its solution picture', len(qs[2]['q_refs']) == 2 and len(qs[0]['s_refs']) == 1
          and all(len(x['q_refs']) >= 1 for x in qs))
    fids = {r['file_id'] for x in qs for r in x['q_refs'] + x['s_refs']}
    check('pictures are private crop files of the original page (same kind as the machine makes)',
          await DB.tejas_files.count_documents({'id': {'$in': list(fids)}, 'kind': 'rendered_png', 'book_import_id': b['id']}) == len(fids), len(fids))
    h = await DB.tejas_hc_held.find({'book_id': b['id']}).to_list(10)
    check('question 5 (no key anywhere) kept for the owner with the reason, never in the list', [(x['number'], x['why']) for x in h] == [(5, 'Jawab nahi mila')], h)
    check('owner message says it plainly', p['message'].startswith('3 page padhe · 5 sawaal mile · 4 list mein jude · 1 theek karne hain'), p['message'])
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False},
                                                  'expected_revision': J(await own.get(ADMIN))['revision']})
    check('owner opens Physics', r.status_code == 200, r.text[:150])
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TESTw322' + uuid.uuid4().hex[:6], 'mode': 'random',
                                                       'counts': {'Physics': 4, 'Chemistry': 0, 'Mathematics': 0}})
    pid = J(r).get('set_id')
    st = await stu.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    a = J(st)
    check('a student makes a Random mock of these 4 and starts it like any mock', r.status_code == 200 and st.status_code == 200 and len(a.get('questions', [])) == 4,
          (r.text[:150], st.text[:150]))
    paper = await DB.tejas_choice_papers.find_one({'id': pid})
    key = {x['id']: x['answer'] for x in paper['questions']}
    saved = [(await stu.put(f"/api/attempts/{a['id']}/answers/{x['id']}", json={'value': key[x['id']], 'revision': 1,
                                                                                'request_id': 'TEST' + uuid.uuid4().hex})).status_code for x in a['questions']]
    await stu.post(f"/api/attempts/{a['id']}/submit")
    for _ in range(30):
        res = await stu.get(f"/api/attempts/{a['id']}/results")
        s = J(res).get('summary') or J(res).get('ledger_summary') or {}
        if J(res).get('status') == 'completed' and s:
            break
        await drain(100000)
        await asyncio.sleep(.2)
    check('all answered right, submitted, marked 16/16 like any mock', saved == [200] * 4 and s.get('score') == 16, (saved, s.get('score')))
    return b


async def budget(own):
    day = datetime.now(timezone.utc).date().isoformat()
    await DB.tejas_hc_ai_daily.update_one({'_id': day}, {'$set': {'pages': R.PAGES_A_DAY}}, upsert=True)
    QUEUE[:] = [dict(BOOK[0]), dict(BOOK[1])]
    b = await upload(own, pdf(2), 'TEST_HC Physics budget', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True)
    await own.post(f"/api/admin/books/{b['id']}/complete")
    bk = await until(b['id'], states=('published', 'failed'), rounds=6)
    check("today's AI pages used up: it waits (reading), says so, reads nothing", bk['state'] == 'reading' and 'Aaj ke AI pages poore' in bk['payload']['message']
          and bk['payload'].get('hc_read', 0) == 0, (bk['state'], bk['payload'].get('message')))
    await DB.tejas_hc_ai_daily.update_one({'_id': day}, {'$set': {'pages': 0}})
    from tejas.book_worker import recover
    await recover()
    bk = await until(b['id'])
    check('the next day (allowance back) it carries on by itself from where it stopped and finishes', bk['state'] == 'published' and bk['payload'].get('hc_read') == 2,
          (bk['state'], bk['payload'].get('message')))


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    R.ASK[0] = fake
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc322w')
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    await doors(own)
    await whole(own, stu)
    await budget(own)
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
            kept.write(f'{H.TEST_DB} hc_whole322 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
