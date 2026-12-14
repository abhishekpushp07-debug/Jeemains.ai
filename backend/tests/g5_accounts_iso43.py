"""TEST-ONLY Phase 43 (REQ-352..356, JRN-326..331): G5 quick-check of accounts on NeetLive, on ONE fresh isolated NEET database.
Reuses the existing account roads (forgot_pin_iso184: Forgot PIN / change PIN / rate limit / cookies; one_account259: one number = one
account on app and web) and adds the NeetLive checks: sign-up refusals, sign-in wrong PIN + limit, cookie flags, reload, two devices,
sign-out, display name only, delete account (PIN again, never in a timed test, signed out everywhere, name gone from the board at once,
optional fixed-list reason, rate limit, audit with no PIN, no PIN in logs), owner "Wapas lao", the 30-day job on a TEST clock with marks
kept unnamed, and the built public pages (NeetLive words, og / twitter tags, no JEE word). TEST accounts only, dropped with the database.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/g5_accounts_iso43.py
"""
import asyncio, logging, os, re, secrets, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, client, mkstaff, drain  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
import forgot_pin_iso184, one_account259  # noqa: E402
from tejas import structure, account_delete as AD, analysis_api as AA  # noqa: E402

DB, DEL, PIN = H.TDB, '/api/me/account/delete', '4826'
BUILD = Path('/app/frontend/build')
JEE = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA|IIT[- ]?JEE)\b')
LOGS = []
PIN_AT = re.compile(rf'(?<![\w.\-]){PIN}(?![\w.\-])')  # the PIN as a value, never 4 digits inside an id, time or number


def leaks(text):
    return bool(PIN_AT.search(str(text)))


class Grab(logging.Handler):
    def emit(self, rec):
        try:
            LOGS.append(rec.getMessage() + ' ' + str(rec.args))
        except Exception:  # noqa: BLE001
            pass


def num():
    return '9' + f'{secrets.randbelow(10 ** 9):09d}'


def cookies(r):
    return r.headers.get_list('set-cookie')


async def signup(ph, p=PIN, c=None):
    c = c or client()
    return c, await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': p, 'confirm_pin': p})


async def signin(ph, p=PIN):
    c = client()
    return c, await c.post('/api/auth/phone', json={'phone': ph, 'pin': p})


def me(r):
    j = r.json() or {}
    j = j.get('data', j) if isinstance(j, dict) else {}
    return j.get('user', j) or {}


async def accounts():
    ph = num()
    r1 = await client().post('/api/auth/phone/signup', json={'phone': ph, 'pin': '1234', 'confirm_pin': '1243'})
    r2 = await client().post('/api/auth/phone/signup', json={'phone': '12345', 'pin': PIN, 'confirm_pin': PIN})
    c, r3 = await signup(ph)
    _, r4 = await signup(ph, '5678')
    _, r4b = await signup(ph)
    check('JRN-326 one number stays one account (a repeat sign-up, same or other PIN, is 409)', r4b.status_code == 409
          and await DB.tejas_phone_profiles.count_documents({'phone': me(r3).get('phone')}) == 1, r4b.status_code)
    check('JRN-326 sign-up refuses a mismatched confirm PIN, a bad phone and an existing phone, each with its message',
          r1.status_code == 422 and r2.status_code == 422 and r4.status_code == 409 and r3.status_code == 200, (r1.status_code, r2.status_code, r3.status_code, r4.text[:120]))
    sc = [x.lower() for x in cookies(r3) if 'token=' in x]
    check('JRN-326 session cookies: HttpOnly, Secure, SameSite on both tokens', len(sc) >= 2 and all('httponly' in x and 'secure' in x and 'samesite' in x for x in sc), sc)
    check('JRN-326 the sign-up answer never carries the PIN or its hash', 'pin_hash' not in r3.text and '$2b$' not in r3.text and not leaks(r3.text.replace(ph, '')))
    sid = me(r3)['id']
    r = await c.get('/api/auth/session'); check('JRN-326 the session survives a reload (same cookie, next request)', me(r).get('id') == sid, r.text[:160])
    c2, r = await signin(ph); check('JRN-326 a second device signs in to the same student id', r.status_code == 200 and me(r).get('id') == sid, r.text[:160])
    assert (await c.put('/api/profile/display-name', json={'name': 'TEST Kavya'})).status_code == 200
    r = await c2.get('/api/auth/session'); u = me(r)
    check('JRN-326 after sign-in the student is named by the display name', u.get('display_name') == 'TEST Kavya' or u.get('name') == 'TEST Kavya', {k: u.get(k) for k in ('name', 'display_name')})
    wrong = []
    for i in range(12):
        _, r = await signin(ph, '0000'); wrong.append(r.status_code)
        if r.status_code == 429:
            break
    _, ok_first = await signin(num(), '0000')
    check('JRN-326 wrong PIN: 401 with a clear message, then the limit (429 with Retry-After)', wrong[0] == 401 and wrong[-1] == 429 and r.headers.get('retry-after', '').isdigit(),
          (wrong, r.text[:160]))
    check('JRN-326 the limit is per number (an unknown other number is just 401, not 429)', ok_first.status_code == 401, ok_first.status_code)
    await DB.tejas_rate_limits.delete_many({}) if 'tejas_rate_limits' in await DB.list_collection_names() else None
    r = await c.post('/api/auth/logout'); s = await c.get('/api/auth/session')
    check('JRN-327 sign-out ends this browser\'s session', r.status_code in (200, 204) and not me(s).get('id'), (r.status_code, s.text[:120]))
    return ph, sid, c2


async def board_and_delete(ph, sid, dev):
    own, _ = await mkstaff('owner', 'own43')
    set_id = await mkset('g543', exam='NEET UG')
    other_c, r = await signup(num()); oid = me(r)['id']
    names = await AA.names_for([sid, oid])
    check('JRN-328 before delete his name is on the board', 'TEST Kavya' in str(names), names)
    await DB.tejas_attempts.insert_one({'id': 'TEST-g543-run', 'user_id': sid, 'set_id': set_id, 'mode': 'exam', 'status': 'active', 'deadline': time.time() + 1800, 'start_key': 'TEST-g543-k1'})
    await DB.tejas_attempts.insert_one({'id': 'TEST-g543-done', 'user_id': sid, 'set_id': set_id, 'mode': 'exam', 'status': 'submitted', 'summary': {'score': 412, 'maximum': 720}, 'start_key': 'TEST-g543-k2'})
    r = await dev.post(DEL, json={'pin': PIN})
    check('JRN-328 never during a timed test: 409 "Pehle chalta hua test submit karo"', r.status_code == 409 and 'submit' in r.text, r.text[:160])
    await DB.tejas_attempts.update_one({'id': 'TEST-g543-run'}, {'$set': {'status': 'submitted', 'deadline': time.time() - 5}})
    r = await dev.post(DEL, json={'pin': PIN, 'reason': 'mera number 98xxxx'})
    check('REQ-353 the reason is optional and only from the fixed list (free text 422)', r.status_code == 422, r.status_code)
    r = await dev.post(DEL, json={'pin': '1111'})
    check('JRN-328 asks the PIN again: a wrong PIN is 403 with the tries left, nothing deleted', r.status_code == 403 and 'try' in r.text
          and not (await DB.tejas_phone_profiles.find_one({'id': sid})).get('deleted_at'), r.text[:160])
    c3, _ = await signin(ph)
    root = logging.getLogger(); g = Grab(); root.addHandler(g); old = root.level; root.setLevel(logging.DEBUG)
    try:
        r = await dev.post(DEL, json={'pin': PIN, 'reason': 'privacy'})
    finally:
        root.removeHandler(g); root.setLevel(old)
    check('JRN-328 delete with the PIN: 200 with the 30-day message, cookies cleared', r.status_code == 200 and '30 din' in r.text and 'access_token=""' in ' '.join(cookies(r)).replace("'", '"'), r.text[:200])
    s = [me(await x.get('/api/auth/session')).get('id') for x in (dev, c3)]
    check('JRN-328 signed out everywhere at once', s == [None, None], s)
    names = await AA.names_for([sid, oid])
    check('JRN-328 his name leaves the board at once', 'TEST Kavya' not in str(names), names)
    ask = await DB.tejas_account_deletions.find_one({'_id': sid})
    check('REQ-353 the record: dates, state and the chosen reason; never the number or PIN', ask and ask.get('reason') == 'privacy' and ph not in str(ask) and not leaks(ask), ask)
    aud = await DB.tejas_audits.find({'resource': sid}).to_list(20)
    check('REQ-353 an audit row for the delete; no PIN anywhere in it', any('delete' in str(a) for a in aud) and not any(leaks(a) or '$2b$' in str(a) for a in aud), [a.get('action') for a in aud])
    check('REQ-353 no PIN in the server logs of the delete', not any(leaks(x) for x in LOGS), [x[:80] for x in LOGS if leaks(x)][:3])
    print(f'NOTE log lines with 4826 only inside an id/time/number (old check failed on these): {sum(PIN in x and not leaks(x) for x in LOGS)} of {len(LOGS)}', flush=True)
    n = 0
    for _ in range(12):
        r = await client().post('/api/auth/phone', json={'phone': ph, 'pin': PIN}); n += 1
        if r.status_code != 403:
            break
    check('JRN-328 after delete the number cannot sign in ("delete ho chuka")', r.status_code == 403 and 'delete' in r.text, (n, r.text[:120]))
    r = await own.post(f'/api/admin/students/{sid}/restore')
    p = await DB.tejas_phone_profiles.find_one({'id': sid})
    check('JRN-328 the owner\'s "Wapas lao" inside 30 days brings the account and its name back', r.status_code == 200 and not p.get('deleted_at') and p.get('display_name') == 'TEST Kavya', r.text[:160])
    c4, r = await signin(ph)
    rl = []
    for i in range(12):
        r = await c4.post(DEL, json={'pin': '0000'}); rl.append(r.status_code)
        if r.status_code == 429:
            break
    check('REQ-353 rate limit on delete attempts with a wrong PIN (403 … then 429)', rl[0] == 403 and rl[-1] == 429, rl)
    await DB.tejas_wrong_pins.delete_many({}) if 'tejas_wrong_pins' in await DB.list_collection_names() else None
    for coll in await DB.list_collection_names():
        if 'wrong' in coll or 'limit' in coll:
            await DB[coll].delete_many({})
    c5, r = await signin(ph)
    r = await c5.post(DEL, json={'pin': PIN})
    await DB.tejas_phone_profiles.update_one({'id': sid}, {'$set': {'purge_after': time.time() - 5}})   # TEST clock: the 30 days are over
    done = await AD.purge_due()
    p = await DB.tejas_phone_profiles.find_one({'id': sid})
    marks = await DB.tejas_attempts.count_documents({'user_id': sid})
    check('JRN-328 the 30-day job removes number, name and PIN; his marks stay without a name', r.status_code == 200 and done == 1 and p['phone'] == 'deleted:' + sid
          and 'pin_hash' not in p and not p.get('display_name') and marks == 2 and 'TEST Kavya' not in str(await AA.names_for([sid])), (done, p.get('phone'), marks))
    o = await DB.tejas_phone_profiles.find_one({'id': oid})
    check('JRN-328 only that account: the other TEST student is untouched', o and not o.get('deleted_at') and o['phone'] != 'deleted:' + oid)


def pages():
    if not (BUILD / 'index.html').exists():
        check('built pages present (run yarn build first)', False, str(BUILD)); return
    for name in ('index.html', 'privacy.html', 'contact.html', 'accessibility.html', 'about.html'):
        f = BUILD / name
        if not f.exists():
            check(f'JRN-329/330 built page {name} present', False); continue
        html = f.read_text()
        text = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', html, flags=re.S)
        check(f'JRN-329/330 no-JavaScript {name}: NeetLive words, og + twitter tags, no JEE word',
              'NeetLive' in text and 'NEET' in text and 'og:title' in html and 'twitter:card' in html and not JEE.findall(text), JEE.findall(text)[:5])
    home = (BUILD / 'index.html').read_text()
    check('JRN-330 the no-JavaScript home has NEET content (headline + 180 questions)', 'NEET' in home and '180' in home, re.findall(r'<h1[^>]*>[^<]*', home)[:2])
    check('JRN-330 fonts preloaded or preconnected in the built head', 'rel="preload"' in home or 'rel="preconnect"' in home)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    for name, fn in ((() if os.environ.get('G5_NO_ROADS') else (('one number one account road (one_account259)', one_account259.main), ('forgot PIN / change PIN road (forgot_pin_iso184)', forgot_pin_iso184.pin_tests)))):
        start = len(RESULTS)
        try:
            await fn()
        except Exception as e:  # noqa: BLE001
            import traceback; traceback.print_exc(); check(f'{name} ran to the end', False, repr(e))
        bad = [r[0] for r in RESULTS[start:] if not r[1]]
        print(f'ROAD {name}: {len(RESULTS) - start - len(bad)}/{len(RESULTS) - start}', flush=True)
    H.use_neet(); await H.tdbmod.indexes()   # the roads' own set-up can leave the TEST DB without its indexes; the app server makes them at start
    for coll in await DB.list_collection_names():
        if 'wrong' in coll or 'limit' in coll:
            await DB[coll].delete_many({})
    ph, sid, dev = await accounts()
    for coll in await DB.list_collection_names():
        if 'wrong' in coll or 'limit' in coll:
            await DB[coll].delete_many({})
    await board_and_delete(ph, sid, dev)
    pages()
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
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
