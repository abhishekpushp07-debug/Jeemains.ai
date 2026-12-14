"""TEST-ONLY Phase 33 (REQ-293..300, JRN-269..275): the book reader on synthetic TEST NEET books, on a disposable DB. No AI (counted).
Uploads go up in 6 MB sha-checked parts; the original stays private under NeetLive's own storage root; the reader worker is sealed;
every variant of neet_pdf_maker33 is read and checked against the maker's truth; a reader version change never re-reads by itself;
the 100 MB TEST book's time per page and memory peak are measured into memory/neetlive/READER_MEASURE_P33.json.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/reader_neet_iso33.py   (drops only its own disposable database)
"""
import asyncio, collections, hashlib, json, os, resource, subprocess, sys, tempfile, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, put_part, drain  # noqa: E402
from neet_pdf_maker33 import make, SUBJ  # noqa: E402
from tejas import structure, book_worker, book_pdf  # noqa: E402
import tejas_storage as _ts  # noqa: E402

OUT, DEVA = {}, __import__('re').compile(r'[\u0900-\u097F]')
MEASURE = Path('/app/memory/neetlive/READER_MEASURE_P33.json')


async def upload(own, raw, title):
    sha = hashlib.sha256(raw).hexdigest()
    r = await own.post('/api/admin/books', json={'filename': title + '.pdf', 'title': title, 'sha256': sha, 'size': len(raw), 'rights_confirmed': True,
                                                'section_id': 'neet-ug:mocks'})
    b = r.json(); ch = b['chunk_size']
    codes = [(await put_part(own, b['id'], n, raw[n * ch:(n + 1) * ch])).status_code for n in range(-(-len(raw) // ch))]
    return b, codes


async def read(own, variant, title=None):
    raw, truth = make(variant)
    b, codes = await upload(own, raw, title or f'TEST NEET {variant}')
    t = time.time(); await own.post(f"/api/admin/books/{b['id']}/complete"); await drain(400)
    view = (await own.get(f"/api/admin/books/{b['id']}")).json()
    pages = [p async for p in H.TDB.tejas_book_pages.find({'book_id': b['id']}).sort('number', 1)]
    mocks = [m async for m in H.TDB.tejas_book_mocks.find({'book_id': b['id']})]
    return {'b': b, 'codes': codes, 'raw': raw, 'truth': truth, 'view': view, 'pages': pages, 'mocks': mocks, 'secs': time.time() - t,
            'qs': mocks[0]['questions'] if len(mocks) == 1 else [], 'issues': mocks[0].get('issues', []) if len(mocks) == 1 else ['mocks: %d' % len(mocks)]}


def truth_key(r, q):
    n = q['original_number'] if r['truth']['questions'].get(46, {}).get('shown') == 46 else SUBJ.index(q['subject']) * 45 + q['original_number']
    return r['truth']['questions'][n]['key']


def core(r, name):
    qs = r['qs']
    check(f'{name}: 180 questions found', len(qs) == 180, len(qs))
    check(f'{name}: subject boundaries P / C / B / Z, 45 each, in order', [q['subject'] for q in qs] == [s for s in SUBJ for _ in range(45)],
          collections.Counter(q['subject'] for q in qs))
    check(f'{name}: every key read matches the printed key (none guessed)', all(q['answer'] == truth_key(r, q) for q in qs if q['answer']) and qs,
          [(q['subject'], q['original_number'], q['answer'], truth_key(r, q)) for q in qs if q['answer'] and q['answer'] != truth_key(r, q)][:5])
    check(f'{name}: no question text carries Hindi', not any(DEVA.search(q.get('text', '')) for q in qs))


def rss_kb(pid='self', key='VmRSS'):
    try:
        return int(next(x for x in Path(f'/proc/{pid}/status').read_text().splitlines() if x.startswith(key)).split()[1])
    except (OSError, StopIteration, ValueError):
        return 0


def worker_hwm(src, items):
    """Peak resident memory (MB) of one sealed reader worker doing `items`, started the way book_pdf.run starts it."""
    with tempfile.TemporaryDirectory(prefix='book-private-') as tmp:
        os.link(src, Path(tmp) / 'input.pdf'); (Path(tmp) / 'request.json').write_text(json.dumps({'items': items}))
        p = subprocess.Popen([sys.executable, str(Path(book_pdf.__file__).with_name('book_pdf_worker.py')), tmp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             env=book_pdf.WORKER_ENV, close_fds=True, start_new_session=True)
        peak = 0
        while p.poll() is None:
            peak = max(peak, rss_kb(p.pid, 'VmHWM')); time.sleep(.005)
    return peak / 1024


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own33')
    # ---- JRN-269 upload in 6 MB sha-checked parts; original private
    raw, _t = make('base')
    sha = hashlib.sha256(raw).hexdigest()
    r = await own.post('/api/admin/books', json={'filename': 'TEST sha.pdf', 'title': 'TEST sha', 'sha256': sha, 'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})
    b = r.json()
    check('JRN-269 a new book names 6 MB parts', b.get('chunk_size') == 6 * 1024 * 1024, b.get('chunk_size'))
    bad = await put_part(own, b['id'], 0, raw[:b['chunk_size']], sha='0' * 64)
    check('JRN-269 a part whose sha256 does not match is refused, nothing saved', bad.status_code == 422 and not await H.TDB.tejas_book_parts.find_one({'book_id': b['id']}), bad.status_code)
    r = await own.post(f"/api/admin/books/{b['id']}/complete")
    check('JRN-269 complete with a part missing is refused (409)', r.status_code == 409, r.status_code)
    base = await read(own, 'base')
    check('JRN-269 base book (%d B) went up in %d sha-checked part(s), all 200' % (len(base['raw']), len(base['codes'])), base['codes'] and set(base['codes']) == {200}, base['codes'])
    keys = [k for k in H.STORE if f"books/{base['b']['id']}/original.pdf" in k]
    OUT['original_key'] = keys
    check('JRN-269 the original is kept, byte-exact, in storage', keys and H.STORE[keys[0]] == base['raw'], keys)
    check('JRN-269 …under NeetLive’s own storage root (STORAGE_ROOT=neetlive), never a public URL',
          _ts.STORAGE_ROOT == 'neetlive' and all(_ts._rooted(k).startswith('neetlive/') for k in keys) and 'http' not in json.dumps(base['view']), (_ts.STORAGE_ROOT, keys))
    check('JRN-269 the owner’s view never shows the storage path', 'source_path' not in json.dumps(base['view']) and 'original.pdf' not in json.dumps(base['view']))
    stu = T.client()
    r = await stu.get(f"/api/admin/books/{base['b']['id']}")
    check('JRN-269 signed out, the book is not readable', r.status_code in (401, 403), r.status_code)
    # ---- JRN-270 base read
    core(base, 'JRN-270 base')
    qs, t = base['qs'], base['truth']
    check('JRN-270 numbering 1–180', [q['original_number'] for q in qs] == list(range(1, 181)))
    check('JRN-270 options A–D on every question', all(list(q['options']) == list('ABCD') for q in qs))
    check('JRN-270 every key found (180)', all(q['answer'] for q in qs))
    check('JRN-270 every printed solution found and bound', all(q['solution_kind'] == 'supplied_worked' for q in qs))
    cls = {p['number']: p['classification'] for p in base['pages']}
    check('JRN-270 answer-key page(s) detected', all(cls.get(n) == 'answer_key' for n in t['key_pages']), {n: cls.get(n) for n in t['key_pages']})
    check('JRN-270 solution pages detected ("Solutions" / "Solution N")', all(cls.get(n) == 'solutions' for n in t['solution_pages']), {n: cls.get(n) for n in t['solution_pages']})
    check('JRN-270 the mock is ready with no held reason', base['mocks'][0]['state'] == 'ready' and not base['issues'], base['issues'][:3])
    r = await own.get(f"/api/admin/books/{base['b']['id']}/pages"); items = r.json().get('items', [])
    r2 = await own.get(f"/api/admin/books/{base['b']['id']}/pages", params={'page': 2}); items += r2.json().get('items', [])
    check('JRN-270 a page-by-page read record: every page, its class and reader version', len(items) == t['pages'] and all(i.get('classification') and i['provenance'].get('reader') for i in items),
          (len(items), t['pages']))
    check('JRN-270 the book records its reader version', base['view'].get('reader_version') == book_worker.READER_VERSION, base['view'].get('reader_version'))
    # ---- JRN-271 two-column, diagrams / tables, formulas, an unsupported key print
    two = await read(own, 'two_column'); core(two, 'JRN-271 two-column')
    check('JRN-271 two-column: held with its reason (owner confirms the columns), never Live unchecked',
          two['mocks'][0]['state'] == 'held' and any('Two-column layout' in i for i in two['issues']), two['issues'][:2])
    dia = await read(own, 'diagrams'); core(dia, 'JRN-271 diagrams / tables')
    inside = lambda a, b: a[0] >= b[0] - .01 and a[1] >= b[1] - .01 and a[2] <= b[2] + .01 and a[3] <= b[3] + .01
    stay = {n: all(any(inside(rect, reg['rect']) for reg in next(q for q in dia['qs'] if q['original_number'] == n)['source_regions']['question']) for rect in rects)
            for n, rects in dia['truth']['rects'].items()}
    check(f'JRN-271 every diagram and table ({len(stay)} questions) sits inside its own question’s region', stay and all(stay.values()), [n for n, ok in stay.items() if not ok][:8])
    check('JRN-271 diagrams / tables: ready, options cut on all 180', dia['mocks'][0]['state'] == 'ready' and all(q['cut']['status'] == 'ok' for q in dia['qs']), dia['issues'][:3])
    fo = await read(own, 'formulas'); core(fo, 'JRN-271 formulas')
    kept = {n: f in next(q for q in fo['qs'] if q['original_number'] == n)['text'] for n, f in fo['truth']['formula_q'].items()}
    check(f'JRN-271 sub- and superscripts intact in {len(kept)} formula questions (H₂SO₄, Fe³⁺, x², SO₄²⁻)', kept and all(kept.values()), [n for n, ok in kept.items() if not ok][:5])
    c4 = await read(own, 'columns4')
    check('JRN-271 a four-column "Q1. (A)" key (not a supported print) is held with reasons, no key guessed',
          c4['mocks'][0]['state'] == 'held' and any('missing or conflicting supplied key' in i for i in c4['issues'])
          and all(q['answer'] == truth_key(c4, q) for q in c4['qs'] if q['answer']), c4['issues'][:2])
    # ---- JRN-272 bilingual, mixed page, (1)–(4), per-subject restart
    bi = await read(own, 'bilingual'); core(bi, 'JRN-272 bilingual')
    bcls = {p['number']: p for p in bi['pages']}
    check(f"JRN-272 all {len(bi['truth']['hindi_pages'])} Hindi pages recognised and skipped with the reason",
          all(bcls[n]['classification'] == 'other_language' and 'Hindi page' in bcls[n]['regions'][0]['text'] for n in bi['truth']['hindi_pages']),
          [n for n in bi['truth']['hindi_pages'] if bcls[n]['classification'] != 'other_language'][:5])
    pl = []
    for pg in (1, 2, 3):
        pl += (await own.get(f"/api/admin/books/{bi['b']['id']}/pages", params={'page': pg})).json().get('items', [])
    check('JRN-272 the page list shows each skipped Hindi page with its reason', [i['number'] for i in pl if i['classification'] == 'other_language' and 'Hindi page' in i.get('reason', '')] == bi['truth']['hindi_pages'],
          [(i['number'], i.get('reason', '')[:20]) for i in pl if i['classification'] == 'other_language'][:3])
    check('JRN-272 bilingual: numbering 1–180 untouched by the Hindi pages; ready', [q['original_number'] for q in bi['qs']] == list(range(1, 181)) and bi['mocks'][0]['state'] == 'ready', bi['issues'][:2])
    mx = await read(own, 'mixed_bilingual'); core(mx, 'JRN-272 mixed Hindi + English page')
    check('JRN-272 a page mixing Hindi lines into English questions is held with its reason', mx['mocks'][0]['state'] == 'held' and any('Hindi line' in i for i in mx['issues']), mx['issues'][:2])
    o14 = await read(own, 'options_1234'); core(o14, 'JRN-272 (1)–(4) options')
    check('JRN-272 (1)–(4) map to A–D (options, keys, cut pieces); the printed labels are kept',
          all(list(q['options']) == list('ABCD') and q.get('printed_labels') == list('1234') and q['answer'] in 'ABCD' and
              {p['part'] for p in q['cut']['parts']} == {'q', 'A', 'B', 'C', 'D'} for q in o14['qs']) and o14['mocks'][0]['state'] == 'ready', o14['issues'][:2])
    rs = await read(own, 'restart'); core(rs, 'JRN-272 per-subject restart')
    check('JRN-272 restart: each subject numbered 1–45, keys and solutions bound per subject, ready',
          [q['original_number'] for q in rs['qs']] == list(range(1, 46)) * 4 and all(q['answer'] and q['solution_kind'] == 'supplied_worked' for q in rs['qs'])
          and rs['mocks'][0]['state'] == 'ready' and rs['mocks'][0]['rules'].get('numbering') == 'per_section', (rs['issues'][:2], rs['mocks'][0]['rules'].get('numbering')))
    check('no AI call anywhere in reading or cutting', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)
    # ---- JRN-273 sealed worker
    probe = r'''
import json, os, socket, sys
sys.path.insert(0, sys.argv[2])
from pdf_organiser_worker import seal
env = sorted(os.environ)
seal(sys.argv[1])
out = {'env': env}
def tryit(name, fn):
    try: fn(); out[name] = 'ALLOWED'
    except Exception as e: out[name] = 'refused ' + type(e).__name__
tryit('network', lambda: socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(('1.1.1.1', 443)))
tryit('socket', lambda: socket.socket())
tryit('read_env_file', lambda: open('/app/backend/.env').read())
tryit('read_etc', lambda: open('/etc/hostname').read())
tryit('list_root', lambda: os.listdir('/app'))
tryit('write_file', lambda: open('/x.txt', 'w').write('x'))
out['uid'] = os.getuid()
print(json.dumps(out))
'''
    with tempfile.TemporaryDirectory() as tmp:
        res = subprocess.run([sys.executable, '-c', probe, tmp, str(Path(book_pdf.__file__).parent)], capture_output=True, timeout=60, env=book_pdf.WORKER_ENV)
    try:
        got = json.loads(res.stdout.decode().strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        got = {'raw': res.stdout[-300:], 'err': res.stderr[-300:]}
    OUT['sealed'] = got
    secrets_seen = [k for k in got.get('env', []) if any(w in k for w in ('MONGO', 'KEY', 'SECRET', 'TOKEN', 'PASSWORD', 'STORAGE', 'SUPABASE', 'DB_NAME'))]
    check('JRN-273 the worker gets no secret, database or storage name in its environment', got.get('env') is not None and not secrets_seen, secrets_seen or got)
    for k in ('network', 'socket', 'read_env_file', 'read_etc', 'list_root', 'write_file'):
        check(f'JRN-273 sealed worker refuses {k}', str(got.get(k, '')).startswith('refused'), got.get(k))
    check('JRN-273 the worker runs as nobody (uid 65534)', got.get('uid') == 65534, got.get('uid'))
    Path('/tmp/p33_seal.pdf').write_bytes(base['raw']); info = book_pdf.inspect('/tmp/p33_seal.pdf', 'info')
    check('JRN-273 the real reader worker reports its seal and reads the TEST book', info.get('pages') == base['truth']['pages'], info)
    # ---- JRN-274 reader version change: no automatic re-read
    bid = base['b']['id']; before = [(p['number'], p['provenance']['reader']) for p in base['pages']]
    old = book_worker.READER_VERSION
    try:
        book_worker.READER_VERSION = old + 1
        await book_worker.recover(); n = await drain(50)
        from tejas.book_store import load_book, enqueue_book
        await enqueue_book(await load_book(bid)); n += await drain(50)
        after = [(p['number'], p['provenance']['reader']) async for p in H.TDB.tejas_book_pages.find({'book_id': bid}).sort('number', 1)]
        view = (await own.get(f'/api/admin/books/{bid}')).json()
        check('JRN-274 after a reader version change the book keeps its old version on record', view.get('reader_version') == old and view.get('state') == base['view']['state'], (view.get('reader_version'), view.get('state')))
        check('JRN-274 …and no page was re-read by itself (every page still carries the old reader)', after == before, (n, after[:3]))
        rr = await H.TDB.tejas_jobs.count_documents({'kind': 'book_step', 'payload.book_id': bid, 'status': 'queued'})
        check('JRN-274 recover() queues no re-read for it', rr == 0, rr)
    finally:
        book_worker.READER_VERSION = old
    # ---- JRN-275 100 MB TEST book
    before_self = rss_kb()
    big = await read(own, 'big', 'TEST NEET big')
    pages = big['truth']['pages']
    t0 = time.perf_counter(); src = '/tmp/p33_big.pdf'; Path(src).write_bytes(big['raw'])
    ext = await book_worker.extract(src, list(range(1, pages + 1)))
    worker_secs = time.perf_counter() - t0
    child_peak = max(worker_hwm(src, [{'action': 'text', 'page': n} for n in range(g, min(pages, g + 9) + 1)]) for g in range(1, pages + 1, 10)) * 1024
    crop_peak = worker_hwm(src, [{'action': 'page', 'page': n} for n in (1, 31, 62)]) * 1024
    self_peak = rss_kb()
    m = {'measured_at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'book_bytes': len(big['raw']), 'pages': pages, 'parts': len(big['codes']),
         'part_bytes': big['b']['chunk_size'], 'upload_complete_and_read_secs': round(big['secs'], 2), 'reader_secs_per_page_full_pipeline': round(big['secs'] / pages, 3),
         'worker_text_extract_secs_per_page': round(worker_secs / pages, 3), 'worker_peak_rss_mb': round(child_peak / 1024, 1),
         'worker_page_picture_peak_rss_mb': round(crop_peak / 1024, 1), 'worker_memory_limit_mb': 1024,
         'api_process_rss_before_big_mb': round(before_self / 1024, 1), 'api_process_rss_after_big_mb': round(self_peak / 1024, 1),
         'base_book_secs_per_page': round(base['secs'] / base['truth']['pages'], 3), 'state': big['view'].get('state'), 'lanes': book_pdf.LANES,
         'note': 'Measured on the preview pod in an isolated suite (storage mocked in memory). worker_peak_rss = VmHWM of a sealed reader worker started exactly as book_pdf.run starts it (10 pages a worker, as the reader does; polled from /proc every 5 ms); api_process_rss = this test process (VmRSS), which also holds the mocked storage copy of every TEST book.'}
    OUT['measure'] = m; OUT['big_issues'] = big['issues'][:3]
    MEASURE.write_text(json.dumps(m, indent=2) + '\n')
    check(f"JRN-275 100 MB TEST book ({len(big['raw'])} B) uploaded in {len(big['codes'])} × 6 MB parts", len(big['codes']) == 17 and set(big['codes']) == {200}, big['codes'])
    check('JRN-275 read with no crash: 180 questions, not failed', big['view'].get('state') in ('ready', 'attention_needed') and len(big['qs']) == 180, (big['view'].get('state'), len(big['qs'])))
    check('JRN-275 every page text-extracted by the worker', len(ext) == pages and not any(e.get('error') for e in ext), [e.get('error') for e in ext if e.get('error')][:2])
    check('JRN-275 time per page and memory peak measured and recorded', MEASURE.exists() and m['worker_peak_rss_mb'] > 0, m)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:2500], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
