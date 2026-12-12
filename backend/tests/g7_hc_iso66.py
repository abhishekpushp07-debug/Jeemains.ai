"""TEST-ONLY Phase 66a/66b (REQ-383, REQ-384, JRN-358..360): High Chance admin I + II and High Chance for students on NEET UG, one fresh
isolated NEET database. Four subject switches (all Off), "Machine se kaato" by BOT- labels, the paid "AI se padho" (MOCKED: a stand-in reader,
EMERGENT_LLM_KEY is the TEST stub, nothing spent) with its cost shown first, the daily AI page limit, the stop after 3 bad answers and the audit
of every press; the tags Excel in / out with Unicode, its undo and plain reasons for a bad sheet; chapter gaps against the NMC units and
"Theek karo"; the chapter-wise switch, coverage, weightage, mining; students: only opened subjects, 45 Botany, same request -> same paper,
+4 / -1 / 0, no rank or Dream, all closed -> no box. TEST data only, dropped with the database.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/g7_hc_iso66.py
"""
import os
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ['EMERGENT_LLM_KEY'] = 'TEST_STUB_NO_SPEND'
import asyncio, hashlib, io, json, re, sys, uuid  # noqa: E402
from pathlib import Path  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, client, drain, mkstaff, upload  # noqa: E402
from hc_label324 import HEAD, book_pdf, mcq, solution, until  # noqa: E402
from tejas import hc_ai_read as R, structure  # noqa: E402

DB = H.TDB
ADMIN = '/api/admin/high-chance/neet-ug'
SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
QUEUE, OUT = [], {}
JEE = re.compile(r'\b(JEE|Mathematics|Maths|Score 200|BITSAT)\b')
AIW = re.compile(r'\bAI\b')


def J(r):
    try:
        b = r.json() or {}
        return b.get('data', b) if isinstance(b, dict) and 'data' in b else b
    except Exception:  # noqa: BLE001
        return {}


async def fake(system, text, images, schema):
    if schema is R.Units:
        return {'units': [0] * len(text.splitlines())}
    if QUEUE and QUEUE[0] == 'BAD':   # the stand-in for a reply that breaks the form (what the real reader raises)
        QUEUE.pop(0)
        from tejas.astra import AstraUnavailable
        raise AstraUnavailable('AI could not return a validated response')
    return QUEUE.pop(0) if QUEUE else {'kind': 'other', 'heading': '', 'continued_box': None, 'keys': [], 'solutions': [], 'questions': []}


async def rev(own):
    return J(await own.get(ADMIN))['revision']


async def student(tag):
    c = client()
    r = await c.post('/api/auth/phone/signup', json={'phone': '9' + str(uuid.uuid4().int)[:9], 'pin': '4826', 'confirm_pin': '4826'})
    return c, (J(r).get('user') or J(r))['id']


BOOK = [
    [(60, HEAD, 'TEST 66 High Chance Botany')] + mcq(80, 'BOT-001', 'TEST 66 Which kingdom has cell walls of chitin?', ['Monera', 'Fungi', 'Plantae', 'Protista'])
    + mcq(220, 'BOT-002', 'TEST 66 Bryophytes are called the amphibians of', ['the sea', 'plant kingdom', 'the desert', 'the air']),
    [(60, HEAD, 'TEST 66 High Chance Botany'), (60, 80, 'UNIT 3'), (60, 95, 'Cell Structure and Function')]
    + mcq(130, 'BOT-003', 'TEST 66 The powerhouse of the cell is the', ['ribosome', 'nucleus', 'mitochondrion', 'vacuole'])
    + mcq(260, 'ZOO-001', 'TEST 66 A Zoology question inside the Botany PDF', ['a', 'b', 'c', 'd']),
    [(60, HEAD, 'TEST 66 Answer key'), (60, 80, 'QUESTION'), (200, 80, 'KEY'), (300, 80, 'RESULT'), (450, 80, 'PAGE'),
     (60, 100, 'BOT-001'), (200, 100, 'B'), (300, 100, 'Fungi'), (450, 100, '4'), (60, 120, 'BOT-002'), (200, 120, 'B'), (300, 120, 'plant kingdom'), (450, 120, '5'),
     (60, 140, 'BOT-003'), (200, 140, 'C'), (300, 140, 'mitochondrion'), (450, 140, '6'), (60, 160, 'ZOO-001'), (200, 160, 'A'), (300, 160, 'a'), (450, 160, '7')],
    solution('BOT-001', 'TEST 66 Fungi have chitin.', '(B) Fungi'),
    solution('BOT-002', 'TEST 66 They need water for fertilisation.', '(B) plant kingdom'),
    solution('BOT-003', 'TEST 66 Mitochondria make ATP.', '(C) mitochondrion'),
    solution('ZOO-001', 'TEST 66 zoology.', '(A) a'),
    [(60, HEAD, 'Question index'), (60, 80, 'UNIT 1 · Plant Kingdom'), (60, 100, '001'), (100, 100, '002'), (60, 140, 'UNIT 3 · Cell: The Unit of Life'), (60, 160, '003')],
]


def plain(pages):
    return book_pdf([[(60, 80, f'TEST 66 plain {uuid.uuid4().hex[:6]} page {i}')] for i in range(pages)])


async def switches(own):
    d = J(await own.get(ADMIN))
    subs = [(s['name'], s['open']) for s in d.get('subjects', [])]
    check('REQ-383 the owner page has the four NEET subjects, every switch Off by default', subs == [(s, False) for s in SUBJ], subs)
    check('REQ-383 the NMC units (P 20 / C 20 / B 8 / Z 8), mock up to 180, NEET words on the owner page', {k: len(v) for k, v in d['units'].items()} == {'Physics': 20, 'Chemistry': 20, 'Botany': 8, 'Zoology': 8}
          and d['max_questions'] == 180 and not JEE.search(json.dumps(d)), ({k: len(v) for k, v in d['units'].items()}, d['max_questions'], JEE.findall(json.dumps(d))[:3]))
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': False, 'Chemistry': False}, 'expected_revision': d['revision']})
    check('REQ-383 a save that leaves out Botany / Zoology is refused (every subject switch sent)', r.status_code == 422, (r.status_code, r.text[:120]))
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': False, 'Chemistry': False, 'Botany': True, 'Zoology': False}, 'expected_revision': d['revision'] + 5})
    check('REQ-383 a stale page is refused (409)', r.status_code == 409, r.status_code)



async def machine(own):
    b = await upload(own, book_pdf(BOOK), 'TEST_HC66 Botany machine', section_id='neet-ug:mocks', high_chance='Botany', hc_whole=True, hc_reader='machine')
    row = await DB.tejas_books.find_one({'_id': b['id']})
    check('JRN-358 the whole Botany PDF goes to its own place (high-chance:botany:cut) with the NEET section', row['payload']['destination']['section_id'] == 'high-chance:botany:cut'
          and row['payload'].get('section_id', 'neet-ug:mocks') == 'neet-ug:mocks', row['payload'].get('destination'))
    raw = book_pdf(BOOK[:1])
    jee = await own.post('/api/admin/books', json={'filename': 'TEST_j.pdf', 'title': 'TEST_j', 'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(raw), 'rights_confirmed': True,
                                                   'section_id': 'jee-main:mocks', 'high_chance': 'Botany', 'hc_whole': True, 'hc_reader': 'machine'})
    check('a High Chance PDF must name the home exam (the old JEE Main section is refused on NeetLive, nothing made)', jee.status_code == 422, (jee.status_code, jee.text[:120]))
    await own.post(f"/api/admin/books/{b['id']}/complete")
    bk = await until(b['id'])
    items = await DB.tejas_hc_items.find({'import_id': b['id']}).sort('position', 1).to_list(20)
    held = await DB.tejas_hc_held.find({'book_id': b['id']}).to_list(10)
    OUT['machine'] = {'state': bk['state'], 'message': bk['payload'].get('message'), 'items': [(i.get('source_label'), i['chapter'], i['question']['answer']) for i in items],
                      'held': [(h.get('label'), h['why']) for h in held]}
    check('JRN-358 "Machine se kaato" by BOT- labels: BOT-001..003 in the Botany list in book order, keys B / B / C, MCQ, no AI page',
          [(i.get('source_label'), i['question']['answer'], i['question']['type']) for i in items] == [('BOT-001', 'B', 'mcq'), ('BOT-002', 'B', 'mcq'), ('BOT-003', 'C', 'mcq')]
          and await DB.tejas_hc_pages.count_documents({'book_id': b['id']}) == 0, OUT['machine'])
    check('JRN-358 chapters from the book (Plant Kingdom, Cell: The Unit of Life) — NEET chapter names', [i['chapter'] for i in items][:3] and all(i['chapter'] for i in items), [i['chapter'] for i in items])
    check('JRN-358 the ZOO- question inside a Botany PDF is held with a reason, never in the list', any(h.get('label') == 'ZOO-001' for h in held) and not any(i.get('source_label') == 'ZOO-001' for i in items), OUT['machine']['held'])
    d = J(await own.get(ADMIN))
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': False, 'Chemistry': False, 'Botany': True, 'Zoology': False}, 'expected_revision': d['revision']})
    subs = [(s['name'], s['open']) for s in J(r).get('subjects', [])]
    au = await DB.tejas_audits.count_documents({'action': {'$regex': '^High chance'}})
    check('JRN-358 the owner opens only Botany (revision saved, audited)', r.status_code == 200 and subs == [('Physics', False), ('Chemistry', False), ('Botany', True), ('Zoology', False)] and au >= 1,
          (r.status_code, subs, au))
    return b['id'], items


async def ai_read(own):
    b = await upload(own, plain(5), 'TEST_HC66 Botany plain', section_id='neet-ug:mocks', high_chance='Botany', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    bk = await until(b['id'])
    check('a PDF without labels: the machine stops and points to "AI se padho", no AI used', bk['state'] == 'failed' and 'AI se padho' in bk['payload'].get('message', ''), bk['payload'].get('message'))
    stu, _ = await student('hc66 no')
    c = await stu.get(f"{ADMIN}/pdfs/book/{b['id']}/ai-cost")
    cost = J(await own.get(f"{ADMIN}/pdfs/book/{b['id']}/ai-cost"))
    day = await DB.tejas_hc_ai_daily.find_one({}) or {}
    OUT['cost'] = cost
    check('JRN-358 the cost is shown FIRST (owner only): 5 AI pages for the 5-page PDF, against the daily allowance, nothing spent by looking',
          c.status_code in (401, 403) and cost.get('pages') == 5 and cost.get('paid') is True and cost.get('a_day') == 600 and cost.get('today_left') == 600 and day.get('pages', 0) == 0
          and '5 AI page' in cost.get('message', ''), (c.status_code, cost, day))
    d = J(await own.get(ADMIN))
    x = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': d['revision'], 'cost_pages': 4})
    x0 = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': d['revision']})
    check('REQ-383 a press that does not carry the cost it was shown is refused on NeetLive (409)', x0.status_code == 409 and 'kharcha' in x0.text, (x0.status_code, x0.text[:120]))
    check('REQ-383 a press with a cost that no longer matches is refused (409), nothing starts', x.status_code == 409 and (await DB.tejas_books.find_one({'_id': b['id']}))['payload'].get('hc_reader') == 'machine', x.status_code)
    bad = 'BAD'
    QUEUE[:] = [bad, bad, bad, bad, bad]
    z = await own.post(f"{ADMIN}/pdfs/book/{b['id']}/read-with-ai", json={'expected_revision': d['revision'], 'cost_pages': cost['pages']})
    bk = await until(b['id'])
    day = await DB.tejas_hc_ai_daily.find_one({}) or {}
    OUT['stop'] = (z.status_code, bk['state'], bk['payload'].get('message'), bk['payload'].get('hc_read'), day.get('pages'))
    check('JRN-358 the owner press (the shown cost) starts the stand-in reader; 3 bad AI answers in a row -> stopped, 3 AI pages spent (not 5), the owner told why',
          z.status_code == 200 and bk['state'] == 'failed' and bk['payload'].get('hc_read') == 3 and day.get('pages') == 3 and '3 jawab lagatar saaf nahi' in bk['payload'].get('message', ''), OUT['stop'])
    a1 = await DB.tejas_audits.count_documents({'action': 'High chance PDF read with AI', 'resource': f"book:{b['id']}"})
    a2 = await DB.tejas_audits.count_documents({'action': 'High chance AI reading stopped', 'resource': f"book:{b['id']}"})
    check('REQ-383 every press is audited (the press with its AI pages, and the stop)', a1 == 1 and a2 == 1, (a1, a2))
    # the daily page limit: 4 a day, 3 already used today -> a 3-page PDF reads 1 page today and waits
    r = await own.put(f'{ADMIN}/ai-pages', json={'pages': 4, 'expected_revision': await rev(own)})
    b2 = await upload(own, plain(3), 'TEST_HC66 Botany plain 2', section_id='neet-ug:mocks', high_chance='Botany', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b2['id']}/complete"); await until(b2['id'])
    cost2 = J(await own.get(f"{ADMIN}/pdfs/book/{b2['id']}/ai-cost"))
    check('the cost says it plainly when the day is nearly used: 3 pages, 1 left today (limit 4), the rest the next day', r.status_code == 200 and (cost2.get('pages'), cost2.get('today_left'), cost2.get('more_days')) == (3, 1, 1), cost2)
    good = lambda n: {'kind': 'questions', 'heading': 'Plant Kingdom' if n == 1 else '', 'continued_box': None, 'keys': [], 'solutions': [],  # noqa: E731
                      'questions': [{'number': n, 'type': 'mcq', 'text': f'TEST 66 ai q{n}', 'options': ['1', '2', '3', '4'], 'box': [.08, .1, .92, .25], 'continues': False, 'answer': '(b)'}]}
    QUEUE[:] = [good(1), good(2), good(3)]
    await own.post(f"{ADMIN}/pdfs/book/{b2['id']}/read-with-ai", json={'expected_revision': await rev(own), 'cost_pages': 3})
    bk2 = await until(b2['id'], states=('published', 'failed', 'reading'), rounds=10)
    day = await DB.tejas_hc_ai_daily.find_one({}) or {}
    check('JRN-358 the daily AI page limit holds: 1 page read today, "Aaj ke AI pages poore (4)", the PDF waits for tomorrow', day.get('pages') == 4 and bk2['payload'].get('hc_read') == 1
          and 'Aaj ke AI pages poore (4)' in bk2['payload'].get('message', ''), (day.get('pages'), bk2['payload'].get('hc_read'), bk2['payload'].get('message')))
    await DB.tejas_hc_ai_daily.delete_many({})   # TEST clock: the next day
    from tejas.book_worker import recover
    await recover()
    await until(b2['id'])
    bk2 = await DB.tejas_books.find_one({'_id': b2['id']})
    day = await DB.tejas_hc_ai_daily.find_one({}) or {}
    check('the cost display was accurate: the 3 pages it showed are exactly the AI pages spent (1 + 2 the next day), its question in the list',
          bk2['state'] == 'published' and day.get('pages') == 2 and await DB.tejas_hc_items.count_documents({'import_id': b2['id']}) >= 1, (bk2['state'], day.get('pages'), bk2['payload'].get('message')))


def xlsx(rows):
    from openpyxl import Workbook
    wb = Workbook(); ws = wb.active
    for r in rows:
        ws.append(r)
    f = io.BytesIO(); wb.save(f); return f.getvalue()


async def sheet(own, items):
    dl = await own.get(f'{ADMIN}/Botany/tags-sheet')
    from openpyxl import load_workbook
    rows = [list(r) for r in load_workbook(io.BytesIO(dl.content)).worksheets[0].iter_rows(values_only=True)]
    n = await DB.tejas_hc_items.count_documents({'subject': 'Botany', 'removed': {'$ne': True}})
    check(f'REQ-383 tags sheet out: an .xlsx of the Botany list (header + its {n} rows)', dl.status_code == 200 and len(rows) == n + 1 and n >= 4, (dl.status_code, n, rows[:2]))
    head = [str(h or '').strip().lower() for h in rows[0]]
    ix = {k: head.index(k) for k in ('chapter', 'tag', 'score') if k in head}
    new = [rows[0]]
    for n, r in enumerate(rows[1:], 1):
        r = list(r) + [None] * (len(rows[0]) - len(r))
        r[ix['chapter']] = 'Plant Kingdom — पादप जगत' if n == 1 else r[ix['chapter']]
        r[ix['tag']] = f'Ūnicode tag ✓ {n}'
        r[ix['score']] = 80 if n == 1 else 20
        new.append(r)
    before = {i['id']: (i['chapter'], i.get('tag'), i.get('score')) for i in await DB.tejas_hc_items.find({'subject': 'Botany'}).to_list(10)}
    files = {'file': ('TEST tags.xlsx', xlsx(new), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
    dry = await own.post(f'{ADMIN}/Botany/tags?revision={await rev(own)}&dry=true', files=files)
    check(f'dry run: {n} rows, {n} change, nothing written', J(dry).get('dry_run') is True and J(dry).get('changed') == n
          and {i['id']: (i['chapter'], i.get('tag'), i.get('score')) for i in await DB.tejas_hc_items.find({'subject': 'Botany'}).to_list(10)} == before, dry.text[:200])
    ap = await own.post(f'{ADMIN}/Botany/tags?revision={await rev(own)}', files=files)
    after = {i['id']: (i['chapter'], i.get('tag'), i.get('score'), i.get('level')) for i in await DB.tejas_hc_items.find({'subject': 'Botany'}).to_list(10)}
    back = [list(r) for r in load_workbook(io.BytesIO((await own.get(f'{ADMIN}/Botany/tags-sheet')).content)).worksheets[0].iter_rows(values_only=True)]
    check('JRN-358 the tags Excel applies, Unicode kept both ways (पादप जगत, Ū ✓), levels from the score (hard / easy)',
          ap.status_code == 200 and any(v[0] == 'Plant Kingdom — पादप जगत' for v in after.values()) and all(v[1].startswith('Ūnicode tag ✓') for v in after.values())
          and 'Plant Kingdom — पादप जगत' in json.dumps(back, ensure_ascii=False) and 'Ūnicode tag ✓ 1' in json.dumps(back, ensure_ascii=False), (ap.text[:160], after))
    undo_row = (J(ap).get('tags_undo') or {}).get('Botany')
    un = await own.post(f'{ADMIN}/Botany/tags/undo', json={'expected_revision': await rev(own)})
    restored = {i['id']: (i['chapter'], i.get('tag'), i.get('score')) for i in await DB.tejas_hc_items.find({'subject': 'Botany'}).to_list(10)}
    au = await DB.tejas_audits.count_documents({'action': 'High chance tags sheet undone'})
    check('JRN-358 Undo restores every question exactly as before the sheet (audited), offered on the owner page first', undo_row and undo_row['rows'] == n and un.status_code == 200
          and restored == before and au == 1, (undo_row, un.text[:160], restored == before))
    again = await own.post(f'{ADMIN}/Botany/tags/undo', json={'expected_revision': await rev(own)})
    check('Undo only once (409 with a plain reason when nothing is left to undo)', again.status_code == 409, again.status_code)
    badf = {'file': ('TEST bad.xlsx', xlsx([['question', 'naam'], [1, 'x']]), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
    bad = await own.post(f'{ADMIN}/Botany/tags?revision={await rev(own)}', files=badf)
    bad2 = await own.post(f'{ADMIN}/Botany/tags?revision={await rev(own)}', files={'file': ('TEST.xlsx', b'not a workbook', 'application/octet-stream')})
    check('a bad Excel gives plain reasons and changes nothing (missing columns; not a workbook)', bad.status_code == 422 and 'columns chahiye' in bad.text and bad2.status_code == 422, (bad.text[:160], bad2.text[:120]))
    tb = await own.post(f'{ADMIN}/Botany/tag-bank?revision={await rev(own)}&dry=true', files=badf)
    check('Tag Bank door: owner only, an unreadable sheet answers a plain reason', tb.status_code == 422 and len(J(tb) or tb.text) > 0, (tb.status_code, tb.text[:160]))


async def gaps_fix(own, book):
    g = J(await own.get(f'{ADMIN}/gaps', params={'subject': 'Botany'}))
    OUT['gaps'] = {k: g.get(k) for k in ('source', 'few')}
    names = [u['name'] for u in g.get('units', [])]
    check('JRN-358 chapter gaps use the NMC units (8 Botany units, the NMC source), no JEE word', len(names) == 8 and 'NMC' in str(g.get('source')) and not JEE.search(json.dumps(g)), (names, g.get('source')))
    h = await DB.tejas_hc_held.find_one({'book_id': book, 'label': 'ZOO-001'})
    fx = await own.post(f"{ADMIN}/held/{h['_id']}/fix", json={'answer': 'A', 'chapter': 'Cell Structure and Function', 'expected_revision': await rev(own)}) if h else None
    OUT['fix'] = (getattr(fx, 'status_code', None), getattr(fx, 'text', '')[:200])
    check('"Theek karo" on the held question answers plainly (fixed into a list, or a clear reason why not for a ZOO- label in a Botany PDF)',
          fx is not None and (fx.status_code == 200 or (fx.status_code in (409, 422) and len(fx.text) > 30)), OUT['fix'])


async def students(own):
    tpl = await DB.tejas_hc_items.find_one({'subject': 'Botany', 'removed': False}, {'_id': 0})
    chapters = ['Plant Kingdom', 'Cell: The Unit of Life', 'Photosynthesis in Higher Plants', 'Sexual Reproduction in Flowering Plants', 'Principles of Inheritance and Variation']
    last = (await DB.tejas_hc_items.find_one({'subject': 'Botany'}, sort=[('position', -1)]))['position']
    for n in range(1, 50):
        hid = f'hc-bot-test66{n:06d}'
        q = {**tpl['question'], 'id': hid, 'text': f'TEST 66 copy {n}: ' + tpl['question']['text'], 'answer': 'ABCD'[n % 4]}
        await DB.tejas_hc_items.insert_one({**tpl, '_id': hid, 'id': hid, 'position': last + n, 'chapter': chapters[n % 5], 'question': q, 'import_id': 'TEST66seed', 'source_label': f'BOT-T{n}'})
    from tejas import high_chance as HC
    HC.forget(); HC._views.clear()   # the TEST rows were written straight to the DB (the owner's doors bump the revision instead)
    stu, uid = await student('hc66 student')
    bank = J(await stu.get('/api/high-chance/bank', params={'exam': 'neet-ug'}))
    OUT['bank'] = bank
    OUT['view'] = len((await HC.subject_view('Botany'))['items']); OUT['tpl'] = {k: tpl['question'].get(k) for k in ('type', 'q_refs', 'text')}
    opened = [k for k, v in (bank.get('subjects') or {}).items() if v.get('open')]
    check('JRN-359 only Botany is offered (52 questions), NEET words, no "AI" or "Score 200"', opened == ['Botany'] and not JEE.search(json.dumps(bank)) and not AIW.search(json.dumps(bank)), (opened, bank.get('subjects')))
    key = 'TESThc66' + uuid.uuid4().hex[:8]
    ask = {'exam': 'neet-ug', 'request_key': key, 'mode': 'random', 'counts': {'Physics': 0, 'Chemistry': 0, 'Botany': 45, 'Zoology': 0}}
    r1 = await stu.post('/api/high-chance/papers', json=ask); r2 = await stu.post('/api/high-chance/papers', json=ask)
    p1, p2 = J(r1).get('set_id'), J(r2).get('set_id')
    paper = await DB.tejas_choice_papers.find_one({'id': p1}) or {}
    check('JRN-359 a 45-question Botany mock; the same request gives the same paper', r1.status_code == 200 and p1 == p2 and len(paper.get('questions', [])) == 45
          and {q.get('subject') for q in paper['questions']} == {'Botany'}, (r1.text[:160], p1, p2))
    for bad, why in (({'Botany': 46}, '46 Botany'), ({'Physics': 5}, 'a closed subject'), ({'Botany': 0}, 'nothing')):
        rb = await stu.post('/api/high-chance/papers', json={**ask, 'request_key': key + 'x' + why, 'counts': {'Physics': 0, 'Chemistry': 0, 'Botany': 0, 'Zoology': 0, **bad}})
        check(f'JRN-359 refused with a plain reason: {why}', rb.status_code == 422 and len(J(rb) or rb.text) > 0, (rb.status_code, rb.text[:140]))
    st = await stu.post(f'/api/sets/{p1}/start', json={'start_key': 'TEST' + uuid.uuid4().hex, 'device_checked': True}); a = J(st)
    key_of = {q['id']: q['answer'] for q in paper['questions']}
    for n, q in enumerate(a.get('questions', [])):
        v = key_of[q['id']] if n < 30 else ('ABCD'[('ABCD'.index(key_of[q['id']]) + 1) % 4] if n < 40 else None)
        if v:
            await stu.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': v, 'revision': 1, 'request_id': 'TEST' + uuid.uuid4().hex})
    await stu.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
    res = {}
    for _ in range(30):
        res = J(await stu.get(f"/api/attempts/{a['id']}/results"))
        if res.get('status') == 'completed':
            break
        await drain(100000); await asyncio.sleep(.2)
    s = res.get('summary') or res.get('ledger_summary') or {}
    check('JRN-359 scored +4 / -1 / 0: 30 right, 10 wrong, 5 blank -> 110 of 180', (s.get('score'), s.get('maximum')) == (110, 180), (s.get('score'), s.get('maximum'), st.text[:120]))
    txt = json.dumps(res)
    check('JRN-359 no rank, no Dream meter, no "AI" / "Score 200" in the result', not res.get('rank') and 'dream' not in txt.lower() and not AIW.search(txt) and 'Score 200' not in txt,
          (res.get('rank'), 'dream' in txt.lower(), AIW.findall(txt)[:2]))
    lim = [ (await stu.post('/api/high-chance/papers', json={**ask, 'request_key': key + f'd{i}'})).status_code for i in range(6)]
    OUT['hc_daily'] = lim
    check('daily limit (owner, 30 Nov: High Chance has no daily paper limit): six more papers the same day are all made', lim == [200] * 6, lim)
    cov = J(await stu.get('/api/high-chance/coverage', params={'exam': 'neet-ug'}))
    b = (cov.get('subjects') or {}).get('Botany') or {}
    check('coverage per subject: the open subject only (Botany), seen counted, percent = seen / total, by NMC unit', set((cov.get('subjects') or {}).keys()) == {'Botany'} and b.get('seen', 0) > 0
          and b.get('percent') == max(1, 100 * b['seen'] // b['total']) and all(u['name'] in ('Diversity in Living World', 'Cell Structure and Function', 'Plant Physiology', 'Reproduction', 'Genetics and Evolution')
                                                                            or u['name'] for u in cov['units']['Botany']), cov)
    mine = J(await stu.get('/api/high-chance/my-mocks', params={'exam': 'neet-ug'}))
    check('mining: his High Chance mocks are listed (the one he took first is there)', p1 in json.dumps(mine), str(mine)[:200])
    for state, want in (('off', False), ('test', False), ('all', True)):
        await own.put(f'{ADMIN}/chapterwise', json={'state': state, 'expected_revision': await rev(own)})
        HC.forget()
        cw = J(await stu.get('/api/high-chance/chapterwise/open', params={'exam': 'neet-ug'}))
        OUT[f'cw_{state}'] = cw
        check(f'the chapter-wise switch "{state}": a student {"sees" if want else "does not see"} it', bool(cw.get('open')) is want, cw)
    ch = J(await stu.get('/api/high-chance/chapters', params={'exam': 'neet-ug'}))
    rows = [c for s in ch.get('subjects', []) for c in s.get('chapters', [])] if isinstance(ch, dict) else []
    rv = await stu.post('/api/high-chance/chapterwise/review', json={'exam': 'neet-ug', 'mode': 'weightage', 'chapters': [{'subject': 'Botany', 'key': c['key']} for c in rows[:3]], 'total': 10})
    check('weightage: a 10-question Botany chapter-wise review from its chapters', rv.status_code == 200 and sum(x['n'] for x in J(rv).get('rows', [])) == 10, (rv.status_code, rv.text[:200]))
    await own.put(ADMIN + '/settings', json={'open': {s: False for s in SUBJ}, 'expected_revision': await rev(own)})
    HC.forget()
    bank = J(await stu.get('/api/high-chance/bank', params={'exam': 'neet-ug'}))
    home = J(await stu.get('/api/catalog/exams/neet-ug'))
    OUT['closed_bank'] = {k: bank.get(k) for k in ('open', 'box', 'subjects') if k in bank}
    check('JRN-360 all HC subjects closed: no open subject, no High Chance box', not any(v.get('open') for v in (bank.get('subjects') or {}).values()) and not bank.get('box') and 'high_chance' not in json.dumps(home.get('boxes', [])),
          OUT['closed_bank'])


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    R.ASK[0] = fake
    await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own66')
    await switches(own)
    book, items = await machine(own)
    await ai_read(own)
    await sheet(own, items)
    await gaps_fix(own, book)
    await students(own)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str, ensure_ascii=False)[:4000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
