# Phase 54 G5: latest-key default for results/cohort (C1), My Tests counts (C2), records
import os, pathlib, pytest, requests

BASE = os.environ.get('REACT_APP_BACKEND_URL') or [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0]
BASE = BASE.rstrip('/')
A1 = '5f3f63cf-0d8c-44eb-990d-3de3bb10acce'


def login(phone, pin):
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/phone', json={'phone': phone, 'pin': pin}, timeout=30)
    if r.status_code != 200:
        pytest.skip(f'login {phone} failed {r.status_code} {r.text[:200]}')
    tok = (r.json() or {}).get('token') or (r.json() or {}).get('access_token')
    if tok:
        s.headers['Authorization'] = f'Bearer {tok}'
    return s


def unwrap(j):
    return j.get('data', j) if isinstance(j, dict) and 'data' in j and isinstance(j['data'], dict) else j


@pytest.fixture(scope='module')
def g5():
    return login('9000054054', '5454')


@pytest.fixture(scope='module')
def done():
    return login('9000054055', '5455')


@pytest.fixture(scope='module')
def s933():
    return login('6000000933', '4821')


def total(j):
    s = j.get('summary') or {}
    return s.get('score'), s.get('maximum')


# Results endpoint: default latest, original, unknown
def test_results_default_latest(g5):
    r = g5.get(f'{BASE}/api/attempts/{A1}/results', timeout=60)
    assert r.status_code == 200, r.text[:300]
    j = unwrap(r.json())
    assert isinstance(j['grade_versions'], list) and len(j['grade_versions']) >= 1
    assert j['score_version'] != 'original'
    sc, mx = total(j)
    print('latest', sc, mx, j['score_version'])
    assert (sc, mx) == (364, 716)


def test_results_original(g5):
    j = unwrap(g5.get(f'{BASE}/api/attempts/{A1}/results?score_version=original', timeout=60).json())
    assert j['score_version'] == 'original'
    assert total(j)[0] == 356


def test_results_latest_explicit_equals_default(g5):
    a = unwrap(g5.get(f'{BASE}/api/attempts/{A1}/results?score_version=latest', timeout=60).json())
    b = unwrap(g5.get(f'{BASE}/api/attempts/{A1}/results', timeout=60).json())
    assert a['score_version'] == b['score_version']


def test_results_unknown_version_404(g5):
    r = g5.get(f'{BASE}/api/attempts/{A1}/results?score_version=nope-xyz', timeout=60)
    assert r.status_code == 404, r.status_code


def test_results_other_student_forbidden(done):
    r = done.get(f'{BASE}/api/attempts/{A1}/results', timeout=60)
    assert r.status_code in (403, 404)


# C1 cohort
def test_cohort_default_latest(g5):
    r = g5.get(f'{BASE}/api/attempts/{A1}/cohort', timeout=60)
    assert r.status_code == 200, r.text[:300]
    j = unwrap(r.json())
    print('cohort default', j)
    assert j.get('state') != 'unavailable' or 'latest key' not in (j.get('reason') or '')


def test_cohort_original_unavailable(g5):
    j = unwrap(g5.get(f'{BASE}/api/attempts/{A1}/cohort?score_version=original', timeout=60).json())
    assert j.get('state') == 'unavailable'
    assert 'latest key' in (j.get('reason') or '')


# C2 counts behind My Tests default tab
def test_counts_done(done):
    j = unwrap(done.get(f'{BASE}/api/my/tests?tab=progress', timeout=60).json())
    print(j['counts'])
    assert not j['counts']['progress'] and j['counts']['completed'] > 0


@pytest.mark.parametrize('who', ['g5', 's933'])
def test_counts_progress(who, request):
    s = request.getfixturevalue(who)
    j = unwrap(s.get(f'{BASE}/api/my/tests?tab=progress', timeout=60).json())
    print(who, j['counts'])
    assert j['counts']['progress'] >= 1


def test_933_fixture_latest_and_original(s933):
    j = unwrap(s933.get(f'{BASE}/api/my/tests?tab=completed', timeout=60).json())
    items = j.get('items') or j.get('tests') or []
    hit = [i for i in items if 'G5 corrected mock' in (i.get('title') or '')]
    assert hit, [i.get('title') for i in items][:10]
    aid = hit[0].get('attempt_id') or hit[0].get('id')
    lat = unwrap(s933.get(f'{BASE}/api/attempts/{aid}/results', timeout=60).json())
    org = unwrap(s933.get(f'{BASE}/api/attempts/{aid}/results?score_version=original', timeout=60).json())
    print(total(lat), total(org))
    assert total(lat) == (364, 716) and total(org)[0] == 360


# Records
@pytest.mark.parametrize('f', ['G5_GATE.md', 'G5_OWNER_SUMMARY.md', 'APP_START.md'])
def test_records(f):
    p = pathlib.Path('/app/memory/neetlive') / f
    assert p.exists() and len(p.read_text()) > 200


def test_creds_section():
    assert 'Phase 54 G5 fixtures' in open('/app/memory/test_credentials.md').read()
