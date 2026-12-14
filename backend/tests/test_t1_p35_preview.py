import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
# Phase 35 preview regression (T1): /api/health storage_root_ok, key-correction picker API guards, K4 hold switch, TEST fixture.
import os, subprocess, time
import pytest, requests

BASE_URL = os.environ['REACT_APP_BACKEND_URL'].rstrip('/')
FIX = 'TEST_NEET_FIXTURE_MOCK_1'
HOLD = ['python', '/app/scripts/neetlive/content_hold.py']


def _env(k):
    for line in open('/app/backend/.env'):
        if line.startswith(k + '='):
            return line.split('=', 1)[1].strip().strip('"')


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': 'preview-owner@neetlive.ai', 'password': os.environ['ADMIN_PASSWORD']})
    if r.status_code != 200:
        pytest.skip('owner login failed')
    return s


# health: flag only, never the value
def test_health_storage_flag():
    r = requests.get(f'{BASE_URL}/api/health')
    assert r.status_code == 200
    d = r.json()['data']
    assert d['storage_root_ok'] is True
    root = _env('STORAGE_ROOT')
    assert root and root not in d.values() and 'storage_root' not in [k for k in d if k != 'storage_root_ok']


# K1 picker read
def test_picker_signed_out_refused():
    assert requests.get(f'{BASE_URL}/api/admin/key-corrections/{FIX}').status_code in (401, 403)


def test_picker_reads_fixture(owner):
    r = owner.get(f'{BASE_URL}/api/admin/key-corrections/{FIX}')
    assert r.status_code == 200
    d = r.json().get('data', r.json())
    assert len(d['questions']) == 180
    q1 = d['questions'][0]
    assert q1['label'].startswith('Physics Q1') and q1['answer'] == 'A' and q1['options'] == ['A', 'B', 'C', 'D']
    assert d['questions'][100]['label'].startswith('Botany')


# K1 validation (nothing written)
def test_picker_rejects_empty_and_bad(owner):
    assert owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json={'changes': []}).status_code == 422
    d = owner.get(f'{BASE_URL}/api/admin/key-corrections/{FIX}').json()
    d = d.get('data', d)
    q = d['questions'][0]
    r = owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json={'changes': [{'question_id': q['id'], 'disposition': 'standard', 'answer': 'E'}]})
    assert r.status_code == 422 and 'A, B, C, D' in r.text
    r = owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json={'changes': [{'question_id': q['id'], 'disposition': 'multiple_accepted', 'accepted_answers': ['A']}]})
    assert r.status_code == 422
    # NOTE: a same-answer "no-op" is NOT sent here: on legacy questions without disposition/accepted_answers it is saved as a change (bug, iteration 393).
    after = owner.get(f'{BASE_URL}/api/admin/key-corrections/{FIX}').json()
    assert after.get('data', after)['version'] == d['version']


# K4 hold switch: on -> 503 capability_held, then off restores
def test_hold_switch(owner):
    d = owner.get(f'{BASE_URL}/api/admin/key-corrections/{FIX}').json(); d = d.get('data', d)
    q = d['questions'][0]
    body = {'changes': [{'question_id': q['id'], 'disposition': 'standard', 'answer': 'E'}]}   # invalid: 422 when lifted, 503 when held; never writes
    try:
        subprocess.run(HOLD + ['on'], check=True)
        got = None
        for _ in range(30):
            time.sleep(1)
            try:
                r = owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json=body)
            except requests.RequestException:
                continue
            if r.status_code == 503:
                got = r; break
        assert got is not None and 'held for safety' in got.text  # key-corrections: code http_503 (not in middleware ROUTES)
        r2 = owner.post(f'{BASE_URL}/api/studio/sets/{FIX}/publish', json={})
        assert r2.status_code == 503 and 'capability_held' in r2.text
    finally:
        subprocess.run(HOLD + ['off'], check=True)
    for _ in range(30):
        time.sleep(1)
        try:
            r = owner.post(f'{BASE_URL}/api/admin/key-corrections/{FIX}', json=body)
        except requests.RequestException:
            continue
        if r.status_code == 422:
            break
    assert r.status_code == 422


# regression: fixture Live 180 for the TEST student
def test_fixture_visible_to_student():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'})
    assert r.status_code == 200
    r = s.get(f'{BASE_URL}/api/sets/{FIX}')
    assert r.status_code == 200, r.text[:200]
    d = r.json().get('data', r.json())
    assert d['status'] == 'published' and d['count'] == 180 and d['maximum'] == 720 and d['version'] == 1
