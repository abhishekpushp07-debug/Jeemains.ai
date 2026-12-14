"""TEST-ONLY (NeetLive Phase 35): publish time and picture first-byte (cold / warm) on the PREVIEW with its real storage (under neetlive/).
One TEST book is read, published, sat by the TEST student, measured, then switched Off and removed. Writes memory/neetlive/PUBLISH_MEASURE_P35.json.
Run: cd /app/backend && python ../scripts/neetlive/p35_preview_measure.py"""
import hashlib, json, os, sys, time
from pathlib import Path
import requests
sys.path.insert(0, '/app/backend/tests')
from neet_pdf_maker33 import make  # noqa: E402

API = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0] + '/api'
env = dict(l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))
own, stu = requests.Session(), requests.Session()
J = lambda r: (r.json() or {}).get('data', r.json()) if r.headers.get('content-type', '').startswith('application/json') else {}
assert own.post(API + '/auth/login', json={'email': env['ADMIN_EMAIL'].strip('"'), 'password': env['ADMIN_PASSWORD'].strip('"')}).status_code == 200
raw, _ = make('base'); sha = hashlib.sha256(raw).hexdigest()
b = J(own.post(API + '/admin/books', json={'filename': 'TEST p35 measure.pdf', 'title': 'TEST NEET p35 measure', 'sha256': sha, 'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks'}))
ch = b['chunk_size']
for n in range(-(-len(raw) // ch)):
    part = raw[n * ch:(n + 1) * ch]
    own.put(f"{API}/admin/books/{b['id']}/parts/{n}", params={'sha256': hashlib.sha256(part).hexdigest()}, data=part, headers={'Content-Type': 'application/octet-stream'})
own.post(f"{API}/admin/books/{b['id']}/complete")
for _ in range(120):
    v = J(own.get(f"{API}/admin/books/{b['id']}"))
    if v.get('state') in ('ready', 'attention_needed', 'failed'):
        break
    time.sleep(2)
mock = next(m for m in v.get('mocks', []))
t0 = time.time(); own.post(API + '/admin/master/status', json={'items': [{'kind': 'book_mock', 'id': mock['id']}], 'to': 'live'})
sid = None
for _ in range(180):
    items = J(own.get(API + '/admin/master/types/neet-ug:mocks/mocks')).get('items', [])
    live = [i for i in items if i.get('kind') == 'set' and i.get('title') == mock.get('label', mock.get('title')) and i.get('status') == 'live']
    m2 = next((m for m in J(own.get(f"{API}/admin/books/{b['id']}")).get('mocks', []) if m['id'] == mock['id']), {})
    if m2.get('set_id') and m2.get('state') == 'published':
        sid = m2['set_id']; break
    time.sleep(1)
publish_secs = round(time.time() - t0, 1)
stu.post(API + '/auth/phone', json={'phone': '6000000933', 'pin': '4821'})
stu.post(f'{API}/sets/{sid}/preflight', json={})
a = J(stu.post(f'{API}/sets/{sid}/start', json={'start_key': 'p35m-' + sha[:12], 'device_checked': True}))
fb = []
for label in ('cold', 'warm'):
    t = time.perf_counter(); r = stu.get(f"{API}/attempts/{a['id']}/assets/pack", stream=True)
    first = next(r.iter_content(1)); first_ms = round((time.perf_counter() - t) * 1000)
    total = len(first) + sum(len(c) for c in r.iter_content(65536)); fb.append({'run': label, 'status': r.status_code, 'first_byte_ms': first_ms, 'total_ms': round((time.perf_counter() - t) * 1000), 'bytes': total})
out = {'measured_at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'where': 'preview (real Emergent storage under neetlive/)', 'questions': 180,
       'publish_secs_click_to_live': publish_secs, 'picture_pack': fb, 'book_bytes': len(raw)}
Path('/app/memory/neetlive/PUBLISH_MEASURE_P35.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out))
stu.post(f"{API}/attempts/{a['id']}/submit", json={'manual': True})
own.post(API + '/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'library'})
print('cleanup', own.post(f"{API}/admin/master/uploads/book/{b['id']}/delete", json={'confirm': 'DELETE'}).status_code)
