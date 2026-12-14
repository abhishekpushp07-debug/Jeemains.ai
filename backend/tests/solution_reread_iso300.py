"""TEST-ONLY iteration 300: 'Solution N' headed solution pages (revised AITS Mock 1 Q55 on page 135) and the owner's "Dobara padho".
A book read by the earlier reader (Solution 2 taken as Q1 continued) is read again with today's reader: Q2 gets its own solution,
owner repairs and published mocks' pages are kept. Isolated DB, storage + AI mocked (harness), real sealed PDF worker, real JWT.
Run: cd /app/backend && python tests/solution_reread_iso300.py
"""
import asyncio, json
import book_publishing_iso170 as T  # noqa: F401  (harness first: isolated DB, mocked storage/AI)
from book_publishing_iso170 import H, check, mkstaff, upload, complete, drain, RESULTS, OUT
from book_publishing_ext170 import pdf, view, page, repair, WS_INSTR
from tejas import book_reader as R
from tejas import structure

ORIGINAL_HEAD = R.solution_head
M = '/api/admin/master'


def J(r):
    d = r.json()
    return d if isinstance(d, dict) else {}


def book(tag):
    instr = [x.format(n=3) for x in WS_INSTR]
    return pdf([['Contents', 'Synthetic revised book.'], ['Mock Test 1'] + instr,
                ['Physics', f'Q1. {tag} question 1: choose the right value.', '(A) one', '(B) two', '(C) three', '(D) four',
                 f'Q2. {tag} question 2: choose the right value.', '(A) one', '(B) two', '(C) three', '(D) four',
                 f'Q3. {tag} question 3: choose the right value.', '(A) one', '(B) two', '(C) three', '(D) four'],
                ['Answer Key', 'Q1. (B)', 'Q2. (B)', 'Q3. (C)'],
                ['Detailed Solutions', 'Question 1', f'{tag}: using the given data the value is two.', '1. Write the data', '2. Solve it', 'Answer: (B)'],
                ['Solution 2', f'{tag}: by definition the value is two.', '1. Recall the unit', '2. Match it', 'Answer: (B)'],
                ['Question 3', f'{tag}: the speed of light is of order three units.', 'Answer: (C)']])


async def problems(c, bid, mid):
    return (await c.get(f'/api/admin/books/{bid}/mocks/{mid}/problems', params={'all': 'true'})).json()


def sol_pages(p):
    return {q['number']: [n for n in q['solution_pages'] if n != 4] for q in p['questions']}  # page 4 is the answer key page


async def control(c, bid, action, by=None):
    v = await view(by or c, bid)
    return await c.post(f'/api/admin/books/{bid}/control', json={'revision': v['revision'], 'action': action})


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await H.tdbmod.indexes(); await structure.seed()
    own, own_id = await mkstaff('owner', 'owner300')
    rev, _ = await mkstaff('reviewer', 'rev300')
    slug = J(await own.post('/api/admin/catalog/exams', json={'name': 'SOLX', 'short': 'SX', 'subjects': ['Physics', 'Chemistry'], 'color': 'rose'})).get('slug')
    sec = J(await own.post(f'/api/admin/catalog/exams/{slug}/sections', json={'name': 'Mock Tests', 'description': '', 'layout': 'list', 'kind': 'mocks'})).get('id')
    check('isolated exam + mock section made', bool(slug and sec), (slug, sec))
    # 1. Today's reader on a fresh upload
    b = await upload(own, book('NEW'), 'TEST_QA300 Fresh', section_id=sec); _, v = await complete(own, b['id'])
    m = next(m for m in v['mocks'] if m['label'] == 'Mock 1')
    p = await problems(own, b['id'], m['id'])
    check('fresh upload: Q1 solution on page 5, Q2 on page 6, Q3 on page 7', sol_pages(p) == {1: [5], 2: [6], 3: [7]}, sol_pages(p))
    check('fresh upload: no "original solution expected" issue', not any('original solution expected' in x for q in p['questions'] for x in q['issues']), [q['issues'] for q in p['questions']])
    # 2. The same kind of book read by the earlier reader (no 'Solution N' heading)
    R.solution_head = lambda line: None
    try:
        b = await upload(own, book('OLD'), 'TEST_QA300 Earlier', section_id=sec); _, v = await complete(own, b['id'])
    finally:
        R.solution_head = ORIGINAL_HEAD
    bid = b['id']; m = next(m for m in v['mocks'] if m['label'] == 'Mock 1')
    p = await problems(own, bid, m['id'])
    check('earlier reader reproduces the bug: Q2 has no solution, page 6 sits under Q1', sol_pages(p).get(2) == [] and 6 in sol_pages(p).get(1, []), sol_pages(p))
    check('earlier reader: mock held', m['state'] == 'held', (m['state'], m['issues'][:3]))
    # An owner repair on the key page must survive the re-read.
    key = await page(own, bid, 4)
    r = await repair(own, bid, 4, key['regions'], note='QA300 owner checked this key page')
    check('owner repair saved on page 4', r.status_code == 200, r.text[:200])
    kept = await H.TDB.tejas_book_pages.find_one({'book_id': bid, 'number': 4})
    before5 = await H.TDB.tejas_book_pages.find_one({'book_id': bid, 'number': 5})
    # Who may press it
    r = await control(rev, bid, 'reread', by=own); check('reviewer cannot press Dobara padho', r.status_code in (403, 404), r.status_code)
    r = await control(own, bid, 'reread'); check('owner Dobara padho accepted', r.status_code == 200, r.text[:300])
    await drain()
    v = await view(own, bid); m = next(m for m in v['mocks'] if m['label'] == 'Mock 1')
    p = await problems(own, bid, m['id'])
    check('after Dobara padho: Q1 page 5, Q2 page 6, Q3 page 7', sol_pages(p) == {1: [5], 2: [6], 3: [7]}, sol_pages(p))
    check('after Dobara padho: Q2 solution issue gone', not any('original solution expected' in x for q in p['questions'] for x in q['issues']), [q['issues'] for q in p['questions']])
    check('after Dobara padho: mock no longer held', m['state'] != 'held', (m['state'], m['issues'][:3]))
    after4 = await H.TDB.tejas_book_pages.find_one({'book_id': bid, 'number': 4})
    check('owner-repaired page kept exactly (revision + provenance)', after4['revision'] == kept['revision'] and after4['provenance'] == kept['provenance'], (after4.get('provenance'), kept.get('provenance')))
    after5 = await H.TDB.tejas_book_pages.find_one({'book_id': bid, 'number': 5})
    check('machine page 5 was read again', after5 and [x['number'] for x in after5['regions'] if x['role'] == 'solution'] == [1] and after5['_id'] == before5['_id'], [(x['role'], x['number']) for x in (after5 or {}).get('regions', [])])
    row = await H.TDB.tejas_books.find_one({'_id': bid})
    check('book finished reading, rereading flag cleared', row['payload'].get('read_pages') == row['payload'].get('pages') and not row['payload'].get('rereading'), {k: row['payload'].get(k) for k in ('read_pages', 'pages', 'rereading')})
    check('audit row written for the re-read', bool(await H.TDB.tejas_audits.find_one({'action': 'Book reread', 'resource': bid})), 'no audit row')
    # 3. A published mock's pages are never re-read
    if m['state'] == 'ready':
        r = await own.post(M + '/status', json={'items': [{'kind': 'book_mock', 'id': m['id']}], 'to': 'live'}); await drain()
        v = await view(own, bid); m = next(m for m in v['mocks'] if m['label'] == 'Mock 1')
        check('fixed mock goes Live', m['state'] == 'published', (r.status_code, r.text[:200], m['state']))
    if m['state'] == 'published':
        s = await H.TDB.tejas_sets.find_one({'id': m['set_id']}, {'_id': 0, 'questions.id': 1, 'questions.s_refs': 1, 'revision': 1})
        pages_before = {x['number']: x['revision'] for x in await H.TDB.tejas_book_pages.find({'book_id': bid}, {'number': 1, 'revision': 1}).to_list(None)}
        r = await control(own, bid, 'reread'); check('second Dobara padho accepted', r.status_code == 200, r.text[:300])
        await drain()
        pages_after = {x['number']: x['revision'] for x in await H.TDB.tejas_book_pages.find({'book_id': bid}, {'number': 1, 'revision': 1}).to_list(None)}
        s2 = await H.TDB.tejas_sets.find_one({'id': m['set_id']}, {'_id': 0, 'questions.id': 1, 'questions.s_refs': 1, 'revision': 1})
        live_pages = sorted({n for numbers in (await H.TDB.tejas_book_mocks.find_one({'_id': m['id']}))['pages'].values() for n in numbers})
        check('published mock pages untouched by Dobara padho', all(pages_after.get(n) == pages_before.get(n) for n in live_pages), (live_pages, pages_before, pages_after))
        check('published paper untouched by Dobara padho', s == s2)
    else:
        check('mock published after the fix (precondition for the Live check)', False, m['state'])


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
        json.dump(RESULTS, open(OUT / 'results300.json', 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(run())
