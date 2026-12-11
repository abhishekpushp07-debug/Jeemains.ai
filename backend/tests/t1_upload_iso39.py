"""TEST-ONLY T1 iteration 399 (Phase 39 JRN-315/317/319/321) independent adversarial checks on a disposable DB. No AI.
Run: cd /app/backend && EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND bash /root/p2/solo.sh python -u tests/t1_upload_iso39.py
"""
import asyncio, hashlib, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, put_part, drain  # noqa: E402
from neet_pdf_maker33 import make  # noqa: E402
from tejas import structure, book_worker  # noqa: E402
import iso_harness_book170 as IH  # noqa: E402

DB = H.TDB
sha = lambda b: hashlib.sha256(b).hexdigest()


async def start(own, raw, title):
    r = await own.post('/api/admin/books', json={'filename': title + '.pdf', 'title': title, 'sha256': sha(raw), 'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})
    return r.json()


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 't1a'); own2, _ = await mkstaff('owner', 't1b')
    from tejas import jobs as J
    J.INLINE_JOBS = False
    base, _ = make('base')
    raw = base + b'\n%' + os.urandom(13 * 2**20)   # TEST: ~13 MB (3 parts) by trailing comment bytes after %%EOF
    b = await start(own, raw, 'TEST_T1 three parts'); ch = b['chunk_size']; total = -(-len(raw) // ch)
    check('setup 3-part TEST book', total == 3 and ch == 6 * 2**20, (total, ch))
    bid = b['id']; p = lambda n: raw[n * ch:(n + 1) * ch]
    # --- edge: part number outside the file, missing sha, wrong content-type, oversize, other owner
    r = await put_part(own, bid, 3, p(2)); check('U1 part number == total refused 422', r.status_code == 422, (r.status_code, r.text[:80]))
    r = await put_part(own, bid, -1, p(0)); check('U2 negative part number refused', r.status_code in (404, 422), r.status_code)
    r = await put_part(own, bid, 0, p(0), sha=None); check('U3 missing sha refused 422', r.status_code == 422, r.status_code)
    r = await put_part(own, bid, 0, p(0), ctype='text/plain'); check('U4 wrong content-type refused 415', r.status_code == 415, r.status_code)
    r = await put_part(own, bid, 2, p(2) + b'xx'); check('U5 part bigger than its declared size refused 413/422', r.status_code in (413, 422), r.status_code)
    r = await put_part(own2, bid, 0, p(0)); n_saved = await DB.tejas_book_parts.count_documents({'book_id': bid})
    check('U6 another owner cannot put a part into my book (no mixing), nothing saved', r.status_code in (403, 404) and n_saved == 0, (r.status_code, n_saved))
    junk = b'NOTAPDF' + p(0)[7:]
    r = await put_part(own, bid, 0, junk); check('U7 part 0 that is not a PDF refused 422', r.status_code == 422, r.status_code)
    r = await put_part(own, bid, 0, p(0)); r2 = await put_part(own, bid, 0, p(0))
    check('U8 same part twice is idempotent (200, 200), one row', r.status_code == r2.status_code == 200 and await DB.tejas_book_parts.count_documents({'book_id': bid, 'number': 0}) == 1, (r.status_code, r2.status_code))
    other = p(0)[:-4] + b'ZZZZ'
    r = await put_part(own, bid, 0, other); check('U9 same number with other bytes (own valid sha) refused 409', r.status_code == 409, r.status_code)
    # --- JRN-319 machine stalled upload
    r = await put_part(own, bid, 1, p(1))
    await DB.tejas_books.update_one({'_id': bid}, {'$set': {'payload.last_part_at': time.time() - 1000}})
    st = (await own.get('/api/admin/machine/status')).json()
    rows = [x for x in st.get('stalled_uploads', []) if x['id'] == bid]
    check('M1 stalled upload listed with 2 / 3 hisse and plain Hinglish reason, attention on', rows and rows[0]['parts'] == 2 and rows[0]['total'] == 3
          and 'Aadha bheja gaya (2 / 3 hisse)' in rows[0]['reason'] and st['attention'], rows)
    st2 = (await own2.get('/api/admin/machine/status')).json()
    check('M2 Machine status is site-wide for owners (second owner sees same stalled list)', any(x['id'] == bid for x in st2.get('stalled_uploads', [])), len(st2.get('stalled_uploads', [])))
    r = await put_part(own, bid, 2, p(2)); row = await DB.tejas_books.find_one({'_id': bid})
    check('M3 a new part stamps last_part_at fresh -> no longer stalled', time.time() - row['payload']['last_part_at'] < 30 and
          not any(x['id'] == bid for x in (await own.get('/api/admin/machine/status')).json().get('stalled_uploads', [])), row['payload'].get('last_part_at'))
    r = await own.post(f'/api/admin/books/{bid}/complete'); r2 = await own.post(f'/api/admin/books/{bid}/complete')
    check('U10 complete 200; a second complete does not 500', r.status_code == 200 and r2.status_code < 500, (r.status_code, r2.status_code, r2.text[:80]))
    r = await put_part(own, bid, 0, p(0)); check('U11 part after complete refused 409', r.status_code == 409, r.status_code)
    # --- JRN-317 the real maintenance pick-up of an expired lease (jobs.maintain selection, not a string match)
    J.INLINE_JOBS = True
    j = await DB.tejas_jobs.find_one({'kind': 'book_step', 'payload.book_id': bid, 'status': 'queued'})
    await DB.tejas_jobs.update_one({'_id': j['_id']}, {'$set': {'status': 'running', 'lease': 'dead-T1', 'lease_until': time.time() - 5, 'attempts': 1}})
    seen = []
    real = J.run_job

    async def spy(id, drain=True):
        seen.append(id); return await real(id, drain)
    J.run_job = spy
    err = ''
    try:
        await J.maintenance('TEST_t1_399_' + uuid.uuid4().hex[:6])
    except Exception as e:  # noqa: BLE001
        err = repr(e)[:200]
    finally:
        J.run_job = real
    j2 = await DB.tejas_jobs.find_one({'_id': j['_id']})
    check('L1 jobs.maintenance() itself picks up the running job whose lease ran out and runs it again', j['id'] in seen and j2.get('lease') != 'dead-T1' and j2.get('attempts', 0) >= 2,
          (err, j['id'] in seen, j2.get('status'), j2.get('attempts')))
    # --- JRN-317 recover(): every book that lost its job, even when more than 20 books are working
    await drain(400)
    row = await DB.tejas_books.find_one({'_id': bid}); sp = row['payload'].get('source_path') or ''
    check('S1 new book source key in NeetLive inner folder neetlive/books/<id>/', f'neetlive/books/{bid}/' in sp and 'jeelive/' not in sp, sp)
    stored = [k for k in IH.STORE if bid in k]
    check('S2 every stored object of the new book sits under neetlive/books/<id>/ (none under jeelive/)', stored and all(f'neetlive/books/{bid}/' in k and '/jeelive/' not in k for k in stored), stored)
    got = next((v for k, v in IH.STORE.items() if k.endswith(sp.split('/', 1)[-1])), None)
    check('S3 stored original matches sha byte for byte', got is not None and sha(got) == sha(raw), got is not None)
    tmpl = await DB.tejas_books.find_one({'_id': bid})
    ids = []
    for i in range(22):
        d = dict(tmpl); d['_id'] = str(uuid.uuid4()); d['state'] = 'received'; d['revision'] = 1; d['updated_at'] = time.time() + i
        d['payload'] = dict(tmpl['payload'], title=f'TEST_T1 clone {i}'); ids.append(d['_id'])
        await DB.tejas_books.insert_one(d)
    J.INLINE_JOBS = False
    from tejas.book_store import enqueue_book
    from tejas.book_models import Book
    for i in ids[:21]:   # 21 books already have their real queued job; the 22nd lost it
        await enqueue_book(Book.from_mongo(await DB.tejas_books.find_one({'_id': i})))
    await book_worker.recover()
    lost = await DB.tejas_jobs.find_one({'kind': 'book_step', 'payload.book_id': ids[21]})
    check('R1 recover() queues the book that lost its job even with 21 other working books (limit 20)', bool(lost), 'no job for the 22nd book')
    nojobs = [i for i in ids if not await DB.tejas_jobs.find_one({'kind': 'book_step', 'payload.book_id': i})]
    counts = [await DB.tejas_jobs.count_documents({'kind': 'book_step', 'payload.book_id': i, 'status': {'$in': ['queued', 'running']}}) for i in ids]
    check('R2 recover() never doubles a book that already has a job', all(c <= 1 for c in counts[:21]), counts)
    m = await DB.tejas_books.count_documents({'removed': False, 'paused': False, 'state': {'$in': ['received', 'reading', 'matching']}})
    print('DIAG books matching recover query', m, 'clone paused field', tmpl.get('paused'), 'nojobs', len(nojobs))
    for i in ids[:21]:
        await DB.tejas_books.update_one({'_id': i}, {'$set': {'state': 'attention_needed'}})
    await book_worker.recover()
    check('R3 control: with only the lost book working, recover() queues it', bool(await DB.tejas_jobs.find_one({'kind': 'book_step', 'payload.book_id': ids[21]})))
    # R4: a job whose lease ran out JOB_ATTEMPTS times is marked failed by maintenance; the book must not stay hidden
    x = ids[21]
    await DB.tejas_books.update_one({'_id': x}, {'$set': {'state': 'reading', 'updated_at': time.time() - 2000}})
    await DB.tejas_jobs.update_many({'payload.book_id': x}, {'$set': {'status': 'running', 'lease': 'dead', 'lease_until': time.time() - 5, 'attempts': 3}})
    J.INLINE_JOBS = True
    await J.maintenance('TEST_t1_399b_' + uuid.uuid4().hex[:6])
    jx = await DB.tejas_jobs.find_one({'payload.book_id': x}); bx = await DB.tejas_books.find_one({'_id': x})
    st = (await own.get('/api/admin/machine/status')).json()
    vis = any(r['id'] == x for r in st['stuck'] + st['failed_books'])
    print('DIAG R4 job', jx.get('status'), jx.get('error', '')[:80], 'book', bx['state'], 'failed_total', st.get('failed_total'), 'visible', vis)
    check('R4 exhausted job: marked failed and the book is visible on the Machine screen (stuck or failed list)', jx['status'] == 'failed' and vis, (jx['status'], bx['state'], vis))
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
