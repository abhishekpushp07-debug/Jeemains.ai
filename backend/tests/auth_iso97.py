"""TEST-ONLY Phase 97 (REQ-535…541, JRN-479…485): sign-in, session and limits on a disposable NEET DB (in-process + 4 real workers).
- the session check: 0 DB ops warm, the cold cost; sign-out everywhere (owner block) and account delete reach all 4 workers within 30 s
- phone limits strict (10 wrong → the same 429 words; a correct PIN still waits); 300 sign-ups + 300 sign-ins from one address all pass
- a flood of wrong PINs on random phones from one address: the flood gets 429s, a real student there still signs in (soft address wait,
  NeetLive), his wrong PIN gets the same 429 words; another address unaffected; flag Off (JeeLive): the old hard address wait
- owner sign-in: rate-limited (10 wrong → 429), every try audited, never the password or the typed email
- /health answers 200 with no DB work; sign-in cookies HttpOnly + Secure + SameSite
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/auth_iso97.py"""
import asyncio, hashlib, json, os, random, subprocess, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_auth97' + uuid.uuid4().hex[:6])   # the 4 workers share this disposable DB
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import book_publishing_iso170 as T  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from tejas import exam_site, auth  # noqa: E402

REPORT = {}
CF = '173.245.48.1'   # a Cloudflare edge hop (the student is the hop left of it)


def xff(ip):
    return {'X-Forwarded-For': f'{ip}, {CF}, 10.0.0.1'}


def ip():
    return f'49.{random.randint(32, 63)}.{random.randint(0, 255)}.{random.randint(1, 254)}'


async def ops(fn):
    await H.TDB.command('profile', 2)
    t = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)
    out = await fn()
    await H.TDB.command('profile', 0)
    n = await H.TDB['system.profile'].count_documents({'ts': {'$gte': t}, 'ns': {'$not': {'$regex': r'system\.profile$'}}})
    await H.TDB['system.profile'].drop()
    return out, n


async def signup(c, phone, addr):
    return await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'}, headers=xff(addr))


async def signin(c, phone, pin, addr):
    return await c.post('/api/auth/phone', json={'phone': phone, 'pin': pin}, headers=xff(addr))


def phone():
    return '9' + str(random.randint(100000000, 999999999))


async def in_process():
    own, _ = await mkstaff('owner', 'own97')
    # JRN-477: the session check
    c = T.client(); p = phone()
    r = await signup(c, p, ip())
    sc = r.headers.get('set-cookie', '')
    check('JRN-485 M: the sign-in cookie is HttpOnly, Secure and SameSite', 'httponly' in sc.lower() and 'secure' in sc.lower() and 'samesite' in sc.lower(), sc[:160])
    me = await c.get('/api/auth/me')
    assert me.status_code == 200, (me.status_code, me.text[:200], r.status_code, r.text[:200])
    _, warm = await ops(lambda: c.get('/api/auth/me'))
    auth.forget_student(user_id=(me.json().get('data') or me.json())['id'])
    _, cold = await ops(lambda: c.get('/api/auth/me'))
    REPORT['session_check_db_ops'] = {'warm': warm, 'cold': cold}
    check('JRN-479: a warm session check needs no DB op (signature + expiry, then the ≤ 10 s cache)', warm == 0, REPORT['session_check_db_ops'])
    keep = auth.STUDENT_SESSION_SECONDS; auth.STUDENT_SESSION_SECONDS = 0
    q1 = await c.get('/api/auth/me'); q2 = await signin(T.client(), p, '8261', ip())
    auth.STUDENT_SESSION_SECONDS = keep
    check('Q: with the session cache off (every check from MongoDB) the session and sign-in still work', q1.status_code == 200 and q2.status_code == 200, (q1.status_code, q2.status_code))
    _, health = await ops(lambda: T.client().get('/health'))
    r = await T.client().get('/health')
    check('JRN-485 J: /health answers 200 like /api/health, with no DB work', r.status_code == 200 and (r.json().get('data') or r.json()).get('status') == 'ok' and health == 0, (r.status_code, health))

    # G / REQ-541: the public answers with a max-age are the same for everyone and set no cookie
    shared = []
    def norm(text, natural):
        try:
            d = json.loads(text)
        except ValueError:
            return text
        d = d.get('data', d) if isinstance(d, dict) else d
        return json.dumps({k: v for k, v in d.items() if k not in natural}, sort_keys=True) if isinstance(d, dict) else text
    for path in ('/api/series/all-india-neet/days', '/api/pages/guides'):
        a0, a1, s0 = await T.client().get(path), await T.client().get(path), await c.get(path)
        try:
            j0, j1 = json.loads(a0.text), json.loads(a1.text)
            j0, j1 = j0.get('data', j0), j1.get('data', j1)
            natural = {k for k in j0 if j0.get(k) != j1.get(k)} | {'server_now', 'now'}   # the clock, from two anonymous reads
        except ValueError:
            natural = set()
        cc = a0.headers.get('cache-control', '')
        shared.append((path, a0.status_code, cc, norm(a0.text, natural) == norm(s0.text, natural), 'set-cookie' in a0.headers or 'set-cookie' in s0.headers, sorted(natural)))
    check('JRN-484 G: public answers with a max-age: public, ≤ 300 s, the same body signed in or not, no cookie set',
          all(code == 200 and cc.startswith('public') and same and not cookie and int(cc.split('max-age=')[1].split(',')[0]) <= 300 for _, code, cc, same, cookie, _n in shared), shared)
    REPORT['public_cache'] = shared
    priv = await c.get('/api/auth/me')
    check('G: a personal answer stays private, no-store', 'no-store' in priv.headers.get('cache-control', ''), priv.headers.get('cache-control'))
    # L / JRN-485: CORS fails closed; the site's own origins pass
    pre = lambda o: T.client().options('/api/auth/me', headers={'Origin': o, 'Access-Control-Request-Method': 'GET'})  # noqa: E731
    evil, mine, www = await pre('https://evil.example'), await pre('https://neetlive.ai'), await pre('https://www.neetlive.ai')
    check('JRN-485 L: CORS: an unknown origin gets no allow-origin; neetlive.ai and www.neetlive.ai get their own (with credentials)',
          'access-control-allow-origin' not in evil.headers and mine.headers.get('access-control-allow-origin') == 'https://neetlive.ai'
          and www.headers.get('access-control-allow-origin') == 'https://www.neetlive.ai' and mine.headers.get('access-control-allow-credentials') == 'true',
          (evil.status_code, evil.headers.get('access-control-allow-origin'), mine.headers.get('access-control-allow-origin'), www.headers.get('access-control-allow-origin')))

    # JRN-480: the phone's own limit is strict
    v = T.client(); pv = phone(); addr = ip()
    await signup(v, pv, addr)
    codes = [(await signin(T.client(), pv, '0000', ip())).status_code for _ in range(10)]
    r = await signin(T.client(), pv, '8261', ip())
    check('JRN-481: 10 wrong PINs on one number (from 10 addresses) → its 15-minute wait; even the correct PIN waits (same words)',
          codes[-1] == 429 and r.status_code == 429 and ((json.loads(r.text).get('error') or {}).get('message') or '').startswith('Too many incorrect PINs. Try again in'), (codes[-3:], r.status_code, r.text[:120]))

    # JRN-481 / REQ-540: 300 sign-ups and 300 sign-ins from one school Wi-Fi
    school = ip(); kids = [phone() for _ in range(300)]
    ups = [(await signup(T.client(), k, school)).status_code for k in kids]
    ins = [(await signin(T.client(), k, '8261', school)).status_code for k in kids]
    check('JRN-482: 300 sign-ups from one address all pass (NeetLive signup_ip_limit 600 / 15 min; was 60)', ups.count(200) == 300, {x: ups.count(x) for x in set(ups)})
    check('JRN-482: then 300 sign-ins from it all pass (a correct PIN is never counted)', ins.count(200) == 300, {x: ins.count(x) for x in set(ins)})

    # JRN-482: a flood of wrong PINs on random phones from one address
    hostel = ip(); real = phone(); await signup(T.client(), real, ip())
    flood = [(await signin(T.client(), phone(), '1234', hostel)).status_code for _ in range(110)]
    ok = await signin(T.client(), real, '8261', hostel)
    bad = await signin(T.client(), real, '0000', hostel)
    other = await signin(T.client(), real, '8261', ip())
    check('JRN-482: the flood gets 429 once its address reaches 100 wrong PINs', flood[-1] == 429 and flood.count(429) >= 9, {x: flood.count(x) for x in set(flood)})
    check('JRN-482 / REQ-540: a real student on that address still signs in with his correct PIN (soft address wait)', ok.status_code == 200, (ok.status_code, ok.text[:120]))
    check('JRN-482: his wrong PIN there gets the same 429 words as before', bad.status_code == 429 and ((json.loads(bad.text).get('error') or {}).get('message') or '').startswith('Too many incorrect PINs. Try again in'), bad.text[:120])
    check('JRN-482: another address is unaffected', other.status_code == 200, other.status_code)
    exam_site.SITE['auth_soft_address'] = False
    old = await signin(T.client(), real, '8261', hostel)
    exam_site.SITE['auth_soft_address'] = True
    check('flag Off (JeeLive): the address wait stays hard, as before (correct PIN → 429)', old.status_code == 429, old.status_code)

    # F: the owner's sign-in is limited and audited, no password stored
    email = (await H.TDB.tejas_users.find_one({'role': 'owner'}))['email']
    secret = 'Wrong-P97-' + uuid.uuid4().hex[:8]
    wrong = [(await T.client().post('/api/auth/login', json={'email': email, 'password': secret}, headers=xff(ip()))).status_code for _ in range(10)]
    rows = await H.TDB.tejas_audit_logs.find({'resource': 'staff-login'}, {'_id': 0}).to_list(100) if 'tejas_audit_logs' in await H.TDB.list_collection_names() else []
    if not rows:
        for name in await H.TDB.list_collection_names():
            if 'audit' in name:
                rows += await H.TDB[name].find({'resource': 'staff-login'}, {'_id': 0}).to_list(100)
    text = json.dumps(rows, default=str)
    check('JRN-483 F: 10 wrong owner passwords → 429 (the same words)', wrong[-1] == 429, wrong[-3:])
    check('JRN-483 F: each try left an audit row (failed / locked), never the password or the typed email', len([r for r in rows if r['action'] == 'staff_login_failed']) == 10
          and secret not in text and email not in text, (len(rows), secret in text, email in text))
    REPORT['owner_audit_sample'] = rows[-1] if rows else None


async def workers():
    """Sign-out everywhere (owner block) and account delete on 4 real workers: every worker refuses the old session within 30 s."""
    import httpx
    ports = [8930 + i for i in range(4)]
    procs = [subprocess.Popen([sys.executable, '-u', str(HERE / 'capacity_iso91.py'), '--worker', str(p)], env=dict(os.environ), cwd=str(HERE.parent),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for p in ports]
    try:
        for p in ports:
            for _ in range(120):
                try:
                    if httpx.get(f'http://127.0.0.1:{p}/api/health', timeout=2).status_code == 200:
                        break
                except Exception:  # noqa: BLE001
                    time.sleep(0.5)
        own, _ = await mkstaff('owner', 'own97w')
        out = {}
        for how in ('block', 'delete'):
            async with httpx.AsyncClient(timeout=10) as w:
                p = phone()
                r = await w.post(f'http://127.0.0.1:{ports[0]}/api/auth/phone/signup', json={'phone': p, 'pin': '8261', 'confirm_pin': '8261'})
                jar = {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())}
                uid = (r.json().get('data') or r.json())['id']
                warm = [(await w.get(f'http://127.0.0.1:{q}/api/auth/me', headers=jar)).status_code for q in ports]
                t0 = time.time()
                if how == 'block':
                    done = await own.post(f'/api/admin/students/{uid}/block')
                else:
                    done = await w.post(f'http://127.0.0.1:{ports[0]}/api/me/account/delete', headers=jar, json={'pin': '8261'})
                gone = {}
                while len(gone) < 4 and time.time() - t0 < 35:
                    for q in ports:
                        if q not in gone and (await w.get(f'http://127.0.0.1:{q}/api/auth/me', headers=jar)).status_code in (401, 403, 410):
                            gone[q] = round(time.time() - t0, 1)
                    await asyncio.sleep(0.5)
                out[how] = {'warm_on_all': warm, 'action': done.status_code, 'refused_after_s': gone}
                check(f'JRN-480 B / N: {how}: all 4 workers refuse the old session within 30 s', warm == [200] * 4 and done.status_code in (200, 204) and len(gone) == 4
                      and max(gone.values()) <= 30, out[how])
        REPORT['revocation'] = out
    finally:
        for pr in procs:
            pr.terminate()
        for pr in procs:
            pr.wait(10)


async def run():
    try:
        check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
        H.use_neet(); await H.tdbmod.indexes()
        exam_site.SITE['auth_soft_address'], exam_site.SITE['signup_ip_limit'], exam_site.SITE['staff_login_audit'] = True, 600, True
        await in_process()
        await workers()
        print('AUTH97', json.dumps(REPORT, default=str))
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
