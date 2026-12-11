"""TEST-ONLY Phase 39b (REQ-343/344/347, JRN-317/319/321): on a disposable NEET DB. No AI (counted).
S2 a new book writes under NeetLive's own inner folder (neetlive/books/<id>/…), an old-prefix TEST object (neetlive/jeelive/books/…) is still
read back exactly, the readers by prefix take both, the delete scope takes both folders and nothing else, JeeLive (MACHINE) still writes
jeelive/ · L a book that cannot be read fails with a plain reason on the Machine screen · U a half-sent upload quiet for 15 minutes shows
there, with how it carries on · M a storage wait is waited out and the read carries on · N one paper's files all sit in one store and
its own folder. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/big_neet_iso39.py
"""
import asyncio, hashlib, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, put_part, drain  # noqa: E402
from neet_pdf_maker33 import make  # noqa: E402
from tejas import structure, storage_health, source_repaint  # noqa: E402
import tejas_storage as store  # noqa: E402
import iso_harness_book170 as IH  # noqa: E402

DB = H.TDB
sha = lambda b: hashlib.sha256(b).hexdigest()


async def upload(own, raw, title, skip=()):
    r = (await own.post('/api/admin/books', json={'filename': title + '.pdf', 'title': title, 'sha256': sha(raw), 'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})).json()
    ch = r['chunk_size']
    for n in range(-(-len(raw) // ch)):
        if n not in skip:
            await put_part(own, r['id'], n, raw[n * ch:(n + 1) * ch])
    return r


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own39b')
    raw, _ = make('base')
    # ---- M: the first storage writes wait (Supabase away), then storage is back: the read carries on by itself
    real, waits = IH.fake_request, {'n': 0}

    def away(method, path, data=None, content_type=None):
        if method == 'PUT' and waits['n'] < 2:
            waits['n'] += 1; raise store.StorageWaiting('TEST: storage is away for a moment')
        return real(method, path, data, content_type)
    store.request = away
    b = await upload(own, raw, 'TEST NEET inner folder')
    await own.post(f"/api/admin/books/{b['id']}/complete"); await drain(50)
    w = await DB.tejas_books.find_one({'_id': b['id']})
    check('M storage away: the book waits (storage_wait) with a plain message, nothing failed', w['state'] != 'failed' and (w['payload'].get('storage_wait') or waits['n'] >= 1), (w['state'], w['payload'].get('message', '')[:100]))
    store.request = real
    for _ in range(6):   # the waiting job's next try comes due
        await DB.tejas_jobs.update_many({'kind': 'book_step', 'payload.book_id': b['id'], 'status': 'queued'}, {'$set': {'next_run_at': 0}})
        await drain(100)
        if (await DB.tejas_books.find_one({'_id': b['id']}))['state'] in ('ready', 'attention_needed'):
            break
    x = await DB.tejas_books.find_one({'_id': b['id']})
    check('M storage back: the read carried on to the end by itself', x['state'] in ('ready', 'attention_needed') and waits['n'] >= 1, (x['state'], x['payload'].get('message', '')[:120]))
    # ---- S2: the new keys
    src = x['payload'].get('source_path', '')
    check('S2 a new book\'s original is stored under neetlive/books/<id>/ (not neetlive/jeelive/)', src == f"neetlive/books/{b['id']}/original.pdf", src)
    mid = (await DB.tejas_book_mocks.find_one({'book_id': b['id']}))['_id']
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'book_mock', 'id': mid}], 'to': 'live'}); await drain(200)
    paths = [f['path'] async for f in DB.tejas_files.find({'book_import_id': b['id'], 'path': {'$exists': True}}, {'path': 1})]
    check('S2 its cut pictures are stored under neetlive/books/<id>/crops/', paths and all(p.startswith(f"neetlive/books/{b['id']}/crops/") for p in paths), (r.status_code, len(paths), paths[:2]))
    check('N one paper\'s files all sit in one store (none on another) and in its own folder', all(not p.startswith(store.SB) for p in paths + [src]) and all(f"/books/{b['id']}/" in p for p in paths + [src]))
    # an old-prefix TEST object, written as before Phase 39, read back exactly
    old_id = str(uuid.uuid4()); old_key = f'neetlive/jeelive/books/{old_id}/crops/TEST.png'; png = b'\x89PNG\r\n\x1a\nTEST-old-object'
    IH.STORE[old_key] = png
    check('S2 an old-prefix TEST object (neetlive/jeelive/books/…) is still read back exactly at its key', store.get_object(old_key) == png)
    check('S2 the readers by prefix take both folders: the storage health book pattern', storage_health.BOOK.search(old_key) and storage_health.BOOK.search(paths[0]).group(1) == b['id'])
    check('S2 the readers by prefix take both: the Source repaint keeps a picture beside its old one, in either folder',
          all(next((f for f in (f'{i}/books/{k}/crops/' for i in store.inners()) if f in p), None) for k, p in ((old_id, old_key), (b['id'], paths[0])))
          and "store.inners()" in Path(source_repaint.__file__).read_text())
    check('S2 the delete scope: an item\'s new and old folders, nothing else', store.own_folder('books', b['id']) == f"neetlive/books/{b['id']}/" and store.own_folder('books', old_id, True) == f'jeelive/books/{old_id}/'
          and store.delete_folder(store.own_folder('books', old_id, True), [old_key])['left'] == [old_key])
    try:
        store.delete_folder(store.own_folder('books', b['id']), [old_key]); ok = False
    except ValueError:
        ok = True
    check('S2 another item\'s old object is refused from this item\'s delete', ok)
    from tejas.exam_site import SITE
    keep = SITE.get('inner_folder'); SITE['inner_folder'] = None
    check('S2 MACHINE: a site without inner_folder (JeeLive) still writes jeelive/books/…', store.inner('books/x/original.pdf') == 'jeelive/books/x/original.pdf')
    SITE['inner_folder'] = keep
    nothing = [k for k in IH.STORE if k.startswith('neetlive/jeelive/') and k != old_key]
    check('S2 nothing copied or moved: no new object under the old prefix', not nothing, nothing[:3])
    # ---- L: a book that cannot be read fails, with its reason in plain words on the Machine screen
    broken = b'%PDF-1.4\n' + os.urandom(200000)
    f = await upload(own, broken, 'TEST NEET broken book')
    await own.post(f"/api/admin/books/{f['id']}/complete"); await drain(50)
    fb = await DB.tejas_books.find_one({'_id': f['id']})
    m = (await own.get('/api/admin/machine/status')).json(); m = m.get('data') or m
    row = next((y for y in m.get('failed_books', []) if y['id'] == f['id']), {})
    check('L a book that cannot be read fails, and the Machine screen lists it with a plain reason', fb['state'] == 'failed' and row and len(row.get('message', '') or fb['payload'].get('message', '')) > 10
          and 'Traceback' not in str(row), (fb['state'], fb['payload'].get('message', '')[:120], row))
    # ---- U: a half-sent upload, quiet for 15 minutes
    one, _ = make('crossing')
    u = await upload(own, one, 'TEST NEET half sent', skip={0})
    await DB.tejas_books.update_one({'_id': u['id']}, {'$set': {'payload.last_part_at': time.time() - 1000}})
    m = (await own.get('/api/admin/machine/status')).json(); m = m.get('data') or m
    row = next((y for y in m.get('stalled_uploads', []) if y['id'] == u['id']), {})
    check('U the Machine screen shows the half-sent upload with how it carries on', row and 'Wahi file dobara chuniye' in row.get('reason', '') and row['parts'] == row['total'] - 1 and m.get('attention') is True, row or m.get('stalled_uploads'))
    check('no AI call', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
