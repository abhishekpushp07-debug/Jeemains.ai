"""TEST-ONLY Phase 10 (T1): read every readable switch in SWITCH_LEDGER with the owner session (GET only). Prints values only."""
import requests
from dotenv import dotenv_values
E = dotenv_values('/app/backend/.env'); B = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
s = requests.Session(); h = {'Origin': B}
print('login', s.post(B + '/api/auth/login', json={'email': E['ADMIN_EMAIL'], 'password': E['ADMIN_PASSWORD']}, headers=h, timeout=20).status_code)
for p, keys in (('/api/app-first', ['on']), ('/api/admin/matched/card-ai-students', ['on']), ('/api/admin/matched/yaad', ['on']),
                ('/api/admin/one-solution', ['on']), ('/api/rapid-fire/state', ['one_sign_in']), ('/api/admin/seo', ['google_pages', 'pyq'])):
    r = s.get(B + p, timeout=20); d = (r.json() or {}).get('data') or {}
    print(p, r.status_code, {k: d.get(k) for k in keys})
s.post(B + '/api/auth/logout', headers=h, timeout=20)
