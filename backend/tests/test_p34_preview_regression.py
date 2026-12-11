# T1 iteration 392 (NeetLive Phase 34): preview regression - health, owner storage indicator, cutter_version 4 + held reason on a real TEST
# crossing book uploaded to preview (deleted after), fixture Live 180, publish hold, routes count.
import hashlib
import json
import re
import sys
import time
import pytest
import requests

sys.path.insert(0, '/app/backend/tests')
from neet_pdf_maker33 import make  # noqa: E402

BASE_URL = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
CRED = open('/app/memory/test_credentials.md').read()
OWNER_EMAIL = re.search(r'Email: `([^`]+)`', CRED).group(1)
OWNER_PW = re.search(r'Password: `([^`]+)`', CRED).group(1)
FIX = 'TEST_NEET_FIXTURE_MOCK_1'
S = {'created': []}


def data(r):
    j = r.json()
    return j['data'] if isinstance(j, dict) and 'data' in j else j


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': OWNER_EMAIL, 'password': OWNER_PW}, timeout=30)
    if r.status_code != 200:
        pytest.skip(f'owner login failed {r.status_code}')
    yield s
    for bid in S['created']:
        r = s.post(f'{BASE_URL}/api/admin/master/uploads/book/{bid}/delete', json={'confirm': 'DELETE'})
        print('DELETE', bid, r.status_code, r.text[:160])


@pytest.fixture(scope='module')
def student():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'}, timeout=30)
    if r.status_code != 200:
        pytest.skip(f'student login failed {r.status_code} {r.text[:200]}')
    return s


# health + auth basics
def test_health():
    r = requests.get(f'{BASE_URL}/api/health', timeout=30)
    assert r.status_code == 200
    print(r.text[:300])


def test_owner_cookie_httponly():
    r = requests.post(f'{BASE_URL}/api/auth/login', json={'email': OWNER_EMAIL, 'password': OWNER_PW}, timeout=30)
    assert r.status_code == 200
    sc = r.headers.get('set-cookie', '')
    assert 'access_token' in sc and 'httponly' in sc.lower()


def test_openapi_routes(owner):
    r = owner.get(f'{BASE_URL}/api/openapi.json', timeout=30)
    assert r.status_code == 200
    paths = r.json()['paths']
    ops = sum(len([m for m in v if m in ('get', 'post', 'put', 'patch', 'delete')]) for v in paths.values())
    print('ROUTES', len(paths), ops)
    assert (len(paths), ops) == (492, 534)


# storage: real preview storage still open under neetlive/
def test_storage_health_not_closed(owner):
    r = owner.get(f'{BASE_URL}/api/admin/storage/health', timeout=90)
    print('STORAGE HEALTH', r.status_code, r.text[:500])
    assert r.status_code == 200
    assert 'Storage is closed' not in r.text
    h = data(r)
    assert h['mode'] == 'emergent' and h['emergent']['ok'] is True and h['level'] != 'red'


def test_fix_list_signed_out():
    r = requests.get(f'{BASE_URL}/api/admin/master/fix', timeout=30)
    assert r.status_code in (401, 403)


# JRN-277/278 on preview: crossing TEST book -> cutter_version 4, Q50 held with precise reason
def test_crossing_book_cutter_version_and_hold(owner):
    raw, _ = make('crossing')
    raw += b'%TEST-iter392-crossing'
    sha = hashlib.sha256(raw).hexdigest()
    r = owner.post(f'{BASE_URL}/api/admin/books', json={'filename': 'TEST_iter392 crossing.pdf', 'title': 'TEST_iter392 crossing', 'sha256': sha,
                   'size': len(raw), 'rights_confirmed': True, 'section_id': 'neet-ug:mocks', 'edition': 'TEST392'})
    assert r.status_code == 200, r.text[:300]
    b = data(r); S['created'].append(b['id'])
    r = owner.put(f"{BASE_URL}/api/admin/books/{b['id']}/parts/0?sha256={sha}", data=raw, headers={'Content-Type': 'application/octet-stream'})
    assert r.status_code == 200, r.text[:200]
    r = owner.post(f"{BASE_URL}/api/admin/books/{b['id']}/complete")
    assert r.status_code in (200, 202), r.text[:200]
    g = {}
    for _ in range(120):
        g = data(owner.get(f"{BASE_URL}/api/admin/books/{b['id']}"))
        if g['state'] in ('ready', 'attention_needed', 'failed', 'published'):
            break
        time.sleep(2)
    print('STATE', g['state'], g.get('message'), 'rv', g.get('reader_version'), 'cv', g.get('cutter_version'))
    assert g['state'] in ('ready', 'attention_needed'), g.get('message')
    assert g.get('cutter_version') == 4
    reason = ''
    for _ in range(60):
        fx = data(owner.get(f'{BASE_URL}/api/admin/master/fix', timeout=60))
        mine = [m for m in fx.get('items', []) if b['id'] in json.dumps(m)]
        if mine:
            reason = json.dumps(mine, ensure_ascii=False)
            break
        time.sleep(3)
    print('FIX ROW', reason[:600])
    assert 'Option C ke bahut door' in reason and 'Q50' in reason


# fixture regression + publish hold
def test_fixture_live_180(student):
    r = student.get(f'{BASE_URL}/api/sets/{FIX}', timeout=60)
    assert r.status_code == 200, r.text[:200]
    j = data(r)
    assert j['count'] == 180 and j['status'] == 'published' and j['exam'] == 'NEET UG'


def test_publish_hold(owner):
    r = owner.post(f'{BASE_URL}/api/studio/sets/{FIX}/publish', json={}, timeout=30)
    print('PUBLISH', r.status_code, r.text[:300])
    assert r.status_code == 503
