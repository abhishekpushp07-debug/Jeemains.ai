"""TEST-ONLY iteration 324 (new Phase 1): High Chance "Machine se kaato" end to end on a small label-style book, and "AI se padho" on a
PDF the machine does not understand (stand-in AI, no paid AI). Isolated test DB (kept), storage in memory.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_label324.py
"""
import asyncio
import hashlib
import sys
import time
import uuid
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
HEAD, FOOT = 25, 830


def J(r):
    try:
        return r.json() or {}
    except Exception:  # noqa: BLE001
        return {}


def mcq(y, label, text, opts):
    return [(60, y, label), (200, y, 'Single-correct MCQ'), (60, y + 20, text),
            (60, y + 45, 'A'), (80, y + 45, opts[0]), (300, y + 45, 'B'), (320, y + 45, opts[1]),
            (60, y + 65, 'C'), (80, y + 65, opts[2]), (300, y + 65, 'D'), (320, y + 65, opts[3])]


def solution(label, text, answer):
    return [(60, HEAD, 'Worked solution'), (60, 80, label), (60, 100, text), (60, 130, 'Answer'), (60, 145, answer)]


TAG = uuid.uuid4().hex[:6]
BOOK = [
    [(60, HEAD, 'TEST 324 High Chance Physics')] + mcq(80, 'PHY-001', f'TEST 324 {TAG} A ball is thrown up. Find its height.', ['2 m', '3 m', '4 m', '5 m'])
    + [(60, 200, 'PHY-002'), (200, 200, 'Numerical answer'), (60, 220, 'TEST 324 Find the speed in m/s.')],
    [(60, HEAD, 'TEST 324 High Chance Physics'), (60, 80, 'UNIT 3'), (60, 95, 'Laws of Motion')]
    + mcq(130, 'PHY-003', 'TEST 324 A block on a smooth plane. Find the force.', ['1 N', '2 N', '4 N', '8 N'])
    + mcq(260, 'PHY-004', 'TEST 324 Two blocks are tied. Find the tension.', ['3 N', '5 N', '6 N', '9 N']),
    [(60, HEAD, 'TEST 324 Answer key'), (60, 80, 'QUESTION'), (200, 80, 'KEY'), (300, 80, 'RESULT'), (450, 80, 'PAGE'),
     (60, 100, 'PHY-001'), (200, 100, 'B'), (300, 100, '3 m'), (450, 100, '4'),
     (60, 120, 'PHY-002'), (200, 120, '12'), (300, 120, '12 m/s'), (450, 120, '5'),
     (60, 140, 'PHY-003'), (200, 140, 'C'), (300, 140, '4 N'), (450, 140, '6'),
     (60, 160, 'PHY-004'), (200, 160, 'D'), (300, 160, '9 N'), (450, 160, '7')],
    solution('PHY-001', 'TEST 324 Using v^2 = u^2 - 2gh the height is 3 m.', '(B) 3 m'),
    solution('PHY-002', 'TEST 324 Using v = u + at.', 'v=12 m/s'),
    solution('PHY-003', 'TEST 324 F = ma gives 4 N.', '(C) 4 N'),
    solution('PHY-004', 'TEST 324 T = 3 N on the lighter block.', '(A) 3 N'),
    [(60, HEAD, 'Question index'), (60, 80, 'UNIT 2 · Kinematics'), (60, 100, '001'), (100, 100, '002'),
     (60, 140, 'UNIT 3 · Laws of Motion'), (60, 160, '003'), (100, 160, '004')],
]


def book_pdf(pages):
    doc = fitz.open()
    for i, lines in enumerate(pages, 1):
        p = doc.new_page()
        for x, y, t in lines:
            p.insert_text((x, y), t, fontsize=10)
        p.insert_text((60, FOOT), f'TEST 324 page {i}', fontsize=8)
    raw = doc.tobytes()
    doc.close()
    return raw


def plain_pdf(pages):
    return book_pdf([[(60, 80, f'TEST 324 plain {TAG} page {i}')] for i in range(pages)])


async def fake(system, text, images, schema):
    if schema is R.Units:
        return {'units': [0] * len(text.splitlines())}
    return QUEUE.pop(0)


async def until(bid, states=('published', 'failed'), rounds=60):
    for _ in range(rounds):
        await drain(100000)
        b = await DB.tejas_books.find_one({'_id': bid})
        if b['state'] in states:
            return b
        await asyncio.sleep(.3)
    return b


async def row_of(own, bid):
    d = J(await own.get(ADMIN))
    return d, next((b for s in d.get('subjects', []) for b in s['books'] if b['id'] == bid), None)


async def doors(own):
    raw = plain_pdf(1)
    base = {'filename': 'TEST_l.pdf', 'title': 'TEST_l', 'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(raw), 'rights_confirmed': True}
    a = await own.post('/api/admin/books', json={**base, 'section_id': 'jee-main:mocks', 'high_chance': 'Physics', 'hc_reader': 'machine'})
    b = await own.post('/api/admin/books', json={**base, 'section_id': 'jee-main:mocks', 'high_chance': 'Physics', 'hc_whole': True, 'hc_reader': 'robot'})
    check('"Machine se kaato" only for a poori High Chance PDF; unknown reader refused (422, nothing made)', a.status_code == b.status_code == 422
          and await DB.tejas_books.count_documents({}) == 0, (a.status_code, b.status_code))


async def machine(own, stu):
    b = await upload(own, book_pdf(BOOK), 'TEST_HC Physics machine', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    row = await DB.tejas_books.find_one({'_id': b['id']})
    check('upload: High Chance Physics, its own place "cut", marked machine', row['payload'].get('hc_reader') == 'machine' and row['payload'].get('hc_whole') is True
          and row['payload']['destination']['section_id'] == 'high-chance:physics:cut', row['payload'].get('destination'))
    t0 = time.time()
    await own.post(f"/api/admin/books/{b['id']}/complete")
    bk = await until(b['id'])
    p = bk['payload']
    print('STATE', bk['state'], p.get('message'), round(time.time() - t0, 1), 's', flush=True)
    card = p.get('hc_card') or {}
    check('samajh-card: label PHY, 4 sawaal (3 MCQ, 1 numerical), 4 key, 4 solution, 4 chapter, 3 ready',
          (card.get('label'), card.get('questions'), card.get('mcq'), card.get('integer'), card.get('keys'), card.get('solutions'), card.get('chapters'), card.get('ready'))
          == ('PHY', 4, 3, 1, 4, 4, 4, 3), card)
    check('samajh-card pages: questions 1-2, key 3, solutions 4-7, index 8',
          card.get('where') == {'question': [[1, 2]], 'key': [[3, 3]], 'solution': [[4, 7]], 'index': [[8, 8]]}, card.get('where'))
    check('book done with no AI at all (no AI pages, no paid reading), the main cutter never ran', bk['state'] == 'published'
          and await DB.tejas_hc_pages.count_documents({'book_id': b['id']}) == 0 and await DB.tejas_book_mocks.count_documents({'book_id': b['id']}) == 0
          and not QUEUE, bk['state'])
    items = await DB.tejas_hc_items.find({'import_id': b['id']}).sort('position', 1).to_list(20)
    check('3 questions in the Physics list in book order, each with its printed label',
          [i.get('source_label') for i in items] == ['PHY-001', 'PHY-002', 'PHY-003'] and all(i['subject'] == 'Physics' and i['removed'] is False for i in items),
          [i.get('source_label') for i in items])
    check('chapters: 001/002 from the book index (Kinematics), 003 from the UNIT heading (Laws of Motion)',
          [i['chapter'] for i in items] == ['Kinematics', 'Kinematics', 'Laws of Motion'], [i['chapter'] for i in items])
    qs = [i['question'] for i in items]
    check('answers from the key table by its columns: B, numerical 12, C (RESULT and PAGE never taken as the key)',
          [x['answer'] for x in qs] == ['B', '12', 'C'] and [x['type'] for x in qs] == ['mcq', 'integer', 'mcq'], [(x['type'], x['answer']) for x in qs])
    check('options A-D read from the bare letters', qs[0]['options'] in (['2 m', '3 m', '4 m', '5 m'], {'A': '2 m', 'B': '3 m', 'C': '4 m', 'D': '5 m'}), qs[0]['options'])
    check('every question has its question picture and its solution page picture', all(len(x['q_refs']) == 1 and len(x['s_refs']) == 1 for x in qs))
    check('marked as cut by the machine', all(x.get('read_by') == 'machine' and x.get('source_label') for x in qs) and all(i.get('read_by') == 'machine' for i in items))
    fids = {r['file_id'] for x in qs for r in x['q_refs'] + x['s_refs']}
    check('pictures are private crops of the original pages', await DB.tejas_files.count_documents({'id': {'$in': list(fids)}, 'kind': 'rendered_png',
                                                                                                     'book_import_id': b['id']}) == len(fids) == 6, len(fids))
    h = await DB.tejas_hc_held.find({'book_id': b['id']}).to_list(10)
    check('PHY-004 (key D, solution prints A) held with the reason and its label, never in the list',
          [(x.get('label'), x['page'], x['why']) for x in h] == [('PHY-004', 2, 'Key aur solution ka jawab alag')], h)
    d, r = await row_of(own, b['id'])
    check('owner page: the row says machine, shows the card and "Theek karo" PHY-004', r and r.get('reader') == 'machine' and (r.get('card') or {}).get('questions') == 4
          and [x.get('label') for x in r.get('whole_fix', [])] == ['PHY-004'], r and {k: r.get(k) for k in ('reader', 'whole_fix')})
    check('owner message says it plainly', p['message'].startswith('4 sawaal mile · 3 list mein jude · 1 theek karne hain'), p['message'])
    x = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': d['revision']})
    check('"AI se padho" refused for a PDF the machine already cut (409, nothing changes)', x.status_code == 409
          and (await DB.tejas_books.find_one({'_id': b['id']}))['payload'].get('hc_reader') == 'machine', x.status_code)
    x = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/remove", json={'expected_revision': d['revision']})
    gone = await DB.tejas_hc_items.count_documents({'import_id': b['id'], 'removed': False})
    d = J(await own.get(ADMIN))
    y = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/restore", json={'expected_revision': d['revision']})
    back = await DB.tejas_hc_items.count_documents({'import_id': b['id'], 'removed': False})
    check('Hatao takes its 3 questions out of the list, Wapas lao brings all 3 back', x.status_code == 200 and y.status_code == 200 and gone == 0 and back == 3,
          (x.status_code, y.status_code, gone, back, x.text[:120], y.text[:120]))
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': J(await own.get(ADMIN))['revision']})
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TESTl324' + uuid.uuid4().hex[:6], 'mode': 'random',
                                                       'counts': {'Physics': 3, 'Chemistry': 0, 'Mathematics': 0}})
    pid = J(r).get('set_id')
    st = await stu.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    a = J(st)
    check('a student makes a Random mock of these 3 and starts it like any mock', r.status_code == 200 and st.status_code == 200 and len(a.get('questions', [])) == 3,
          (r.text[:150], st.text[:150]))
    paper = await DB.tejas_choice_papers.find_one({'id': pid})
    key = {x['id']: x['answer'] for x in paper['questions']}
    saved = [(await stu.put(f"/api/attempts/{a['id']}/answers/{x['id']}", json={'value': key[x['id']], 'revision': 1,
                                                                                'request_id': 'TEST' + uuid.uuid4().hex})).status_code for x in a['questions']]
    await stu.post(f"/api/attempts/{a['id']}/submit")
    s = {}
    for _ in range(30):
        res = await stu.get(f"/api/attempts/{a['id']}/results")
        s = J(res).get('summary') or J(res).get('ledger_summary') or {}
        if J(res).get('status') == 'completed' and s:
            break
        await drain(100000)
        await asyncio.sleep(.2)
    check('all answered right, submitted, marked 12/12 like any mock', saved == [200] * 3 and s.get('score') == 12, (saved, s.get('score')))


async def lost(own, stu):
    b = await upload(own, plain_pdf(2), 'TEST_HC Physics plain', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    bk = await until(b['id'])
    p = bk['payload']
    check('a PDF without labels: the machine stops, says why and points to "AI se padho"; nothing added, no AI used',
          bk['state'] == 'failed' and (p.get('hc_card') or {}).get('ok') is False and 'PHY-001 jaise label nahi mile' in p.get('message', '')
          and 'AI se padho' in p.get('message', '') and await DB.tejas_hc_items.count_documents({'import_id': b['id']}) == 0
          and await DB.tejas_hc_pages.count_documents({'book_id': b['id']}) == 0, (bk['state'], p.get('message')))
    d, r = await row_of(own, b['id'])
    check('owner page row: machine, card not ok', r and r['reader'] == 'machine' and r['card']['ok'] is False and r['state'] == 'failed', r)
    x = await stu.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': d['revision']})
    y = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': d['revision'] + 7})
    check('"AI se padho" door: not for a student; a stale page is refused; the book is unchanged',
          x.status_code in (401, 403) and y.status_code == 409 and (await DB.tejas_books.find_one({'_id': b['id']}))['payload'].get('hc_reader') == 'machine',
          (x.status_code, y.status_code))
    QUEUE[:] = [{'kind': 'questions', 'heading': 'Chapter 3 Laws of Motion', 'continued_box': None, 'keys': [], 'solutions': [],
                 'questions': [{'number': 1, 'type': 'mcq', 'text': 'TEST 324 ai q1', 'options': ['1', '2', '3', '4'], 'box': [.08, .1, .92, .25],
                                'continues': False, 'answer': '(b)'}]},
                {'kind': 'questions', 'heading': '', 'continued_box': None, 'keys': [], 'solutions': [],
                 'questions': [{'number': 2, 'type': 'integer', 'text': 'TEST 324 ai q2', 'options': [], 'box': [.08, .1, .92, .25],
                                'continues': False, 'answer': '7'}]}]
    z = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': d['revision']})
    check('"AI se padho" on the same PDF: accepted, no new upload, the row now reads with AI', z.status_code == 200 and await DB.tejas_books.count_documents({}) == 2
          and (await DB.tejas_books.find_one({'_id': b['id']}))['payload'].get('hc_reader') == 'ai', (z.status_code, z.text[:200]))
    bk = await until(b['id'])
    items = await DB.tejas_hc_items.find({'import_id': b['id']}).sort('position', 1).to_list(5)
    check('the AI read both pages of that same PDF and added its 2 questions (B, 7); the machine card is gone',
          bk['state'] == 'published' and bk['payload'].get('hc_read') == 2 and 'hc_card' not in bk['payload']
          and [i['question']['answer'] for i in items] == ['B', '7'] and all(i['question'].get('read_by') == 'ai' for i in items),
          (bk['state'], bk['payload'].get('message'), [i['question']['answer'] for i in items]))
    w = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': J(await own.get(ADMIN))['revision']})
    check('"AI se padho" cannot be pressed twice (409 once AI has read it)', w.status_code == 409, w.status_code)
    au = await DB.tejas_audits.find_one({'action': 'High chance PDF read with AI', 'resource': f"book:{b['id']}"})
    check('the switch is written in the audit trail', bool(au), au)


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    R.ASK[0] = fake
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc324l')
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    await doors(own)
    await machine(own, stu)
    await lost(own, stu)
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
            kept.write(f'{H.TEST_DB} hc_label324 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
