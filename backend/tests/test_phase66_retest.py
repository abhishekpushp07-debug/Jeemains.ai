# Phase 66 retest: Score 200/650 format files owner vs student access
import os, re, pytest, requests
BASE = os.environ['REACT_APP_BACKEND_URL'].rstrip('/')
CREDS = open('/app/memory/test_credentials.md').read()
EMAIL = re.search(r'Email: `([^`]+)`', CREDS).group(1)
PW = re.search(r'Password: `([^`]+)`', CREDS).group(1)
FILES = {'format.pdf': 'pdf', 'sample_bank.pdf': 'pdf', 'dna_template.xlsx': 'sheet'}


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/login', json={'email': EMAIL, 'password': PW})
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    return s


@pytest.fixture(scope='module')
def student():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/phone', json={'phone': '9000054055', 'pin': '5455'})
    if r.status_code != 200:
        pytest.skip(f'student login {r.status_code} {r.text[:100]}')
    return s


@pytest.mark.parametrize('name', list(FILES))
def test_owner_downloads(owner, name):
    r = owner.get(f'{BASE}/api/admin/score200/format/{name}')
    assert r.status_code == 200, r.text[:200]
    assert FILES[name] in r.headers.get('content-type', ''), r.headers.get('content-type')
    if name.endswith('.pdf'):
        assert r.content[:4] == b'%PDF'
    else:
        assert r.content[:2] == b'PK'


@pytest.mark.parametrize('name', list(FILES))
def test_student_refused(student, name):
    assert student.get(f'{BASE}/api/admin/score200/format/{name}').status_code in (401, 403)


@pytest.mark.parametrize('name', list(FILES))
def test_anon_refused(name):
    assert requests.get(f'{BASE}/api/admin/score200/format/{name}').status_code in (401, 403)
