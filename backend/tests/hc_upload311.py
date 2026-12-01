"""TEST-ONLY iteration 311 (Pocket 6): High Chance's own PDF goes through the main upload machine.
Mock-wise and chapter-wise PDFs, read and cut by the same machine; each made test is private to High Chance (qa_only, restricted to the owner,
in no section and no list); High Chance lists only its own uploads (no AITS or other machine test), "List mein jodo" joins once each;
an ordinary upload to a mock type is unchanged (stays Draft). Isolated test DB (kept, never dropped), storage in memory, no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_upload311.py
"""
import asyncio
import hashlib
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, build_pdf, check, client, complete, drain, mkstaff, q3, upload  # noqa: E402
import fitz  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
ADMIN = '/api/admin/high-chance/jee-main'
REAL = '/root/pdfengine/chemistry_chapterwise.pdf'


def J(r):
    try:
        d = r.json()
    except Exception:  # noqa: BLE001
        return {}
    return d if d is not None else {}


def chapter8():
    src = fitz.open(REAL); doc = fitz.open(); doc.insert_pdf(src, from_page=706, to_page=738); doc.insert_pdf(src, from_page=2522, to_page=2526)
    doc.set_toc([[1, '08 Redox Reactions', 1], [2, 'Questions', 1], [2, 'Answer key', 17], [2, 'Solutions', 18],
                 [1, '24 Miscellaneous', 34], [2, 'Questions', 34], [2, 'Answer key', 36], [2, 'Solutions', 37]])
    raw = doc.tobytes(garbage=3, deflate=True); doc.close(); src.close()
    return raw + b'\n%' + uuid.uuid4().hex.encode()


def create(c, raw, **extra):
    return c.post('/api/admin/books', json={'filename': 'TEST_hc.pdf', 'title': 'TEST_hc', 'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(raw),
                                            'rights_confirmed': True, **extra})


async def page(own, subject):
    d = J(await own.get(ADMIN))
    return next(s for s in d['subjects'] if s['name'] == subject), d


async def validation(own):
    raw = build_pdf([{'n': 1, 'qs': q3('V1'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}])
    codes = [(await create(own, raw, section_id='jee-main:mocks', high_chance='Biology')).status_code,
             (await create(own, raw, section_id='jee-main:pyq', high_chance='Physics')).status_code,
             (await create(own, raw, section_id='jee-main:aits', high_chance='Physics')).status_code,
             (await create(own, raw, section_id='jee-main:mocks', high_chance='Physics', replace_all=True)).status_code,
             (await create(own, raw, section_id='jee-main:mocks', high_chance='Physics', year=2024)).status_code,
             (await create(own, raw, section_id='jee-main:mocks', high_chance='Physics', release_at=time.time() + 9999)).status_code]
    check('wrong subject, wrong mock type, replace, year, time: all 422', codes == [422] * 6, codes)
    check('nothing was created by refused uploads', await DB.tejas_books.count_documents({}) == 0, await DB.tejas_books.count_documents({}))


async def mockwise(own, stu, owner_email):
    mocks = [{'n': 1, 'qs': q3('HC1'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}, {'n': 2, 'qs': q3('HC2'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}]
    raw = build_pdf(mocks)
    b = await upload(own, raw, 'TEST_HC Physics mocks', section_id='jee-main:mocks', high_chance='Physics')
    row = await DB.tejas_books.find_one({'_id': b['id']})
    dest = row['payload']['destination']
    check('mock-wise: destination is High Chance Physics (no student section)', dest.get('high_chance') == 'Physics' and dest['section_id'] == 'high-chance:physics:mocks'
          and dest['section_name'] == 'High Chance · Physics' and dest.get('layout') == 'list', dest)
    check('mock-wise: tests are made by themselves (auto) and no high_chance key left in payload', row['payload'].get('auto_publish') is True and 'high_chance' not in row['payload'], row['payload'].get('auto_publish'))
    again = J(await create(own, raw, section_id='jee-main:mocks', high_chance='Physics', title='TEST_HC Physics mocks', filename='TEST_HC Physics mocks.pdf'))
    check('same PDF again to High Chance Physics: same upload carries on', again.get('id') == b['id'], (again.get('id'), b['id']))
    r, view = await complete(own, b['id'])
    for _ in range(20):
        await drain(100000)
        ms = await DB.tejas_book_mocks.find({'book_id': b['id']}).to_list(10)
        if ms and all(m.get('set_id') for m in ms):
            break
        await asyncio.sleep(0.5)
    states = sorted(m['state'] for m in ms)
    check('mock-wise: machine read and cut both mocks, both tests made', states == ['published', 'published'], [(m['label'], m['state'], m['issues'][:2]) for m in ms])
    sets = await DB.tejas_sets.find({'book_import_id': b['id']}).to_list(10)
    private = all(s.get('high_chance_upload') == 'Physics' and s.get('qa_only') is True and s.get('audience') == 'restricted' and s.get('allowed_emails') == [owner_email]
                  and not s.get('catalog_section_id') and s.get('status') == 'published' and not s.get('competition') for s in sets)
    check('mock-wise: each test is private to High Chance (qa_only, owner only, in no section)', len(sets) == 2 and private,
          [{k: s.get(k) for k in ('high_chance_upload', 'qa_only', 'audience', 'allowed_emails', 'catalog_section_id', 'status')} for s in sets])
    s, d = await page(own, 'Physics')
    bk = next((x for x in s['books'] if x['id'] == b['id']), {})
    check('owner page: the PDF shows with its state and 2 tests made', bk.get('made') == 2 and bk.get('held') == 0 and bk.get('state') in ('published', 'ready'), bk)
    ids = sorted(x['id'] for x in s['tests'])
    check('owner page: both tests listed with 3 sawaal each, 0 added', ids == sorted(x['id'] for x in sets) and all(x['count'] == 3 and x['added'] == 0 for x in s['tests']), s['tests'])
    c, _ = await page(own, 'Chemistry')
    check('Chemistry sees no Physics upload or test', c['books'] == [] and c['tests'] == [], (c['books'], c['tests']))
    sid = sets[0]['id']
    for path in (f'/api/my/sets/{sid}',):
        r = await stu.get(path)
        check('student cannot open the private test (404/403)', r.status_code in (403, 404), (r.status_code, r.text[:150]))
    r = await stu.post(f'/api/sets/{sid}/start', json={'preview': False, 'start_key': 'k311-' + uuid.uuid4().hex[:10]})
    check('student cannot start the private test', r.status_code in (403, 404), (r.status_code, r.text[:150]))
    for who, cl in (('student', stu), ('owner', own)):
        lst = J(await cl.get('/api/my/sets'))
        items = lst.get('items', lst) if isinstance(lst, dict) else lst
        check(f'{who} catalog does not list High Chance tests', not any(x.get('id') in ids for x in items or []), [x.get('id') for x in items or []][:10])
    mt = J(await own.get('/api/admin/master/types/jee-main:mocks/mocks'))
    flat = str(mt)
    check('JEE Main Mock Tests section shows neither the High Chance PDF nor its tests', b['id'] not in flat and not any(i in flat for i in ids), flat[:300])
    fx = await own.get('/api/admin/master/fix')
    check('Fix list still opens (200)', fx.status_code == 200, fx.status_code)
    rev = d['revision']
    r = await own.post(f'{ADMIN}/Chemistry/add-test', json={'set_id': sid, 'expected_revision': rev})
    check('a Physics High Chance test cannot join Chemistry (404)', r.status_code == 404, (r.status_code, r.text[:150]))
    r = await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': sid, 'expected_revision': rev})
    n = await DB.tejas_hc_items.count_documents({'subject': 'Physics', 'import_id': sid})
    check('List mein jodo: its 3 Physics sawaal join', r.status_code == 200 and n == 3, (r.status_code, r.text[:200], n))
    r2 = await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': sid, 'expected_revision': J(r)['revision']})
    check('pressing again adds nothing twice', r2.status_code == 200 and J(r2)['message'].startswith('0 sawaal')
          and await DB.tejas_hc_items.count_documents({'subject': 'Physics', 'import_id': sid}) == 3, (r2.status_code, r2.text[:150]))
    return b['id'], raw, J(r2)['revision']


async def others_hidden(own, rev):
    base = {'status': 'published', 'version': 1, 'revision': 1, 'audience': 'all', 'exam': 'JEE Main', 'created_at': time.time(),
            'questions': [{'id': f'TEST_q311_{i}', 'number': i, 'subject': 'Physics', 'section': 'Physics', 'type': 'mcq', 'answer': 'A'} for i in range(1, 4)]}
    await DB.tejas_sets.insert_many([{**base, 'id': 'TEST_aits311', 'title': 'Mock 25', 'book_import_id': 'TEST_bk311a', 'series_import': True, 'series_id': 'jee-main-aits'},
                                     {**base, 'id': 'TEST_mock311', 'title': 'TEST Machine Mock', 'book_import_id': 'TEST_bk311b', 'catalog_section_id': 'jee-main:mocks'}])
    s, _ = await page(own, 'Physics')
    check('AITS and other machine tests are not offered in High Chance', not {'TEST_aits311', 'TEST_mock311'} & {x['id'] for x in s['tests']}, [x['id'] for x in s['tests']])
    codes = [(await own.post(f'{ADMIN}/Physics/add-test', json={'set_id': i, 'expected_revision': rev})).status_code for i in ('TEST_aits311', 'TEST_mock311')]
    check('and cannot be joined (404)', codes == [404, 404], codes)


async def ordinary(own):
    mocks = [{'n': 1, 'qs': q3('OR1'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}]
    b = await upload(own, build_pdf(mocks), 'TEST_ordinary311', section_id='jee-main:mocks')
    row = await DB.tejas_books.find_one({'_id': b['id']})
    check('ordinary upload: unchanged destination and stays Draft (no auto)', row['payload']['destination']['section_id'] == 'jee-main:mocks'
          and not row['payload']['destination'].get('high_chance') and row['payload'].get('auto_publish') is False, row['payload']['destination'])
    await complete(own, b['id']); await drain(100000)
    ms = await DB.tejas_book_mocks.find({'book_id': b['id']}).to_list(5)
    check('ordinary upload: its mock waits as Draft, no test made', ms and all(not m.get('set_id') for m in ms), [(m['state'], m.get('set_id')) for m in ms])


async def same_pdf_elsewhere(own, raw, bid):
    b = await upload(own, raw, 'TEST_HC same pdf normal', section_id='jee-main:mocks')
    c = J(await create(own, raw, section_id='jee-main:mocks', high_chance='Chemistry'))
    check('same PDF to a normal mock type or another subject is its own upload', b['id'] != bid and c.get('id') not in (bid, b['id'], None), (bid, b['id'], c.get('id')))


async def chapterwise(own):
    if not os.path.exists(REAL):
        check('chapter-wise: real chapter PDF present', False, REAL)
        return
    b = await upload(own, chapter8(), 'TEST_HC Chemistry chapter 8', section_id='jee-main:chapters', high_chance='Chemistry')
    row = await DB.tejas_books.find_one({'_id': b['id']})
    p = row['payload']
    check('chapter-wise: High Chance Chemistry, chapters, subject fixed', p['destination'].get('high_chance') == 'Chemistry' and p['destination']['section_id'] == 'high-chance:chemistry:chapters'
          and p.get('chapters') is True and p.get('subject') == 'Chemistry', (p['destination'].get('section_id'), p.get('chapters'), p.get('subject')))
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(40):
        await drain(100000)
        bk = await DB.tejas_books.find_one({'_id': b['id']}, {'state': 1})
        if bk['state'] not in ('received', 'reading', 'matching'):
            break
        await asyncio.sleep(1)
    ms = await DB.tejas_book_mocks.find({'book_id': b['id']}).sort('order', 1).to_list(20)
    print('CHAPTER STATES', bk['state'], [((m.get('chapter') or {}).get('title'), m['state'], len(m['questions']), m['issues'][:1]) for m in ms], flush=True)
    check('chapter-wise: the machine read the PDF into chapter tests', len(ms) >= 1 and all(m['questions'] for m in ms), [(m['label'], len(m['questions'])) for m in ms])
    sets = await DB.tejas_sets.find({'book_import_id': b['id']}).to_list(20)
    ok = all(s.get('high_chance_upload') == 'Chemistry' and s.get('qa_only') and s.get('audience') == 'restricted' and s.get('test_kind') == 'chapter'
             and not s.get('catalog_section_id') and all(q['subject'] == 'Chemistry' for q in s['questions']) for s in sets)
    made = sum(m['state'] == 'published' for m in ms)
    check('chapter-wise: every made test is private, chapter kind, all Chemistry', ok and len(sets) == made, (made, len(sets)))
    s, _ = await page(own, 'Chemistry')
    bk = next((x for x in s['books'] if x['id'] == b['id']), {})
    check('chapter-wise: owner page shows the PDF (chapters) with made and to-fix counts', bk.get('chapters') is True and bk.get('made') == made
          and bk.get('held') == sum(m['state'] == 'held' for m in ms) and len(bk.get('fix', [])) == bk.get('held'), bk)
    check('chapter-wise: its made tests list under Chemistry', sorted(x['id'] for x in s['tests']) == sorted(x['id'] for x in sets), (s['tests'], [x['id'] for x in sets]))


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await structure.seed()
    own, own_id = await mkstaff('owner', 'hc311')
    owner_email = (await DB.tejas_users.find_one({'id': own_id}))['email']
    stu = client(); r = await stu.post('/api/auth/phone/signup', json={'phone': '97' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    await validation(own)
    bid, raw, rev = await mockwise(own, stu, owner_email)
    await others_hidden(own, rev)
    await ordinary(own)
    await same_pdf_elsewhere(own, raw, bid)
    await chapterwise(own)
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
            kept.write(f'{H.TEST_DB} hc_upload311 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
