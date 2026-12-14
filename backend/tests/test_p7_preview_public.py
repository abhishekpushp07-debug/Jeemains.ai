# NeetLive Phase 7 preview checks (public URL): Rapid Fire doors 503, CEO 503, student 410, relays 503 stay signed in, owner openapi count
import os, re, secrets, pytest, requests

BASE = os.environ.get('REACT_APP_BACKEND_URL') or [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL=')][0]
BASE = BASE.rstrip('/')
CREDS = open('/app/memory/test_credentials.md').read()
OWNER_EMAIL = re.search(r'Email: `([^`]+)`', CREDS).group(1)
OWNER_PW = re.search(r'Password: `([^`]+)`', CREDS).group(1)
PHONE_RE = re.compile(r'(\+?91)?[6-9]\d{9}')


@pytest.fixture(scope='module')
def student():
    s = requests.Session(); s.headers['Origin'] = BASE
    r = s.post(f'{BASE}/api/auth/phone', json={'phone': '6000000921', 'pin': '4821'}, timeout=20)
    if r.status_code != 200:
        pytest.skip(f'student login {r.status_code}')
    return s


@pytest.fixture(scope='module')
def owner():
    s = requests.Session(); s.headers['Origin'] = BASE
    r = s.post(f'{BASE}/api/auth/login', json={'email': OWNER_EMAIL, 'password': OWNER_PW}, timeout=20)
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    return s


# JRN-74 Rapid Fire doors
def test_rf_connect_503():
    r = requests.get(f'{BASE}/api/rapid-fire/connect', params={'return_to': 'https://x.test/r', 'state': 'a' * 32, 'challenge': 'b' * 43}, allow_redirects=False, timeout=20)
    assert r.status_code == 503 and 'not available' in r.text, (r.status_code, r.text[:120])


@pytest.mark.parametrize('p,body', [('/api/rapid-fire/exchange', {'code': secrets.token_urlsafe(32), 'verifier': 'v' * 43, 'return_to': 'https://x.test/r'}),
                                    ('/api/rapid-fire/check', {'links': [secrets.token_urlsafe(32)]})])
def test_rf_post_503(p, body):
    r = requests.post(f'{BASE}{p}', json=body, headers={'Origin': BASE}, timeout=20)
    assert r.status_code == 503 and 'not available' in r.text, (p, r.status_code, r.text[:120])


# JRN-76 CEO
@pytest.mark.parametrize('p', ['/api/ceo/v1/summary', '/api/ceo/signups'])
@pytest.mark.parametrize('auth', [None, 'Bearer ' + 'm' * 40])
def test_ceo_503(owner, p, auth):
    h = {'Authorization': auth} if auth else {}
    r = owner.get(f'{BASE}{p}', headers=h, timeout=20)
    assert r.status_code == 503, (p, r.status_code, r.text[:120])
    assert not PHONE_RE.search(r.text), 'phone-like number in body'


# JRN-80 student AI solving
def test_student_solutions_410(student):
    r = student.post(f'{BASE}/api/attempts/x/solutions/y', json={}, timeout=20)
    assert r.status_code == 410, (r.status_code, r.text[:120])


# JRN-72 relays on preview: 503 and student stays signed in
@pytest.mark.parametrize('m,p', [('GET', '/api/rank/meta'), ('POST', '/api/rank/estimate'), ('GET', '/api/dream'), ('GET', '/api/mission/me')])
def test_relays_503_signed_in(student, m, p):
    r = student.request(m, f'{BASE}{p}', json={} if m == 'POST' else None, timeout=20)
    assert r.status_code == 503, (p, r.status_code, r.text[:120])
    assert r.elapsed.total_seconds() < 2.5
    assert student.get(f'{BASE}/api/auth/me', timeout=20).status_code == 200


# Regression owner openapi
def test_owner_openapi(owner):
    r = owner.get(f'{BASE}/api/openapi.json', timeout=30)
    assert r.status_code == 200
    paths = r.json()['paths']
    ops = sum(1 for v in paths.values() for k in v if k in ('get', 'post', 'put', 'patch', 'delete'))
    print('OPENAPI', len(paths), ops)
    assert (len(paths), ops) == (480, 522)
