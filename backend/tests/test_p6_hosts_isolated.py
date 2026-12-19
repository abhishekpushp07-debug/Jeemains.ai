"""TEST-ONLY NeetLive Phase 6: no JeeLive host in live code; addresses come from this site's own FRONTEND_URL or configuration
(empty = off), on an ISOLATED DB. Outbound recorder blocks and counts every non-test request.
Run: cd /app/backend/tests && python -m pytest test_p6_hosts_isolated.py -p no:asyncio -n0 -q -p no:cacheprovider
"""
import asyncio, os, socket, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
import httpx, pytest
import iso_auth_harness_iter118 as A
from tejas import jl_track, seo_indexnow, guides

H = A.H
LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(LOOP)
run = LOOP.run_until_complete
BACKEND = Path(__file__).resolve().parents[1]
OWN = urlsplit(os.environ['FRONTEND_URL'])
OWN_ORIGIN, OWN_HOST = f'{OWN.scheme}://{OWN.netloc}', OWN.hostname
OUT = []
_real_async = httpx.AsyncClient.send


async def _rec(self, request, *a, **k):
    if request.url.host == 'api.test.example':
        return await _real_async(self, request, *a, **k)
    OUT.append(str(request.url.copy_with(query=None)))
    raise httpx.ConnectError('outbound blocked by test', request=request)


@pytest.fixture(scope='module', autouse=True)
def isolated_db():
    run(A.seed())
    run(H.TDB.tejas_phone_profiles.insert_one({'id': 'p6-student', 'phone': '+916000000000', 'test_account': True}))
    httpx.AsyncClient.send = _rec
    yield
    httpx.AsyncClient.send = _real_async
    run(A.drop())


def req(method, path):
    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url='https://api.test.example') as c:
            return await c.request(method, path)
    return run(go())


def test_ledger_no_open_rows():
    sys.path.insert(0, '/app/scripts/neetlive')
    import host_ledger
    open_rows = [f'{r[0]}:{r[1]}' for r in host_ledger.rows() if r[4] in ('OPEN', 'tool')]
    assert open_rows == [], open_rows[:20]


def test_collector_off_even_with_key(monkeypatch):
    monkeypatch.setenv('JLIVE_TRACKING_SECRET_KEY', 'k' * 32)
    monkeypatch.delenv('JLIVE_COLLECTOR_URL', raising=False)
    n = len(OUT)
    run(jl_track._send('p6_event', 'p6-student', {}, 'e-p6'))
    assert OUT[n:] == []


def test_indexnow_off_without_its_own_site(monkeypatch):
    # Phase 89 fail-closed rule: live() is true only when the told-about address is the site's own site_url host and the server runs on it.
    from tejas.exam_site import SITE
    monkeypatch.setitem(SITE, 'site_url', 'https://neetlive.ai')   # NeetLive's LOCAL value, set here so the check never depends on load order
    home = 'neetlive.ai'
    monkeypatch.delenv('INDEXNOW_SITE_URL', raising=False)
    for host in ('https://neetlive-x.emergent.host', 'https://jeelive.ai', os.environ['FRONTEND_URL']):
        monkeypatch.setenv('FRONTEND_URL', host)
        assert seo_indexnow.live() is False, host
    monkeypatch.setenv('INDEXNOW_SITE_URL', 'https://neetlive-x.emergent.host')
    monkeypatch.setenv('FRONTEND_URL', 'https://neetlive-x.emergent.host')
    assert seo_indexnow.live() is False   # not the site_url host
    monkeypatch.delenv('INDEXNOW_SITE_URL')
    for own in (f'https://{home}', f'https://www.{home}'):
        monkeypatch.setenv('FRONTEND_URL', own)
        assert seo_indexnow.live() is True, own
    assert seo_indexnow.live(came_in_on='x.preview.emergentagent.com') is False
    monkeypatch.setenv('FRONTEND_URL', 'https://other.emergent.host')
    assert seo_indexnow.live() is False


def test_indexnow_send_makes_no_request_here(monkeypatch):
    monkeypatch.delenv('INDEXNOW_SITE_URL', raising=False)
    n = len(OUT)
    run(seo_indexnow.send('test'))
    assert OUT[n:] == []


def test_guides_links_use_own_host():
    r = req('GET', '/api/guides/sitemap.xml')
    assert r.status_code == 200 and 'jeelive' not in r.text.lower()


@pytest.mark.parametrize('tool,args', [('load_live.py', ['https://jeelive.ai', '+91600001', 'x', '1']),
                                       ('live_owner.py', ['https://jeelive.ai', 'count']),
                                       ('build_pin_app_handoff.py', [])])
def test_live_tools_refuse_foreign_host(tool, args):
    p = subprocess.run([sys.executable, f'tools/{tool}', *args], cwd=BACKEND, capture_output=True, text=True, timeout=60,
                       env={**os.environ, 'PYTHONPATH': str(BACKEND)})
    lines = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
    assert p.returncode != 0 and len(lines) == 1 and 'REFUSED' in lines[0], lines[-3:]


def test_live_tool_guard_allows_own_host():
    sys.path.insert(0, str(BACKEND / 'tools'))
    import own_host
    own_host.refuse_unless_own(OWN_ORIGIN)
    own_host.refuse_unless_own('http://127.0.0.1:8790')


STUDENT_GETS = ['/api/auth/me', '/api/auth/session', '/api/app-first', '/api/catalog/exams', '/api/choice/home', '/api/dream', '/api/me/preferences',
                '/api/me/referral', '/api/mission/me', '/api/my/misfire/summary', '/api/my/tests', '/api/profile/rank-details', '/api/rank/x/adv/meta',
                '/api/rank/x/wb/meta', '/api/rapid-fire/state', '/api/series/all-india-jee', '/api/series/all-india-jee/history',
                '/api/series/all-india-jee/streak', '/api/attempt-papers/jan-2027/status']
OWNER_GETS = ['/api/admin/catalog', '/api/admin/machine/status', '/api/admin/master/summary', '/api/admin/seo', '/api/admin/seo/indexnow',
              '/api/admin/seo/search-students', '/api/admin/storage/health']


def _session(path, body):
    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url='https://api.test.example') as c:
            r = await c.post(path, json=body, headers={'Origin': list(__import__('server').origins)[0]})
            return r.status_code, dict(r.cookies)
    return run(go())


def _gets(cookies, paths):
    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url='https://api.test.example') as c:
            c.cookies.update(cookies)
            return [(p, (await c.get(p)).status_code) for p in paths]
    return run(go())


# REQ-76: the API calls of the walked student journey (Home, series, My Tests, Rank, Mission) and the owner's Super Admin home
def test_walked_journey_no_outbound():
    n = len(OUT)
    code, stu = _session('/api/auth/phone/signup', {'phone': '6000000977', 'pin': '4821', 'confirm_pin': '4821'})
    assert code == 200, code
    got = _gets(stu, STUDENT_GETS)
    code, own = _session('/api/auth/login', {'email': A.OWNER_EMAIL, 'password': A.OWNER_PW})
    assert code == 200
    got += _gets(own, OWNER_GETS)
    assert all(c < 500 or p.startswith(('/api/dream', '/api/mission', '/api/rank', '/api/me/referral')) for p, c in got), got
    assert OUT[n:] == [], OUT[n:][:5]


def test_no_outbound_at_all():
    assert OUT == [], OUT[:5]
