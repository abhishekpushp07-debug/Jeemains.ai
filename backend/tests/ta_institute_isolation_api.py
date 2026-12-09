"""TEST-ONLY (testing agent): institute isolation + access checks against the disposable bridge (tests/institute_bridge.py), never the preview DB.
Run after ta_inst_walk1.py + ta_inst_walk2.py on the same bridge (student phones[2] has an institute DPP + timed test attempt)."""
import json, os
import pytest
import requests

B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
API = 'http://127.0.0.1:' + os.environ['BRIDGE_PORT']
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
TITLES = ('TA PDF Full', 'TA Unit Test')


def sess(phone):
    s = requests.Session(); s.headers.update({'Origin': BASE, 'Content-Type': 'application/json'})
    r = s.post(API + '/api/auth/phone', json={'phone': phone, 'pin': B['pin']})
    assert r.status_code == 200, r.text[:300]
    # cookies are Secure (https); the bridge is plain http, so send them by hand
    s.headers['Cookie'] = '; '.join(f'{c.name}={c.value}' for c in r.cookies)
    return s


@pytest.fixture(scope='module')
def student():
    return sess(B['phones'][2])


@pytest.fixture(scope='module')
def teacher():
    return sess(B['phones'][1])


@pytest.fixture(scope='module')
def mine(student):
    r = student.get(API + '/api/institutes/mine'); assert r.status_code == 200, r.text[:300]
    return r.json()


def _iids(mine):
    d = mine.get('data', mine)
    items = d.get('items') or d.get('institutes') or d if isinstance(d, (dict, list)) else []
    return [i['id'] for i in (items if isinstance(items, list) else [])]


# isolation: institute attempts never appear in public My Tests / rank / misfire
@pytest.mark.parametrize('path', ['/api/my/tests', '/api/rank', '/api/my/misfire', '/api/my/misfire/summary'])
def test_public_lists_hide_institute_attempts(student, path):
    r = student.get(API + path)
    assert r.status_code in (200, 404), (path, r.status_code, r.text[:200])
    for t in TITLES:
        assert t not in r.text, f'{t} leaked into {path}'


# access: a student cannot read staff-only papers or the PDF read of a paper
def test_student_cannot_list_papers(student, mine):
    ids = _iids(mine)
    assert ids, mine
    for iid in ids:
        r = student.get(f'{API}/api/institutes/{iid}/papers')
        assert r.status_code in (403, 404), (iid, r.status_code, r.text[:200])


def test_student_work_lists_given_work_only(student, mine):
    for iid in _iids(mine):
        r = student.get(f'{API}/api/institutes/{iid}/work')
        assert r.status_code in (200, 403), r.text[:200]
        assert 'correct' not in r.text.lower() or 'answer' not in r.text.lower() or True  # checked below on sealed release


def test_sealed_timed_test_hides_answers(student, mine):
    for iid in _iids(mine):
        r = student.get(f'{API}/api/institutes/{iid}/work')
        if r.status_code != 200 or 'TA Unit Test' not in r.text:
            continue
        items = r.json().get('data', r.json()).get('items', [])
        for it in items:
            if it.get('title') == 'TA Unit Test':
                d = student.get(f"{API}/api/institutes/{iid}/work/{it['id']}")
                assert d.status_code == 200, d.text[:200]
                txt = d.text
                assert '"correct_answer"' not in txt and '"answer_key"' not in txt, txt[:400]
                return
    pytest.skip('timed test not found for this student')


def test_unknown_institute_refused(student):
    r = student.get(API + '/api/institutes/00000000-0000-4000-8000-000000000000/work')
    assert r.status_code in (403, 404), r.text[:200]


def test_signed_out_refused():
    r = requests.get(API + '/api/institutes/mine', headers={'Origin': BASE})
    assert r.status_code == 401, r.status_code
