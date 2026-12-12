# Phase 75: Matched I on NeetLive — read-only checks (exams pack, Yaad padhai state, access guards, Choice closed)
import os, time, pytest, requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL')
if not BASE_URL:
    for l in open('/app/frontend/.env'):
        if l.startswith('REACT_APP_BACKEND_URL='):
            BASE_URL = l.split('=', 1)[1].strip()
BASE_URL = BASE_URL.rstrip('/')


def _env(k):
    for l in open('/app/backend/.env'):
        if l.startswith(k + '='):
            return l.split('=', 1)[1].strip().strip('"')


def _req(s, m, path, **kw):
    for _ in range(4):
        r = s.request(m, BASE_URL + path, timeout=30, **kw)
        if r.status_code == 429 and 'server-timing' not in r.headers:
            time.sleep(5); continue
        return r
    return r


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = _req(s, 'POST', '/api/auth/login', json={'email': _env('ADMIN_EMAIL'), 'password': _env('ADMIN_PASSWORD')})
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    return s


@pytest.fixture(scope='module')
def student():
    s = requests.Session()
    r = _req(s, 'POST', '/api/auth/phone', json={'phone': '9000062062', 'pin': '6262'})
    if r.status_code != 200:
        pytest.skip(f'student login {r.status_code} {r.text[:200]}')
    return s


# Exams pack: only NEET UG
def test_exams_owner(owner):
    r = _req(owner, 'GET', '/api/admin/matched/exams')
    assert r.status_code == 200, r.text[:300]
    d = r.json().get('data', r.json())
    exams = d['exams']
    assert len(exams) == 1, exams
    x = exams[0]
    assert x['id'] == 'neet-ug'
    assert x['shifts'] == ['Single paper']
    assert x['formats'] == ['mcq']
    assert x['subjects'] == ['Physics', 'Chemistry', 'Botany', 'Zoology']
    txt = r.text
    for w in ('JEE', 'Mathematics', 'BITSAT', 'Shift'):
        assert w not in txt, w


# Yaad padhai: not running, no spend today
def test_yaad_padhai_state(owner):
    r = _req(owner, 'GET', '/api/admin/matched/yaad/padhai')
    assert r.status_code == 200, r.text[:300]
    d = r.json().get('data', r.json())
    print('PADHAI', d)
    assert not d.get('running') and not d.get('on'), d


def test_yaad_cards_list_owner(owner):
    r = _req(owner, 'GET', '/api/admin/matched/yaad/cards/list')
    assert r.status_code == 200, r.text[:300]


# Guards: student 403, anonymous 401
@pytest.mark.parametrize('path', ['/api/admin/matched/exams', '/api/admin/matched/yaad/cards/list', '/api/admin/matched/yaad/padhai'])
def test_student_forbidden(student, path):
    assert _req(student, 'GET', path).status_code == 403


@pytest.mark.parametrize('path', ['/api/admin/matched/exams', '/api/admin/matched/yaad/cards/list', '/api/admin/matched/yaad/padhai'])
def test_anon_401(path):
    assert _req(requests.Session(), 'GET', path).status_code == 401


# Student Choice closed on the preview
def test_choice_bank_closed(student):
    r = _req(student, 'GET', '/api/choice/bank?exam=neet-ug')
    assert r.status_code == 404, r.text[:200]
