"""TEST-ONLY T1 iteration 400 (Phase 42): a stalled book upload sent to the Library via the Machine's 'Library mein bhejo' route
(POST /api/admin/master/uploads/book/{id}/dismiss) is listed in the Library, restorable, and the other upload is untouched.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/t1_stalled_dismiss_restore_iso400.py"""
import asyncio, hashlib, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from tejas import structure  # noqa: E402


def j(r):
    x = r.json()
    return x.get('data', x) if isinstance(x, dict) else x


async def upload(c, title):
    raw = b'%PDF-1.4 TEST ' + title.encode() * 50
    r = await c.post('/api/admin/books', json={'filename': title + '.pdf', 'title': title, 'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(raw) * 3,
                                               'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})
    assert r.status_code == 200, r.text[:300]
    return j(r)['id']


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 't1d400')
    a, b = await upload(own, 'TEST_T1_stalled_A'), await upload(own, 'TEST_T1_stalled_B')
    await H.TDB.tejas_books.update_one({'_id': b}, {'$set': {'paused': True}})   # B was paused before: restore must bring paused back
    r = await own.post(f'/api/admin/master/uploads/book/{b}/dismiss', json={})
    rb, ra = await H.TDB.tejas_books.find_one({'_id': b}), await H.TDB.tejas_books.find_one({'_id': a})
    check('dismiss 200 and only that upload archived (not removed)', r.status_code == 200 and rb.get('archived') is True and rb.get('removed') is False and not ra.get('archived'),
          (r.status_code, r.text[:200], rb.get('archived'), rb.get('removed'), ra.get('archived')))
    r = await own.post(f'/api/admin/master/uploads/book/{b}/dismiss', json={})
    check('second dismiss of the same upload -> 404 (no double archive)', r.status_code == 404, (r.status_code, r.text[:160]))
    lib = j(await own.get('/api/admin/library'))
    ids = [u.get('id') for u in lib.get('uploads') or []]
    check('the dismissed upload is listed in the Library uploads', b in ids and a not in ids, (ids, list((lib.get('uploads') or [{}])[0].keys()) if lib.get('uploads') else None))
    r = await own.post('/api/admin/library/restore', json={'uploads': [{'kind': 'book', 'id': b}]})
    rb = await H.TDB.tejas_books.find_one({'_id': b})
    check('restore brings it back (archived unset, paused as before)', r.status_code == 200 and j(r).get('uploads') == 1 and not rb.get('archived') and rb.get('paused') is True,
          (r.status_code, r.text[:200], rb.get('archived'), rb.get('paused')))
    stu, _ = await mkstaff('reviewer', 't1r400')
    r = await stu.post(f'/api/admin/master/uploads/book/{a}/dismiss', json={})
    check('a reviewer (not owner) cannot dismiss an upload', r.status_code in (401, 403), r.status_code)
    check('no AI call', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)
    check('the other upload untouched throughout', not (await H.TDB.tejas_books.find_one({'_id': a})).get('archived'))


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
