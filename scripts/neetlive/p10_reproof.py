"""TEST-ONLY (NeetLive Phase 10, JRN-107/109, REQ-120/122): re-proof on the preview. TEST picture into the own store (sha256), outside
connections "not available" (app-server relays as a TEST student, Rapid Fire doors, CEO APIs), collector empty, IndexNow cron skipped.
Prints statuses / booleans only; the TEST student is marked "Test account" by the owner at the end."""
import hashlib, os, secrets, sys, time
import httpx
from dotenv import dotenv_values, load_dotenv

load_dotenv('/app/backend/.env')
sys.path.insert(0, '/app/backend')
B = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
V = os.environ
import tejas_storage as S  # noqa: E402

blob = b'TEST NeetLive Phase 10 picture ' + secrets.token_bytes(32)
ref = S.put_object(f'tests/TEST_p10_{secrets.token_hex(6)}.bin', blob, 'application/octet-stream')
ref = ref if isinstance(ref, str) else (ref or {}).get('path', '')
back = S.get_object(ref)
back = back[0] if isinstance(back, tuple) else back
print('picture: under neetlive/', str(ref).startswith('neetlive/'), '| sha256 equal', hashlib.sha256(back).hexdigest() == hashlib.sha256(blob).hexdigest(), '| supabase', S.supabase_on())
print('collector address empty', not V.get('JLIVE_COLLECTOR_URL', '').strip(), '| app server empty', not V.get('JEELIVE_APP_API', '').strip(),
      '| rapid fire returns empty', not V.get('RAPID_FIRE_RETURN_URLS', '').strip(), '| IndexNow site empty', not V.get('INDEXNOW_SITE_URL', '').strip())
c = httpx.Client(timeout=30)
phone = '60000' + str(secrets.randbelow(10 ** 5)).zfill(5)
r = c.post(B + '/api/auth/phone/signup', json={'phone': phone, 'pin': '4821', 'confirm_pin': '4821'}); print('TEST student signup', r.status_code)
for m, p in (('GET', '/api/rank/meta'), ('POST', '/api/rank/estimate'), ('GET', '/api/dream'), ('POST', '/api/dream/mocks'), ('POST', '/api/dream/cheered'), ('GET', '/api/mission/me')):
    t = time.monotonic(); r = c.request(m, B + p, json={} if m == 'POST' else None)
    print('relay', m, p, r.status_code, round((time.monotonic() - t) * 1000), 'ms')
print('still signed in /api/auth/me', c.get(B + '/api/auth/me').status_code)
tok = secrets.token_urlsafe(32)[:43]
for m, p, body in (('GET', '/api/rapid-fire/connect?return_to=https%3A%2F%2Fx.test%2Fr&state=' + 'a' * 32 + '&challenge=' + 'b' * 43, None),
                   ('POST', '/api/rapid-fire/exchange', {'code': tok, 'verifier': 'v' * 43, 'return_to': 'https://x.test/r'}), ('POST', '/api/rapid-fire/check', {'links': [tok]})):
    r = c.request(m, B + p, json=body, follow_redirects=False); print('rapid fire', m, p.split('?')[0], r.status_code)
print('rapid fire state (student)', c.get(B + '/api/rapid-fire/state').text[:160])
for p in ('/api/ceo/v1/summary', '/api/ceo/v1/daily', '/api/ceo/v1/funnel', '/api/ceo/v1/retention'):
    print('ceo', p, httpx.get(B + p, headers={'Authorization': 'Bearer ' + secrets.token_urlsafe(24)}).status_code)
sec = V['WEBHOOK_CRON_SECRET']
r = httpx.post(B + '/api/cron/indexnow', json={'event': 'schedule.triggered', 'run_id': 'p10-ix-' + secrets.token_hex(4)}, headers={'Authorization': 'Bearer ' + sec}); print('IndexNow cron', r.status_code)
uid = c.get(B + '/api/auth/me').json()['data']['id']
o = httpx.Client(timeout=30); o.post(B + '/api/auth/login', json={'email': V['ADMIN_EMAIL'], 'password': V['ADMIN_PASSWORD']})
print('TEST student marked test account', o.post(f'{B}/api/admin/students/{uid}/test-account').status_code); o.post(B + '/api/auth/logout')
