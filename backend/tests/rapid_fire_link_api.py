"""TEST-ONLY (7 Dec 2026) Rapid Fire with no sign-in wall, Phase 1, the website's half (tejas/rapid_fire_link.py + the sign-in hooks in
auth.py, phone.py, students.py, account_delete.py). The real app on an isolated DB (iso_harness_book170) with TEST students and a TEST
owner/reviewer; Rapid Fire's server is a fake (httpx MockTransport): nothing leaves this machine. Drops only its own DB.
Run: cd /app/backend && python tests/rapid_fire_link_api.py"""
import asyncio, base64, hashlib, json, os, secrets, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as B  # noqa: E402  (imports the harness first: isolated DB)
from book_publishing_iso170 import H, check, client, mkstaff  # noqa: E402
import httpx  # noqa: E402
from tejas import rapid_fire_link as R  # noqa: E402

RET = 'https://jeelive-mobile.emergent.host/api/arena/website-signin'
PIN, PIN2 = '4826', '7391'
PUSHES, WORLD = [], {'answer': 200}
KEY = os.environ['APP_SERVER_KEY'] = 'TEST_' + secrets.token_urlsafe(24)   # this test process only
KEYED = []
# NeetLive Phase 7: the doors answer "not available" while Rapid Fire's addresses are empty; this test plays the configured case
R.RETURNS = frozenset({RET}); R.APP_API = R.APP_API or 'https://app.test.example'


def fake(request):
    if str(request.url) == R.APP_API + '/rf/website-signout':
        PUSHES.append(json.loads(request.content))
        KEYED.append(request.headers.get('x-jl-relay') == KEY)
        return httpx.Response(WORLD['answer'])
    return httpx.Response(599)


class Fake(httpx.AsyncClient):
    def __init__(self, **kw):
        super().__init__(transport=httpx.MockTransport(fake), **kw)


def pkce():
    v = secrets.token_urlsafe(48)
    return v, base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode()


def sha(x):
    return hashlib.sha256(x.encode()).hexdigest()


async def connect(c, challenge, prompt=None, state='state-0123456789abcdef', return_to=RET):
    q = {'return_to': return_to, 'state': state, 'challenge': challenge, **({'prompt': prompt} if prompt else {})}
    return await c.get('/api/rapid-fire/connect', params=q, follow_redirects=False)


def where(r):
    loc = r.headers.get('location', '')
    u = urlsplit(loc)
    return loc, f'{u.scheme}://{u.netloc}{u.path}' if u.scheme else u.path, {k: v[0] for k, v in parse_qs(u.query).items()}


async def link_for(c):
    """connect + exchange as the student signed in on c: (link, student) or (None, reply)."""
    v, ch = pkce()
    _, _, q = where(await connect(c, ch))
    if 'code' not in q:
        return None, q
    r = await server().post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})
    return (r.json()['link'], r.json()['student']) if r.status_code == 200 else (None, r.text)


async def alive(*ids):
    r = await server().post('/api/rapid-fire/check', json={'links': list(ids)})
    return r.json()['links']


def server(key=None):
    """Rapid Fire's server: no browser Origin header, its APP_SERVER_KEY in X-JL-Relay."""
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=B.client().base_url, timeout=60,
                             headers={'X-JL-Relay': KEY if key is None else key} if key != '' else {})


async def settle():
    for _ in range(50):
        if not R._pushes:
            return
        await asyncio.sleep(.05)


async def student(phone, c=None, pin=PIN, new=True):
    c = c or client()
    r = await c.post('/api/auth/phone/signup' if new else '/api/auth/phone', json={'phone': phone, 'pin': pin, **({'confirm_pin': pin} if new else {})})
    assert r.status_code == 200, r.text
    j = r.json()
    return c, j.get('user', j)


async def main():
    R.httpx = SimpleNamespace(AsyncClient=Fake, HTTPError=httpx.HTTPError)
    R.PUSH_WAITS = (0, 0, 0)
    own, _ = await mkstaff('owner', 'rf')
    rev, _ = await mkstaff('reviewer', 'rf')
    v, ch = pkce()

    # visitors
    anon = client()
    loc, base, q = where(await connect(anon, ch))
    check('visitor: back to Rapid Fire as a guest, state kept, no code', base == RET and q == {'guest': '1', 'state': 'state-0123456789abcdef'}, loc)
    loc, base, q = where(await connect(anon, ch, 'login'))
    nxt = q.get('next', '')
    check('visitor + prompt=login: the normal sign-in first, then /rapid-fire/continue with the same three values', base == '/login'
          and nxt.startswith('/rapid-fire/continue?') and parse_qs(urlsplit(nxt).query) == {'return_to': [RET], 'state': ['state-0123456789abcdef'], 'challenge': [ch]}, loc)
    check('visitor + prompt=signup: the normal sign-up first', where(await connect(anon, ch, 'signup'))[1] == '/signup')
    for label, kw in [('another return address', {'return_to': 'https://evil.example/cb'}), ('a return address with a query', {'return_to': RET + '?x=1'}),
                      ('a short state', {'state': 'short'}), ('a bad challenge', {'challenge': 'x' * 42})]:
        args = {'challenge': ch, **kw}
        r = await connect(anon, args.pop('challenge'), **args)
        check(f'refused (400): {label}', r.status_code == 400, (r.status_code, r.headers.get('location')))
    check('refused (422): an unknown prompt', (await connect(anon, ch, 'force')).status_code == 422)

    # a student signed in in this browser
    a_phone, b_phone, c_phone = '+919811100001', '+919811100002', '+919811100003'
    ca, a = await student(a_phone)
    r = await connect(ca, ch)
    loc, base, q = where(r)
    check('student: back to Rapid Fire with a one-time code and the state', base == RET and set(q) == {'code', 'state'} and len(q['code']) == 43, loc)
    check('nothing personal in the address (no number, no name, no session)', '9811100001' not in loc and 'access' not in loc.lower() and a['id'] not in loc, loc)
    check('the redirect is never stored', 'no-store' in r.headers.get('cache-control', ''), r.headers.get('cache-control'))
    s = server()
    for label, k in [('no key', ''), ('a wrong key', 'TEST_' + secrets.token_urlsafe(24))]:
        r1 = await server(k).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})
        r2 = await server(k).post('/api/rapid-fire/check', json={'links': [secrets.token_urlsafe(32)]})
        check(f'exchange and check with {label}: 403', r1.status_code == 403 and r2.status_code == 403, (r1.text, r2.text))
    bad = await s.post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': pkce()[0], 'return_to': RET})
    check('exchange with a wrong verifier: 400', bad.status_code == 400, bad.text)
    again = await s.post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})
    check('...and the code is spent: the right verifier afterwards is 400 too', again.status_code == 400, again.text)
    _, _, q = where(await connect(ca, ch))
    r = await s.post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': 'https://jeelive-mobile.emergent.host/api/arena/other'})
    check('exchange naming another return address: 400', r.status_code == 400, r.text)
    _, _, q = where(await connect(ca, ch))
    await H.TDB.tejas_rf_codes.update_one({'_id': sha(q['code'])}, {'$set': {'expires_at': datetime.now(timezone.utc) - timedelta(seconds=1)}})
    r = await s.post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})
    check('a code older than 60 s: 400', r.status_code == 400, r.text)
    _, _, q = where(await connect(ca, ch))
    await server('').post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})   # keyless: must not spend it
    r = await s.post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})
    j = r.json()
    check('exchange: 200 with a link and the student (id, name, mobile), even after a keyless try', r.status_code == 200 and len(j.get('link', '')) == 43
          and j.get('student') == {'id': a['id'], 'name': 'Learner', 'mobile': a_phone}, r.text)
    check('exchange is never stored', 'no-store' in r.headers.get('cache-control', ''))
    r2 = await s.post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})
    check('the same code twice: 400', r2.status_code == 400, r2.text)
    link_a = j['link']
    stored = await H.TDB.tejas_rf_links.find_one({})
    check('links and codes are kept only as SHA-256', stored['_id'] == sha(link_a) and not await H.TDB.tejas_rf_codes.find_one({'_id': q['code']}))
    check('check: the link is signed in', await alive(link_a) == {link_a: True})
    junk = secrets.token_urlsafe(32)
    check('check: unknown and malformed ids are simply not signed in', await alive(link_a, junk, 'short') == {link_a: True, junk: False, 'short': False})
    check('check: more than 500 ids refused (422)', (await s.post('/api/rapid-fire/check', json={'links': [junk] * 501})).status_code == 422)
    check('check: a browser (another origin) cannot call it', (await s.post('/api/rapid-fire/check', json={'links': [link_a]}, headers={'Origin': 'https://evil.example'})).status_code == 403)
    check('the website sign-in itself is unchanged', (await ca.get('/api/auth/me')).status_code == 200)

    # another student on the same browser
    ca2, _ = await student(a_phone, new=False)          # A's second device
    link_a2, _ = await link_for(ca2)
    PUSHES.clear()
    _, b = await student(b_phone, c=ca)                  # B signs up on A's browser
    await settle()
    check('another student signs in on the same browser: the earlier link ends', await alive(link_a, link_a2) == {link_a: False, link_a2: True})
    check('...Rapid Fire is told at once (sha256 of the link, reason), with the server key', PUSHES == [{'links_sha256': [sha(link_a)], 'reason': 'another_sign_in'}]
          and KEYED[-1] is True, PUSHES)
    check('...this browser is now B; A stays signed in on the other device', (await ca.get('/api/auth/me')).json()['id'] == b['id']
          and (await ca2.get('/api/auth/me')).status_code == 200)
    link_b, sb = await link_for(ca)
    check('B through the same browser: B, never A', sb['id'] == b['id'], sb)

    # sign-out
    PUSHES.clear()
    r = await ca.post('/api/auth/logout')
    await settle()
    check('sign-out: 200, the link ends, Rapid Fire is told', r.status_code == 200 and await alive(link_b) == {link_b: False}
          and PUSHES == [{'links_sha256': [sha(link_b)], 'reason': 'signed_out'}], PUSHES)
    check('after sign-out the browser is a guest for Rapid Fire', where(await connect(ca, ch))[2].get('guest') == '1')

    # PIN change, Forgot PIN, owner reset
    PUSHES.clear()
    r = await ca2.post('/api/auth/pin', json={'phone': a_phone, 'new_pin': PIN2, 'confirm_pin': PIN2})
    await settle()
    check('PIN change: the link ends, Rapid Fire is told', r.status_code == 200 and await alive(link_a2) == {link_a2: False}
          and PUSHES == [{'links_sha256': [sha(link_a2)], 'reason': 'pin_changed'}], (r.text, PUSHES))
    link_a3, sa3 = await link_for(ca2)
    check('the same browser, signed in with the new PIN, links again', link_a3 and sa3['id'] == a['id'], sa3)
    PUSHES.clear()
    r = await client().post('/api/auth/pin/reset', json={'phone': a_phone, 'new_pin': PIN, 'confirm_pin': PIN})
    await settle()
    check('Forgot PIN: the link ends, Rapid Fire is told', r.status_code == 200 and await alive(link_a3) == {link_a3: False}
          and PUSHES == [{'links_sha256': [sha(link_a3)], 'reason': 'pin_changed'}], (r.text, PUSHES))
    cd, _ = await student(a_phone, new=False)
    link_a4, _ = await link_for(cd)
    pv = (await H.TDB.tejas_phone_profiles.find_one({'id': a['id']}))['pin_version']
    PUSHES.clear()
    r = await own.post('/api/auth/owner/student-pin-reset', json={'phone': a_phone, 'new_pin': PIN2, 'confirm_pin': PIN2, 'expected_pin_version': pv})
    await settle()
    check('owner PIN reset: the link ends, Rapid Fire is told', r.status_code == 200 and await alive(link_a4) == {link_a4: False}
          and PUSHES and PUSHES[0]['reason'] == 'pin_changed', (r.text, PUSHES))

    # block and delete
    ce, _ = await student(a_phone, new=False, pin=PIN2)
    link_a5, _ = await link_for(ce)
    PUSHES.clear()
    r = await own.post(f"/api/admin/students/{a['id']}/block")
    await settle()
    check('block: the link ends, Rapid Fire is told', r.status_code == 200 and await alive(link_a5) == {link_a5: False}
          and PUSHES == [{'links_sha256': [sha(link_a5)], 'reason': 'blocked'}], (r.text, PUSHES))
    cc, _ = await student(c_phone)
    link_c, _ = await link_for(cc)
    PUSHES.clear()
    r = await cc.post('/api/me/account/delete', json={'pin': PIN})
    await settle()
    check('delete: the link ends, Rapid Fire is told', r.status_code == 200 and await alive(link_c) == {link_c: False}
          and PUSHES == [{'links_sha256': [sha(link_c)], 'reason': 'deleted'}], (r.text, PUSHES))

    # staff, an expired access cookie, the app's own server calling sign-in
    for label, c in [('owner', own), ('reviewer', rev)]:
        check(f'{label} signed in: Rapid Fire guest, even with prompt=login (no loop)', where(await connect(c, ch))[2].get('guest') == '1'
              and where(await connect(c, ch, 'login'))[2].get('guest') == '1')
    cf, f = await student('+919811100004')
    cf.cookies.delete('access_token')
    r = await connect(cf, ch)
    check('only the 7-day cookie left: still a code, and the website cookie is renewed like /auth/session does',
          'code' in where(r)[2] and 'access_token=' in r.headers.get('set-cookie', ''), r.headers.get('set-cookie', '')[:80])
    app_srv = server()
    r = await app_srv.post('/api/auth/phone', json={'phone': '+919811100004', 'pin': PIN})
    kept = r.cookies.get('access_token')
    await app_srv.post('/api/auth/phone', json={'phone': '+919811100004', 'pin': PIN})   # again, carrying the first sign-in's cookies
    me = await server().get('/api/auth/me', cookies={'access_token': kept})
    check('a sign-in with no browser Origin (the app or a server) never switches off a session it carries', me.status_code == 200, me.text)

    # a push that fails never stops a sign-out
    cg, _ = await student('+919811100006')
    link_g, _ = await link_for(cg)
    WORLD['answer'], PUSHES[:] = 500, []
    r = await cg.post('/api/auth/logout')
    await settle()
    check('Rapid Fire down: sign-out still 200, tried 3 times, the link still ends', r.status_code == 200 and len(PUSHES) == 3
          and await alive(link_g) == {link_g: False}, len(PUSHES))
    WORLD['answer'] = 200

    # owner's switch (only the card's words)
    check('switch: Off at first', (await anon.get('/api/rapid-fire/state')).json() == {'one_sign_in': False})
    check('switch: signed out 401, reviewer 403', (await anon.put('/api/admin/rapid-fire', json={'on': True})).status_code == 401
          and (await rev.put('/api/admin/rapid-fire', json={'on': True})).status_code == 403)
    r = await own.put('/api/admin/rapid-fire', json={'on': True})
    check('switch: owner turns it On, audited', r.status_code == 200 and (await anon.get('/api/rapid-fire/state')).json() == {'one_sign_in': True}
          and await H.TDB.tejas_audits.count_documents({'action': 'Rapid Fire one sign-in switch'}) == 1, r.text)
    await own.put('/api/admin/rapid-fire', json={'on': False})

    # too many bounces from one network: back as a guest, never an error page (app's ask, 8 Dec)
    rs = [await connect(anon, ch) for _ in range(125)]
    _, _, q = where(rs[-1])
    check('more than 120 bounces a minute from one network: every answer a 302 to the return address; over the limit guest=1 + state, no code',
          all(r.status_code == 302 for r in rs) and where(rs[-1])[1] == RET and q.get('guest') == '1' and q.get('state') == 'state-0123456789abcdef' and 'code' not in q,
          (rs[-1].status_code, q))
    before = await H.TDB.tejas_rf_codes.count_documents({})
    cz, _ = await student('+919811100009')
    check('...(that student is signed in on the website)', (await cz.get('/api/auth/me')).status_code == 200)
    r = await connect(cz, ch)
    _, _, q = where(r)
    check('...a signed-in student over the limit also goes back as a guest: no code made, no sign-in screen', r.status_code == 302
          and q.get('guest') == '1' and 'code' not in q and await H.TDB.tejas_rf_codes.count_documents({}) == before, (r.status_code, q))
    r = await connect(anon, ch, state='bad')
    check('...a bad link over the limit is still 400, never a redirect', r.status_code == 400, r.status_code)


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('completed without exception', False, repr(e))
    finally:
        R.httpx = httpx
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in B.RESULTS if not r[1]]
        print('dropped', H.TEST_DB)
        print(f'TOTAL {len(B.RESULTS)} PASS {len(B.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
