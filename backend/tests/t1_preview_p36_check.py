# T1 Phase 36 preview read-only checks: switch Off for students, owner eye label state, fixture Live, routes count, S1 headers via ingress
import os, json, requests
from pathlib import Path

env = dict(l.split('=', 1) for l in Path('/app/backend/.env').read_text().splitlines() if '=' in l and not l.startswith('#'))
fe = dict(l.split('=', 1) for l in Path('/app/frontend/.env').read_text().splitlines() if '=' in l)
BASE = fe['REACT_APP_BACKEND_URL'].strip().strip('"').rstrip('/')
EMAIL, PW = env['ADMIN_EMAIL'].strip().strip('"'), env['ADMIN_PASSWORD'].strip().strip('"')
R = []
def check(n, ok, info=''):
    R.append((n, bool(ok))); print(('PASS ' if ok else 'FAIL ') + n, '' if ok else str(info)[:300])

own = requests.Session(); r = own.post(f'{BASE}/api/auth/login', json={'email': EMAIL, 'password': PW})
check('owner login', r.status_code == 200, r.status_code)
o = own.get(f'{BASE}/api/openapi.json')
if o.status_code == 200:
    d = o.json(); ops = sum(1 for p in d['paths'].values() for m in p if m in ('get', 'post', 'put', 'patch', 'delete'))
    print('paths', len(d['paths']), 'ops', ops); check('routes 493/536', (len(d['paths']), ops) == (493, 536), (len(d['paths']), ops))
check('openapi signed out 401', requests.get(f'{BASE}/api/openapi.json').status_code == 401)
sec = own.get(f'{BASE}/api/admin/catalog/sections/neet-ug:chapters')
print('section', sec.status_code, sec.text[:200])
stu = requests.Session(); r = stu.post(f'{BASE}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'})
check('student login', r.status_code == 200, (r.status_code, r.text[:100]))
hub = stu.get(f'{BASE}/api/catalog/exams/neet-ug').json(); hub = hub.get('data', hub)
ids = [s.get('id') for s in hub.get('sections', [])]; print('hub sections', ids)
check('student hub has no chapters card', 'neet-ug:chapters' not in ids, ids)
cat = stu.get(f'{BASE}/api/exam-navigation/neet-ug/catalogue', params={'kind': 'chapters'})
check('student chapters catalogue 404', cat.status_code == 404, (cat.status_code, cat.text[:120]))
mine = stu.get(f'{BASE}/api/my/sets', params={'exam': 'NEET UG'}).json()
check('fixture visible to student', 'TEST_NEET_FIXTURE_MOCK_1' in json.dumps(mine))
fx = own.get(f'{BASE}/api/admin/sets/TEST_NEET_FIXTURE_MOCK_1')
if fx.status_code == 200:
    f = fx.json(); f = f.get('data', f)
    check('fixture Live 180 q', f.get('status') == 'published' and len(f.get('questions', [])) == 180, (f.get('status'), len(f.get('questions', []))))
else:
    print('admin set get', fx.status_code)
ms = own.get(f'{BASE}/api/admin/master/types/neet-ug:mocks/mocks')
if ms.status_code == 200:
    it = [i for i in ms.json().get('items', []) if i.get('id') == 'TEST_NEET_FIXTURE_MOCK_1']
    print('master mocks fixture', [(i.get('status'), i.get('questions') or i.get('question_count')) for i in it])
# ingress header for a student private endpoint
h = stu.get(f'{BASE}/api/my/sets', params={'exam': 'NEET UG'})
print('ingress cache-control', h.headers.get('cache-control'), 'cf', h.headers.get('cf-cache-status'))
print(f'TOTAL {len(R)} PASS {sum(o for _, o in R)}')
