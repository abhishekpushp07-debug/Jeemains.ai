"""Phase 28 (JRN-231..238) public-URL checks: chapter time rates P 1.4 / C 1.0 / B 0.8 / Z 0.8 everywhere.
The owner rate change (JRN-235) sets Physics 1.5 and ALWAYS resets to 1.4 (teardown) on the preview DB."""
import os
import re
import time
import requests
import pytest

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL') or open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0]
BASE_URL = BASE_URL.rstrip('/')
RATES = {'Physics': 1.4, 'Chemistry': 1.0, 'Botany': 0.8, 'Zoology': 0.8}


def J(r):
    d = r.json()
    return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


def _creds():
    t = open('/app/memory/test_credentials.md').read()
    return re.search(r'Email: `([^`]+)`', t).group(1), re.search(r'Password: `([^`]+)`', t).group(1)


@pytest.fixture(scope='module')
def own():
    s = requests.Session()
    e, p = _creds()
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': e, 'password': p})
    if r.status_code != 200:
        pytest.skip(f'owner login failed {r.status_code}')
    return s


@pytest.fixture(scope='module')
def stu():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'})
    if r.status_code != 200:
        pytest.skip(f'student login failed {r.status_code}')
    return s


def _settings(own):
    r = own.get(f'{BASE_URL}/api/admin/choice/neet-ug')
    assert r.status_code == 200, r.text[:200]
    return J(r)['settings']


def _payload(st, minutes):
    return {'expected_revision': st['revision'], 'pick': st['pick'], 'random': st['random'], 'max_questions': st['max_questions'],
            'max_per_subject': st['max_per_subject'], 'minutes_per_question': minutes, 'misfire': st.get('misfire'),
            'misfire_daily_limit': st.get('misfire_daily_limit'), 'shuffle': st.get('shuffle'), 'shuffle_more': st.get('shuffle_more'),
            'shuffle_exact': st.get('shuffle_exact')}


# JRN-231/233: one set of rates on every student read
def test_owner_settings_rates(own):
    st = _settings(own)
    assert st['minutes'] == RATES
    assert sum(45 * v for v in st['minutes'].values()) == pytest.approx(180)


@pytest.mark.parametrize('path', ['/api/choice/home', '/api/high-chance/chapters', '/api/high-chance/bank', '/api/my/misfire/mock-home'])
def test_student_reads_rates(stu, path):
    r = stu.get(f'{BASE_URL}{path}')
    assert r.status_code == 200, f'{path} {r.status_code} {r.text[:200]}'
    d = J(r)
    if path.endswith('mock-home') and d.get('on') is False:
        pytest.skip('Misfire Mock is off on the preview (on: false)')
    assert d['minutes_per_question'] == RATES, d['minutes_per_question']
    assert not {'Mathematics'} & set(d['minutes_per_question'])


def test_signed_out_admin_choice():
    assert requests.get(f'{BASE_URL}/api/admin/choice/neet-ug').status_code in (401, 403)


def test_student_cannot_save(stu, own):
    st = _settings(own)
    r = stu.put(f'{BASE_URL}/api/admin/choice/neet-ug', json=_payload(st, {**RATES, 'Physics': 1.5}))
    assert r.status_code in (401, 403)


def test_bad_rate_422(own):
    st = _settings(own)
    r = own.put(f'{BASE_URL}/api/admin/choice/neet-ug', json=_payload(st, {**RATES, 'Physics': 0.4}))
    assert r.status_code == 422
    assert _settings(own)['revision'] == st['revision']


def test_stale_revision_409(own):
    st = _settings(own)
    r = own.put(f'{BASE_URL}/api/admin/choice/neet-ug', json={**_payload(st, RATES), 'expected_revision': st['revision'] + 50})
    assert r.status_code == 409


# JRN-235: owner Physics 1.5 -> new revision -> students follow; reset to 1.4 (another revision)
def test_owner_rate_change_and_reset(own, stu):
    st = _settings(own)
    rev0 = st['revision']
    try:
        r = own.put(f'{BASE_URL}/api/admin/choice/neet-ug', json=_payload(st, {**RATES, 'Physics': 1.5}))
        assert r.status_code == 200, r.text[:300]
        st1 = J(r)['settings']
        assert st1['revision'] == rev0 + 1 and st1['minutes']['Physics'] == 1.5
        time.sleep(16)
        assert J(stu.get(f'{BASE_URL}/api/choice/home'))['minutes_per_question']['Physics'] == 1.5
        assert J(stu.get(f'{BASE_URL}/api/high-chance/chapters'))['minutes_per_question']['Physics'] == 1.5
    finally:
        cur = _settings(own)
        if cur['minutes'] != RATES:
            r = own.put(f'{BASE_URL}/api/admin/choice/neet-ug', json=_payload(cur, RATES))
            assert r.status_code == 200, r.text[:300]
    back = _settings(own)
    assert back['minutes'] == RATES and back['revision'] == rev0 + 2
    time.sleep(16)
    assert J(stu.get(f'{BASE_URL}/api/choice/home'))['minutes_per_question'] == RATES


# JRN-238: route count
def test_openapi_counts(own):
    d = own.get(f'{BASE_URL}/api/openapi.json').json()
    ops = sum(1 for p in d['paths'].values() for m in p if m in ('get', 'put', 'post', 'delete', 'patch'))
    assert (len(d['paths']), ops) == (485, 527)
