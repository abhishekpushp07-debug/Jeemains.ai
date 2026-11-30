"""TEST-ONLY iteration 275 (testing agent T1): adversarial checks of Phase 1 (charan 2 + 3) on the isolated harness.
Isolated tejas_isolated_* DB (kept; name in /root/p2/kept_test_dbs.txt). Every account is a TEST sign-up. Nothing real touched.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/phase1_adv_t1_275.py
"""
import asyncio
import json
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, T, RESULTS, check, build, H_client  # noqa: F401

from starlette.requests import Request
from tejas import account_delete as AD, phone as P, live_series as LS, series_board as SB, test_accounts as TA
from tejas.class_stats import handle as handle_of

DEL, PIN, ADMIN, BOARD = '/api/me/account/delete', '8261', '/api/admin/students', '/api/series/all-india-jee/leaderboard'
SID = LS.SERIES_ID


def msg(r):
    try:
        j = json.loads(r.text or '{}') or {}
    except Exception:  # noqa: BLE001
        return r.text
    return j.get('detail') or (j.get('error') or {}).get('message') or ''


def req(headers, host=None):
    scope = {'type': 'http', 'method': 'GET', 'path': '/', 'headers': [(k.lower().encode(), v.encode()) for k, v in headers.items()]}
    if host:
        scope['client'] = (host, 1234)
    return Request(scope)


async def signup(phone):
    c = H_client()
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': PIN, 'confirm_pin': PIN})
    assert r.status_code == 200, r.text
    j = r.json()
    return c, j.get('user', j)['id']


async def signin(phone, pin=PIN):
    c = H_client()
    return c, await c.post('/api/auth/phone', json={'phone': phone, 'pin': pin})


async def live(user, day, score, at, ended=True, mode='series_live'):
    await T.tejas_attempts.insert_one({'id': 'TEST-sa-' + uuid.uuid4().hex[:12], 'user_id': user, 'set_id': 'TEST-S-' + day, 'series_id': SID, 'series_date': day,
                                       'exam': 'JEE Main', 'title': 'TEST All India · ' + day, 'version': 1, 'count': 75, 'deadline': at, 'answers': {},
                                       'mode': mode, 'status': 'completed', 'grading_status': 'ready', 'start_key': 'TEST' + uuid.uuid4().hex,
                                       'started_at': at - 3000, 'submitted_at': at, 'competition_end': time.time() - 3600 if ended else time.time() + 3600,
                                       'summary': {'score': score, 'maximum': 300, 'correct': max(0, score // 4), 'attempted': max(1, score // 4 + 2), 'total_seconds': 3000}})


async def board(c, q=None):
    SB._seen.clear()
    r = await c.get(BOARD, params={'q': q} if q is not None else None)
    return r, r.json() if r.status_code == 200 else {}


def pipeline():
    key24 = 'K' * 24
    old = os.environ.pop('APP_SERVER_KEY', None)
    try:
        spoof = {P.APP_KEY_HEADER: key24, P.APP_STUDENT_IP: '8.8.8.8'}
        base_peer = P.client_ip(req({}, '49.36.1.1'))
        r1 = P.client_ip(req(spoof, '49.36.1.1'))
        check('spoof without secret: x-jeelive-student-ip ignored (peer address used)', r1 == base_peer == '49.36.1.1', (r1, base_peer))
        os.environ['APP_SERVER_KEY'] = 'K' * 23
        r2 = P.app_server(req({P.APP_KEY_HEADER: 'K' * 23, P.APP_STUDENT_IP: '8.8.8.8'}))
        check('23-char secret (below 24) is ignored even with a matching header', r2 == (False, None), r2)
        os.environ['APP_SERVER_KEY'] = key24
        r3 = P.app_server(req(spoof))
        r4 = P.app_server(req({P.APP_KEY_HEADER: key24 + 'X', P.APP_STUDENT_IP: '8.8.8.8'}))
        r5 = P.app_server(req({P.APP_KEY_HEADER: key24, P.APP_STUDENT_IP: '8.8.8.8, 9.9.9.9'}))
        r6 = P.app_server(req({P.APP_KEY_HEADER: key24, P.APP_STUDENT_IP: '127.0.0.1'}))
        r7 = P.app_server(req({P.APP_KEY_HEADER: key24, P.APP_STUDENT_IP: '2001:4860:4860::8888'}))
        r8 = P.app_server(req({P.APP_KEY_HEADER: key24.lower(), P.APP_STUDENT_IP: '8.8.8.8'}))
        check('exactly 24 chars works; longer/case-changed header rejected; list / loopback ip -> None; global IPv6 accepted',
              r3 == (True, '8.8.8.8') and r4 == (False, None) and r8 == (False, None) and r5 == (True, None) and r6 == (True, None) and r7[0] and r7[1] == '2001:4860:4860::8888',
              (r3, r4, r5, r6, r7, r8))
        k1 = P._wrong_pin_keys('+919811100000', req(spoof))
        check('with secret + app header: wrong-PIN keys = number + the student ip sent (2 keys)', len(k1) == 2, len(k1))
    finally:
        os.environ.pop('APP_SERVER_KEY', None)
        if old is not None:
            os.environ['APP_SERVER_KEY'] = old


async def main():
    assert not H.leftover_real_handles()
    pipeline()
    x = await build()
    own, rev, riya = x['own'], x['rev'], x['riya']

    # ---- delete: PIN format strictness
    s1, sid = await signup('9811127501')
    bad = [(await s1.post(DEL, json=b)).status_code for b in ({'pin': 8261}, {'pin': '82611'}, {'pin': '82a1'}, {}, {'pin': None})]
    check('delete: int PIN, 5 digits, letters, empty body, null -> all 422', bad == [422] * 5, bad)

    # ---- delete: wrong-PIN lockout after 10 tries; the right PIN is then also refused; shared with sign-in
    s2, lid = await signup('9811127502')
    codes, msgs = [], []
    for _ in range(10):
        r = await s2.post(DEL, json={'pin': '0000'})
        codes.append(r.status_code)
        msgs.append(msg(r))
    r_ok = await s2.post(DEL, json={'pin': PIN})
    _, r_sign = await signin('9811127502')
    p = await T.tejas_phone_profiles.find_one({'id': lid})
    check('delete lockout: tries 1-9 -> 403 with tries left counting down, 10th -> 429', codes[:9] == [403] * 9 and codes[9] == 429 and '9 try' in msgs[0] and '1 try' in msgs[8],
          (codes, msgs[0], msgs[8], msgs[9]))
    check('delete lockout: then the right PIN is 429 too and the account is NOT deleted', r_ok.status_code == 429 and not p.get('deleted_at'), (r_ok.status_code, r_ok.text[:100]))
    check('delete lockout is shared with sign-in (no brute-force side door)', r_sign.status_code == 429, (r_sign.status_code, r_sign.text[:100]))

    # ---- running series_live test blocks delete
    s3, rid = await signup('9811127503')
    await T.tejas_attempts.insert_one({'id': 'TEST-adv-run', 'user_id': rid, 'set_id': 'TEST-S', 'mode': 'series_live', 'status': 'active', 'deadline': time.time() + 600})
    r = await s3.post(DEL, json={'pin': PIN})
    check('a running All India live test blocks delete 409', r.status_code == 409, r.text[:120])
    await T.tejas_attempts.update_one({'id': 'TEST-adv-run'}, {'$set': {'status': 'completed'}})

    # ---- delete -> restore twice -> delete again: the record must say waiting again with the new dates
    assert (await s3.put('/api/profile/display-name', json={'name': 'TEST Advik'})).status_code == 200
    r = await s3.post(DEL, json={'pin': PIN})
    first = await T.tejas_account_deletions.find_one({'_id': rid})
    ra = await own.post(f'{ADMIN}/{rid}/restore')
    rb = await own.post(f'{ADMIN}/{rid}/restore')
    n_aud = await T.tejas_audits.count_documents({'action': 'owner_account_restored', 'resource': rid})
    p = await T.tejas_phone_profiles.find_one({'id': rid})
    check('restore twice: both 200, audit once, name back', r.status_code == 200 and ra.status_code == 200 and rb.status_code == 200 and n_aud == 1 and p.get('display_name') == 'TEST Advik',
          (ra.status_code, rb.status_code, n_aud))
    _, si = await signin('9811127503')
    check('restore does not revive old sessions: old cookie still signed out, fresh sign-in works', not ((await s3.get('/api/auth/session')).json() or {}).get('user') and si.status_code == 200)
    await asyncio.sleep(1.1)
    s3b, _ = await signin('9811127503')
    r2 = await s3b.post(DEL, json={'pin': PIN})
    second = await T.tejas_account_deletions.find_one({'_id': rid})
    p = await T.tejas_phone_profiles.find_one({'id': rid})
    check('delete again after restore: 200 and profile gets a NEW purge_after', r2.status_code == 200 and p['purge_after'] > first['purge_after'], (r2.status_code,))
    check('delete again after restore: tejas_account_deletions record is back to state "waiting" with the new dates',
          second.get('state') == 'waiting' and second.get('purge_after') == p['purge_after'], second)

    # ---- purge twice / purge then sign-in / restore after purge
    p1 = await own.post(f'{ADMIN}/{rid}/purge')
    p2 = await own.post(f'{ADMIN}/{rid}/purge')
    n_aud = await T.tejas_audits.count_documents({'action': 'owner_account_removed_now', 'resource': rid})
    _, si = await signin('9811127503')
    check('purge twice: both 200, audit once; after purge sign-in of the old number is not 200', p1.status_code == 200 and p2.status_code == 200 and n_aud == 1 and si.status_code != 200,
          (p1.status_code, p2.status_code, n_aud, si.status_code, si.text[:100]))
    rr = await own.post(f'{ADMIN}/{rid}/restore')
    check('restore after purge 409', rr.status_code == 409, rr.text[:100])
    pr = [(await c.post(f'{ADMIN}/{rid}/purge')).status_code for c in (rev, riya, H_client())]
    check('purge/restore: reviewer 403, student 403, no sign-in 401; unknown id 404', pr == [403, 403, 401]
          and (await own.post(f'{ADMIN}/nobody/purge')).status_code == 404 and (await own.post(f'{ADMIN}/nobody/restore')).status_code == 404, pr)
    rf = await H_client().post('/api/auth/pin/reset', json={'phone': '9811127503', 'new_pin': '4321', 'confirm_pin': '4321'})
    check('Forgot PIN after purge does not reach the old account', rf.status_code != 200 or not await T.tejas_phone_profiles.find_one({'id': rid, 'pin_hash': {'$exists': True}}), rf.text[:100])
    c_new, nid = await signup('9811127503')
    check('purge then signup: brand-new id', nid != rid, (nid, rid))

    # ---- test-account on staff / unknown / deleted id
    staff_id = (await rev.get('/api/auth/session')).json()['user']['id']
    t1 = await own.post(f'{ADMIN}/{staff_id}/test-account')
    t2 = await own.delete(f'{ADMIN}/nobody/test-account')
    t3 = await own.delete(f'{ADMIN}/{nid}/test-account')
    check('test-account on a staff id 404, unknown DELETE 404, DELETE on an unmarked account 200 (idempotent)', t1.status_code == 404 and t2.status_code == 404 and t3.status_code == 200,
          (t1.status_code, t2.status_code, t3.status_code))

    # ---- series board: zero days / ties / search edge cases / deleted names
    a_id = (await riya.get('/api/auth/session')).json()['user']['id']
    b_id = (await x['arjun'].get('/api/auth/session')).json()['user']['id']
    s4, did = await signup('9811127504')
    assert (await s4.put('/api/profile/display-name', json={'name': 'TEST Dhruv'})).status_code == 200
    r, d = await board(c_new)
    check('board with no released day: state none for anyone', d.get('state') == 'none', d)
    at = time.time() - 9000
    for u, s in ((a_id, 100), (b_id, 100), (did, 100)):
        await live(u, '2026-12-09', s, at)
    await live(nid, '2026-12-09', 0, at + 5, ended=False)
    r, d = await board(c_new)
    check('3-way tie: all rank 1; a student with no counted day gets you=None and is not in n', d.get('state') == 'ready' and [z['rank'] for z in d['rows']] == [1, 1, 1]
          and d['you'] is None and d['n'] == 3, (d.get('rows'), d.get('you')))
    q_long = (await c_new.get(BOARD, params={'q': 'x' * 21})).status_code
    _, d0 = await board(c_new, '0')
    _, d9 = await board(c_new, '999')
    _, dre = await board(c_new, '.*')
    _, dpar = await board(c_new, '(')
    check('search: 21 chars 422; rank 0 / 999 / ".*" / "(" find nothing and do not error', q_long == 422 and d0['found'] == [] and d9['found'] == [] and dre['found'] == [] and dpar.get('found') == [],
          (q_long, d0.get('found'), d9.get('found'), dre.get('found'), dpar))
    _, dn = await board(c_new, 'test dhruv')
    found_named = [z['named'] for z in dn['found']]
    assert (await s4.post(DEL, json={'pin': PIN})).status_code == 200
    _, dd = await board(c_new, 'test dhruv')
    _, dall = await board(c_new)
    hdd = handle_of(SID, did)
    row = next((z for z in dall['rows'] if z['handle'] == hdd), None)
    check('deleted account: at once its name is gone from series board rows and from search; its marks stay as Learner', found_named == [True] and dd['found'] == []
          and row and row['named'] is False and row['name'].startswith('Learner ') and 'TEST Dhruv' not in json.dumps(dall), (found_named, dd.get('found'), row))
    _, dh = await board(c_new, hdd[:6])
    check('search by Learner code: no duplicate rows', len(dh['found']) == len({z['handle'] for z in dh['found']}), dh.get('found'))

    # ---- test account viewer sees itself; another student sees n-1
    await own.post(f'{ADMIN}/{b_id}/test-account')
    TA.forget()
    _, da = await board(riya)
    _, db_ = await board(x['arjun'])
    check('tie + test account: riya sees n=2 (no arjun); arjun sees n=3 with himself rank 1', da['n'] == 2 and handle_of(SID, b_id) not in json.dumps(da)
          and db_['n'] == 3 and db_['you'] and db_['you']['rank'] == 1, (da.get('n'), db_.get('n'), db_.get('you')))
    await own.delete(f'{ADMIN}/{b_id}/test-account')
    TA.forget()
    check('no phone number in any board answer', '98111' not in json.dumps([d, dall, da, db_]))
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} phase1_adv_t1_275 {int(time.time())}\n')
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
        for r in f:
            print('FAILED:', r)
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
