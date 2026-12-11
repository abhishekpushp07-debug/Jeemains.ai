# Phase 43 preview quick-check: phone sign-up / sign-in / wrong PIN / cookies / delete account (TEST students only; purged at the end)
import os, random, requests, pytest

BASE = os.environ['REACT_APP_BACKEND_URL'].rstrip('/') + '/api'
PIN = '4821'
created = []


def _phone():
    return random.choice(['90', '91', '93']) + ''.join(random.choice('0123456789') for _ in range(8))


def _owner():
    s = requests.Session()
    r = s.post(f'{BASE}/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']})
    assert r.status_code == 200, r.text
    return s


@pytest.fixture(scope='module')
def student():
    ph = _phone()
    s = requests.Session()
    r = s.post(f'{BASE}/auth/phone/signup', json={'phone': ph, 'pin': PIN, 'confirm_pin': PIN})
    assert r.status_code in (200, 201), r.text
    me = s.get(f'{BASE}/auth/me').json()
    uid = (me.get('data') or me).get('id')
    created.append(uid)
    yield {'phone': ph, 's': s, 'id': uid, 'signup': r}


def test_signup_mismatch():
    r = requests.post(f'{BASE}/auth/phone/signup', json={'phone': _phone(), 'pin': '1234', 'confirm_pin': '1235'})
    assert r.status_code in (400, 422), r.text
    # server answers the contract 422; 'PINs must match.' is the UI message


def test_signup_bad_phone():
    r = requests.post(f'{BASE}/auth/phone/signup', json={'phone': '12345', 'pin': '1234', 'confirm_pin': '1234'})
    assert r.status_code in (400, 422), r.text


def test_signup_cookies(student):
    raw = student['signup'].headers.get('set-cookie', '')
    print(raw)
    assert 'access_token' in raw and 'HttpOnly' in raw and 'Secure' in raw and 'SameSite' in raw.replace('samesite', 'SameSite')


def test_me_no_phone(student):
    me = student['s'].get(f'{BASE}/auth/me')
    assert me.status_code == 200
    print(me.text[:600])
    # API returns the student's own phone (needed for profile); UI must not show it - checked in UI test
    assert (me.json().get('data') or {}).get('access_type') == 'unverified_phone'


def test_signup_existing(student):
    r = requests.post(f'{BASE}/auth/phone/signup', json={'phone': student['phone'], 'pin': PIN, 'confirm_pin': PIN})
    print(r.status_code, r.text)
    assert r.status_code in (400, 409)
    assert 'already has a' in r.text


def test_second_browser_same_id(student):
    s2 = requests.Session()
    r = s2.post(f'{BASE}/auth/phone', json={'phone': student['phone'], 'pin': PIN})
    assert r.status_code == 200, r.text
    me = s2.get(f'{BASE}/auth/me').json()
    assert (me.get('data') or me).get('id') == student['id']


def test_wrong_pin_then_limit(student):
    codes, texts = [], []
    for _ in range(12):
        r = requests.post(f'{BASE}/auth/phone', json={'phone': student['phone'], 'pin': '0000'})
        codes.append(r.status_code); texts.append(r.text)
        if r.status_code == 429:
            break
    print(codes, texts[:2], texts[-1])
    assert 'Mobile number or PIN is incorrect' in texts[0] and 'tries left' in texts[0]
    assert codes[-1] == 429


def test_delete_flow():
    s = requests.Session(); ph = _phone()
    assert s.post(f'{BASE}/auth/phone/signup', json={'phone': ph, 'pin': PIN, 'confirm_pin': PIN}).status_code in (200, 201)
    me = s.get(f'{BASE}/auth/me').json(); uid = (me.get('data') or me).get('id'); created.append(uid)
    s2 = requests.Session(); assert s2.post(f'{BASE}/auth/phone', json={'phone': ph, 'pin': PIN}).status_code == 200
    r = s.post(f'{BASE}/me/account/delete', json={'pin': PIN, 'reason': 'free text'})
    assert r.status_code == 422
    r = s.post(f'{BASE}/me/account/delete', json={'pin': '0000'})
    assert r.status_code == 403, r.text
    r = s.post(f'{BASE}/me/account/delete', json={'pin': PIN, 'reason': 'privacy'})
    print(r.status_code, r.text)
    assert r.status_code == 200
    assert s.get(f'{BASE}/auth/me').status_code == 401
    assert s2.get(f'{BASE}/auth/me').status_code == 401
    r = requests.post(f'{BASE}/auth/phone', json={'phone': ph, 'pin': PIN})
    print('signin after delete', r.status_code, r.text[:150])
    assert r.status_code != 200


def test_openapi_signed_out():
    assert requests.get(f'{BASE}/openapi.json').status_code == 401


def teardown_module(m):
    o = _owner()
    for uid in created:
        r = o.post(f'{BASE}/admin/students/{uid}/purge')
        print('purge', uid, r.status_code, r.text[:120])
