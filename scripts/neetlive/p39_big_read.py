"""TEST-ONLY (NeetLive Phase 39, JRN-318 / pockets O–R): a 3,800-page TEST NEET book read on the bridge (disposable DB) while a TEST
student takes the 180-question paper again and again. Measures: the read's time, pages and pictures an hour, the student's p50 / p95 before
and during the read (start, answer save, submit, result), and the memory peak of the app process and of one sealed reader worker.
Writes memory/neetlive/BIG_READ_P39.json. Run through scripts/neetlive/neet_bridge_run.sh (BRIDGE_BOOKS not needed)."""
import asyncio, hashlib, json, os, statistics, subprocess, sys, threading, time, uuid
import httpx
from pymongo import MongoClient
sys.path.insert(0, '/app/backend/tests')
import fitz  # noqa: E402
from neet_pdf_maker33 import make  # noqa: E402

API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
assert os.environ['BRIDGE_DB'].startswith('tejas_isolated_')
DB = MongoClient('mongodb://localhost:27017')[os.environ['BRIDGE_DB']]
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
PAGES = int(os.environ.get('BIG_PAGES', 3800))
OUT = '/app/memory/neetlive/BIG_READ_P39.json'


def book():
    cache = f'/root/p2/test_neet_{PAGES}.pdf'   # TEST-only, built once
    if os.path.exists(cache):
        return open(cache, 'rb').read()
    raw, _ = make('base'); d = fitz.open(stream=raw, filetype='pdf'); d.subset_fonts()   # fonts subset so 3,800 pages fit in 100 MB
    one = fitz.open(stream=d.tobytes(deflate=True, garbage=3), filetype='pdf'); doc = fitz.open()
    while len(doc) < PAGES:   # the 40-page TEST mock book again and again (95 mocks); every page is read and cut in full
        doc.insert_pdf(one)
    doc.select(list(range(PAGES))); out = doc.tobytes(deflate=True); doc.close()
    open(cache, 'wb').write(out); return out


MEM = {'app_mb': 0, 'worker_mb': 0, 'workers_at_once': 0}


def rss(pid):
    try:
        return int(next(l for l in open(f'/proc/{pid}/status') if l.startswith('VmRSS')).split()[1]) / 1024
    except (OSError, StopIteration):
        return 0


def sampler(stop):
    app = int(subprocess.run(['pgrep', '-f', 'tests/neet_bridge22.py'], capture_output=True, text=True).stdout.split()[0])
    while not stop.is_set():
        MEM['app_mb'] = max(MEM['app_mb'], rss(app))
        kids = subprocess.run(['pgrep', '-f', 'book_pdf_worker.py'], capture_output=True, text=True).stdout.split()
        MEM['workers_at_once'] = max(MEM['workers_at_once'], len(kids))
        for k in kids:
            MEM['worker_mb'] = max(MEM['worker_mb'], rss(k))
        time.sleep(0.3)


async def signin(c, path, body):
    r = await c.post(path, json=body)
    c.headers['cookie'] = '; '.join(f"{h.split('=', 1)[0]}={h.split('=', 1)[1].split(';', 1)[0]}" for h in r.headers.get_list('set-cookie'))
    return r.status_code


async def student(c, sid, T, until):
    while not until():
        for name, call in (('catalogue', lambda: c.get('/api/exam-navigation/neet-ug/catalogue')),):
            t = time.perf_counter(); await call(); T[name].append((time.perf_counter() - t) * 1000)
        t = time.perf_counter(); r = await c.post(f'/api/sets/{sid}/start', json={'start_key': str(uuid.uuid4())}); T['start'].append((time.perf_counter() - t) * 1000)
        a = (r.json().get('data') or {}) if r.status_code < 300 else {}
        if not a.get('id'):
            await asyncio.sleep(1); continue
        for q in (a.get('questions') or [])[:5]:
            t = time.perf_counter(); await c.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': 'A', 'revision': 1, 'request_id': str(uuid.uuid4())}); T['save'].append((time.perf_counter() - t) * 1000)
        t = time.perf_counter(); await c.post(f"/api/attempts/{a['id']}/submit"); T['submit'].append((time.perf_counter() - t) * 1000)
        t0 = time.perf_counter()
        for _ in range(80):
            r = await c.get(f"/api/attempts/{a['id']}/results")
            if (r.json().get('data') or {}).get('summary') is not None or r.status_code >= 400:
                break
            await asyncio.sleep(0.25)
        T['result_ready'].append((time.perf_counter() - t0) * 1000)


def stats(T):
    out = {}
    for k, v in T.items():
        v = sorted(v)
        out[k] = {'n': len(v), 'p50_ms': round(statistics.median(v), 1) if v else None, 'p95_ms': round(v[int(len(v) * .95) - 1], 1) if len(v) >= 20 else None}
    return out


async def main():
    sid = B['n180'] if isinstance(B['n180'], str) else B['n180']['id']   # the bridge's Live 180-question TEST paper
    t = time.time(); raw = book(); built = time.time() - t
    sha = hashlib.sha256(raw).hexdigest()
    async with httpx.AsyncClient(base_url=API, headers={'Origin': BASE}, timeout=300) as own, httpx.AsyncClient(base_url=API, headers={'Origin': BASE}, timeout=120) as stu:
        await signin(own, '/api/auth/login', B['owner']); await signin(stu, '/api/auth/phone', {'phone': B['phones'][1 if len(B['phones']) > 1 else 0], 'pin': B['pin']})
        idle = {k: [] for k in ('catalogue', 'start', 'save', 'submit', 'result_ready')}
        n0 = time.time(); await student(stu, sid, idle, lambda: time.time() - n0 > 60)
        b = (await own.post('/api/admin/books', json={'filename': 'TEST_NEET_3800.pdf', 'title': 'TEST NEET 3800 pages', 'sha256': sha, 'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})).json()
        b = b.get('data') or b; ch = b['chunk_size']
        t_up = time.time()
        codes = [(await own.put(f"/api/admin/books/{b['id']}/parts/{n}", params={'sha256': hashlib.sha256(raw[n * ch:(n + 1) * ch]).hexdigest()}, content=raw[n * ch:(n + 1) * ch],
                                headers={'content-type': 'application/octet-stream'})).status_code for n in range(-(-len(raw) // ch))]
        upload_s = time.time() - t_up
        stop = threading.Event(); th = threading.Thread(target=sampler, args=(stop,), daemon=True); th.start()
        t_read = time.time(); await own.post(f"/api/admin/books/{b['id']}/complete")
        state = {'s': None}

        def done():
            row = DB.tejas_books.find_one({'_id': b['id']}, {'state': 1, 'payload.read_pages': 1}) or {}
            state['s'] = row.get('state'); state['read'] = (row.get('payload') or {}).get('read_pages')
            return row.get('state') in ('ready', 'attention_needed', 'failed') or time.time() - t_read > 3000
        busy = {k: [] for k in idle}
        await student(stu, sid, busy, done)
        read_s = time.time() - t_read; stop.set(); th.join(2)
        # pictures an hour: a clean 180-question TEST book is published (every question, option and solution picture cut), student still taking the paper
        raw2, _ = make('base'); sha2 = hashlib.sha256(raw2).hexdigest()
        p2 = (await own.post('/api/admin/books', json={'filename': 'TEST_NEET_pics.pdf', 'title': 'TEST NEET pictures', 'sha256': sha2, 'size': len(raw2), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'})).json()
        p2 = p2.get('data') or p2
        for n in range(-(-len(raw2) // p2['chunk_size'])):
            part = raw2[n * p2['chunk_size']:(n + 1) * p2['chunk_size']]
            await own.put(f"/api/admin/books/{p2['id']}/parts/{n}", params={'sha256': hashlib.sha256(part).hexdigest()}, content=part, headers={'content-type': 'application/octet-stream'})
        await own.post(f"/api/admin/books/{p2['id']}/complete")
        for _ in range(240):
            if (DB.tejas_books.find_one({'_id': p2['id']}) or {}).get('state') in ('ready', 'attention_needed', 'failed'):
                break
            await asyncio.sleep(0.5)
        m2 = DB.tejas_book_mocks.find_one({'book_id': p2['id']})
        stop2 = threading.Event(); th2 = threading.Thread(target=sampler, args=(stop2,), daemon=True); th2.start()
        t_pub = time.time(); await own.post('/api/admin/master/status', json={'items': [{'kind': 'book_mock', 'id': m2['_id']}], 'to': 'live'})
        pub = {k: [] for k in idle}
        await student(stu, sid, pub, lambda: bool((DB.tejas_book_mocks.find_one({'_id': m2['_id']}) or {}).get('set_id')) or time.time() - t_pub > 1200)
        pub_s = time.time() - t_pub; stop2.set(); th2.join(2)
        pics2 = DB.tejas_files.count_documents({'book_import_id': p2['id']})
        row = DB.tejas_books.find_one({'_id': b['id']}); mocks = DB.tejas_book_mocks.count_documents({'book_id': b['id']})
        pics = DB.tejas_files.count_documents({'book_import_id': b['id']})
        res = {'measured_at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'pages': PAGES, 'bytes': len(raw), 'parts': len(codes), 'part_codes': sorted(set(codes)),
               'build_s': round(built, 1), 'upload_s': round(upload_s, 1), 'read_s': round(read_s, 1), 'state': row['state'], 'read_pages': row['payload'].get('read_pages'),
               'message': row['payload'].get('message', '')[:200], 'mocks': mocks, 'pictures': pics, 'pages_per_hour': round(PAGES / read_s * 3600),
               'publish_pictures': pics2, 'publish_s': round(pub_s, 1), 'pictures_per_hour': round(pics2 / pub_s * 3600) if pub_s else None, 'student_during_publish': stats(pub),
               'memory_peak': MEM, 'student_idle': stats(idle), 'student_during_read': stats(busy),
               'lanes': os.cpu_count()}
    json.dump(res, open(OUT, 'w'), indent=1)
    print('BIG READ', json.dumps(res)[:3000])


asyncio.run(main())
