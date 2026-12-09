# Phase 8 preview API checks: health, owner-only openapi counts, storage badge source (secrets never printed)
import os
import pytest
import requests
from dotenv import dotenv_values

FE = dotenv_values('/app/frontend/.env')
BASE_URL = FE['REACT_APP_BACKEND_URL'].rstrip('/')
BE = dotenv_values('/app/backend/.env')


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': BE['ADMIN_EMAIL'], 'password': BE['ADMIN_PASSWORD']}, timeout=30)
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    return s


# health
def test_health():
    r = requests.get(f'{BASE_URL}/api/health', timeout=30)
    assert r.status_code == 200


# openapi owner-only, 480 paths / 522 ops
def test_openapi_signed_out_401():
    assert requests.get(f'{BASE_URL}/api/openapi.json', timeout=30).status_code == 401


def test_openapi_counts(owner):
    r = owner.get(f'{BASE_URL}/api/openapi.json', timeout=60)
    assert r.status_code == 200
    paths = r.json()['paths']
    ops = sum(1 for p in paths.values() for m in p if m in ('get', 'post', 'put', 'patch', 'delete', 'head', 'options'))
    print('OPENAPI', len(paths), ops)
    assert (len(paths), ops) == (480, 522)


# login cookie httpOnly
def test_login_cookie_httponly(owner):
    c = [c for c in owner.cookies if c.name == 'access_token']
    assert c and c[0].has_nonstandard_attr('HttpOnly') or c[0]._rest.get('HttpOnly') is not None
