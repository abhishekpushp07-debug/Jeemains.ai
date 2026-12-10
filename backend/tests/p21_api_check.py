"""TEST-ONLY (NeetLive Phase 21, JRN-178/180/181 API part): reads the preview DB through the API only (no writes).
Owner + TEST student sign in; secrets come from backend .env / process env, never printed."""
import json, subprocess
import httpx

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
pid = subprocess.check_output(['pgrep', '-f', 'uvicorn server:app']).split()[0].decode()
ENV = {k: v.strip().strip('"') for k, v in (l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l)}
ENV.update(dict(x.split('=', 1) for x in open(f'/proc/{pid}/environ').read().split('\0') if '=' in x))
out = {}


def J(r):
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'error' in d else d


own, stu = httpx.Client(base_url=BASE), httpx.Client(base_url=BASE)
out['owner_login'] = own.post('/api/auth/login', json={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']}).status_code
out['student_login'] = stu.post('/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'}).status_code
cat = J(own.get('/api/admin/catalog'))
out['master_cards'] = [(e['slug'], e['color'], e['shown'], [s['name'] for s in e['sections']]) for e in cat['items']]
out['student_catalog'] = [e['slug'] for e in J(stu.get('/api/catalog/exams'))['items']]
out['owner_catalog'] = [e['slug'] for e in J(own.get('/api/catalog/exams'))['items']]
out['student_hubs'] = {s: stu.get(f'/api/catalog/exams/{s}').status_code for s in ('neet-ug', 'jee-main', 'bitsat', 'comedk')}
n = J(stu.get('/api/catalog/exams/neet-ug'))
out['neet_hub'] = (n['name'], n['subjects'], [s['slug'] for s in n['sections']])
r = stu.get('/api/series'); out['series_public'] = (r.status_code, [x.get('id') for x in (J(r) or {}).get('items', [])] if r.status_code == 200 else None)
print(json.dumps(out, indent=1))
