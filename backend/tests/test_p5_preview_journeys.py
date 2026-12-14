"""TEST-ONLY NeetLive Phase 5 preview journeys (public URL): JRN-49 staff login new/old, JRN-51 TEST student signup,
JRN-56 cron secret, route contract (openapi 480/522), health. Secrets are read from files and never printed."""
import os, random, re
from pathlib import Path
import pytest, requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL') or re.search(r'REACT_APP_BACKEND_URL=(\S+)', Path('/app/frontend/.env').read_text()).group(1)
BASE_URL = BASE_URL.rstrip('/')
ORIGIN = {'Origin': BASE_URL}


def _cred():
    t = Path('/app/memory/test_credentials.md').read_text()
    return re.search(r'Email: `([^`]+)`', t).group(1), re.search(r'Password: `([^`]+)`', t).group(1)


def _env(name):
    for l in Path('/app/backend/.env').read_text().splitlines():
        if l.startswith(name + '='):
            return l.split('=', 1)[1].strip().strip('"').strip("'")
    return ''


@pytest.fixture(scope='module')
def owner():
    s = requests.Session(); s.headers.update(ORIGIN)
    em, pw = _cred()
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': em, 'password': pw})
    assert r.status_code == 200, r.status_code
    assert 'access_token' in s.cookies
    return s


# health + route contract
def test_health():
    r = requests.get(f'{BASE_URL}/api/health')
    assert r.status_code == 200


def test_openapi_signed_out_401():
    assert requests.get(f'{BASE_URL}/api/openapi.json', headers=ORIGIN).status_code == 401


def test_openapi_owner_480_522(owner):
    r = owner.get(f'{BASE_URL}/api/openapi.json')
    assert r.status_code == 200
    paths = r.json()['paths']
    ops = sum(1 for p in paths.values() for m in p if m in ('get', 'post', 'put', 'patch', 'delete', 'head', 'options'))
    print('paths', len(paths), 'ops', ops)
    assert (len(paths), ops) == (480, 522)


# JRN-49
def test_owner_me_role(owner):
    r = owner.get(f'{BASE_URL}/api/auth/me')
    assert r.status_code == 200
    d = r.json()['data']; u = d.get('user', d)
    assert u.get('role') in ('owner', 'super_admin', 'admin'), u.get('role')


def test_old_login_refused_no_session():
    if not Path('/root/p2/old_secrets').exists():
        pytest.skip('old secrets deleted in Phase 10 (last refusal measured then)')
    em = Path('/root/p2/old_secrets/admin_email_old').read_text().strip()
    pw = Path('/root/p2/old_secrets/admin_password_old').read_text().strip()
    s = requests.Session(); s.headers.update(ORIGIN)
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': em, 'password': pw})
    assert r.status_code == 401, r.status_code
    assert 'access_token' not in s.cookies
    assert s.get(f'{BASE_URL}/api/auth/me').status_code == 401


# JRN-56
def test_cron_right_secret_2xx():
    r = requests.post(f'{BASE_URL}/api/cron/maintenance', headers={'Authorization': 'Bearer ' + _env('WEBHOOK_CRON_SECRET')},
                      json={'event': 'schedule.triggered', 'run_id': 'TEST_p5_tester'})
    print('cron', r.status_code)
    assert 200 <= r.status_code < 300


def test_cron_wrong_secret_401():
    r = requests.post(f'{BASE_URL}/api/cron/maintenance', headers={'Authorization': 'Bearer ' + 'w' * 40},
                      json={'event': 'schedule.triggered', 'run_id': 'TEST_p5_wrong'})
    assert r.status_code == 401


# JRN-51
STATE = {}


def test_student_signup_signin_mark_test(owner):
    phone = '60000' + ''.join(random.choice('0123456789') for _ in range(5))
    pin = '%04d' % random.randint(1000, 9999)
    s = requests.Session(); s.headers.update(ORIGIN)
    r = s.post(f'{BASE_URL}/api/auth/phone/signup', json={'phone': phone, 'pin': pin, 'confirm_pin': pin})
    print('signup', r.status_code, 'phone 60000*****')
    assert r.status_code == 200, r.text[:200]
    me = s.get(f'{BASE_URL}/api/auth/me'); assert me.status_code == 200
    d = me.json()['data']; u = d.get('user', d); sid = u['id']; STATE['sid'] = sid
    assert u.get('role') == 'student'
    s2 = requests.Session(); s2.headers.update(ORIGIN)
    r = s2.post(f'{BASE_URL}/api/auth/phone', json={'phone': phone, 'pin': pin})
    assert r.status_code == 200
    d2 = s2.get(f'{BASE_URL}/api/auth/me').json()['data']; assert d2.get('user', d2)['id'] == sid
    r = owner.post(f'{BASE_URL}/api/admin/students/{sid}/test-account')
    assert r.status_code == 200 and r.json()['data']['test_account'] is True
    Path('/tmp/p5_student.txt').write_text(f'{phone}\n{pin}\n{sid}\n')
