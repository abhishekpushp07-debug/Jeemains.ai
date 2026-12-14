"""TEST-ONLY iteration 318 (T1 independent review): extra checks around High Chance PDF Hatao / Wapas lao that hc_remove318 does not cover.
Owner-only + validation, a test withdrawn BEFORE Hatao stays withdrawn after Wapas lao, two Hatao at the same moment make one removal,
an item removed with its PDF ignores a hand "remove", Wapas lao exactly at the 2000 cap succeeds, a paused PDF comes back paused (machine idle),
an ordinary (non-HC) PDF's old "Remove access" still works, stale revision on upload Hatao/Wapas lao.
Isolated test DB (kept, never dropped), storage in memory, no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_remove318_t1.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from book_publishing_iso170 import build_pdf, complete, drain, q3, upload  # noqa: E402
from hc_remove318 import rev, synthetic, written  # noqa: E402
from tejas import jobs as JOBS  # noqa: E402
from tejas import structure  # noqa: E402

PDFS = ADMIN + '/pdfs'


async def make_book(own):
    raw = build_pdf([{'n': 1, 'qs': q3('T1A'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}, {'n': 2, 'qs': q3('T1B'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}])
    b = await upload(own, raw, 'TEST_HC T1 318 mocks', section_id='jee-main:mocks', high_chance='Physics')
    await complete(own, b['id'])
    ms = []
    for _ in range(30):
        await drain(100000)
        ms = await DB.tejas_book_mocks.find({'book_id': b['id']}).to_list(10)
        if ms and all(m.get('set_id') for m in ms):
            break
        await asyncio.sleep(0.5)
    sets = sorted(ms, key=lambda m: m.get('order', 0))
    check('T1 setup: HC PDF made 2 tests', len(sets) == 2 and all(m.get('set_id') for m in sets), [(m.get('state'), m.get('set_id')) for m in ms])
    return b['id'], [m['set_id'] for m in sets]


async def auth_validation(own, stu, bid):
    r = await stu.get(f'{PDFS}/book/{bid}/remove')
    check('student cannot read the count (401/403)', r.status_code in (401, 403), r.status_code)
    r = await stu.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': await rev(own)})
    check('student cannot Hatao (401/403) and the PDF stays', r.status_code in (401, 403) and not (await DB.tejas_books.find_one({'_id': bid}))['removed'], r.status_code)
    r = await stu.post(f'{PDFS}/book/{bid}/add-all', json={'expected_revision': await rev(own)})
    check('student cannot add-all (401/403)', r.status_code in (401, 403), r.status_code)
    r = await own.get(f'/api/admin/high-chance/neet/pdfs/book/{bid}/remove')
    check('wrong exam: 404', r.status_code == 404, r.status_code)
    r = await own.get(f'{PDFS}/folder/{bid}/remove')
    check('unknown kind: 422', r.status_code == 422, r.status_code)
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': -1})
    check('negative revision: 422', r.status_code == 422, r.status_code)
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={})
    check('missing revision: 422', r.status_code == 422, r.status_code)
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': await rev(own), 'force': True})
    check('extra body field refused (422) and nothing removed', r.status_code == 422 and not (await DB.tejas_books.find_one({'_id': bid}))['removed'], r.status_code)
    r = await own.get(f'{PDFS}/book/TEST_nope_318/remove')
    check('unknown PDF: 404', r.status_code == 404, r.status_code)
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    check('Wapas lao on a PDF that was never removed: 404', r.status_code == 404, r.status_code)


async def prewithdrawn(own, bid, sids):
    # the owner had already withdrawn mock 2 (fixture: isolated DB); Hatao counts only mock 1; Wapas lao must not bring mock 2 back to life
    await DB.tejas_sets.update_one({'id': sids[1]}, {'$set': {'status': 'withdrawn', 'live_enabled': False}})
    f = J(await own.get(f'{PDFS}/book/{bid}/remove'))
    check('count: 1 test (the already-withdrawn one not counted), 6 sawaal', (f.get('tests'), f.get('questions')) == (1, 6), f)
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': await rev(own)})
    check('Hatao: 200', r.status_code == 200, r.text[:150])
    return r


async def hand_remove_noop(own, ids):
    r = await own.post(f'{ADMIN}/items/{ids[0]}/remove', json={'removed': True, 'expected_revision': await rev(own)})
    it = await DB.tejas_hc_items.find_one({'_id': ids[0]})
    check('a hand "remove" on an item already removed with its PDF keeps its PDF mark', r.status_code == 200 and it['removed'] and it.get('removed_with'), (r.status_code, it.get('removed_with')))


async def restore_at_cap(own, bid, sids, ids):
    have = await DB.tejas_hc_items.count_documents({'subject': 'Physics', 'removed': {'$ne': True}})
    back = await DB.tejas_hc_items.count_documents({'_id': {'$in': ids}, 'removed': True})
    fill = [synthetic('Physics', 't1cap', n, 30000 + n) for n in range(1, 2000 - have - back + 1)]
    if fill:
        await DB.tejas_hc_items.insert_many(fill)
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    now_have = await DB.tejas_hc_items.count_documents({'subject': 'Physics', 'removed': {'$ne': True}})
    check(f'Wapas lao landing exactly on 2000 is allowed (200, list {now_have})', r.status_code == 200 and now_have == 2000, (r.status_code, r.text[:160]))
    if fill:
        await DB.tejas_hc_items.delete_many({'_id': {'$in': [x['_id'] for x in fill]}})
    st = {s['id']: s for s in await DB.tejas_sets.find({'book_import_id': bid}).to_list(10)}
    check('Wapas lao: mock 1 back to published+live', st[sids[0]]['status'] == 'published' and st[sids[0]]['live_enabled'], st[sids[0]]['status'])
    check('Wapas lao: mock 2 (withdrawn before Hatao) stays withdrawn', st[sids[1]]['status'] == 'withdrawn' and not st[sids[1]]['live_enabled'], st[sids[1]]['status'])
    await DB.tejas_sets.update_one({'id': sids[1]}, {'$set': {'status': 'published', 'live_enabled': True}})   # fixture undone


async def double_press(own, bid):
    rv = await rev(own)
    a, b = await asyncio.gather(own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': rv}),
                                own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': rv}))
    codes = sorted([a.status_code, b.status_code])
    n = await DB.tejas_hc_pdf_removals.count_documents({'key': 'book:' + bid, 'state': 'removed'})
    check('two Hatao at the same moment: one 200, the other 409/404, exactly one open removal', codes[0] == 200 and codes[1] in (404, 409) and n == 1, (codes, n))
    r = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    check('and Wapas lao after it works (200)', r.status_code == 200, r.text[:150])


async def paused_book(own, bid, ids):
    bk = await DB.tejas_books.find_one({'_id': bid})
    r = await own.post(f'/api/admin/books/{bid}/control', json={'revision': bk['revision'], 'action': 'pause'})
    check('setup: the PDF paused by the owner', r.status_code == 200, (r.status_code, r.text[:150]))
    r = await own.post(f'{PDFS}/book/{bid}/remove', json={'expected_revision': await rev(own)})
    r2 = await own.post(f'{PDFS}/book/{bid}/restore', json={'expected_revision': await rev(own)})
    bk = await DB.tejas_books.find_one({'_id': bid})
    check('paused PDF: Hatao + Wapas lao bring it back paused, state "paused", no "carries on" note',
          r.status_code == 200 and r2.status_code == 200 and bk['paused'] and bk['state'] == 'paused' and 'aage chal' not in J(r2).get('message', ''), (bk['paused'], bk['state']))
    q = await DB.tejas_jobs.count_documents({'kind': 'book_step', 'status': 'queued', 'set_id': bid})
    check('paused PDF: no machine step queued by Wapas lao', q == 0, q)
    check('its 6 sawaal back on the list', await DB.tejas_hc_items.count_documents({'_id': {'$in': ids}, 'removed': False}) == 6)


async def ordinary_remove(own):
    raw = build_pdf([{'n': 1, 'qs': q3('T1ORD'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')]}])
    b = await upload(own, raw, 'TEST_ordinary T1 318', section_id='jee-main:mocks')
    real = JOBS.run_job

    async def later(_id):
        return None
    JOBS.run_job = later
    try:
        await own.post(f"/api/admin/books/{b['id']}/complete")
    finally:
        JOBS.run_job = real
    bk = await DB.tejas_books.find_one({'_id': b['id']})
    r = await own.post(f"/api/admin/books/{b['id']}/control", json={'revision': bk['revision'], 'action': 'remove'})
    bk = await DB.tejas_books.find_one({'_id': b['id']})
    check('ordinary non-HC PDF: old "Remove access" still works (200, removed)', r.status_code == 200 and bk['removed'], (r.status_code, r.text[:150]))
    r = await own.get(f"{PDFS}/book/{b['id']}/remove")
    check('ordinary non-HC PDF is not a High Chance PDF (404 on HC count)', r.status_code == 404, r.status_code)


async def upload_stale(own, own_id):
    await DB.tejas_imports.insert_one({'id': 'TEST_imp318t1', 'title': 'TEST_HC T1 old upload', 'format': 'xlsx', 'status': 'ready', 'high_chance': 'Physics',
                                       'questions': [written('Physics', 't1old', n) for n in (1, 2)], 'issues': [], 'created_at': time.time(), 'owner_id': own_id})
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': 'TEST_imp318t1', 'expected_revision': await rev(own)})
    check('old upload joins (setup)', r.status_code == 200, r.text[:150])
    r = await own.post(f'{PDFS}/upload/TEST_imp318t1/remove', json={'expected_revision': 0})
    check('old upload Hatao with an old page: 409, nothing marked', r.status_code == 409 and not (await DB.tejas_imports.find_one({'id': 'TEST_imp318t1'})).get('hc_removed'), r.status_code)
    r = await own.post(f'{PDFS}/upload/TEST_imp318t1/remove', json={'expected_revision': await rev(own)})
    r2 = await own.post(f'{PDFS}/upload/TEST_imp318t1/restore', json={'expected_revision': 0})
    check('old upload Wapas lao with an old page: 409, still removed', r.status_code == 200 and r2.status_code == 409
          and (await DB.tejas_imports.find_one({'id': 'TEST_imp318t1'})).get('hc_removed'), (r.status_code, r2.status_code))
    r = await own.post(f'{PDFS}/upload/TEST_imp318t1/add-all', json={'expected_revision': await rev(own)})
    check('add-all is only for PDFs (upload kind: 404/405)', r.status_code in (404, 405), r.status_code)
    r = await own.post(f'{PDFS}/upload/TEST_imp318t1/restore', json={'expected_revision': await rev(own)})
    check('old upload Wapas lao: 200', r.status_code == 200, r.text[:150])


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await structure.seed()
    own, own_id = await mkstaff('owner', 'hc318t1')
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '94' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])
    bid, sids = await make_book(own)
    r = await own.post(f'{PDFS}/book/{bid}/add-all', json={'expected_revision': await rev(own)})
    check('add-all: 6 sawaal join', r.status_code == 200 and J(r).get('added') == 6, r.text[:150])
    ids = [x['_id'] for x in await DB.tejas_hc_items.find({'import_id': {'$in': sids}}).sort('position', 1).to_list(10)]
    await auth_validation(own, stu, bid)
    await prewithdrawn(own, bid, sids)
    await hand_remove_noop(own, ids)
    await restore_at_cap(own, bid, sids, ids)
    await double_press(own, bid)
    await paused_book(own, bid, ids)
    await ordinary_remove(own)
    await upload_stale(own, own_id)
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
            kept.write(f'{H.TEST_DB} hc_remove318_t1 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
