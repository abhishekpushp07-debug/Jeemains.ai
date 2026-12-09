"""TEST-ONLY NeetLive Phase 5: fail-closed configuration on an ISOLATED DB (in-process ASGI, real auth).
REQ-61 required name missing/empty -> start refused with one line; REQ-58 old-secret token -> 401; REQ-65 old-key media link
refused; REQ-62 empty optional outside settings -> "not available" and 0 outbound requests (recorder blocks and counts them).
Old JWT secret for REQ-58/65 is read from P5_OLD_JWT_FILE (root-only file outside memory); those two skip without it.
Run: cd /app/backend/tests && python -m pytest test_p5_config_failclosed_isolated.py -p no:asyncio -n0 -q
"""
import asyncio, hashlib, hmac, base64, os, socket, subprocess, sys, time
from pathlib import Path
import httpx, jwt, pytest
import iso_auth_harness_iter118 as A
import server
from tejas import media, shared_cache, jl_track, app_connect, rapid_fire_link
import tejas_storage

H = A.H
LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(LOOP)
run = LOOP.run_until_complete
CANON = list(server.origins)[0]
TEST_HOST = 'api.test.example'
BACKEND = Path(__file__).resolve().parents[1]
OLD_FILE = os.environ.get('P5_OLD_JWT_FILE', '/root/p2/old_secrets/jwt_old')
REQUIRED = ['MONGO_URL', 'DB_NAME', 'JWT_SECRET', 'WEBHOOK_CRON_SECRET', 'ADMIN_EMAIL', 'ADMIN_PASSWORD', 'FRONTEND_URL']
OUT = []
_real_async, _real_sync, _real_conn = httpx.AsyncClient.send, httpx.Client.send, socket.create_connection


async def _rec_async(self, request, *a, **k):
    if request.url.host == TEST_HOST:
        return await _real_async(self, request, *a, **k)
    OUT.append(str(request.url.copy_with(query=None)))
    raise httpx.ConnectError('outbound blocked by test', request=request)


def _rec_sync(self, request, *a, **k):
    OUT.append(str(request.url.copy_with(query=None)))
    raise httpx.ConnectError('outbound blocked by test', request=request)


def _rec_conn(address, *a, **k):
    if address[0] not in ('localhost', '127.0.0.1', '::1'):
        OUT.append(f'socket {address[0]}:{address[1]}')
    return _real_conn(address, *a, **k)


@pytest.fixture(scope='module', autouse=True)
def isolated_db():
    run(A.seed())
    httpx.AsyncClient.send, httpx.Client.send, socket.create_connection = _rec_async, _rec_sync, _rec_conn
    yield
    httpx.AsyncClient.send, httpx.Client.send, socket.create_connection = _real_async, _real_sync, _real_conn
    run(A.drop())


def req(method, path, cookies=None, **kw):
    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url='https://' + TEST_HOST) as c:
            if cookies:
                c.cookies.update(cookies)
            return await c.request(method, path, headers={'Origin': CANON, **kw.pop('headers', {})}, **kw)
    return run(go())


@pytest.fixture(scope='module')
def owner():
    r = req('POST', '/api/auth/login', json={'email': A.OWNER_EMAIL, 'password': A.OWNER_PW})
    assert r.status_code == 200, r.text[:200]
    return {k: v for k, v in r.cookies.items()}


# REQ-61: one subprocess per required name, value empty (load_dotenv never overrides it, so .env cannot refill it)
@pytest.mark.parametrize('name', REQUIRED)
def test_required_empty_refuses_start(name):
    env = {**os.environ, name: '', 'PYTHONPATH': str(BACKEND)}
    p = subprocess.run([sys.executable, '-c', 'import server'], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=120)
    lines = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
    assert p.returncode != 0, 'server imported with ' + name + ' empty'
    assert len(lines) == 1 and name in lines[0], lines[-3:]


def test_required_missing_named():
    from tejas.required_config import missing
    assert missing({}) == REQUIRED
    assert missing({n: 'x' for n in REQUIRED}) == []


def _old():
    p = Path(OLD_FILE)
    if not p.exists():
        pytest.skip('no old JWT secret file')
    return p.read_text().strip()


# REQ-58: the same session payload, re-signed with the pre-rotation secret, is refused; the new-secret original still works
def test_old_secret_token_refused(owner):
    old = _old()
    assert old != os.environ['JWT_SECRET']
    tok = owner['access_token']
    assert req('GET', '/api/auth/me', cookies={'access_token': tok}).status_code == 200
    forged = jwt.encode(jwt.decode(tok, options={'verify_signature': False}), old, algorithm='HS256')
    r = req('GET', '/api/auth/me', cookies={'access_token': forged})
    assert r.status_code == 401, r.status_code


# REQ-65: a media link signed with the old key fails the signature check; a fresh one passes it
def test_old_key_media_link_refused():
    old_key = hashlib.sha256(b'tejas-media-v1:' + _old().encode()).digest()
    pack, exp = 'ab' * 32, int(time.time()) + 3600
    raw = hmac.new(old_key, f'{pack}.0.1.0.{exp}'.encode(), hashlib.sha256).digest()
    old_sig = base64.urlsafe_b64encode(raw[:16]).decode().rstrip('=')
    r = req('GET', f'/api/media/pack/{pack}/0-1-0-{exp}-{old_sig}.bin')
    assert r.status_code == 404 and 'not valid' in r.text
    r = req('GET', f'/api/media/pack/{pack}/0-1-0-{exp}-{media.sign(pack, 0, 1, 0, exp)}.bin')
    assert 'not valid' not in r.text, r.text[:120]  # signature accepted; the empty pack itself has no bytes (served bytes: media_cdn_iso198)


# REQ-62: each optional outside setting empty -> "not available" / off, and no outbound request
def test_settings_empty_here():
    for n in ['JEELIVE_APP_API', 'JEELIVE_SITE_URL', 'JEELIVE_SHARE_LINK_BASE', 'RAPID_FIRE_RETURN_URLS', 'SUPABASE_URL', 'SUPABASE_SECRET_KEY',
              'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN', 'MEDIA_CDN_URL', 'JLIVE_TRACKING_SECRET_KEY', 'CEO_DASHBOARD_KEY',
              'WEBSITE_CEO_TOKEN', 'APP_SERVER_KEY']:
        assert not os.environ.get(n, '').strip(), n + ' is set; this suite checks the empty state'


@pytest.mark.parametrize('method,path', [('GET', '/api/rank/meta'), ('POST', '/api/rank/estimate'), ('GET', '/api/mission/me'),
                                         ('GET', '/api/dream'), ('POST', '/api/dream/mocks')])
def test_app_server_off(owner, method, path):
    n = len(OUT)
    r = req(method, path, cookies=owner, json={} if method == 'POST' else None)
    assert r.status_code == 503, (path, r.status_code, r.text[:120])
    assert OUT[n:] == []


def test_share_link_and_site_off():
    n = len(OUT)
    r = req('GET', '/api/j/abcdefg', follow_redirects=False)
    loc = r.headers.get('location', '')
    assert r.status_code < 500 and not loc.startswith('http'), (r.status_code, loc)
    assert app_connect.APP_API == '' and app_connect.SITE == '' and OUT[n:] == []


def test_rapid_fire_returns_off():
    n = len(OUT)
    r = req('GET', '/api/rapid-fire/connect', params={'return_to': 'https://jeelive-mobile.emergent.host/x', 'state': 'a' * 32, 'challenge': 'b' * 43})
    assert r.status_code == 503 and rapid_fire_link.RETURNS == frozenset() and OUT[n:] == []  # Phase 7: "not available"


def test_rapid_fire_signout_push_off():
    n, t = len(OUT), time.monotonic()
    run(rapid_fire_link._push(['0' * 64], 'test'))
    assert OUT[n:] == [] and time.monotonic() - t < 1


def test_supabase_upstash_cdn_off():
    assert tejas_storage.configured() is False
    run(shared_cache.start())
    assert shared_cache._redis['http'] is None
    assert media.CDN == ''
    assert [u for u in OUT if 'supabase' in u or 'upstash' in u] == []


def test_collector_off():
    n = len(OUT)
    run(jl_track._send('test_event', 'some-student-id', {}, 'e1'))
    assert OUT[n:] == []


@pytest.mark.parametrize('path', ['/api/ceo/v1/summary', '/api/ceo/signups'])
def test_ceo_off(path):
    n = len(OUT)
    r = req('GET', path, headers={'Authorization': 'Bearer ' + 'x' * 30})
    assert r.status_code == 503 and OUT[n:] == []


def test_no_outbound_at_all():
    assert [u for u in OUT if not u.startswith('/')] == [], OUT[:5]


# REQ-64: no load_dotenv(..., override=True) anywhere in backend code or tools (platform values always win)
def test_no_dotenv_override():
    import re
    hits = []
    for p in BACKEND.rglob('*.py'):
        if '/tests/' in str(p) or 'node_modules' in str(p):
            continue
        for i, l in enumerate(p.read_text(errors='ignore').splitlines(), 1):
            if 'load_dotenv(' in l and re.search(r'override\s*=\s*True', l):
                hits.append(f'{p.relative_to(BACKEND)}:{i}')
    assert hits == [], hits
