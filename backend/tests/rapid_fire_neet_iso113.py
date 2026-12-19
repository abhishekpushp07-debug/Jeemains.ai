"""TEST-ONLY Phase 113 (REQ-754…774, JRN-635…645, Q-122…126): NeetLive's 4 Rapid Fire sign-in doors to the app team's NEET contract, on a
disposable DB (dropped) with TEST students and a TEST owner. The sign-out push goes to a stand-in app server on 127.0.0.1 (never the real
app host). The Rapid Fire key value is then searched for in every log line, every later answer and the files under /app/memory and /app/backend.
Run: cd /app/backend && python tests/rapid_fire_neet_iso113.py"""
import asyncio, base64, hashlib, json, logging, os, secrets, subprocess, sys, threading, time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, client, mkstaff, _oj  # noqa: E402
from g5_accounts_iso43 import PIN  # noqa: E402
import httpx  # noqa: E402
from starlette.requests import Request  # noqa: E402
from tejas import rapid_fire_link as R, phone, structure  # noqa: E402

RET = 'https://jeelive-mobile.emergent.host/api/arena/neetlive-signin'
STATE = 'state-0123456789abcdef'
LOGS, SEEN, GOT = [], [], []
STAND = {'answer': 200}


class Grab(logging.Handler):
    def emit(self, rec):
        try:
            LOGS.append(rec.getMessage())
        except Exception:  # noqa: BLE001
            pass


class StandIn(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get('content-length') or 0))
        GOT.append({'path': self.path, 'key': self.headers.get('x-jl-relay'), 'body': body.decode()})
        self.send_response(STAND['answer']); self.send_header('content-type', 'application/json'); self.end_headers()
        self.wfile.write(b'{"data":{"ok":true},"error":null,"meta":{}}')

    def log_message(self, *a):
        pass


def pkce():
    v = secrets.token_urlsafe(48)
    return v, base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode()


def sha(x):
    return hashlib.sha256(x.encode()).hexdigest()


_ips = iter(range(1, 60000))


def browser():
    """A browser on its own network (its own X-Forwarded-For student hop, left of a Cloudflare hop)."""
    n = next(_ips)
    c = client()
    c.headers['X-Forwarded-For'] = f'49.{36 + n // 65000}.{(n // 250) % 250}.{n % 250 + 1}, 104.16.0.1, 10.0.0.1'
    return c


def server(key):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=client().base_url, timeout=60,
                             headers={'X-JL-Relay': key} if key else {})


def where(r):
    loc = r.headers.get('location', '')
    u = urlsplit(loc)
    return loc, (f'{u.scheme}://{u.netloc}{u.path}' if u.scheme else u.path), {k: v[0] for k, v in parse_qs(u.query).items()}


async def connect(c, ch, prompt=None, state=STATE, return_to=RET):
    q = {'return_to': return_to, 'state': state, 'challenge': ch, **({'prompt': prompt} if prompt else {})}
    return await c.get('/api/rapid-fire/connect', params=q, follow_redirects=False)


async def student(name='Asha Verma'):
    c = browser()
    ph = '9' + f'{secrets.randbelow(10 ** 9):09d}'
    r = await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': PIN, 'confirm_pin': PIN})
    assert r.status_code == 200, r.text
    u = r.json().get('user', r.json())
    await H.TDB.tejas_phone_profiles.update_one({'id': u['id']}, {'$set': {'display_name': name}})
    return c, u, ph


async def settle():
    for _ in range(200):
        if not R._pushes:
            return
        await asyncio.sleep(.02)


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    logging.getLogger().addHandler(Grab()); logging.getLogger().setLevel(logging.DEBUG)
    srv = ThreadingHTTPServer(('127.0.0.1', 0), StandIn); threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.environ['RAPID_FIRE_SIGNOUT_URL'] = f'http://127.0.0.1:{srv.server_port}/api/rf/neetlive-signout'   # this test process only
    os.environ['APP_SERVER_KEY'] = 'TEST-env-' + secrets.token_urlsafe(24)
    R.PUSH_WAITS = (0, 0.05, 0.1)
    check('NeetLive profile and the built-in return address (env RAPID_FIRE_RETURN_URLS empty here)', R._neet() and R._neet_returns() == {RET}
          and not os.environ.get('RAPID_FIRE_RETURN_URLS'), R._neet_returns())
    own, _ = await mkstaff('owner', 'rf113')
    anon = browser()

    # JRN-635 state
    r = await anon.get('/api/rapid-fire/state'); j = _oj(r)
    check('JRN-635 state: 200, wrapper, data.ok = true, one_sign_in kept', r.status_code == 200 and j['data']['ok'] is True and 'one_sign_in' in j['data']
          and j['error'] is None and j['meta'].get('api_version') == '1', j)

    # JRN-645 no key yet
    cs, us, _ = await student()
    v, ch = pkce()
    loc, base, q = where(await connect(cs, ch))
    check('JRN-645 no Rapid Fire key: a signed-in student is sent back as a guest (no code minted)', base == RET and q == {'guest': '1', 'state': STATE}
          and await H.TDB.tejas_rf_codes.count_documents({}) == 0, loc)
    for door, body in (('exchange', {'code': 'a' * 43, 'verifier': v, 'return_to': RET}), ('check', {'links': ['a' * 43]})):
        r = await server('x' * 43).post(f'/api/rapid-fire/{door}', json=body); j = _oj(r)
        check(f'JRN-645 no key: {door} 503 "Rapid Fire is not available right now." in the wrapper', r.status_code == 503 and j['data'] is None
              and j['error']['message'] == 'Rapid Fire is not available right now.', (r.status_code, j))

    # JRN-636 the owner's key
    stu_c = cs
    s1 = (await stu_c.get('/api/admin/rapid-fire-keys')).status_code; s2 = (await anon.get('/api/admin/rapid-fire-keys')).status_code
    s3 = (await stu_c.post('/api/admin/rapid-fire-keys', json={})).status_code
    check('JRN-636 owner-only: student 403, signed-out 401, student cannot make a key', (s1, s2, s3) == (403, 401, 403), (s1, s2, s3))
    r = await own.post('/api/admin/rapid-fire-keys', json={}); k1 = r.json()
    K1 = k1.get('key', '')
    check('REQ-769 a key of 43+ random characters, shown once', r.status_code == 200 and len(K1) >= 43 and k1.get('shown_once') is True, (r.status_code, len(K1)))
    doc = await H.TDB.tejas_rf_keys.find_one({'id': k1['id']}, {'_id': 0})
    check('REQ-771 stored encrypted at rest + its SHA-256 (the raw key in no field)', doc and K1 not in json.dumps(doc, default=str) and doc['hash'] == sha(K1)
          and R._open(doc['sealed']) == K1, sorted(doc or {}))
    r = await own.post('/api/admin/rapid-fire-keys', json={}); K2 = r.json().get('key', '')
    r3 = await own.post('/api/admin/rapid-fire-keys', json={})
    check('REQ-769 at most 2 active (a third: 409)', r.status_code == 200 and r3.status_code == 409, (r.status_code, r3.status_code))
    lst = await own.get('/api/admin/rapid-fire-keys'); SEEN.append(lst.text); d = lst.json()
    check('REQ-774 the card: fingerprint / created only, the key never shown again', d['active'] == 2 and K1 not in lst.text and K2 not in lst.text
          and all(set(x) == {'id', 'fingerprint', 'created_at', 'retired_at', 'active'} for x in d['keys']), d)
    r = await own.post(f"/api/admin/rapid-fire-keys/{k1['id']}/retire", json={})
    kid2 = next(x['id'] for x in d['keys'] if x['id'] != k1['id'])
    r2 = await own.post(f'/api/admin/rapid-fire-keys/{kid2}/retire', json={})
    check('rotation: the older retires, the last active cannot (409)', r.status_code == 200 and r2.status_code == 409, (r.status_code, r2.status_code))
    rs = await asyncio.gather(*[own.post('/api/admin/rapid-fire-keys', json={}) for _ in range(4)])
    act = await H.TDB.tejas_rf_keys.count_documents({'retired_at': None})
    check('REQ-769 4 creates at once with 1 active: exactly 1 more made, never 3 active', act == 2 and sorted(x.status_code for x in rs) == [200, 409, 409, 409], (act, [x.status_code for x in rs]))
    extra = next(x.json() for x in rs if x.status_code == 200)
    rs = await asyncio.gather(*[own.post(f'/api/admin/rapid-fire-keys/{i}/retire', json={}) for i in (kid2, extra['id'])])
    act = await H.TDB.tejas_rf_keys.count_documents({'retired_at': None})
    check('2 retires at once with 2 active: one goes, never 0 active', act == 1 and sorted(x.status_code for x in rs) == [200, 409], (act, [x.status_code for x in rs]))
    alive = await H.TDB.tejas_rf_keys.find_one({'retired_at': None}, {'_id': 0, 'id': 1})
    KEY = K2 if alive['id'] == kid2 else extra['key']
    au = [a async for a in H.TDB.tejas_audits.find({'action': {'$regex': '^rapid_fire_key_'}}, {'_id': 0})]
    check('the audit rows name the owner by id only (no email or other fields)', au and all(isinstance(a['actor'], str) for a in au), [type(a['actor']).__name__ for a in au])

    # JRN-642 keys never open each other's doors
    ak = (await own.post('/api/admin/app-keys', json={})).json().get('key', '')
    from tejas import app_keys
    await app_keys.refresh(force=True)
    for label, k in (('no key', ''), ('a wrong key', secrets.token_urlsafe(32)), ('a Phase 107 app account key', ak),
                     ('the env APP_SERVER_KEY', os.environ['APP_SERVER_KEY']), ('the retired Rapid Fire key', K1)):
        r1 = await server(k).post('/api/rapid-fire/exchange', json={'code': 'a' * 43, 'verifier': v, 'return_to': RET})
        r2 = await server(k).post('/api/rapid-fire/check', json={'links': ['a' * 43]})
        check(f'JRN-642 {label}: exchange + check 403 in the wrapper', r1.status_code == 403 and r2.status_code == 403 and _oj(r1)['error'] and _oj(r2)['data'] is None, (r1.text[:120], r2.text[:120]))
    for label, raw in (('broken JSON', b'{not json'), ('an empty body', b'{}'), ('no links', b'{"links": []}')):
        r = await server('').post('/api/rapid-fire/check', content=raw, headers={'content-type': 'application/json'})
        r2 = await server('').post('/api/rapid-fire/exchange', content=raw, headers={'content-type': 'application/json'})
        check(f'REQ-766 nothing read before the key: {label} without a key is 403 (not 400 / 422)', r.status_code == 403 and r2.status_code == 403, (r.status_code, r2.status_code))
    rq = Request({'type': 'http', 'method': 'POST', 'path': '/', 'headers': [(b'x-jl-relay', KEY.encode())], 'client': ('127.0.0.1', 5)})
    check('REQ-770 the Rapid Fire key does not open the app account / test doors', phone.app_server(rq) == (False, None))

    # JRN-641 bad connect visits
    n0 = await H.TDB.tejas_rf_codes.count_documents({})
    for label, kw in (('another host', {'return_to': 'https://evil.example/api/arena/neetlive-signin'}), ('an extra path', {'return_to': RET + '/x'}),
                      ('http', {'return_to': RET.replace('https', 'http')}), ("JeeLive's return address", {'return_to': 'https://jeelive-mobile.emergent.host/api/arena/website-signin'}),
                      ('a query', {'return_to': RET + '?x=1'}), ('a bad state', {'state': 'short'}), ('a bad challenge', {'ch': 'x' * 42})):
        r = await connect(cs, kw.pop('ch', ch), **kw)
        check(f'JRN-641 400: {label}', r.status_code == 400 and _oj(r)['error'], (r.status_code, r.headers.get('location')))
    check('JRN-641 no code minted by any bad visit', await H.TDB.tejas_rf_codes.count_documents({}) == n0)

    # JRN-637 the happy path
    me = (await cs.get('/api/auth/me')).json(); me = me.get('user', me)
    r = await connect(cs, ch); loc, base, q = where(r)
    check('JRN-637 302 to neetlive-signin with a 43-char code and the same state', r.status_code == 302 and base == RET and set(q) == {'code', 'state'}
          and len(q['code']) == 43 and q['state'] == STATE and 'no-store' in r.headers.get('cache-control', ''), loc)
    r = await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET}); SEEN.append(r.text); j = _oj(r)
    dd = j.get('data') or {}
    check('JRN-637 exchange: data = {student: {id, name}, link}, nothing else', r.status_code == 200 and set(dd) == {'student', 'link'} and set(dd['student']) == {'id', 'name'}
          and j['error'] is None, j)
    check('REQ-762 id stable, 8-61 characters, the same id as the app account API (/auth/me)', 8 <= len(dd['student']['id']) <= 61 and dd['student']['id'] == me['id'] == us['id'], dd)
    check('REQ-762 name is the first name only; link is 43 characters', dd['student']['name'] == 'Asha' and len(dd['link']) == 43, dd)
    LINK1 = dd['link']

    # Q-123 one-time code
    r = await connect(cs, ch); code = where(r)[2]['code']
    rs = await asyncio.gather(*[server(KEY).post('/api/rapid-fire/exchange', json={'code': code, 'verifier': v, 'return_to': RET}) for _ in range(10)])
    ok = [x for x in rs if x.status_code == 200]
    check('Q-123 10 concurrent replays of one code: exactly one succeeds, 9 answer 400 in the wrapper', len(ok) == 1 and sum(x.status_code == 400 and _oj(x)['error'] is not None for x in rs) == 9,
          [x.status_code for x in rs])
    bad = 0
    _, _, q = where(await connect(cs, ch))
    await H.TDB.tejas_rf_codes.update_one({'_id': sha(q['code'])}, {'$set': {'expires_at': datetime.now(timezone.utc) - timedelta(seconds=1)}})
    bad += (await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})).status_code != 400
    _, _, q = where(await connect(cs, ch))
    bad += (await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': pkce()[0], 'return_to': RET})).status_code != 400
    bad += (await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET})).status_code != 400   # spent by the wrong try
    _, _, q = where(await connect(cs, ch))
    bad += (await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v, 'return_to': RET + 'x'})).status_code != 400
    check('Q-123 codes accepted after 60 s / with a wrong verifier / after a wrong try / for another return_to: 0', bad == 0, bad)

    # Q-122 privacy: 50 exchanges
    leaks = 0
    people = []
    for i in range(5):
        c, u, ph = await student(f'Ravi{i} Kumar Sharma')
        people.append((c, u, ph))
    for i in range(50):
        c, u, ph = people[i % 5]
        v2, ch2 = pkce()
        _, _, q = where(await connect(c, ch2))
        r = await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v2, 'return_to': RET}); SEEN.append(r.text)
        t = r.text
        sid = [x for x in c.cookies.jar]
        dd = (_oj(r) or {}).get('data') or {}
        leaks += (r.status_code != 200 or set(dd) != {'student', 'link'} or set(dd['student']) != {'id', 'name'} or dd['student']['name'] != f'Ravi{i % 5}'
                  or ph[-10:] in t or 'Kumar' in t or 'Sharma' in t or any(ck.value in t for ck in sid))
    check('Q-122 50 exchanges: 0 answers with a phone, PIN, session id, token or full name', leaks == 0, leaks)

    # JRN-639 / JRN-640 guests and prompts
    v3, ch3 = pkce()
    loc, base, q = where(await connect(anon, ch3, 'none'))
    check('JRN-639 signed out + prompt=none: guest=1 with the state', base == RET and q == {'guest': '1', 'state': STATE}, loc)
    for prompt, page in (('login', '/login'), ('signup', '/signup')):
        loc, base, q = where(await connect(anon, ch3, prompt)); nxt = q.get('next', '')
        check(f'JRN-639 prompt={prompt}: NeetLive {page} first, then /rapid-fire/continue with the same three values', base == page
              and parse_qs(urlsplit(nxt).query) == {'return_to': [RET], 'state': [STATE], 'challenge': [ch3]} and nxt.startswith('/rapid-fire/continue?'), loc)
    nc, nu, nph = await student('Meera')   # "signs in" after the login page: the continue page calls connect with prompt=none
    loc, base, q = where(await connect(nc, ch3, 'none'))
    check('JRN-639 after the sign-in, back to return_to with a code', base == RET and len(q.get('code', '')) == 43, loc)
    loc, base, q = where(await connect(own, ch3))
    check('JRN-640 owner / staff signed in: guest=1', base == RET and q == {'guest': '1', 'state': STATE}, loc)
    rl = browser()
    rs = [await connect(rl, ch3) for _ in range(121)]
    check('JRN-640 / REQ-761 121 visits from one network in a minute: every one a 302, the last guest=1, never 429',
          all(x.status_code == 302 for x in rs) and where(rs[-1])[2] == {'guest': '1', 'state': STATE}, [x.status_code for x in rs][-3:])

    # JRN-643 / Q-125 check
    rnd = [secrets.token_urlsafe(32) for _ in range(499)]
    times = []
    for _ in range(20):
        t0 = time.perf_counter()
        r = await server(KEY).post('/api/rapid-fire/check', json={'links': [LINK1] + rnd})
        times.append((time.perf_counter() - t0) * 1000)
    lk = _oj(r)['data']['links']
    p95 = sorted(times)[18]
    check('JRN-643 check with 500 links: 200, the live link true, the 499 others false', r.status_code == 200 and lk[LINK1] is True and sum(lk.values()) == 1 and len(lk) == 500, sum(lk.values()))
    check(f'Q-125 check 500 links p95 = {p95:.0f} ms (Must 3000, Plan 500)', p95 < 3000, p95)

    # JRN-644 / Q-124 sign-out reach + push
    secs, pushes_ok = [], 0
    for i in range(20):
        c, u, ph = await student(f'Tara{i}')
        v4, ch4 = pkce()
        _, _, q = where(await connect(c, ch4))
        link = _oj(await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v4, 'return_to': RET}))['data']['link']
        n = len(GOT)
        t0 = time.perf_counter()
        out = await c.post('/api/auth/logout')
        dead = _oj(await server(KEY).post('/api/rapid-fire/check', json={'links': [link]}))['data']['links'][link] is False
        secs.append(time.perf_counter() - t0 if dead and out.status_code == 200 else 99)
        await settle()
        new = GOT[n:]
        pushes_ok += len(new) == 1 and new[0]['path'] == '/api/rf/neetlive-signout' and new[0]['key'] == KEY and json.loads(new[0]['body']) == {'links_sha256': [sha(link)], 'reason': 'signed_out'}
    check(f'Q-124 20 sign-outs: check says false at once (worst {max(secs):.2f} s, Must 1 s)', max(secs) < 1, secs)
    check('JRN-644 20 pushes: POST /api/rf/neetlive-signout, X-JL-Relay = the key, body {links_sha256: [sha256], reason: signed_out}', pushes_ok == 20, pushes_ok)

    async def with_link():
        c, u, ph = await student('Isha Rao')
        v5, ch5 = pkce()
        _, _, q = where(await connect(c, ch5))
        return c, u, ph, _oj(await server(KEY).post('/api/rapid-fire/exchange', json={'code': q['code'], 'verifier': v5, 'return_to': RET}))['data']['link']

    async def ends(label, act):
        c, u, ph, link = await with_link()
        n = len(GOT)
        st = await act(c, u, ph)
        dead = _oj(await server(KEY).post('/api/rapid-fire/check', json={'links': [link]}))['data']['links'][link] is False
        await settle()
        got = [json.loads(g['body']) for g in GOT[n:]]
        check(f'JRN-644 {label}: the action completes, check false at once, the push names the link with reason signed_out',
              st == 200 and dead and {'links_sha256': [sha(link)], 'reason': 'signed_out'} in got, (st, dead, got))

    await ends('PIN change', lambda c, u, ph: _st(c.post('/api/auth/pin', json={'phone': ph, 'new_pin': '7391', 'confirm_pin': '7391'})))
    await ends('Forgot PIN', lambda c, u, ph: _st(browser().post('/api/auth/pin/reset', json={'phone': ph, 'new_pin': '7392', 'confirm_pin': '7392'})))

    async def owner_reset(c, u, ph):
        pv = (await H.TDB.tejas_phone_profiles.find_one({'id': u['id']}, {'pin_version': 1})).get('pin_version', 0)
        return (await own.post('/api/auth/owner/student-pin-reset', json={'phone': ph, 'new_pin': '7393', 'confirm_pin': '7393', 'expected_pin_version': pv})).status_code
    await ends('owner PIN reset', owner_reset)
    await ends('owner block', lambda c, u, ph: _st(own.post(f"/api/admin/students/{u['id']}/block", json={})))
    await ends('account delete', lambda c, u, ph: _st(c.post('/api/me/account/delete', json={'pin': PIN})))

    # REQ-768 a failing stand-in never stops the sign-out
    STAND['answer'] = 500
    c, u, ph, link = await with_link()
    n = len(GOT)
    out = await c.post('/api/auth/logout')
    dead = _oj(await server(KEY).post('/api/rapid-fire/check', json={'links': [link]}))['data']['links'][link] is False
    await settle()
    check('REQ-768 the stand-in answers 500: sign-out still 200, check false, the push was retried', out.status_code == 200 and dead and len(GOT) - n >= 3, (out.status_code, dead, len(GOT) - n))
    STAND['answer'] = 200
    srv_port = srv.server_port
    srv.shutdown(); srv.server_close()
    c, u, ph, link = await with_link()
    out = await c.post('/api/auth/logout'); await settle()
    check('REQ-768 the stand-in is down: sign-out still 200', out.status_code == 200, out.status_code)

    sealed = (await H.TDB.tejas_rf_keys.find_one({'retired_at': None}))['sealed']
    await H.TDB.tejas_rf_keys.update_one({'retired_at': None}, {'$set': {'sealed': R._seal('x') [:-4] + 'AAAA'}})
    c, u, ph, link = await with_link()
    out = await c.post('/api/auth/logout'); await settle()
    m = (await own.get('/api/admin/rapid-fire-keys')).json()['meter']
    check('a key that can no longer be read (JWT_SECRET changed): sign-out still 200, the card says so', out.status_code == 200 and 'unreadable' in m['push']['result'], m['push'])
    await H.TDB.tejas_rf_keys.update_one({'retired_at': None}, {'$set': {'sealed': sealed}})

    # REQ-774 the card's meter
    lst = await own.get('/api/admin/rapid-fire-keys'); SEEN.append(lst.text); m = lst.json()['meter']
    check('REQ-774 the card shows the last exchange / check / push time and result', all(m.get(k) and m[k].get('at') and m[k].get('result') for k in ('exchange', 'check', 'push'))
          and 'not delivered' in m['push']['result'], m)

    # Q-122 the stand-in's received bodies
    bodies = [g['body'] for g in GOT]
    check('Q-122 every push body is only {links_sha256, reason}: no phone, PIN, session, token or name', bodies and all(set(json.loads(b)) == {'links_sha256', 'reason'} for b in bodies)
          and not any(ph[-10:] in b for b in bodies for _, _, ph in people), len(bodies))

    # REQ-771 the key is nowhere
    check('REQ-771 neither key value in any log line', not any(K1 in x or K2 in x for x in LOGS), len(LOGS))
    check('REQ-771 neither key value in any later answer (only its own create answer)', not any(K1 in t or K2 in t for t in SEEN))
    hits = subprocess.run(['grep', '-rlF', '-e', K1, '-e', K2, '/app/memory', '/app/backend', '/app/frontend/src', '/var/log/supervisor', '--exclude-dir=__pycache__', '--exclude-dir=node_modules'],
                          capture_output=True, text=True).stdout.strip()
    check('REQ-771 neither key value in any file under /app/memory, /app/backend, /app/frontend/src or the supervisor logs', not hits, hits[:200])
    check('the stand-in was local only', srv_port and os.environ['RAPID_FIRE_SIGNOUT_URL'].startswith('http://127.0.0.1:'))
    check('no real DB handle touched', not H.leftover_real_handles())


async def _st(coro):
    return (await coro).status_code


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e)[:200])
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
