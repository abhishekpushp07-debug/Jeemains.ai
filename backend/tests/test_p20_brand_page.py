# NeetLive Phase 20: owner-only read-only brand page API (board, pictures, sheet PDF), refusal and og:image checks.
import os, re, io
import pytest, requests

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
ENV = {k: v.strip().strip('"') for k, v in (l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))}


@pytest.fixture(scope='module')
def owner():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/login', json={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']})
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    return s


@pytest.fixture(scope='module')
def student():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'})
    if r.status_code != 200:
        pytest.skip(f'student login {r.status_code}')
    return s


@pytest.fixture(scope='module')
def board(owner):
    r = owner.get(f'{BASE}/api/admin/brand')
    assert r.status_code == 200
    j = r.json()
    return j.get('data', j)


# Brand board
def test_board_shape(board):
    assert len(board['colours']) == 15
    for c in board['colours']:
        assert re.fullmatch(r'#[0-9A-F]{6}', c['light']) and re.fullmatch(r'#[0-9A-F]{6}', c['dark'])
    assert len(board['logos']) == 9
    assert board['pairs'] == 166, board['pairs']
    assert board['missing_after'] == []
    assert all(r['before'] and r['after'] for r in board['rows'])


def test_logos_load(board):
    for l in board['logos']:
        r = requests.get(BASE + l)
        assert r.status_code == 200 and len(r.content) > 100, l


def test_pictures_owner(owner, board):
    for r in board['rows'][:3] + board['rows'][-2:]:
        for side in ('before', 'after'):
            x = owner.get(f"{BASE}/api/admin/brand/picture/{side}/{r['name']}")
            assert x.status_code == 200 and x.content[:2] == b'\xff\xd8', (side, r['name'])


def test_picture_validation(owner):
    assert owner.get(f'{BASE}/api/admin/brand/picture/middle/home__390__light.jpg').status_code == 422
    for bad in ('..%2F..%2Fbackend%2F.env', 'home__391__light.jpg', 'HOME__390__light.jpg', 'home__390__light.png', '..__390__light.jpg'):
        assert owner.get(f'{BASE}/api/admin/brand/picture/before/{bad}').status_code in (404, 422), bad
    assert owner.get(f'{BASE}/api/admin/brand/picture/before/zzz_none__390__light.jpg').status_code == 404
    assert owner.get(f'{BASE}/api/admin/brand/picture/before/../../backend/.env').status_code in (404, 422)


def test_sheet_pdf(owner):
    r = owner.get(f'{BASE}/api/admin/brand/sheet.pdf', timeout=180)
    assert r.status_code == 200 and r.content[:5] == b'%PDF-'
    assert 'NeetLive-brand-sheet.pdf' in r.headers.get('content-disposition', '')
    import fitz
    d = fitz.open(stream=r.content, filetype='pdf')
    assert 80 <= d.page_count <= 90, d.page_count
    assert 'NeetLive.ai' in d[0].get_text()


# Refusal
@pytest.mark.parametrize('path', ['/api/admin/brand', '/api/admin/brand/sheet.pdf', '/api/admin/brand/picture/before/home__390__light.jpg'])
def test_student_403(student, path):
    assert student.get(BASE + path).status_code == 403


@pytest.mark.parametrize('path', ['/api/admin/brand', '/api/admin/brand/sheet.pdf', '/api/admin/brand/picture/before/home__390__light.jpg'])
def test_anon_401(path):
    assert requests.get(BASE + path).status_code == 401


@pytest.mark.parametrize('method', ['post', 'put', 'delete', 'patch'])
def test_read_only(owner, method):
    assert getattr(owner, method)(f'{BASE}/api/admin/brand').status_code in (404, 405)


# og:image absolute
def test_og_image():
    html = requests.get(BASE + '/').text
    from PIL import Image
    for prop in ('og:image', 'twitter:image'):
        m = re.search(r'<meta[^>]+(?:property|name)="%s"[^>]+content="([^"]+)"' % prop, html)
        assert m, prop
        url = m.group(1)
        assert url.startswith('https://'), url
        r = requests.get(url)
        assert r.status_code == 200
        assert Image.open(io.BytesIO(r.content)).size == (1200, 630)


def test_index_manifest_no_jeelive():
    html = requests.get(BASE + '/').text
    assert not re.search(r'jeelive', re.sub(r'jeelive-theme', '', html), re.I) or print(re.findall(r'.{40}jeelive.{40}', html, re.I))
    m = requests.get(BASE + '/manifest.json').text
    assert 'jeelive' not in m.lower(), m
