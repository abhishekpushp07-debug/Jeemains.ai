"""TEST-ONLY (NeetLive Phase 10, JRN-108 / REQ-121): last refusal checks with the old secrets on the preview, before /root/p2/old_secrets is deleted.
Old JWT session (the owner's fresh token re-signed with the old secret), old staff login, an old-key media link. Prints statuses only."""
import base64, hashlib, hmac, secrets, time
import httpx, jwt
from dotenv import dotenv_values

B = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/'); V = dotenv_values('/app/backend/.env')
OLD = {n: open(f'/root/p2/old_secrets/{n}').read().strip() for n in ('jwt_old', 'admin_email_old', 'admin_password_old')}
assert OLD['jwt_old'] != V['JWT_SECRET']
c = httpx.Client(timeout=30)
r = c.post(B + '/api/auth/login', json={'email': V['ADMIN_EMAIL'], 'password': V['ADMIN_PASSWORD']}); print('new staff login', r.status_code)
tok = c.cookies.get('access_token')
claims = jwt.decode(tok, options={'verify_signature': False})
forged = jwt.encode(claims, OLD['jwt_old'], algorithm='HS256')
print('fresh session /api/auth/me', httpx.get(B + '/api/auth/me', cookies={'access_token': tok}).status_code)
print('old-secret session /api/auth/me', httpx.get(B + '/api/auth/me', cookies={'access_token': forged}).status_code)
print('old-secret session owner route', httpx.get(B + '/api/admin/machine/status', cookies={'access_token': forged}).status_code)
for label, e, p in (('old email + old password', OLD['admin_email_old'], OLD['admin_password_old']), ('new email + old password', V['ADMIN_EMAIL'], OLD['admin_password_old'])):
    print(label, httpx.post(B + '/api/auth/login', json={'email': e, 'password': p}).status_code)


def link(secret, pack, exp):
    key = hashlib.sha256(b'tejas-media-v1:' + secret.encode()).digest()
    raw = hmac.new(key, f'{pack}.0.12.1.{exp}'.encode(), hashlib.sha256).digest()
    return f'{B}/api/media/pack/{pack}/0-12-1-{exp}-{base64.urlsafe_b64encode(raw[:16]).decode().rstrip("=")}.bin'


pack, exp = secrets.token_hex(32), (int(time.time()) // 86400 + 2) * 86400
for label, s in (('old-key media link', OLD['jwt_old']), ('new-key media link (same unknown pack)', V['JWT_SECRET'])):
    r = httpx.get(link(s, pack, exp)); print(label, r.status_code, r.text[:90].replace('\n', ' '))
c.post(B + '/api/auth/logout'); print('logout done')
