# T1 iter 397: Phase 38 preview API checks (read-only + refusals; nothing is deleted or restored)
import os, requests, pytest
from dotenv import dotenv_values

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/') + '/api'
ENV = dotenv_values('/app/backend/.env')


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(BASE + '/auth/login', json={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']}, timeout=30)
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    tok = (r.json() or {}).get('token') or (r.json() or {}).get('access_token')
    if tok:
        s.headers['Authorization'] = 'Bearer ' + tok
    return s


# Routes / openapi gate
def test_openapi_signed_out_401():
    assert requests.get(BASE + '/openapi.json', timeout=30).status_code == 401


def test_openapi_owner_counts(owner):
    r = owner.get(BASE + '/openapi.json', timeout=60)
    assert r.status_code == 200
    paths = r.json()['paths']
    ops = sum(1 for p in paths.values() for m in p if m in ('get', 'post', 'put', 'patch', 'delete'))
    print('paths', len(paths), 'ops', ops)
    assert len(paths) == 495 and ops == 538


# Library listing
def test_library_list(owner):
    r = owner.get(BASE + '/admin/library', timeout=60)
    assert r.status_code == 200
    d = r.json()['data']
    assert isinstance(d['items'], list) and isinstance(d['uploads'], list)
    for t in d['items']:
        assert 'ever_live' in t and 'section_id' in t
    assert not any(t['id'] == 'TEST_NEET_FIXTURE_MOCK_1' for t in d['items'])


def test_library_signed_out():
    assert requests.get(BASE + '/admin/library', timeout=30).status_code in (401, 403)
    assert requests.post(BASE + '/admin/library/delete', json={'ids': ['x'], 'confirm': 'DELETE'}, timeout=30).status_code in (401, 403)


# Delete phrase must be exact
@pytest.mark.parametrize('phrase', ['delete', 'DELETE ', 'Delete', '', None])
def test_delete_wrong_phrase_422(owner, phrase):
    body = {'ids': ['00000000-0000-0000-0000-000000000000']}
    if phrase is not None:
        body['confirm'] = phrase
    assert owner.post(BASE + '/admin/library/delete', json=body, timeout=30).status_code == 422


def test_delete_nothing_chosen_422(owner):
    assert owner.post(BASE + '/admin/library/delete', json={'ids': [], 'uploads': [], 'confirm': 'DELETE'}, timeout=30).status_code == 422


def test_delete_unknown_id_noop(owner):
    r = owner.post(BASE + '/admin/library/delete', json={'ids': ['00000000-0000-0000-0000-000000000000'], 'confirm': 'DELETE'}, timeout=30)
    assert r.status_code == 200 and r.json()['data']['deleted'] == 0


# Group delete refused when once-Live papers in the list (uses an existing once-Live Library paper; refusal deletes nothing)
def test_group_delete_once_live_409(owner):
    items = owner.get(BASE + '/admin/library', timeout=60).json()['data']['items']
    once = [t for t in items if t.get('ever_live') and str(t.get('title', '')).upper().startswith('TEST')]
    if not once:
        pytest.skip('no once-Live paper in the preview Library')
    r = owner.post(BASE + '/admin/library/delete', json={'ids': [once[0]['id']], 'confirm': 'DELETE', 'group': True}, timeout=30)
    assert r.status_code == 409
    after = owner.get(BASE + '/admin/library', timeout=60).json()['data']['items']
    assert any(t['id'] == once[0]['id'] for t in after)


# Live fixture untouched
def test_fixture_still_live(owner):
    r = owner.get(BASE + '/admin/library', timeout=60).json()['data']
    assert 'TEST_NEET_FIXTURE_MOCK_1' not in [t['id'] for t in r['items']]
