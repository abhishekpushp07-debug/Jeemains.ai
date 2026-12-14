import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
# Phase 83 Witcircle feed v1 on the PREVIEW (feed Off, no WITCIRCLE_FEED_KEY): every door 503 {off:true}; owner card; openapi.
# Read-only except the off-request log rows the server itself writes; never PUTs on=true.
import os
import time
import uuid

import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
OWNER = {'email': 'preview-owner@neetlive.ai', 'password': os.environ['ADMIN_PASSWORD']}
STUDENT = {'phone': '6000000933', 'pin': '4821'}
FEEDS = ['papers', 'series', 'catalogue', 'score650', 'high-chance', 'chapter-wise', 'choice', 'misfire', 'keys', 'results', 'rank',
         'matched', 'matched-cards', 'pictures']
DOORS = ['/api/feed/v1'] + [f'/api/feed/v1/{f}' for f in FEEDS] + ['/api/media/feed/v1/' + 'a' * 64 + '.png', '/api/media/feed/v1/' + '0123abcd' * 8 + '.png']


def sig_headers():
    return {'X-Feed-Timestamp': str(int(time.time())), 'X-Feed-Nonce': uuid.uuid4().hex, 'X-Feed-Signature': 'f' * 64}


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/login', json=OWNER)
    if r.status_code != 200:
        pytest.skip(f'owner login failed {r.status_code}')
    return s


@pytest.fixture(scope='module')
def student():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/phone', json=STUDENT)
    if r.status_code != 200:
        pytest.skip(f'student login failed {r.status_code}')
    return s


def assert_off(r, door):
    assert r.status_code == 503, (door, r.status_code, r.text[:120])
    assert r.json() == {'off': True}, (door, r.text[:120])


@pytest.mark.parametrize('door', DOORS)
def test_door_off_unsigned_and_signed(door):
    assert_off(requests.get(f'{BASE_URL}{door}', params={'cursor': '0'} if '/feed/v1/' in door and 'media' not in door else None), door)
    assert_off(requests.get(f'{BASE_URL}{door}', headers=sig_headers()), door)


@pytest.mark.parametrize('door', DOORS)
def test_door_off_with_sessions(door, owner, student):
    for s in (owner, student):
        assert_off(s.get(f'{BASE_URL}{door}', headers=sig_headers()), door)


def test_unknown_feed_and_bad_names():
    r = requests.get(f'{BASE_URL}/api/feed/v1/nosuchfeed')
    assert_off(r, 'nosuchfeed')
    r = requests.get(f'{BASE_URL}/api/feed/v1/BAD_NAME')
    assert r.status_code in (422, 503, 404) and 'items' not in r.text, (r.status_code, r.text[:120])
    r = requests.get(f'{BASE_URL}/api/media/feed/v1/xyz.png')
    assert r.status_code in (404, 422) and 'image' not in r.headers.get('content-type', ''), r.status_code


def test_owner_card(owner):
    r = owner.get(f'{BASE_URL}/api/admin/witcircle-feed')
    assert r.status_code == 200, r.text[:200]
    d = r.json()
    d = d.get('data', d)
    assert d['on'] is False and d['key_set'] is False
    assert 'errors_24h' in d and 'log' in d and isinstance(d['log'], list)
    assert d['feeds'] == FEEDS and d['version'] == 'v1'
    for row in d['log']:
        assert set(row) <= {'at', 'door', 'cursor', 'count', 'outcome', 'ms'}, row


def test_owner_card_student_403_anon_401(student):
    assert student.get(f'{BASE_URL}/api/admin/witcircle-feed').status_code == 403
    assert student.put(f'{BASE_URL}/api/admin/witcircle-feed', json={'on': True}).status_code == 403
    assert requests.get(f'{BASE_URL}/api/admin/witcircle-feed').status_code == 401
    assert requests.put(f'{BASE_URL}/api/admin/witcircle-feed', json={'on': True}).status_code == 401


def test_owner_put_off_idempotent_and_validation(owner):
    r = owner.put(f'{BASE_URL}/api/admin/witcircle-feed', json={'on': False})
    assert r.status_code == 200, r.text[:200]
    d = r.json(); d = d.get('data', d)
    assert d['on'] is False and d['key_set'] is False
    assert owner.put(f'{BASE_URL}/api/admin/witcircle-feed', json={'on': 'maybe'}).status_code == 422
    assert owner.put(f'{BASE_URL}/api/admin/witcircle-feed', json={}).status_code == 422
    g = owner.get(f'{BASE_URL}/api/admin/witcircle-feed').json()
    assert g.get('data', g)['on'] is False
    assert_off(requests.get(f'{BASE_URL}/api/feed/v1/papers'), 'papers after PUT off')


def test_openapi(owner):
    assert requests.get(f'{BASE_URL}/api/openapi.json').status_code == 401
    r = owner.get(f'{BASE_URL}/api/openapi.json')
    assert r.status_code == 200
    paths = r.json()['paths']
    for p in ('/api/feed/v1', '/api/feed/v1/{feed}', '/api/media/feed/v1/{name}', '/api/admin/witcircle-feed'):
        assert p in paths, p
