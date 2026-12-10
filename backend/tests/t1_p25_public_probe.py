"""TEST-ONLY T1 Phase 25 public probe (read-only + held routes): openapi route count, hold 503 on the running server, health speed.
Run: cd /app/backend && python tests/t1_p25_public_probe.py   (no writes; publish/regrade target a non-existent set id and are stopped by the hold)
"""
import os, re, statistics, time
import requests
from pathlib import Path

env = Path('/app/frontend/.env').read_text()
BASE = re.search(r'REACT_APP_BACKEND_URL=(\S+)', env).group(1).rstrip('/')
cred = Path('/app/memory/test_credentials.md').read_text()
EMAIL = re.search(r'Email: `([^`]+)`', cred).group(1); PW = re.search(r'Password: `([^`]+)`', cred).group(1)
s = requests.Session()
r = s.post(f'{BASE}/api/auth/login', json={'email': EMAIL, 'password': PW}); print('login', r.status_code, 'cookie access_token' , 'access_token' in s.cookies)
o = s.get(f'{BASE}/api/openapi.json'); d = o.json()
paths = d.get('paths', {}); ops = sum(len([m for m in v if m in ('get', 'post', 'put', 'patch', 'delete')]) for v in paths.values())
print('openapi', o.status_code, 'paths', len(paths), 'ops', ops)
print('openapi signed out', requests.get(f'{BASE}/api/openapi.json').status_code)
for path in ('/api/studio/sets/TEST_T1_NOPE/publish', '/api/studio/sets/TEST_T1_NOPE/regrade'):
    r = s.post(BASE + path, json={'confirm': True, 'note': 'TEST T1 hold probe only'})
    print('held', path, r.status_code, r.headers.get('X-Tejas-Safety-Hold'), r.headers.get('Retry-After'))
r = s.put(f'{BASE}/api/studio/sets/TEST_T1_NOPE/questions/x', json={'disposition': 'nta_magic', 'review_note': 'TEST'})
print('unknown disposition PUT (no set)', r.status_code)
t = []
for _ in range(15):
    a = time.perf_counter(); requests.get(f'{BASE}/api/health'); t.append((time.perf_counter() - a) * 1000)
print('public health median ms', round(statistics.median(t), 1))
