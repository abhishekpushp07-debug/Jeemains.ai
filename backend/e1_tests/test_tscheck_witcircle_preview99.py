import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
# Phase 99 preview: feed + sandbox doors off with no keys; owner card 'not set'; student 403; pings Off.
import time
import uuid

import httpx
import pytest

API = 'http://localhost:8001/api'
OWNER = {'email': 'preview-owner@neetlive.ai', 'password': os.environ['ADMIN_PASSWORD']}
STUDENT = {'phone': '6000000933', 'pin': '4821'}
FEEDS = ['papers', 'series', 'catalogue', 'score650', 'high-chance', 'chapter-wise', 'choice', 'misfire', 'keys', 'results', 'rank',
         'matched', 'matched-cards', 'pictures', 'students']


def hdr(sandbox=False):
    h = {'X-Feed-Timestamp': str(int(time.time())), 'X-Feed-Nonce': uuid.uuid4().hex, 'X-Feed-Signature': 'f' * 64}
    if sandbox:
        h['X-Feed-Sandbox'] = '1'
    return h


@pytest.fixture(scope='module')
def owner():
    c = httpx.Client(timeout=30)
    r = c.post(f'{API}/auth/login', json=OWNER)
    assert r.status_code == 200, r.text[:200]
    c.headers['Cookie'] = '; '.join(f'{k}={v}' for k, v in r.cookies.items())
    return c


@pytest.mark.parametrize('sandbox', [False, True])
@pytest.mark.parametrize('door', [''] + ['/' + f for f in FEEDS])
def test_doors_off(door, sandbox):
    r = httpx.get(f'{API}/feed/v1{door}', params={'cursor': 0, 'limit': 5}, headers=hdr(sandbox), timeout=30)
    assert r.status_code == 503 and r.json() == {'off': True}, (r.status_code, r.text[:200])


def test_no_headers_off():
    r = httpx.get(f'{API}/feed/v1/students', timeout=30)
    assert r.status_code == 503 and r.json() == {'off': True}


def test_owner_card(owner):
    r = owner.get(f'{API}/admin/witcircle-feed')
    assert r.status_code == 200, r.text[:200]
    d = r.json()['data']
    print({k: d.get(k) for k in ('health', 'lag_seconds', 'keys', 'last_key_used', 'pings_on', 'pings')})
    keys = d['keys']
    for slot in keys.values():
        if isinstance(slot, dict) and 'set' in slot:
            assert slot['set'] is False, keys
    assert 'cursors' in d and 'health' in d


def test_student_403():
    c = httpx.Client(timeout=30)
    r = c.post(f'{API}/auth/phone', json=STUDENT)
    assert r.status_code == 200, r.text[:200]
    c.headers['Cookie'] = '; '.join(f'{k}={v}' for k, v in r.cookies.items())
    assert c.get(f'{API}/auth/me').status_code == 200
    assert c.get(f'{API}/admin/witcircle-feed').status_code == 403
    assert c.put(f'{API}/admin/witcircle-feed/keys', json={'retire': 'current'}).status_code in (401, 403)
