"""TEST-ONLY Phase 10 (T1): health, owner openapi counts, JRN-108 old-staff-login refusal (one wrong password for the current email),
old_secrets folder gone, isolated DBs all listed in kept_test_dbs.txt. Prints statuses / counts only (no secrets)."""
import os, secrets, requests
from pymongo import MongoClient
from dotenv import dotenv_values

E = dotenv_values('/app/backend/.env'); F = dotenv_values('/app/frontend/.env')
BASE = F['REACT_APP_BACKEND_URL'].rstrip('/')
s = requests.Session()
print('health', s.get(BASE + '/api/health', timeout=20).status_code)
print('openapi signed out', s.get(BASE + '/api/openapi.json', timeout=20).status_code)
print('old_secrets folder exists', os.path.exists('/root/p2/old_secrets'))
# JRN-108: any non-current password for the current staff email -> 401 (single attempt, far below the 10-try lock)
bad = 'TEST_old_' + secrets.token_urlsafe(12)
assert bad != E['ADMIN_PASSWORD']
r = requests.post(BASE + '/api/auth/login', json={'email': E['ADMIN_EMAIL'], 'password': bad}, headers={'Origin': BASE}, timeout=20)
print('current email + non-current password', r.status_code, 'set-cookie access_token', 'access_token' in r.headers.get('set-cookie', ''))
r = s.post(BASE + '/api/auth/login', json={'email': E['ADMIN_EMAIL'], 'password': E['ADMIN_PASSWORD']}, headers={'Origin': BASE}, timeout=20)
sc = r.headers.get('set-cookie', '')
print('current staff login', r.status_code, '| httponly', 'httponly' in sc.lower())
o = s.get(BASE + '/api/openapi.json', timeout=30).json()
print('openapi paths', len(o['paths']), 'ops', sum(len([m for m in v if m in ('get', 'post', 'put', 'patch', 'delete')]) for v in o['paths'].values()))
s.post(BASE + '/api/auth/logout', headers={'Origin': BASE}, timeout=20)
names = [n for n in MongoClient(E['MONGO_URL']).list_database_names() if n.startswith('tejas_isolated_')]
kept = {l.split()[0] for l in open('/root/p2/kept_test_dbs.txt') if l.strip()}
print('isolated dbs', len(names), 'unlisted', len([n for n in names if n not in kept]), 'kept lines', len(kept))
