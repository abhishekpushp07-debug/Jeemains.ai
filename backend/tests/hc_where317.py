"""TEST-ONLY iteration 317 (High Chance 900, Phase 1, pocket 1: look only; nothing in the app changes).
Where a High Chance PDF, its tests, its listed questions and an older "Purane uploads" record show today, and what the owner can do
to them from each place, including today's "Remove access" on the PDF's own page. Each line prints SEEN or NOT SEEN; the findings
go to /app/memory/hc900/p1_where_hc.json. Isolated test DB (kept, never dropped), storage in memory, no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_where317.py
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
from tejas import question_records as QR  # noqa: E402
from tejas import structure  # noqa: E402

OUT = Path('/app/memory/hc900/p1_where_hc_now.json')   # p1_where_hc.json keeps the findings from before Phase 1
SEEN = []


def saw(place, what, seen, note=''):
    SEEN.append({'place': place, 'what': what, 'seen': bool(seen), 'note': str(note)[:200]})
    print(('SEEN     ' if seen else 'NOT SEEN ') + f'| {place} | {what} | {str(note)[:120]}', flush=True)


def has(obj, *ids):
    flat = json.dumps(obj, default=str)
    return any(i in flat for i in ids)


async def owner_places(own, keys, label):
    for sid in ('jee-main:mocks', 'jee-main:chapters', 'jee-main:pyq'):
        r = await own.get(f'/api/admin/master/types/{sid}/mocks')
        saw(f'Master type {sid} (its uploads and mocks)', f'{label} PDF or its tests', has(J(r), *keys), r.status_code)
    fx = J(await own.get('/api/admin/master/fix'))
    saw('Fix list · Fix karna hai', f'{label} PDF mocks', has(fx.get('items', []), *keys), f"{len(fx.get('items', []))} rows")
    saw('Fix list · Live ke liye taiyaar', f'{label} PDF mocks', has(fx.get('ready', []), *keys), f"{len(fx.get('ready', []))} rows")
    sm = await own.get('/api/admin/master/summary')
    saw('Master summary', f'{label} PDF', has(J(sm), *keys), sm.status_code)
    lib = J(await own.get('/api/admin/library'))
    saw('Library', f'{label} PDF or its tests', has(lib, *keys), f"{lib.get('total')} tests, {len(lib.get('uploads') or [])} uploads")
    st = await own.get('/api/admin/machine/status')
    saw('Machine status', f'{label} PDF', has(J(st), *keys), st.status_code)
    saw('/api/admin/books (owner book list; the website does not read it)', f'{label} PDF', has(J(await own.get('/api/admin/books')), *keys))
    saw('/api/admin/overview (not read by the website)', f'{label} PDF', has(J(await own.get('/api/admin/overview')), *keys))


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await structure.seed()
    own, own_id = await mkstaff('owner', 'hc317')
    owner_email = (await DB.tejas_users.find_one({'id': own_id}))['email']
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '96' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    check('student signup (isolated)', r.status_code == 200, r.text[:150])

    bid, _raw, _rev = await U.mockwise(own, stu, owner_email)   # mock-wise Physics PDF: 2 private tests, 3 sawaal joined to the list
    sets = [s['id'] for s in await DB.tejas_sets.find({'book_import_id': bid}, {'id': 1}).to_list(10)]
    item_ids = [d['id'] async for d in DB.tejas_hc_items.find({'import_id': {'$in': sets}}, {'id': 1})]
    check('setup: 2 tests and 3 listed sawaal', len(sets) == 2 and len(item_ids) == 3, (sets, item_ids))
    await U.chapterwise(own)   # chapter-wise Chemistry PDF from the real chapter book
    cb = await DB.tejas_books.find_one({'payload.destination.section_id': 'high-chance:chemistry:chapters'}, {'_id': 1})
    cid = (cb or {}).get('_id', 'none')
    csets = [s['id'] for s in await DB.tejas_sets.find({'book_import_id': cid}, {'id': 1}).to_list(50)]
    await DB.tejas_imports.insert_one({'id': 'TEST_imp317', 'title': 'TEST_HC old upload', 'format': 'xlsx', 'status': 'ready', 'high_chance': 'Physics', 'questions': [],
                                       'issues': [], 'created_at': time.time(), 'owner_id': own_id})   # an older "Purane uploads" record, shaped as imports.py saves it

    s, _ = await U.page(own, 'Physics')
    saw('High Chance page (Physics)', 'mock-wise PDF, its 2 tests, old upload, 3 sawaal',
        any(b['id'] == bid for b in s['books']) and set(sets) <= {t['id'] for t in s['tests']} and any(x['id'] == 'TEST_imp317' for x in s['uploads'])
        and sum(1 for it in s['items'] if it['id'] in item_ids) == 3)
    await owner_places(own, (bid, *sets), 'mock-wise HC')
    await owner_places(own, (cid, *csets), 'chapter-wise HC')

    bv = await own.get(f'/api/admin/books/{bid}')
    saw('PDF ke pages (/super-admin/upload?book=)', 'opens for the HC PDF, with Pause / Retry / Dobara padho / Remove access', bv.status_code == 200, bv.status_code)
    df = J(await own.get(f'/api/admin/master/uploads/book/{bid}/delete'))
    saw('Delete for good (type DELETE)', 'allowed for an HC PDF whose tests were made', df.get('allowed'), df.get('reason', ''))
    src = await QR.sources('jee-main')
    saw('Question records (JEE Main sources)', 'mock-wise HC PDF', bid in src, src.get(bid))
    saw('Question records (JEE Main sources)', 'chapter-wise HC PDF', cid in src, src.get(cid))

    lst = J(await own.get('/api/studio/imports'))
    saw('Studio imports list', 'old HC upload', has(lst, 'TEST_imp317'))
    one = await own.get('/api/studio/imports/TEST_imp317')
    saw('/studio/imports/:id (opened from HC "Dekho")', 'opens for the old HC upload', one.status_code == 200, one.status_code)

    d = J(await own.get(ADMIN))
    r = await own.put(f'{ADMIN}/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': d['revision']})
    check('owner opens Physics (isolated)', r.status_code == 200, r.text[:150])
    sq = J(await stu.get('/api/high-chance/subjects/Physics/questions'))
    saw('Student High Chance list (Physics)', 'the 3 joined sawaal', sum(1 for i in sq.get('items', []) if i['id'] in item_ids) == 3, sq.get('total'))
    saw('Student catalog /api/my/sets', 'HC tests', has(J(await stu.get('/api/my/sets')), *sets, *csets))

    r = await own.post(f'/api/admin/books/{bid}/control', json={'revision': J(bv)['revision'], 'action': 'remove', 'reason': 'TEST pocket 1'})
    check('Phase 1: old Remove access on an HC PDF is refused (409), pointing to High Chance "Hatao"', r.status_code == 409 and 'Hatao' in r.text, r.text[:200])
    r = await own.post(f'{ADMIN}/pdfs/book/{bid}/remove', json={'expected_revision': J(await own.get(ADMIN))['revision']})
    check('Phase 1: High Chance "Hatao" on the PDF is accepted (isolated)', r.status_code == 200, r.text[:200])
    s2, _ = await U.page(own, 'Physics')
    saw('After Hatao · High Chance page', 'the PDF or its tests', any(b['id'] == bid for b in s2['books']) or bool(set(sets) & {t['id'] for t in s2['tests']}))
    saw('After Hatao · High Chance page', 'its 3 sawaal still on the list', sum(1 for it in s2['items'] if it['id'] in item_ids and not it['removed']) == 3)
    sq2 = J(await stu.get('/api/high-chance/subjects/Physics/questions'))
    saw('After Hatao · student list', 'its 3 sawaal still listed', sum(1 for i in sq2.get('items', []) if i['id'] in item_ids) == 3, sq2.get('total'))
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TEST317-' + uuid.uuid4().hex[:10], 'mode': 'pick',
                                                         'subject': 'Physics', 'question_ids': item_ids[:1]})
    saw('After Hatao · student', 'can still make a mock with its sawaal', r.status_code == 200, (r.status_code, r.text[:120]))
    t = J(await own.get('/api/admin/master/types/jee-main:mocks/mocks'))
    saw('After Hatao · Master type jee-main:mocks', 'the HC PDF', has(t, bid))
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
            kept.write(f'{H.TEST_DB} hc_where317 {int(time.time())}\n')
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps({'db': H.TEST_DB, 'at': int(time.time()), 'seen': SEEN}, indent=1))
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)} · places {len(SEEN)}')


if __name__ == '__main__':
    asyncio.run(run())
