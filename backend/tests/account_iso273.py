"""TEST-ONLY iteration 273 (Phase 1, charan 3): the app server's secret pipeline (the secret itself is filled later) and account delete.
The real app in an isolated test DB (kept after the run; its name in /root/p2/kept_test_dbs.txt); storage in memory; no AI.
Nothing is removed from any real data: every account here is a TEST sign-up inside the isolated DB.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/account_iso273.py
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, T, RESULTS, check, build, H_client  # noqa: F401

from starlette.requests import Request
from tejas import account_delete as AD, phone as P

DEL, PIN = '/api/me/account/delete', '8261'
KEY = 'TEST-app-server-key-0123456789abcdef'


def msg(r):
    j = json.loads(r.text or '{}') or {}
    return j.get('detail') or (j.get('error') or {}).get('message') or ''


def req(headers):
    return Request({'type': 'http', 'method': 'GET', 'path': '/', 'headers': [(k.lower().encode(), v.encode()) for k, v in headers.items()]})


async def signup(phone):
    c = H_client()
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': PIN, 'confirm_pin': PIN})
    assert r.status_code == 200, r.text
    j = r.json()
    return c, j.get('user', j)['id']


async def signin(phone, pin=PIN):
    c = H_client()
    return c, await c.post('/api/auth/phone', json={'phone': phone, 'pin': pin})


def pipeline():
    cf = {'x-forwarded-for': '1.2.3.4, 49.36.10.20, 172.70.1.1, 10.0.0.1'}
    before = P.client_ip(req(cf))
    old = os.environ.pop('APP_SERVER_KEY', None)
    try:
        app = {P.APP_KEY_HEADER: KEY, P.APP_STUDENT_IP: '49.36.99.7'}
        no_secret = P.app_server(req(app)) == (False, None) and P.client_ip(req({**cf, **app})) == before
        os.environ['APP_SERVER_KEY'] = 'short-key'
        short = P.app_server(req(app)) == (False, None)
        os.environ['APP_SERVER_KEY'] = KEY
        right = P.app_server(req(app)) == (True, '49.36.99.7') and P.client_ip(req({**cf, **app})) == '49.36.99.7'
        wrong = P.app_server(req({**app, P.APP_KEY_HEADER: KEY[:-1] + 'X'})) == (False, None) and P.client_ip(req({**cf, P.APP_KEY_HEADER: 'nope', P.APP_STUDENT_IP: '8.8.8.8'})) == before
        private = P.app_server(req({**app, P.APP_STUDENT_IP: '10.1.2.3'})) == (True, None) and P.app_server(req({P.APP_KEY_HEADER: KEY})) == (True, None)
        relay = P.app_server(req({P.APP_RELAY_HEADER: KEY, 'x-forwarded-for': '49.36.99.8, 10.0.0.5, 172.70.1.1'})) == (True, '49.36.99.8') \
            and P.app_server(req({P.APP_RELAY_HEADER: 'wrong-' + KEY, 'x-forwarded-for': '49.36.99.8'})) == (False, None)
    finally:
        os.environ.pop('APP_SERVER_KEY', None)
        if old is not None:
            os.environ['APP_SERVER_KEY'] = old
    check('app server: with its secret (24+ characters) the student address it sends is counted, never its own', right, before)
    check('app server: no secret set, a short secret, or a wrong / missing secret: the address is read exactly as today', no_secret and short and wrong)
    check('app server: a private or missing student address with the right secret counts no address (only the per-number limit)', private)
    check('app server: the app side\'s own header X-JL-Relay works too; then the first X-Forwarded-For entry it wrote is the student', relay)



async def main():
    assert not H.leftover_real_handles()
    pipeline()
    x = await build()
    own, rev = x['own'], x['rev']
    sphone = '9811127311'
    s1, sid = await signup(sphone)
    s2, r = await signin(sphone)
    check('the same student signed in on a second device', r.status_code == 200)
    assert (await s1.put('/api/profile/display-name', json={'name': 'TEST Kavya'})).status_code == 200
    await T.tejas_invite_contacts.insert_many([{'id': 'TEST-ct-1', 'user_id': sid, 'name': 'Friend One', 'phone': '9811100001', 'at': time.time()},
                                               {'id': 'TEST-ct-2', 'user_id': sid, 'name': 'Friend Two', 'phone': '9811100002', 'at': time.time()}])
    await T.tejas_attempts.insert_one({'id': 'TEST-ad-old', 'user_id': sid, 'set_id': 'TEST-set', 'mode': 'practice', 'status': 'completed', 'summary': {'score': 40, 'maximum': 100}})

    r1 = await s1.post(DEL, json={'pin': '1111'})
    r2 = await own.post(DEL, json={'pin': PIN})
    r3 = await s1.post(DEL, json={'pin': PIN, 'extra': 1})
    check('wrong PIN: 403 (not 401: the session is fine) with the tries left; staff: 403; an unknown field: 422; the account is untouched',
          r1.status_code == 403 and 'try' in msg(r1) and r2.status_code == 403 and r3.status_code == 422
          and not (await T.tejas_phone_profiles.find_one({'id': sid}, {'deleted_at': 1})).get('deleted_at'), (r1.text[:120], r2.status_code, r3.status_code))
    await T.tejas_attempts.insert_one({'id': 'TEST-ad-run', 'user_id': sid, 'set_id': 'TEST-set', 'mode': 'practice', 'status': 'active', 'deadline': time.time() + 1800})
    r4 = await s1.post(DEL, json={'pin': PIN})
    check('a timed test of his is running: 409 "Pehle chalta hua test submit karo", nothing changes',
          r4.status_code == 409 and 'submit' in msg(r4) and (await s1.get('/api/auth/session')).json().get('user'), r4.text[:160])
    await T.tejas_attempts.update_one({'id': 'TEST-ad-run'}, {'$set': {'status': 'completed', 'deadline': time.time() - 5}})
    await T.tejas_attempts.insert_one({'id': 'TEST-ad-stale', 'user_id': sid, 'set_id': 'TEST-set', 'mode': 'practice', 'status': 'active', 'deadline': 0})

    r5 = await s1.post(DEL, json={'pin': PIN})
    b = r5.json() if r5.status_code == 200 else {}
    p = await T.tejas_phone_profiles.find_one({'id': sid})
    cookies = ' '.join(r5.headers.get_list('set-cookie'))
    check('delete: 200 with the 30-day message (an old untimed practice left open does not stop it); cookies cleared',
          r5.status_code == 200 and b.get('days') == 30 and '30 din' in b.get('message', '') and 'access_token=""' in cookies.replace("'", '"'), (r5.text[:200], cookies[:200]))
    sess = [await c.get('/api/auth/session') for c in (s1, s2)]
    check('at once: signed out on both devices', all(not (s.json() or {}).get('user') for s in sess if s.status_code == 200) and all(s.status_code in (200, 401) for s in sess),
          [s.text[:80] for s in sess])
    _, r6 = await signin(sphone)
    _, r7 = await signin(sphone, '0000')
    r8 = await H_client().post('/api/auth/phone/signup', json={'phone': sphone, 'pin': PIN, 'confirm_pin': PIN})
    r9 = await H_client().post('/api/auth/pin/reset', json={'phone': sphone, 'new_pin': '4321', 'confirm_pin': '4321'})
    check('at once: sign-in with the right PIN 403 "delete ho chuka"; a new account on the number 409; Forgot PIN 403',
          r6.status_code == 403 and 'delete' in msg(r6) and r7.status_code == 401 and r8.status_code == 409 and 'delete' in msg(r8)
          and r9.status_code in (403, 422), (r6.text[:120], r7.status_code, r8.text[:120], r9.text[:120]))
    check('at once: his name left the leaderboard (display name gone; kept only for "Wapas lao" until removal)',
          not p.get('display_name') and not p.get('display_key') and p.get('deleted_name') == 'TEST Kavya' and p['phone'] == P.normalize_phone(sphone) and abs(p['purge_after'] - p['deleted_at'] - 30 * 86400) < 2)
    ask = await T.tejas_account_deletions.find_one({'_id': sid})
    check('the record: only dates, the account id and a state, never the number', ask and set(ask) == {'_id', 'requested_at', 'purge_after', 'state'} and ask['state'] == 'waiting', ask)
    r10 = await s1.post(DEL, json={'pin': PIN})
    check('asked again after delete: no session, 401', r10.status_code == 401, r10.status_code)

    lst = (await own.get('/api/admin/students', params={'q': sphone})).json()
    row = next((s for s in lst.get('items', lst.get('students', [])) if s['id'] == sid), None)
    check('Super Admin › Students: the row shows the delete and its removal date', row and row['deleted_at'] and row['purge_after'] and row['purged'] is False, row)
    r11 = await rev.post(f'/api/admin/students/{sid}/restore')
    r12 = await own.post(f'/api/admin/students/{sid}/restore')
    p = await T.tejas_phone_profiles.find_one({'id': sid})
    _, r13 = await signin(sphone)
    check('Wapas lao: staff 403; the owner brings it back, the name returns, the number and PIN sign in again',
          r11.status_code == 403 and r12.status_code == 200 and not p.get('deleted_at') and p.get('display_name') == 'TEST Kavya' and r13.status_code == 200,
          (r11.status_code, r12.text[:120], r13.text[:120]))
    c5, _ = await signin(sphone)
    assert (await c5.post(DEL, json={'pin': PIN})).status_code == 200
    r14 = await own.post(f'/api/admin/students/{sid}/purge')
    p = await T.tejas_phone_profiles.find_one({'id': sid})
    cts = await T.tejas_invite_contacts.find({'user_id': sid}).to_list(10)
    att = await T.tejas_attempts.count_documents({'user_id': sid})
    check('Abhi hatao: number, name, PIN gone; Mission friends\' numbers gone; his test marks stay without a name',
          r14.status_code == 200 and p['phone'] == 'deleted:' + sid and 'pin_hash' not in p and p['name'] == 'Learner' and not p.get('display_name') and p.get('purged_at')
          and len(cts) == 2 and all(c['phone'].startswith('removed:') and not c['name'] for c in cts) and att == 3, (r14.text[:120], p.get('phone'), cts))
    r15 = await own.post(f'/api/admin/students/{sid}/restore')
    check('after removal Wapas lao: 409', r15.status_code == 409, r15.text[:120])
    c6, nid = await signup(sphone)
    check('after removal the same number makes a new account; nothing old joins it',
          nid != sid and await T.tejas_attempts.count_documents({'user_id': nid}) == 0 and (await c6.get('/api/auth/session')).json()['user']['id'] == nid)
    r16 = await own.post(f'/api/admin/students/{nid}/purge')
    check('Abhi hatao on an account that never asked: 409', r16.status_code == 409, r16.text[:120])

    c7, wid = await signup('9811127312')
    assert (await c7.post(DEL, json={'pin': PIN})).status_code == 200
    await T.tejas_phone_profiles.update_one({'id': wid}, {'$set': {'purge_after': time.time() - 5}})   # TEST: as 30 days passing
    n = await AD.purge_due()
    w = await T.tejas_phone_profiles.find_one({'id': wid})
    check('the server\'s maintenance removes an account whose 30 days are over, and only that one',
          n == 1 and w['phone'] == 'deleted:' + wid and (await T.tejas_phone_profiles.find_one({'id': nid}))['phone'] == P.normalize_phone(sphone))
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} account_iso273 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
