"""TEST-ONLY NeetLive Phase 7: outside connections answer "not available" on an ISOLATED DB (in-process ASGI, real auth).
REQ-79 empty app server -> 503 try-again body, 0 outbound, student stays signed in; REQ-80/Q-21 black-hole app server -> 503 within 2 s;
REQ-82 Rapid Fire doors -> 503 "not available" while its addresses are empty; REQ-84 events add no delay.
Run: cd /app/backend/tests && python -m pytest test_p7_outside_isolated.py -p no:asyncio -n0 -q -p no:cacheprovider
"""
import asyncio, socket, threading, time
import httpx, pytest
import iso_auth_harness_iter118 as A
import server
from tejas import app_connect, rapid_fire_link, jl_track

H = A.H
LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(LOOP)
run = LOOP.run_until_complete
CANON = list(server.origins)[0]
TEST_HOST = 'api.test.example'
OUT, ALLOW = [], set()
_real = httpx.AsyncClient.send
RELAYS = [('GET', '/api/rank/meta'), ('POST', '/api/rank/estimate'), ('GET', '/api/dream'), ('POST', '/api/dream/mocks'),
          ('POST', '/api/dream/cheered'), ('GET', '/api/mission/me')]


async def _rec(self, request, *a, **k):
    if request.url.host == TEST_HOST or f'{request.url.host}:{request.url.port}' in ALLOW:
        return await _real(self, request, *a, **k)
    OUT.append(str(request.url.copy_with(query=None)))
    raise httpx.ConnectError('outbound blocked by test', request=request)


def black_hole():
    """A TCP server that accepts and never answers (the worst kind of upstream)."""
    s = socket.socket(); s.bind(('127.0.0.1', 0)); s.listen(200)
    held = []
    threading.Thread(target=lambda: [held.append(s.accept()) for _ in iter(int, 1)], daemon=True).start()
    return s.getsockname()[1]


@pytest.fixture(scope='module', autouse=True)
def isolated_db():
    run(A.seed())
    httpx.AsyncClient.send = _rec
    yield
    httpx.AsyncClient.send = _real
    run(A.drop())


def client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url='https://' + TEST_HOST, headers={'Origin': CANON}, timeout=30)


@pytest.fixture(scope='module')
def student():
    async def go():
        async with client() as c:
            r = await c.post('/api/auth/phone/signup', json={'phone': '6000000981', 'pin': '4821', 'confirm_pin': '4821'})
            assert r.status_code == 200, r.text[:200]
            return dict(r.cookies)
    return run(go())


def calls(cookies, items, **kw):
    async def go():
        async with client() as c:
            c.cookies.update(cookies)
            out = []
            for m, p in items:
                t = time.monotonic()
                r = await c.request(m, p, json={} if m == 'POST' else None, **kw)
                out.append((p, r.status_code, (time.monotonic() - t) * 1000, r.text))
            return out
    return run(go())


def test_empty_app_server_try_again_and_signed_in(student):
    assert app_connect.APP_API == ''
    n = len(OUT)
    for p, code, ms, body in calls(student, RELAYS):
        assert code == 503 and ('Retry dabao' in body or 'dobara try karo' in body), (p, code, body[:120])
    assert OUT[n:] == []
    assert calls(student, [('GET', '/api/auth/me')])[0][1] == 200


def test_black_hole_app_server_503_within_2s(student, monkeypatch):
    port = black_hole()
    ALLOW.add(f'127.0.0.1:{port}')
    monkeypatch.setattr(app_connect, 'APP_API', f'http://127.0.0.1:{port}')
    app_connect._http = None
    worst = {}
    for m, p in RELAYS:
        async def ten(m=m, p=p):
            async with client() as c:
                c.cookies.update(student)
                async def one():
                    t = time.monotonic(); r = await c.request(m, p, json={} if m == 'POST' else None)
                    return r.status_code, (time.monotonic() - t) * 1000
                return await asyncio.gather(*[one() for _ in range(10)])
        res = run(ten())
        assert all(code == 503 for code, _ in res), (p, res)
        worst[p] = max(ms for _, ms in res)
    print('WORST_MS', {k: round(v) for k, v in worst.items()})
    assert max(worst.values()) <= 2000, worst
    assert calls(student, [('GET', '/api/auth/me')])[0][1] == 200
    app_connect._http = None


def test_rapid_fire_doors_not_available():
    n = len(OUT)
    r = calls({}, [('GET', '/api/rapid-fire/connect?return_to=https%3A%2F%2Fx.test%2Fr&state=' + 'a' * 32 + '&challenge=' + 'b' * 43)])[0]
    assert r[1] == 503 and 'not available' in r[3], r[:2]
    import secrets as _s
    tok = _s.token_urlsafe(32)
    for p, body in (('/api/rapid-fire/exchange', {'code': tok, 'verifier': 'v' * 43, 'return_to': 'https://x.test/r'}),
                    ('/api/rapid-fire/check', {'links': [tok]})):
        async def go(p=p, body=body):
            async with client() as c:
                r = await c.post(p, json=body)
                return p, r.status_code, 0, r.text
        r = run(go())
        assert r[1] == 503 and 'not available' in r[3], r[:2]
    assert OUT[n:] == []


def test_events_add_no_delay(monkeypatch):
    monkeypatch.setenv('JLIVE_TRACKING_SECRET_KEY', 'k' * 32)
    async def go():
        t = time.monotonic()
        for _ in range(50):
            jl_track.track_server('p7_event', 'nobody', {})
        ms = (time.monotonic() - t) * 1000
        await asyncio.sleep(0.2)
        return ms
    assert run(go()) < 50


# REQ-88: student automatic AI solving answers 410 (PAID_AI_AUDIT.md row 1)
def test_student_auto_ai_solving_410(student):
    r = calls(student, [('POST', '/api/attempts/any/solutions/any')])[0]
    assert r[1] == 410 and 'paused' in r[3], r[:2]


# REQ-85 / REQ-86: CEO API and signups 503 with no key and with a made-up key; IndexNow on preview sends nothing
def test_ceo_and_indexnow_off():
    from tejas import seo_indexnow
    for p in ('/api/ceo/v1/summary', '/api/ceo/signups'):
        for h in ({}, {'Authorization': 'Bearer ' + 'm' * 40}):
            r = calls({}, [('GET', p)], headers=h)[0]
            assert r[1] in (503, 401) and 'phone' not in r[3], (p, r[1])
    n = len(OUT)
    out = run(seo_indexnow.send('test'))
    assert 'kuch nahi bheja' in out['status'] and OUT[n:] == []


def test_no_outbound_at_all():
    assert OUT == [], OUT[:5]
