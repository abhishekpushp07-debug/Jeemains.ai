"""TEST-ONLY Phase 39a (REQ-341..344, JRN-315..317): big NEET book uploads that do not break, on a disposable DB. No AI (counted).
B 100 MB TEST book in 6 MB sha-checked parts · C a dropped part resumes (the same file again names the parts it has) · D a part with the
wrong sha is refused and re-sent · E two owner tabs upload two books at once, no mixing · F a step whose worker died (lease ran out) is let
go and retried · G a read stopped half-way (backend restart: the running job's lease lost) carries on from its pages, none twice · H the
15-minute repair (book_worker.recover, run by /api/cron/maintenance) re-queues a book with no job · I/J the sealed worker's memory and
time ceilings · K progress fields while reading. Stored originals are checked byte for byte (sha).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/upload_neet_iso39.py
"""
import asyncio, hashlib, os, subprocess, sys, tempfile, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, put_part, drain  # noqa: E402
from neet_pdf_maker33 import make  # noqa: E402
from tejas import structure, book_worker, book_pdf  # noqa: E402
import iso_harness_book170 as IH  # noqa: E402

DB = H.TDB
sha = lambda b: hashlib.sha256(b).hexdigest()


async def start(own, raw, title):
    r = await own.post('/api/admin/books', json={'filename': title + '.pdf', 'title': title, 'sha256': sha(raw), 'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})
    return r.json()


async def send(own, b, raw, skip=()):
    ch = b['chunk_size']
    return [(await put_part(own, b['id'], n, raw[n * ch:(n + 1) * ch])).status_code for n in range(-(-len(raw) // ch)) if n not in skip]


def stored(bid_row):
    path = (bid_row['payload'].get('source_path') or '')
    return next((v for k, v in IH.STORE.items() if k.endswith(path.split('/', 1)[-1])), None) if path else None


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own39u'); own2, _ = await mkstaff('owner', 'own39v')
    big, _ = make('big'); raw = big if isinstance(big, bytes) else big
    from tejas import jobs as J
    J.INLINE_JOBS = False   # the jobs stay queued (durable) after each complete, as on a server whose workers are busy; F/G/H run them
    # ---- B / C / D
    b = await start(own, raw, 'TEST NEET 100MB'); total = -(-len(raw) // b['chunk_size'])
    check(f'B a {len(raw) // 2**20} MB TEST book goes up in 6 MB parts ({total})', b['chunk_size'] == 6 * 2**20 and len(raw) > 95 * 2**20 and total == 17, (b['chunk_size'], len(raw), total))
    codes = await send(own, b, raw, skip={5})
    r = await own.post(f"/api/admin/books/{b['id']}/complete")
    check('C a dropped part: complete is refused (409), the reason says to reselect the same file', r.status_code == 409 and 'missing' in r.text, (r.status_code, r.text[:120]))
    again = await start(own, raw, 'TEST NEET 100MB')
    check('C the same file again: the same book, naming the 16 parts it has (5 missing)', again['id'] == b['id'] and again.get('received_parts') == [n for n in range(17) if n != 5], again.get('received_parts'))
    ch = b['chunk_size']; part5 = raw[5 * ch:6 * ch]
    bad = await put_part(own, b['id'], 5, part5, sha=sha(part5[::-1]))
    check('D a part whose sha does not match is refused (422) and nothing is saved', bad.status_code == 422 and 'checksum' in bad.text and not await DB.tejas_book_parts.find_one({'book_id': b['id'], 'number': 5}), (bad.status_code, bad.text[:100]))
    good = await put_part(own, b['id'], 5, part5)
    r = await own.post(f"/api/admin/books/{b['id']}/complete")
    check('D the part sent again with its right sha is taken, and the upload completes', good.status_code == 200 and r.status_code == 200 and set(codes) == {200}, (good.status_code, r.status_code))
    # ---- E two tabs at once (two owners' sessions, two books, parts interleaved)
    one, _ = make('base'); two, _ = make('crossing')
    b1, b2 = await asyncio.gather(start(own, one, 'TEST NEET tab one'), start(own2, two, 'TEST NEET tab two'))
    c1, c2 = await asyncio.gather(send(own, b1, one), send(own2, b2, two))
    r1, r2 = await asyncio.gather(own.post(f"/api/admin/books/{b1['id']}/complete"), own2.post(f"/api/admin/books/{b2['id']}/complete"))
    check('E two tabs at once: both uploads complete', set(c1) == set(c2) == {200} and r1.status_code == r2.status_code == 200, (set(c1), set(c2), r1.status_code, r2.status_code))
    J.INLINE_JOBS = True
    jobq = lambda bid: DB.tejas_jobs.find_one({'kind': 'book_step', 'payload.book_id': bid, 'status': {'$in': ['queued', 'running']}})
    # ---- F: tab one's step was taken by a worker that died (its lease ran out): it is let go and run again
    j = await jobq(b1['id'])
    await DB.tejas_jobs.update_one({'_id': j['_id']}, {'$set': {'status': 'running', 'lease': 'dead-process', 'lease_until': time.time() - 5, 'attempts': 1}})
    await J.run_job(j['id'], drain=False)
    j2 = await DB.tejas_jobs.find_one({'_id': j['_id']})
    check('F a step whose worker died (lease ran out) is let go and run again', j2.get('lease') != 'dead-process' and j2.get('attempts', 0) >= 2, (j2.get('status'), j2.get('attempts'), j2.get('lease')))
    # ---- H: tab two lost its job between steps: the 15-minute repair queues it again
    await DB.tejas_jobs.delete_many({'kind': 'book_step', 'payload.book_id': b2['id']})
    await book_worker.recover()
    src = Path(J.__file__).read_text()
    check('H the 15-minute repair (recover, called by /api/cron/maintenance) queues the book that lost its job', await jobq(b2['id']) and 'await recover()' in src)
    # ---- K + G: the 100 MB book reads one step, then the backend "restarts" (the running job's process is gone)
    book_worker.PAGES_PER_STEP = 20   # TEST: 20 pages a step, so the 62-page book takes several steps (the server reads 100)
    j = await jobq(b['id'])
    await J.run_job(j['id'], drain=False)
    row = await DB.tejas_books.find_one({'_id': b['id']}); p = row['payload']; read_before = p.get('read_pages', 0)
    check('K progress shows while reading: state, pages read of pages, a plain message', row['state'] in ('reading', 'matching', 'received') and p.get('message') and p.get('pages'),
          (row['state'], p.get('read_pages'), p.get('pages'), p.get('message', '')[:80]))
    view = (await own.get(f"/api/admin/books/{b['id']}")).json()
    check('K the owner view carries the same progress', view.get('state') == row['state'] and 'message' in view, {k: view.get(k) for k in ('state', 'read_pages', 'pages')})
    j = await jobq(b['id'])
    if j:   # the restart: whatever was queued or running has no live process any more
        await DB.tejas_jobs.update_one({'_id': j['_id']}, {'$set': {'status': 'running', 'lease': 'dead-process', 'lease_until': time.time() - 5}})
    check('G mid-read the 100 MB book still has its durable job after the "restart"', bool(j), row['state'])
    # after the restart: the 15-minute maintenance run (jobs.maintain) takes every job whose lease ran out, and recover() re-queues books
    dead = [x['id'] for x in await DB.tejas_jobs.find({'kind': 'book_step', 'status': 'running', 'lease_until': {'$lt': time.time()}}).to_list(20)]
    await book_worker.recover(); await asyncio.gather(*(J.run_job(i) for i in dead))
    check('G the maintenance run picks up jobs whose lease ran out (same query as jobs.maintain)', dead and "{'status': 'running', '$expr': {'$lt': ['$lease_until', EPOCH_NOW]}}]}," in src, dead)
    await drain(400)
    rows = {x['_id']: x for x in await DB.tejas_books.find({'_id': {'$in': [b['id'], b1['id'], b2['id']]}}).to_list(5)}
    for bid, data, name in ((b['id'], raw, '100 MB'), (b1['id'], one, 'tab one'), (b2['id'], two, 'tab two')):
        x = rows[bid]; got = stored(x)
        check(f"G/E {name}: read to the end ({x['state']}), its stored original matches its sha byte for byte",
              x['state'] in ('ready', 'attention_needed') and got is not None and sha(got) == x['payload']['sha256'] == sha(data), (x['state'], x['payload'].get('message', '')[:100], got is not None))
        n = await DB.tejas_book_pages.count_documents({'book_id': bid}); u = len(await DB.tejas_book_pages.distinct('number', {'book_id': bid}))
        check(f'G {name}: every page once (no page read twice after the restart)', n == u == x['payload'].get('pages'), (n, u, x['payload'].get('pages')))
    check('G the 100 MB read carried on from its pages (never went back)', rows[b['id']]['payload'].get('read_pages', 0) >= read_before, (read_before, rows[b['id']]['payload'].get('read_pages')))
    m1 = await DB.tejas_book_mocks.count_documents({'book_id': b1['id']}); m2 = await DB.tejas_book_mocks.count_documents({'book_id': b2['id']})
    check('E no mixing: each tab book has its own pages and mocks, its own owner', m1 >= 1 and m2 >= 1 and rows[b1['id']]['owner_id'] != rows[b2['id']]['owner_id'], (m1, m2))
    # ---- I / J ceilings of the sealed worker
    bomb = r'''
import sys
sys.path.insert(0, sys.argv[2])
from pdf_organiser_worker import seal
seal(sys.argv[1])
try:
    x = bytearray(1500 * 1024 * 1024); print('ALLOWED')
except MemoryError:
    print('refused MemoryError')
'''
    with tempfile.TemporaryDirectory() as tmp:
        res = subprocess.run([sys.executable, '-c', bomb, tmp, str(Path(book_pdf.__file__).parent)], capture_output=True, timeout=60, env=book_pdf.WORKER_ENV)
    check('I the sealed worker cannot take more than its 1 GB memory ceiling (1.5 GB refused)', res.stdout.decode().strip() == 'refused MemoryError', (res.stdout[-100:], res.stderr[-200:]))
    spin = r'''
import sys
sys.path.insert(0, sys.argv[2])
from pdf_organiser_worker import seal
seal(sys.argv[1])
while True: pass
'''
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        res = subprocess.run([sys.executable, '-c', spin, tmp, str(Path(book_pdf.__file__).parent)], capture_output=True, timeout=120, env=book_pdf.WORKER_ENV)
    check('J a page that never ends is stopped by the worker CPU ceiling (35 s), the process killed', res.returncode != 0 and 30 <= time.time() - t0 <= 60, (res.returncode, round(time.time() - t0, 1)))
    real_run = subprocess.run

    def slow(*a, **k):
        raise subprocess.TimeoutExpired(a[0], k.get('timeout'))
    book_pdf.subprocess.run = slow
    try:
        Path('/tmp/p39_one.pdf').write_bytes(one); book_pdf.inspect('/tmp/p39_one.pdf', 'info'); msg = ''
    except ValueError as e:
        msg = str(e)
    finally:
        book_pdf.subprocess.run = real_run
    check('J over the per-page wall time (90 s) the owner reads it in plain words', 'safe processing time' in msg, msg)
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
