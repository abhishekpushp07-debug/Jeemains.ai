# NeetLive Phase 20 retest (iteration_372): picture burst on 'media' lane, student read lane during burst, PDF captions free of JeeLive.
import concurrent.futures as cf
import pytest, requests

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
ENV = {k: v.strip().strip('"') for k, v in (l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))}


def login_owner():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/login', json={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']})
    if r.status_code != 200:
        pytest.skip(f'owner login {r.status_code}')
    return s


@pytest.fixture(scope='module')
def owner():
    return login_owner()


@pytest.fixture(scope='module')
def student():
    s = requests.Session()
    r = s.post(f'{BASE}/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'})
    if r.status_code != 200:
        pytest.skip(f'student login {r.status_code}')
    return s


# Sheet PDF: every page text free of JeeLive, new caption present
def test_pdf_no_jeelive(owner):
    import fitz
    r = owner.get(f'{BASE}/api/admin/brand/sheet.pdf', timeout=180)
    assert r.status_code == 200
    d = fitz.open(stream=r.content, filetype='pdf')
    text = ''.join(p.get_text() for p in d)
    assert 'jeelive' not in text.lower()
    assert '(left: before, old look · right: after, new look)' in text


# Burst: all 332 pictures fetched with 48 parallel workers (beyond media limit 32) while a student reads /api/auth/me and home
def test_picture_burst_and_student_reads(owner, student):
    j = owner.get(f'{BASE}/api/admin/brand').json()
    rows = j.get('data', j)['rows']
    urls = [f'{BASE}/api/admin/brand/picture/{s}/{r["name"]}' for r in rows for s in ('before', 'after') if r.get(s)]
    assert len(urls) == 332, len(urls)
    cookies = owner.cookies

    def pic(u):
        return requests.get(u, cookies=cookies, timeout=60).status_code

    def stud(u):
        return student.get(u, timeout=60).status_code

    with cf.ThreadPoolExecutor(56) as ex:
        pf = [ex.submit(pic, u) for u in urls]
        sf = [ex.submit(stud, f'{BASE}/api/auth/me' if i % 2 else f'{BASE}/api/test-pass/aits') for i in range(40)]
        ps = [f.result() for f in pf]
        ss = [f.result() for f in sf]
    bad = [c for c in ps if c != 200]
    print('pictures', len(ps), 'non-200', len(bad), sorted(set(bad)), 'student', sorted(set(ss)))
    assert not bad, f'{len(bad)} picture failures {sorted(set(bad))}'
    assert 503 not in ss, ss
