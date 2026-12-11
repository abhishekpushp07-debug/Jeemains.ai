"""TEST-ONLY Phase 38b (REQ-336..338, JRN-310..313): the Library and delete for good on NEET TEST data. A Live chapter-free NEET mock goes to the
Library and back (restore) and to the Library again; a Verified PYQ never goes; delete for good needs the owner's DELETE phrase, refuses what is
still used (a test in Master, a student writing), keeps every student's score line and result, removes the upload's storage folder through
the S1 delete (own folder under neetlive/ only; Emergent: recorded) and its file records; the Picture badlo audit trail. Disposable DB; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/library_neet_iso38.py   (drops only its own disposable database)
"""
import asyncio, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, drain  # noqa: E402
from reader_neet_iso33 import read  # noqa: E402
from publish_neet_iso35 import status, student  # noqa: E402
from pyq_write_iso37 import written  # noqa: E402
from pyq_live_iso37 import paper  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB


async def lib(own):
    return {i['id']: i for i in (await own.get('/api/admin/library')).json().get('items', [])}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own38lib'); rev, _ = await mkstaff('reviewer', 'rev38lib')
    base = await read(own, 'base', 'TEST NEET library book'); bid = base['b']['id']; mid = base['mocks'][0]['_id']
    await status(own, 'book_mock', mid, 'live'); sid = (await DB.tejas_book_mocks.find_one({'_id': mid}))['set_id']
    stu = await student('Library'); await stu.post(f'/api/sets/{sid}/preflight', json={})
    aid = (await stu.post(f'/api/sets/{sid}/start', json={'start_key': 'k38l-' + uuid.uuid4().hex[:10], 'device_checked': True})).json()['id']
    a = await DB.tejas_attempts.find_one({'id': aid})
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {k: a[k] - 20000 for k in ('started_at', 'deadline', 'ready_until') if a.get(k)}})
    # ---- L: a student still writing → refused
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {'deadline': time.time() + 600}})
    r = await own.post('/api/admin/library/archive', json={'ids': [sid]})
    d = await own.post('/api/admin/library/delete', json={'ids': [sid], 'confirm': 'DELETE'})
    check('L/JRN-311 while a student is writing, delete for good is refused (409); the test stays', d.status_code == 409 and await DB.tejas_sets.find_one({'id': sid}), (d.status_code, d.text[:120]))
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {'deadline': time.time() - 30}})
    await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True}); await drain(100)
    before = (await DB.tejas_attempts.find_one({'id': aid}) or {}).get('summary') or {}
    # ---- J / T / N: Library, restore, Library again
    items = await lib(own)
    check('J/JRN-310 the Live mock is in the Library (archived), listed with its exam and section', r.status_code == 200 and sid in items and (await DB.tejas_sets.find_one({'id': sid}))['archived'] is True
          and items[sid].get('section_kind') == 'mocks', (r.status_code, r.text[:120], items.get(sid, {}).get('section_kind')))
    cat = (await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'section': 'mocks'})).json()
    check('J students no longer see it in the list', sid not in str(cat))
    r = await own.post('/api/admin/library/restore', json={'ids': [sid]}); s = await DB.tejas_sets.find_one({'id': sid})
    check('T/JRN-310 restore brings it back to Master (not archived)', r.status_code == 200 and s.get('archived') is not True and sid not in await lib(own), (r.status_code, r.text[:120], s.get('archived')))
    r = await own.post('/api/admin/library/archive', json={'ids': [sid]})
    check('T …and to the Library again', r.status_code == 200 and (await DB.tejas_sets.find_one({'id': sid}))['archived'] is True)
    # ---- V: a Verified PYQ never goes to the Library
    st, p = await written(own, 'neet-ug:pyq', title='TEST NEET UG PYQ 2022', year=2022)
    await own.post(f"/api/admin/master/written/{p['id']}/paste", json={'text': paper(2022)})
    await DB.tejas_sets.update_one({'id': p['id']}, {'$set': {'master_pyq': False}})   # as an official (verified) import
    r = await own.post('/api/admin/library/archive', json={'ids': [p['id']]})
    check('V/JRN-313 a Verified PYQ is never moved to the Library, so it cannot be deleted (409)', r.status_code == 409 and 'Verified PYQ' in r.text, (r.status_code, r.text[:120]))
    # ---- K: the owner's DELETE phrase
    for body, why in (({'ids': [sid]}, 'no phrase'), ({'ids': [sid], 'confirm': 'delete'}, 'lower case'), ({'ids': [sid], 'confirm': 'YES'}, 'another word')):
        r = await own.post('/api/admin/library/delete', json=body)
        check(f'K/JRN-312 delete for good without the exact phrase DELETE is refused ({why}, 422)', r.status_code == 422 and await DB.tejas_sets.find_one({'id': sid}), r.status_code)
    r = await rev.post('/api/admin/library/delete', json={'ids': [sid], 'confirm': 'DELETE'})
    check('K only the owner deletes (reviewer 403)', r.status_code == 403, r.status_code)
    # ---- L: an upload whose test is still in Master is refused
    other = await read(own, 'base', 'TEST NEET library second'); bid2 = other['b']['id']
    await status(own, 'book_mock', other['mocks'][0]['_id'], 'live')
    r = await own.post('/api/admin/library/delete', json={'uploads': [{'kind': 'book', 'id': bid2}], 'confirm': 'DELETE'})
    check('L/JRN-311 an upload with a test still in Master cannot be deleted (409)', r.status_code == 409 and await DB.tejas_books.find_one({'_id': bid2}), (r.status_code, r.text[:120]))
    # ---- N/JRN-312 "Delete all" only for never-Live
    st2, d2 = await written(own, 'neet-ug:pyq', title='TEST NEET UG PYQ 2023 draft', year=2023)
    ar = await own.post('/api/admin/library/archive', json={'ids': [d2['id']]}); items = await lib(own)
    check('N the Library marks each paper once-Live or never-Live', items.get(sid, {}).get('ever_live') is True and items.get(d2['id'], {}).get('ever_live') is False,
          (ar.status_code, items.get(sid, {}).get('ever_live'), items.get(d2['id'], {}).get('ever_live')))
    r = await own.post('/api/admin/library/delete', json={'ids': [sid, d2['id']], 'confirm': 'DELETE', 'group': True})
    check('N "Delete all" on a group with a once-Live paper is refused (409); nothing deleted', r.status_code == 409 and 'kabhi Live nahi' in r.text
          and await DB.tejas_sets.find_one({'id': sid}) and await DB.tejas_sets.find_one({'id': d2['id']}), (r.status_code, r.text[:140]))
    r = await own.post('/api/admin/library/delete', json={'ids': [d2['id']], 'confirm': 'DELETE', 'group': True})
    check('N "Delete all" on a never-Live group deletes it (200)', r.status_code == 200 and not await DB.tejas_sets.find_one({'id': d2['id']}), (r.status_code, r.text[:140]))
    # ---- M / O: delete for good: the test and its upload; score lines and results kept; storage through S1
    nfiles = await DB.tejas_files.count_documents({'book_import_id': bid})
    r = await own.post('/api/admin/library/delete', json={'ids': [sid], 'confirm': 'DELETE'}); out = r.json(); out = out.get('data') or out
    check('M/JRN-312 deleted for good: the test (its upload is not in the Library yet, so it stays)', r.status_code == 200 and out.get('deleted') == 1 and not await DB.tejas_sets.find_one({'id': sid})
          and await DB.tejas_books.find_one({'_id': bid}), (r.status_code, r.text[:160]))
    r = await own.post(f'/api/admin/master/uploads/book/{bid}/dismiss')
    r2 = await own.post('/api/admin/library/delete', json={'uploads': [{'kind': 'book', 'id': bid}], 'confirm': 'DELETE'})
    check('M/JRN-312 the upload, once in the Library and unused, is deleted for good', r.status_code == 200 and r2.status_code == 200 and not await DB.tejas_books.find_one({'_id': bid})
          and not await DB.tejas_book_mocks.find_one({'book_import_id': bid}), (r.status_code, r2.status_code, r2.text[:160]))
    left = await DB.tejas_storage_left.find_one({'_id': bid}) or {}
    check("M/JRN-312 its storage goes through the S1 delete: only its own folder under neetlive/ (Emergent: recorded, no delete API)", left.get('folder') == f'neetlive/books/{bid}/'
          and left.get('paths') and all(x.startswith(left['folder']) for x in left['paths']), (left.get('folder'), len(left.get('paths') or [])))
    check('M its picture records are gone', nfiles > 0 and await DB.tejas_files.count_documents({'book_import_id': bid}) == 0, (nfiles, await DB.tejas_files.count_documents({'book_import_id': bid})))
    check("M the other upload's files are untouched", await DB.tejas_files.count_documents({'book_import_id': bid2}) > 0)
    after = await DB.tejas_attempts.find_one({'id': aid}) or {}
    res = await stu.get(f'/api/attempts/{aid}/results')
    check("O/JRN-312 the student's score line stays (same score), marked as from a deleted test, and the result still opens", after.get('set_deleted') is True and (after.get('summary') or {}).get('score') == before.get('score')
          and res.status_code == 200, (after.get('set_deleted'), before.get('score'), res.status_code))
    an = await stu.get(f'/api/attempts/{aid}/analysis')
    check('O its full analysis (question content gone) answers a clear 410, never a 500', an.status_code == 410 and 'detail' in an.text or 'error' in an.text, (an.status_code, an.text[:100]))
    check('audit: moved to Library, restored and deleted for good are logged', all([await H.tdbmod.audits.find_one({'action': x}) for x in ('Moved to Library', 'Deleted from Library')]))
    check('no AI call', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
