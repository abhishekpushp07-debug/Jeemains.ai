# Phase 113 NeetLive Rapid Fire doors: read-only preview checks (no key is ever created here)
import os
import secrets
import requests
import pytest
from urllib.parse import urlparse, parse_qs

BASE_URL = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0].rstrip('/')
RET = 'https://jeelive-mobile.emergent.host/api/arena/neetlive-signin'
CH = secrets.token_urlsafe(32)[:43]
ST = 'state-0123456789abcdef'


def _env_ok(j):
    return set(j) >= {'data', 'error', 'meta'}


def test_state_envelope():
    r = requests.get(f'{BASE_URL}/api/rapid-fire/state', timeout=20)
    assert r.status_code == 200
    j = r.json()
    assert _env_ok(j) and j['error'] is None
    assert j['data']['ok'] is True and isinstance(j['data']['one_sign_in'], bool)


@pytest.mark.parametrize('door,body', [('check', {'links': ['x']}),
                                       ('exchange', {'code': 'a' * 43, 'verifier': 'b' * 43, 'return_to': RET})])
def test_no_key_503(door, body):
    r = requests.post(f'{BASE_URL}/api/rapid-fire/{door}', json=body, timeout=20)
    assert r.status_code == 503, r.text
    j = r.json()
    assert _env_ok(j) and j['data'] is None
    assert 'Rapid Fire is not available right now.' in str(j['error'])


def test_no_key_503_with_app_server_key_header():
    # Even a bogus/any relay header must not open the doors without a Rapid Fire key
    r = requests.post(f'{BASE_URL}/api/rapid-fire/check', json={'links': ['x']}, headers={'X-JL-Relay': 'z' * 43}, timeout=20)
    assert r.status_code == 503


def test_no_key_503_bad_body_not_read():
    r = requests.post(f'{BASE_URL}/api/rapid-fire/check', data='not json', headers={'Content-Type': 'application/json'}, timeout=20)
    assert r.status_code == 503


def test_admin_keys_signed_out():
    r = requests.get(f'{BASE_URL}/api/admin/rapid-fire-keys', timeout=20)
    assert r.status_code == 401
    assert _env_ok(r.json())


def test_admin_keys_student_403():
    s = requests.Session()
    lr = s.post(f'{BASE_URL}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'}, timeout=20)
    if lr.status_code != 200:
        pytest.skip(f'student login {lr.status_code}')
    assert s.get(f'{BASE_URL}/api/admin/rapid-fire-keys', timeout=20).status_code == 403
    assert s.post(f'{BASE_URL}/api/admin/rapid-fire-keys', json={}, timeout=20).status_code == 403
    # signed-in student, no key -> connect still guest=1 (no code minted)
    r = s.get(f'{BASE_URL}/api/rapid-fire/connect', params={'return_to': RET, 'state': ST, 'challenge': CH}, allow_redirects=False, timeout=20)
    assert r.status_code == 302 and 'guest=1' in r.headers['location'] and 'code=' not in r.headers['location']


def test_admin_keys_owner_read():
    s = requests.Session()
    lr = s.post(f'{BASE_URL}/api/auth/login', json={'email': 'preview-owner@neetlive.ai', 'password': 'Nl-Z39OpybLpMPfGHFyyN33jAm2'}, timeout=20)
    assert lr.status_code == 200
    r = s.get(f'{BASE_URL}/api/admin/rapid-fire-keys', timeout=20)
    assert r.status_code == 200
    d = r.json()['data']
    assert d['active'] == 0 and d['max_active'] == 2
    assert set(d['meter']) == {'exchange', 'check', 'push'}
    assert all('hash' not in k and 'sealed' not in k for k in d['keys'])


def test_connect_builtin_guest():
    r = requests.get(f'{BASE_URL}/api/rapid-fire/connect', params={'return_to': RET, 'state': ST, 'challenge': CH}, allow_redirects=False, timeout=20)
    assert r.status_code == 302
    loc = r.headers['location']
    assert loc.startswith(RET + '?')
    q = parse_qs(urlparse(loc).query)
    assert q == {'guest': ['1'], 'state': [ST]}
    assert 'no-store' in r.headers.get('cache-control', '')


@pytest.mark.parametrize('prompt', ['login', 'signup'])
def test_connect_prompt_no_key_guest(prompt):
    r = requests.get(f'{BASE_URL}/api/rapid-fire/connect', params={'return_to': RET, 'state': ST, 'challenge': CH, 'prompt': prompt}, allow_redirects=False, timeout=20)
    assert r.status_code == 302
    print(prompt, r.headers['location'])


@pytest.mark.parametrize('rt', ['https://evil.example/api/arena/neetlive-signin', RET + '/', RET + '?x=1',
                                'https://jeelive-mobile.emergent.host/api/arena/signin', 'http://jeelive-mobile.emergent.host/api/arena/neetlive-signin'])
def test_connect_other_return_400(rt):
    r = requests.get(f'{BASE_URL}/api/rapid-fire/connect', params={'return_to': rt, 'state': ST, 'challenge': CH}, allow_redirects=False, timeout=20)
    assert r.status_code == 400


@pytest.mark.parametrize('st,ch', [('short', CH), (ST, 'x' * 42), (ST, 'x' * 44), ('bad state!!!!!!!!!!', CH)])
def test_connect_bad_state_challenge_400(st, ch):
    r = requests.get(f'{BASE_URL}/api/rapid-fire/connect', params={'return_to': RET, 'state': st, 'challenge': ch}, allow_redirects=False, timeout=20)
    assert r.status_code == 400
