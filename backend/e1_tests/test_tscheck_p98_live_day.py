import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
import httpx, time

B = 'http://localhost:8001'
OWN = {'email': 'preview-owner@neetlive.ai', 'password': os.environ['ADMIN_PASSWORD']}
DOORS = [('get', '/api/admin/live-day', None),
         ('put', '/api/admin/live-day/switch', {'name': 'starts', 'on': True}),
         ('post', '/api/admin/live-day/all-clear', {}),
         ('put', '/api/admin/live-day/banner', {'text': 'x'}),
         ('post', '/api/admin/live-day/checklist', {'kind': 'pre', 'day': '2026-01-01'}),
         ('post', '/api/admin/live-day/extend', {'day': '2026-01-01', 'minutes': 15, 'reason': 'tscheck-p98 reason'}),
         ('post', '/api/admin/live-day/integrity', {'day': '2026-01-01'})]


def owner():
    c = httpx.Client(base_url=B, timeout=30)
    r = c.post('/api/auth/login', json=OWN); assert r.status_code == 200
    c.headers['Cookie'] = '; '.join(f'{k}={v}' for k, v in r.cookies.items())
    return c


def student():
    c = httpx.Client(base_url=B, timeout=30)
    ph = '60009' + str(int(time.time() * 1000))[-5:]
    r = c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '4821', 'confirm_pin': '4821'})
    assert r.status_code in (200, 201), r.text
    c.headers['Cookie'] = '; '.join(f'{k}={v}' for k, v in r.cookies.items())
    return c


def test_owner_page_and_doors():
    o = owner()
    r = o.get('/api/admin/live-day')
    assert r.status_code == 200, r.text
    assert 'Platform se nahi milta' in r.text
    s = student()
    v = httpx.Client(base_url=B, timeout=30)
    for m, p, j in DOORS:
        kw = {'json': j} if j is not None else {}
        assert getattr(s, m)(p, **kw).status_code == 403, p
        assert getattr(v, m)(p, **kw).status_code == 401, p


def test_status_public_identical():
    v = httpx.get(B + '/api/live/status')
    s = student().get('/api/live/status')
    assert v.status_code == 200 and s.status_code == 200
    assert v.json()['data'] == s.json()['data']
    assert 'max-age=5' in v.headers.get('cache-control', '') and 'public' in v.headers.get('cache-control', '')
    assert 'set-cookie' not in v.headers and 'set-cookie' not in s.headers
    assert 'phone' not in v.text.lower() and 'email' not in v.text.lower()


def test_email_refused_and_all_clear():
    o = owner()
    r = o.put('/api/admin/live-day/switch', json={'name': 'email', 'on': True})
    assert r.status_code >= 400, r.text
    assert o.put('/api/admin/live-day/banner', json={'text': 'tscheck-p98 banner'}).status_code == 200
    assert 'tscheck-p98' in httpx.get(B + '/api/live/status').text
    r = o.post('/api/admin/live-day/all-clear', json={})
    assert r.status_code == 200, r.text
    st = httpx.get(B + '/api/live/status').text
    assert 'tscheck-p98' not in st
    d = o.get('/api/admin/live-day').json()
    print(str(d)[:600])
