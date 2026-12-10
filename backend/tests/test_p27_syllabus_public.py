"""Phase 27 (JRN-223..230) public-URL checks: NEET syllabus pack + Level aur Tags. Read-only on real data (no PUT on real tests)."""
import os
import re
import requests
import pytest

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL') or open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0]
BASE_URL = BASE_URL.rstrip('/')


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
        pytest.skip(f'student login failed {r.status_code} {r.text[:100]}')
    return s


# Level aur Tags (JRN-224)
def test_levels_neet_200(own):
    r = own.get(f'{BASE_URL}/api/admin/levels/neet-ug')
    assert r.status_code == 200, r.text[:200]
    d = J(r)
    ch = d['syllabus']['chapters']
    assert len(ch) == 82 and d['syllabus']['version'] == 1
    assert list(dict.fromkeys(c['subject'] for c in ch)) == ['Physics', 'Chemistry', 'Botany', 'Zoology']
    assert 'shift' not in [h.get('key') for h in d.get('homes') or []]


def test_levels_jee_404(own):
    for p in ('/api/admin/levels/jee-main', '/api/admin/levels/jee-main/classes'):
        r = own.get(f'{BASE_URL}{p}')
        assert r.status_code == 404, (p, r.status_code, r.text[:120])


def test_levels_signed_out_401():
    for p in ('/api/admin/levels/neet-ug', '/api/admin/levels/neet-ug/classes'):
        assert requests.get(f'{BASE_URL}{p}').status_code in (401, 403)


def test_levels_student_forbidden(stu):
    assert stu.get(f'{BASE_URL}/api/admin/levels/neet-ug').status_code in (401, 403)


def test_classes_list(own):
    r = own.get(f'{BASE_URL}/api/admin/levels/neet-ug/classes')
    assert r.status_code == 200
    items = J(r)['items']
    for x in items:
        assert x['class_level'] in (11, 12, None) and x['default'] in (11, 12, None)
    print('classes items', len(items), [(x['subject'], x['number'], x['chapter'], x['class_level']) for x in items[:10]])


def test_classes_put_bad_value_422(own):
    r = own.put(f'{BASE_URL}/api/admin/levels/neet-ug/classes/TEST_nope27', json={'class_level': 13})
    assert r.status_code == 422, r.text[:200]


def test_classes_put_unknown_404(own):
    r = own.put(f'{BASE_URL}/api/admin/levels/neet-ug/classes/TEST_nope27', json={'class_level': 12})
    assert r.status_code == 404, r.text[:200]


def test_classes_put_jee_404(own):
    r = own.put(f'{BASE_URL}/api/admin/levels/jee-main/classes/TEST_nope27', json={'class_level': 12})
    assert r.status_code == 404, r.text[:200]


# Chapter lists (JRN-226)
def test_choice_home_82(stu):
    r = stu.get(f'{BASE_URL}/api/choice/home')
    assert r.status_code == 200
    d = J(r)
    assert len(d.get('syllabus') or []) == 82
    assert 'shift' not in r.text.lower(), 'shift word in student choice payload'


def test_hc_botany_17(own):
    r = own.get(f'{BASE_URL}/api/admin/high-chance/neet-ug/chapters', params={'subject': 'Botany'})
    assert r.status_code == 200
    sy = J(r).get('syllabus') or []
    assert len(sy) == 17 and sy[0]['name'] == 'The Living World'
    names = [c['name'] for c in sy]
    assert 'Transport in Plants' not in names and 'Mineral Nutrition' not in names


def test_matched_exams_counts(own):
    r = own.get(f'{BASE_URL}/api/admin/matched/exams')
    assert r.status_code == 200
    e = next(x for x in J(r)['exams'] if x.get('id') == 'neet-ug')
    assert [len(e['chapters'][s]) for s in ('Physics', 'Chemistry', 'Botany', 'Zoology')] == [29, 21, 17, 15]


def test_student_catalogue_chapters(stu):
    r = stu.get(f'{BASE_URL}/api/exam-navigation/neet-ug/catalogue', params={'section': 'chapters'})
    assert r.status_code == 200, r.text[:200]
    assert 'shift' not in r.text.lower()
    print('catalogue keys', list(J(r))[:10], len(J(r).get('items') or []))


# Route count (JRN-230)
def test_openapi_counts(own):
    assert requests.get(f'{BASE_URL}/api/openapi.json').status_code == 401
    r = own.get(f'{BASE_URL}/api/openapi.json')
    assert r.status_code == 200
    paths = r.json()['paths']
    ops = sum(len([m for m in v if m in ('get', 'post', 'put', 'delete', 'patch')]) for v in paths.values())
    print('paths', len(paths), 'ops', ops)
    assert (len(paths), ops) == (485, 527)
