"""TEST-ONLY iteration 318 (High Chance 900, Phase 1, pockets 2-14): a High Chance PDF or older upload leaves High Chance and comes back.
Hatao (counted first, nothing written by the count), the running step fenced, tests withdrawn, only its own sawaal off (a hand-removed one
untouched), students' made mocks unchanged, a stale pick gets a clear 422; Wapas lao (2000 cap, old order at the end, chapter/tag/score kept,
an unfinished PDF carries on); old "Remove access" refused for HC PDFs; "Saare tests list mein jodo" in PDF order, once each; 300 x 3 list.
Isolated test DB (kept, never dropped), storage in memory, no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_remove318.py
"""
import asyncio
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hc_upload311 as U  # noqa: E402
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from book_publishing_iso170 import build_pdf, drain, q3, upload  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from tejas import jobs as JOBS  # noqa: E402
from tejas import question_records as QR  # noqa: E402
from tejas import structure  # noqa: E402
from tejas.book_store import lock_book, save_book  # noqa: E402

PDFS = ADMIN + '/pdfs'
SUBS = ('Physics', 'Chemistry', 'Mathematics')


async def rev(own):
    return J(await own.get(ADMIN))['revision']


async def pick(stu, ids, subject='Physics'):
    return await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TEST318-' + uuid.uuid4().hex[:10], 'mode': 'pick',
                                                            'subject': subject, 'question_ids': ids})


async def open_all(own, want):
    d = J(await own.get(ADMIN))
    r = await own.put(ADMIN + '/settings', json={'open': {s: s in want for s in SUBS}, 'expected_revision': d['revision']})
    check(f'owner opens {"/".join(want)} (isolated)', r.status_code == 200, r.text[:150])


async def snap(ids):
    return json.dumps(await DB.tejas_hc_items.find({'_id': {'$in': ids}}, {'question': 0}).sort('_id', 1).to_list(50), default=str)


def written(subject, tag, n):
    return {'id': f'TEST_{tag}_{n}', 'number': n, 'subject': subject, 'section': subject, 'type': 'mcq', 'render_mode': 'written',
            'text': f'TEST {tag} {subject} question {n}: which unit is right?', 'options': ['joule', 'newton', 'watt', 'pascal'], 'answer': 'A'}


def synthetic(subject, tag, n, pos):
    iid = f'TEST-{tag}-{subject[:3]}-{n:04d}'
    return {'_id': iid, 'id': iid, 'subject': subject, 'import_id': 'TEST_syn318', 'import_title': 'TEST synthetic', 'source_number': n, 'position': pos,
            'removed': False, 'chapter': f'TEST chapter {n % 12}', 'tag': '', 'score': None, 'level': None, 'question': written(subject, tag, n),
            'added_at': time.time(), 'added_by': 'TEST'}


async def not_anywhere(own, bid, label):
    flat = ''
    for sid in ('jee-main:mocks', 'jee-main:chapters', 'jee-main:pyq'):
        flat += json.dumps(J(await own.get(f'/api/admin/master/types/{sid}/mocks')), default=str)
    for path in ('/api/admin/master/fix', '/api/admin/library', '/api/admin/machine/status', '/api/admin/books'):
        flat += json.dumps(J(await own.get(path)), default=str)
    check(f'{label}: in no type page, Fix list, Library, machine status or book list', bid not in flat)
    check(f'{label}: not a JEE Main question-records source', bid not in await QR.sources('jee-main'))


async def add_all_part(own, stu, owner_email):
    bid, _raw, _ = await U.mockwise(own, stu, owner_email)   # 2 private tests; the first one's 3 sawaal joined
    order = {m['set_id']: m['order'] for m in await DB.tejas_book_mocks.find({'book_id': bid}).to_list(10)}
    first, second = sorted(order, key=order.get)
    r = await own.post(f'{PDFS}/book/{bid}/add-all', json={'expected_revision': await rev(own)})
    d = J(r)
    check('add-all: the other test joins (3 new, 3 already there)', r.status_code == 200 and d.get('added') == 3 and d.get('already') == 3, r.text[:200])
    rows = await DB.tejas_hc_items.find({'import_id': {'$in': [first, second]}}).sort('position', 1).to_list(20)
    check('add-all: the list keeps the PDF order (mock 1, then mock 2)', [x['import_id'] for x in rows] == [first] * 3 + [second] * 3, [x['import_id'] for x in rows])
    r = await own.post(f'{PDFS}/book/{bid}/add-all', json={'expected_revision': await rev(own)})
    check('add-all again: nothing twice', J(r).get('added') == 0 and await DB.tejas_hc_items.count_documents({'import_id': {'$in': [first, second]}}) == 6, r.text[:150])
    r = await own.post(f'{PDFS}/book/{bid}/add-all', json={'expected_revision': 0})
    check('add-all with an old page: 409', r.status_code == 409, r.status_code)
    ids = [x['id'] for x in rows]
    for n, i in enumerate(ids):
        await DB.tejas_hc_items.update_one({'_id': i}, {'$set': {'chapter': f'TEST chapter {n}', 'tag': 'TEST tag', 'score': 40 + n}})
    return bid, ids


async def remove_part(own, stu, bid, ids):
    off = ids[2]
    r = await own.post(f'{ADMIN}/items/{off}/remove', json={'removed': True, 'expected_revision': await rev(own)})
    check('one sawaal taken off by hand first', r.status_code == 200, r.text[:150])
    await open_all(own, ('Physics',))
    r = await pick(stu, ids[:2])
    check('student makes a mock with 2 of its sawaal before the removal', r.status_code == 200, r.text[:200])
    pid = J(r).get('set_id')
    paper = await DB.tejas_choice_papers.find_one({'id': pid}, {'_id': 0})
    before, rv = await snap(ids), await rev(own)
    f = J(await own.get(f'{PDFS}/book/{bid}/remove'))
    check('count: 2 tests hide, 5 sawaal leave, 1 already off, machine not on it', (f.get('tests'), f.get('questions'), f.get('already_off'), f.get('working')) == (2, 5, 1, False), f)
    check('count: the message says nothing is deleted for good', 'wapas la sakte' in f.get('message', ''), f.get('message'))
    check('count writes nothing (list and revision the same)', await snap(ids) == before and await rev(own) == rv)
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': rv - 1})
    bk = await DB.tejas_books.find_one({'_id': bid})
    check('Hatao with an old page: 409 and nothing changed', r.status_code == 409 and await snap(ids) == before and not bk['removed'], r.status_code)
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': rv})
    check('Hatao: 200 with the counts in the message', r.status_code == 200 and '2 test' in J(r).get('message', '') and '5 sawaal' in J(r).get('message', ''), r.text[:200])
    s, _ = await U.page(own, 'Physics')
    check('page: the PDF and its tests are gone from High Chance', not any(b['id'] == bid for b in s['books']) and not any(t['id'] in order_sets(ids) for t in s['tests']))
    rp = s.get('removed_pdfs') or []
    check('page: "Hataaye hue" shows it with 2 tests and 5 sawaal', len(rp) == 1 and rp[0]['id'] == bid and rp[0]['kind'] == 'book' and rp[0]['tests'] == 2 and rp[0]['questions'] == 5, rp)
    by = {x['id']: x for x in s['items']}
    check('list: its 5 are off and marked "with the PDF"; the hand-removed one is off, unmarked',
          all(by[i]['removed'] and by[i]['with_pdf'] for i in ids if i != off) and by[off]['removed'] and not by[off]['with_pdf'], [(by[i]['removed'], by[i]['with_pdf']) for i in ids])
    bk = await DB.tejas_books.find_one({'_id': bid})
    check('PDF: removed, paused, its lock taken away, the removal noted', bk['removed'] and bk['paused'] and bk['state'] == 'removed' and not bk.get('lock_token')
          and bk['payload'].get('hc_removed', {}).get('mark'), (bk['removed'], bk['paused'], bk['state']))
    st = await DB.tejas_sets.find({'book_import_id': bid}).to_list(10)
    check('its 2 tests withdrawn (not deleted)', len(st) == 2 and all(x['status'] == 'withdrawn' and not x['live_enabled'] for x in st), [(x['status'], x['live_enabled']) for x in st])
    check('nothing erased: all 6 sawaal rows and the PDF are still stored', await DB.tejas_hc_items.count_documents({'_id': {'$in': ids}}) == 6 and bk.get('payload', {}).get('source_path'))
    check('owner log: the removal is audited', await DB.tejas_audits.count_documents({'action': 'High chance PDF removed', 'resource': 'book:' + bid}) == 1)
    sq = J(await stu.get('/api/high-chance/subjects/Physics/questions'))
    check('student list: none of its sawaal', not any(i['id'] in ids for i in sq.get('items', [])), sq.get('total'))
    r = await pick(stu, ids[:1])
    check('a mock picked from a list read before Hatao: clear 422 "List dobara kholo", nothing made', r.status_code == 422 and 'List dobara kholo' in r.text, (r.status_code, r.text[:160]))
    check("the student's mock made before is exactly as it was", await DB.tejas_choice_papers.find_one({'id': pid}, {'_id': 0}) == paper)
    r = await stu.get(f'/api/my/sets/{pid}')
    check('and it still opens for the student', r.status_code == 200, (r.status_code, r.text[:120]))
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': await rev(own)})
    check('Hatao again: 404 (already gone), no second removal', r.status_code == 404 and await DB.tejas_hc_pdf_removals.count_documents({'key': 'book:' + bid}) == 1, r.status_code)
    check('count again: 404', (await own.get(f'{PDFS}/book/{bid}/remove')).status_code == 404)
    check('its pages (/super-admin/upload?book=): 404 now', (await own.get(f'/api/admin/books/{bid}')).status_code == 404)
    r = await own.post(f'/api/admin/books/{bid}/control', json={'revision': bk['revision'], 'action': 'resume'})
    check('its old Resume button does nothing (404/409)', r.status_code in (404, 409) and (await DB.tejas_books.find_one({'_id': bid}))['removed'], r.status_code)
    await not_anywhere(own, bid, 'removed HC PDF')
    r = await own.post(f'{ADMIN}/items/{ids[0]}/remove', json={'removed': False, 'expected_revision': await rev(own)})
    check('one of its sawaal cannot be put back alone (409, says use Wapas lao)', r.status_code == 409 and 'Wapas lao' in r.text, (r.status_code, r.text[:150]))
    r = await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': st[0]['id'], 'expected_revision': await rev(own)})
    check('its withdrawn test cannot join the list (404)', r.status_code == 404, r.status_code)
    r = await own.post(f'{PDFS}/book/{bid}/add-all', json={'expected_revision': await rev(own)})
    check('add-all on a removed PDF: 404', r.status_code == 404, r.status_code)
    q = (await DB.tejas_sets.find_one({'id': st[0]['id']}))['questions']
    await DB.tejas_sets.insert_one({'id': 'TEST_late318', 'title': 'TEST late test', 'exam': 'JEE Main', 'status': 'published', 'live_enabled': True, 'book_import_id': bid,
                                    'high_chance_upload': 'Physics', 'qa_only': True, 'created_at': time.time(), 'questions': q})   # a step that published at the last moment
    s, _ = await U.page(own, 'Physics')
    r = await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': 'TEST_late318', 'expected_revision': await rev(own)})
    check('a test the machine published at the last moment stays hidden and cannot join (404)', not any(t['id'] == 'TEST_late318' for t in s['tests']) and r.status_code == 404, r.status_code)
    ORDER_SETS.append('TEST_late318')
    return off


ORDER_SETS = []


def order_sets(_ids):
    return set(ORDER_SETS)


async def restore_part(own, stu, bid, ids, off):
    mk = (await DB.tejas_books.find_one({'_id': bid}))['payload']['hc_removed']['mark']
    await DB.tejas_books.update_one({'_id': bid}, {'$set': {'payload.hc_removed.mark': 'TEST-other'}})   # the PDF's row changed meanwhile
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    check('Wapas lao when the PDF row changed: 409, nothing brought back, tests stay withdrawn', r.status_code == 409
          and await DB.tejas_hc_items.count_documents({'_id': {'$in': ids}, 'removed': True}) == 6
          and await DB.tejas_sets.count_documents({'book_import_id': bid, 'status': 'withdrawn'}) == 2, (r.status_code, r.text[:150]))
    await DB.tejas_books.update_one({'_id': bid}, {'$set': {'payload.hc_removed.mark': mk}})
    have = await DB.tejas_hc_items.count_documents({'subject': 'Physics', 'removed': {'$ne': True}})
    fill = [synthetic('Physics', 'fill', n, 10000 + n) for n in range(1, 1998 - have + 1)]
    await DB.tejas_hc_items.insert_many(fill)
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    check('Wapas lao past the 2000 cap: 422, nothing back', r.status_code == 422 and '2000' in r.text
          and await DB.tejas_hc_items.count_documents({'_id': {'$in': ids}, 'removed': True}) == 6, (r.status_code, r.text[:160]))
    await DB.tejas_hc_items.delete_many({'_id': {'$in': [x['_id'] for x in fill]}})
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': 0})
    check('Wapas lao with an old page: 409', r.status_code == 409, r.status_code)
    await DB.tejas_hc_items.insert_one(synthetic('Physics', 'other', 1, 50))   # another sawaal added while the PDF was away
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    check('Wapas lao: 200, "5 sawaal" back', r.status_code == 200 and '5 sawaal' in J(r).get('message', ''), r.text[:200])
    rows = await DB.tejas_hc_items.find({'_id': {'$in': ids}}).sort('position', 1).to_list(10)
    back = [x for x in rows if not x['removed']]
    check('only its 5 came back; the hand-removed one stays off', [x['id'] for x in back] == [i for i in ids if i != off]
          and next(x for x in rows if x['id'] == off)['removed'], [x['id'] for x in back])
    check('they come back at the end of the list, in their old order', all(x['position'] > 50 for x in back), [x['position'] for x in back])
    check('chapter, tag and score kept', all(x['chapter'] == f'TEST chapter {ids.index(x["id"])}' and x['tag'] == 'TEST tag' and x['score'] == 40 + ids.index(x['id']) for x in back))
    check('the removal mark is gone from them', not any(x.get('removed_with') for x in back))
    st = await DB.tejas_sets.find({'book_import_id': bid}).to_list(10)
    check('its tests are Private again (published, as before)', all(x['status'] == 'published' and x['live_enabled'] for x in st if x['id'] != 'TEST_late318'), [(x['status'], x['live_enabled']) for x in st])
    bk = await DB.tejas_books.find_one({'_id': bid})
    check('PDF: back as it was (published, not paused, no removal note)', not bk['removed'] and not bk['paused'] and bk['state'] == 'published' and 'hc_removed' not in bk['payload'], (bk['state'], bk['paused']))
    s, _ = await U.page(own, 'Physics')
    check('page: the PDF and its 2 tests (and the late one) are back; "Hataaye hue" empty', any(b['id'] == bid for b in s['books']) and len([t for t in s['tests'] if t['id'] in ORDER_SETS]) == 3
          and not s.get('removed_pdfs'))
    m = await DB.tejas_hc_pdf_removals.find_one({'key': 'book:' + bid})
    check('owner log: removal and return both kept', m['state'] == 'restored' and [e['what'] for e in m['events']] == ['removed', 'restored']
          and await DB.tejas_audits.count_documents({'action': 'High chance PDF restored', 'resource': 'book:' + bid}) == 1)
    sq = J(await stu.get('/api/high-chance/subjects/Physics/questions'))
    check('student list: its 5 are back', sum(1 for i in sq.get('items', []) if i['id'] in ids) == 5, sq.get('total'))
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    check('Wapas lao again: 404', r.status_code == 404, r.status_code)
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': await rev(own)})
    r2 = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    check('it can leave and come back a second time', r.status_code == 200 and r2.status_code == 200
          and await DB.tejas_hc_items.count_documents({'_id': {'$in': ids}, 'removed': False}) == 5, (r.status_code, r2.status_code))
    await DB.tejas_hc_items.delete_one({'_id': 'TEST-other-Phy-0001'})


async def upload_part(own, own_id):
    await DB.tejas_imports.insert_one({'id': 'TEST_imp318', 'title': 'TEST_HC old upload 318', 'format': 'xlsx', 'status': 'ready', 'high_chance': 'Physics',
                                       'questions': [written('Physics', 'old', n) for n in (1, 2)], 'issues': [], 'created_at': time.time(), 'owner_id': own_id})
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': 'TEST_imp318', 'expected_revision': await rev(own)})
    n = await DB.tejas_hc_items.count_documents({'import_id': 'TEST_imp318', 'removed': False})
    check('old upload: its 2 sawaal join', r.status_code == 200 and n == 2, (r.status_code, r.text[:150], n))
    f = J(await own.get(f'{PDFS}/upload/TEST_imp318/remove'))
    check('old upload count: 0 tests, 2 sawaal', (f.get('tests'), f.get('questions')) == (0, 2), f)
    r = await own.post(f'{PDFS}/upload/TEST_imp318/remove', json={'expected_revision': await rev(own)})
    s, _ = await U.page(own, 'Physics')
    check('old upload Hatao: gone from "Purane uploads", in "Hataaye hue", its 2 sawaal off', r.status_code == 200 and not any(x['id'] == 'TEST_imp318' for x in s['uploads'])
          and any(x['id'] == 'TEST_imp318' and x['kind'] == 'upload' and x['questions'] == 2 for x in s['removed_pdfs'])
          and await DB.tejas_hc_items.count_documents({'import_id': 'TEST_imp318', 'removed': True}) == 2, r.text[:150])
    check('old upload record itself kept (only marked)', (await DB.tejas_imports.find_one({'id': 'TEST_imp318'})).get('hc_removed'))
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': 'TEST_imp318', 'expected_revision': await rev(own)})
    check('a removed old upload cannot join the list (409)', r.status_code == 409, (r.status_code, r.text[:150]))
    r = await own.post(f'{PDFS}/upload/TEST_imp318/restore', json={'expected_revision': await rev(own)})
    s, _ = await U.page(own, 'Physics')
    check('old upload Wapas lao: back in "Purane uploads" with its 2 sawaal', r.status_code == 200 and any(x['id'] == 'TEST_imp318' for x in s['uploads'])
          and await DB.tejas_hc_items.count_documents({'import_id': 'TEST_imp318', 'removed': False}) == 2, r.text[:150])
    from tejas import high_chance as HCM
    claim = HCM.claim

    async def racing(expected, u, change=None):
        await claim(expected, u, change)
        await DB.tejas_imports.update_one({'id': 'TEST_imp318'}, {'$set': {'hc_removed': {'at': time.time(), 'mark': 'TEST-elsewhere'}}})   # taken off another way meanwhile
    HCM.claim = racing
    try:
        r = await own.post(f'{PDFS}/upload/TEST_imp318/remove', json={'expected_revision': await rev(own)})
    finally:
        HCM.claim = claim
    check('Hatao racing another removal: 409, its mark voided, its sawaal untouched', r.status_code == 409
          and await DB.tejas_hc_pdf_removals.count_documents({'key': 'upload:TEST_imp318', 'state': 'void'}) == 1
          and await DB.tejas_hc_items.count_documents({'import_id': 'TEST_imp318', 'removed': False}) == 2, (r.status_code, r.text[:150]))
    await DB.tejas_imports.update_one({'id': 'TEST_imp318'}, {'$unset': {'hc_removed': ''}})


async def unfinished_part(own):
    raw = build_pdf([{'n': 1, 'qs': q3('HC318U'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}])
    b = await upload(own, raw, 'TEST_HC Physics unfinished 318', section_id='jee-main:mocks', high_chance='Physics')
    real = JOBS.run_job

    async def later(_id):
        return None
    JOBS.run_job = later
    try:
        r = await own.post(f"/api/admin/books/{b['id']}/complete")
    finally:
        JOBS.run_job = real
    bk = await DB.tejas_books.find_one({'_id': b['id']})
    check('unfinished PDF: received, its machine step waiting', r.status_code == 200 and bk['state'] == 'received', (r.status_code, bk['state']))
    r = await own.post(f"/api/admin/books/{b['id']}/control", json={'revision': bk['revision'], 'action': 'remove'})
    check('old "Remove access" on an HC PDF: refused (409), points to High Chance "Hatao"', r.status_code == 409 and 'Hatao' in r.text
          and not (await DB.tejas_books.find_one({'_id': b['id']}))['removed'], (r.status_code, r.text[:150]))
    book, token = await lock_book(b['id'])   # as if a machine step were running right now
    f = J(await own.get(f"{PDFS}/book/{b['id']}/remove"))
    check('count: says the machine is on it and will stop', f.get('working') is True and 'ruk jayegi' in f.get('message', ''), f)
    r = await own.post(f"{PDFS}/book/{b['id']}/remove", json={'expected_revision': await rev(own)})
    check('Hatao while a step runs: 200', r.status_code == 200, r.text[:150])
    try:
        await save_book(book, token)
        saved = 'saved'
    except HTTPException as e:
        saved = e.status_code
    check('the running step cannot save after Hatao (409)', saved == 409, saved)
    await drain(100000)
    check('while removed the machine makes nothing', await DB.tejas_sets.count_documents({'book_import_id': b['id']}) == 0
          and (await DB.tejas_books.find_one({'_id': b['id']}))['state'] == 'removed')
    r = await own.post(f"{PDFS}/book/{b['id']}/restore", json={'expected_revision': await rev(own)})
    check('Wapas lao: 200, says the machine carries on', r.status_code == 200 and 'aage chal' in J(r).get('message', ''), r.text[:200])
    for _ in range(20):
        await drain(100000)
        ms = await DB.tejas_book_mocks.find({'book_id': b['id']}).to_list(5)
        if ms and all(m.get('set_id') for m in ms):
            break
        await asyncio.sleep(0.5)
    bk = await DB.tejas_books.find_one({'_id': b['id']})
    check('the unfinished PDF carried on from where it was and made its test', bk['state'] in ('published', 'ready') and await DB.tejas_sets.count_documents({'book_import_id': b['id']}) == 1,
          (bk['state'], [(m['state'], m.get('set_id')) for m in ms]))


async def scale_part(own, stu):
    for s in SUBS:   # each subject topped up to exactly 300 listed sawaal; nothing is deleted
        have = await DB.tejas_hc_items.count_documents({'subject': s, 'removed': {'$ne': True}})
        await DB.tejas_hc_items.insert_many([synthetic(s, 'big', n, 20000 + n) for n in range(1, 300 - have + 1)])
    await open_all(own, SUBS)
    t0 = time.monotonic()
    d = J(await own.get(ADMIN))
    took = time.monotonic() - t0
    check(f'300 x 3: owner page shows 300 in each ({took:.1f}s)', all(sum(1 for x in s['items'] if not x['removed']) == 300 for s in d['subjects']) and took < 10)
    totals = [J(await stu.get(f'/api/high-chance/subjects/{s}/questions')).get('total') for s in SUBS]
    check('300 x 3: student sees 300 in each list', totals == [300, 300, 300], totals)
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TEST318-' + uuid.uuid4().hex[:10], 'mode': 'random',
                                                         'counts': {'Physics': 25, 'Chemistry': 25, 'Mathematics': 25}})
    pid = J(r).get('set_id')
    paper = await DB.tejas_choice_papers.find_one({'id': pid}, {'questions': 1}) if pid else None
    check('300 x 3: a 75-question Random mock is made', r.status_code == 200 and paper and len(paper['questions']) == 75, (r.status_code, r.text[:150]))


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await structure.seed()
    own, own_id = await mkstaff('owner', 'hc318')
    owner_email = (await DB.tejas_users.find_one({'id': own_id}))['email']
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    bid, ids = await add_all_part(own, stu, owner_email)
    ORDER_SETS.extend(s['id'] for s in await DB.tejas_sets.find({'book_import_id': bid}, {'id': 1}).to_list(10))
    off = await remove_part(own, stu, bid, ids)
    await restore_part(own, stu, bid, ids, off)
    await upload_part(own, own_id)
    await unfinished_part(own)
    await scale_part(own, stu)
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
            kept.write(f'{H.TEST_DB} hc_remove318 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
