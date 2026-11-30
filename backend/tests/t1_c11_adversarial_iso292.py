"""TEST-ONLY T1 adversarial suite for charan 11 (iteration 292): edge cases of my-days, CEO signups, Misfire kind filters/waiting and the Rank X relay.
Same harness as tests/c11_rest_iso291.py: throw-away isolated DB (dropped at the end), storage mocked, app server scripted (no network), no paid AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t1_c11_adversarial_iso292.py
"""
import asyncio
import os
import sys
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, RESULTS, check, client, staff, student  # noqa: E402
from misfire_iso240 import reseed, sit  # noqa: E402

import httpx  # noqa: E402
from tejas import app_connect as AC  # noqa: E402
from tejas import misfire as MF  # noqa: E402
from tejas import test_accounts as TA  # noqa: E402
from tejas.analysis_rules import VERSION  # noqa: E402
from tejas.live_series import FIRST, IST, SERIES_ID  # noqa: E402
from c11_rest_iso291 import att, uid_of  # noqa: E402

MY = '/api/series/all-india-jee/my-days'


# --- Misfire: ?kind= with subject / chapter / status=fixed; waiting with queued + ready-but-unsynced
async def misfire(riya, rid):
    made = {}
    for kind, sid in {'chapter': 'TEST_P2', 'matched': 'TEST_C1', 'shift': 'TEST_M1'}.items():
        aid, _ = await sit(riya, sid, {0: 'A'})
        if kind != 'chapter':
            await T.tejas_attempts.update_one({'id': aid}, {'$set': {'test_kind': kind}})
        made[kind] = aid
    await riya.get('/api/my/misfire', params={'status': 'open'})
    row = await T.tejas_misfires.find_one({'attempt_id': made['matched']})
    check('A0 matched paper rows exist with kind matched', row and row.get('kind') == 'matched', row and row.get('kind'))
    if not row:
        return
    sub = row['subject']
    r = await riya.get('/api/my/misfire', params={'status': 'open', 'kind': 'matched', 'subject': sub})
    want = await T.tejas_misfires.count_documents({'attempt_id': made['matched'], 'subject': sub, 'status': 'open'})
    items = r.json().get('items', [])
    check('A1 kind + subject: only that paper and subject', r.status_code == 200 and r.json()['total'] == want and want
          and all(x['kind'] == 'matched' and x['subject'] == sub for x in items), (r.status_code, r.json().get('total'), want))
    r = await riya.get('/api/my/misfire', params={'status': 'open', 'kind': 'matched', 'chapter': row['chapter']})
    want = await T.tejas_misfires.count_documents({'attempt_id': made['matched'], 'chapter': row['chapter'], 'status': 'open'})
    check('A2 kind + chapter: only that paper and chapter', r.status_code == 200 and r.json()['total'] == want and want
          and all(x['kind'] == 'matched' for x in r.json()['items']), (r.status_code, r.json().get('total'), want))
    r = await riya.get('/api/my/misfire', params={'status': 'open', 'kind': 'shift', 'subject': 'NoSuchSubject'})
    check('A3 kind + unknown subject = empty, no error', r.status_code == 200 and r.json()['total'] == 0, r.text[:200])
    await T.tejas_misfires.update_one({'_id': row['_id']}, {'$set': {'status': 'fixed'}})
    r = await riya.get('/api/my/misfire', params={'status': 'fixed', 'kind': 'matched'})
    check('A4 status=fixed + kind=matched lists only the fixed matched row', r.status_code == 200 and r.json()['total'] == 1
          and r.json()['items'][0]['id'] == row['_id'], r.text[:300])
    r2 = await riya.get('/api/my/misfire', params={'status': 'fixed', 'kind': 'shift'})
    check('A5 status=fixed + kind=shift is empty', r2.json()['total'] == 0, r2.json().get('total'))
    kinds = {k['kind']: k['count'] for k in r.json().get('kinds', [])}
    check('A6 fixed kinds list counts only fixed rows', kinds == {'matched': 1}, kinds)
    for bad in ('matched;drop', 'MATCHED', 'x' * 21):
        check(f'A7 bad kind {bad[:12]!r} -> 422', (await riya.get('/api/my/misfire', params={'kind': bad})).status_code == 422)
    # waiting: one queued paper + one graded paper that could not be taken yet (transient)
    base = (await riya.get('/api/my/misfire/summary')).json()['waiting']
    await T.tejas_attempts.insert_one({'id': 'TEST_Q2', 'user_id': rid, 'set_id': 'TEST_P2', 'title': 'TEST queued', 'status': 'completed',
                                       'mode': 'practice', 'test_kind': 'choice', 'grading_status': 'queued', 'submitted_at': time.time(), 'rules': {}})
    await T.tejas_misfire_sync.delete_one({'_id': made['shift']})
    real = MF.take

    async def flaky(*a, **k):
        raise RuntimeError('TEST passing db hiccup')
    MF.take = flaky
    try:
        w = (await riya.get('/api/my/misfire/summary')).json()['waiting']
    finally:
        MF.take = real
    check('A8 queued + ready-but-unsynced both count as waiting (2)', base == 0 and w == 2, (base, w))
    w = (await riya.get('/api/my/misfire/summary')).json()['waiting']
    check('A9 once the ready one is taken only the queued one waits (1)', w == 1, w)
    await T.tejas_attempts.update_one({'id': 'TEST_Q2'}, {'$set': {'grading_status': 'weird'}})
    check('A10 an unknown grading_status never waits', (await riya.get('/api/my/misfire/summary')).json()['waiting'] == 0)
    await T.tejas_attempts.update_one({'id': 'TEST_Q2'}, {'$set': {'grading_status': 'queued', 'test_kind': 'misfire'}})
    check('A11 a queued Misfire Mock never waits', (await riya.get('/api/my/misfire/summary')).json()['waiting'] == 0)


# --- my-days: retake on same day, old rules_version, two test accounts above, one already left out
async def my_days(riya, rid):
    t = time.time()
    d = [(FIRST + timedelta(days=i)).isoformat() for i in range(4)]

    def head(cid, scores, n, rv=VERSION, left=()):
        return {'_id': cid, 'scores': scores, 'n': n, 'computed_at': t - 30, 'rules_version': rv, 'left_out': list(left)}

    def ent(cid, uid, aid, score):
        return {'_id': cid + ':' + uid, 'cohort_id': cid, 'user_id': uid, 'attempt_id': aid, 'score': score, 'updated_at': t - 100}
    await T.tejas_attempts.insert_many([
        att('TEST_R1', rid, d[0], t - 5000, 'TEST_RC1'),
        att('TEST_R1RETAKE', rid, d[0], t - 6000, 'TEST_RCX', parent_attempt='TEST_R1'),  # older submit but a retake
        att('TEST_R2', rid, d[1], t - 4000, 'TEST_RC2'),
        att('TEST_R3', rid, d[2], t - 3000, 'TEST_RC3')])
    await T.tejas_class_stats.insert_many([
        head('TEST_RC1', [[250, 1], [240, 1], [200, 1], [100, 1]], 4),
        head('TEST_RCX', [[10, 1]], 1),
        head('TEST_RC2', [[150, 1]], 1, rv='old-rules'),
        head('TEST_RC3', [[300, 1], [90, 2]], 3, left=['TEST_TB'])])  # TEST_TB already out of this build
    await T.tejas_class_entries.insert_many([
        ent('TEST_RC1', rid, 'TEST_R1', 200), ent('TEST_RCX', rid, 'TEST_R1RETAKE', 10), ent('TEST_RC2', rid, 'TEST_R2', 150),
        ent('TEST_RC1', 'TEST_TB', 'TEST_TB1', 250), ent('TEST_RC1', 'TEST_TC', 'TEST_TC1', 240),
        ent('TEST_RC3', 'TEST_TB', 'TEST_TB3', 400), ent('TEST_RC3', 'TEST_TC', 'TEST_TC3', 300), ent('TEST_RC3', rid, 'TEST_R3', 90)])
    await T.tejas_phone_profiles.insert_many([
        {'id': 'TEST_TB', 'phone': '+919800000998', 'display_name': 'QA tb', 'test_account': True, 'created_at': t},
        {'id': 'TEST_TC', 'phone': '+919800000997', 'display_name': 'QA tc', 'test_account': True, 'created_at': t}])
    TA.forget()
    r = await riya.get(MY)
    by = {x['day']: x for x in r.json().get('days', [])}
    one = by.get(1, {})
    check('B1 a retake (parent_attempt) on the same day is never the day\'s paper', one.get('attempt_id') == 'TEST_R1' and one.get('score') == 200, one)
    check('B2 two test accounts above the student: rank 1 of 2', one.get('rank') == 1 and one.get('n') == 2, one)
    check('B3 a day whose class was built on old rules is not shown', 2 not in by, sorted(by))
    three = by.get(3, {})
    check('B4 a test account already left out of the build is not taken out twice (tied 90s: rank 1 of 2)', three.get('rank') == 1 and three.get('n') == 2, three)
    check('B5 nothing of the test accounts leaks', 'TEST_TB' not in r.text and 'TEST_TC' not in r.text and 'TEST_R1RETAKE' not in r.text, r.text[:300])


# --- CEO signups: header shapes, token length boundary, paging, future since
async def ceo(anon):
    t = time.time()
    await T.tejas_phone_profiles.insert_one({'id': 'TEST_V1', 'phone': '+919800000101', 'display_name': 'Vihaan QA', 'exam': 'jee', 'created_at': t - 3600})
    path = '/api/ceo/signups'
    key23 = 'k' * 23
    os.environ['WEBSITE_CEO_TOKEN'] = key23
    check('E1 a 23-character token keeps the door closed (503)', (await anon.get(path, headers={'Authorization': 'Bearer ' + key23})).status_code == 503)
    key = 'K' * 12 + uuid.uuid4().hex[:12]
    assert len(key) == 24
    os.environ['WEBSITE_CEO_TOKEN'] = key
    check('E2 exactly 24 characters opens it', (await anon.get(path, headers={'Authorization': 'Bearer ' + key})).status_code == 200)
    check('E3 lowercase "bearer" accepted (scheme is case-insensitive)', (await anon.get(path, headers={'Authorization': 'bearer ' + key})).status_code == 200)
    check('E4 extra spaces around the token accepted', (await anon.get(path, headers={'Authorization': 'Bearer    ' + key + '  '})).status_code == 200)
    check('E5 "Bearer" with no token -> 401', (await anon.get(path, headers={'Authorization': 'Bearer '})).status_code == 401)
    check('E6 token without scheme -> 401', (await anon.get(path, headers={'Authorization': key})).status_code == 401)
    check('E7 token prefix only -> 401', (await anon.get(path, headers={'Authorization': 'Bearer ' + key[:23]})).status_code == 401)
    check('E8 Basic scheme -> 401', (await anon.get(path, headers={'Authorization': 'Basic ' + key})).status_code == 401)
    auth = {'Authorization': 'Bearer ' + key}
    r = await anon.get(path, params={'page': 999, 'limit': 10}, headers=auth)
    check('E9 page beyond pages: 200 with empty items and true totals', r.status_code == 200 and r.json()['items'] == [] and r.json()['total'] >= 1
          and r.json()['page'] == 999, r.text[:200])
    future = (datetime.now(IST).date() + timedelta(days=30)).isoformat()
    r = await anon.get(path, params={'since': future}, headers=auth)
    check('E10 since in the future: 200, zero rows, pages 1', r.status_code == 200 and r.json()['total'] == 0 and r.json()['items'] == [] and r.json()['pages'] == 1, r.text[:200])
    check('E11 page=0 refused (422)', (await anon.get(path, params={'page': 0}, headers=auth)).status_code == 422)
    check('E12 since with time part refused (422)', (await anon.get(path, params={'since': '2026-01-01T00:00'}, headers=auth)).status_code == 422)
    r = await anon.get(path + '/daily', params={'days': 401}, headers=auth)
    check('E13 daily days=401 refused (422)', r.status_code == 422, r.status_code)
    r = await anon.get(path + '/daily', params={'days': 1}, headers=auth)
    check('E14 daily days=1: one row = today (IST)', r.status_code == 200 and len(r.json()) == 1 and r.json()[0]['date'] == datetime.now(IST).date().isoformat(), r.text[:200])
    check('E15 error answers carry no-referrer too', (await anon.get(path)).headers.get('referrer-policy') == 'no-referrer')
    os.environ.pop('WEBSITE_CEO_TOKEN', None)


# --- Rank X relay: traversal, case, trailing slash, body size
async def rank_x(anon):
    calls = []

    async def fake(method, path, *, content=None, json=None, token=None, timeout=None, busy=AC.BUSY):
        calls.append((method, path))
        return httpx.Response(200, json={'ok': path})
    real = AC._call
    AC._call = fake
    try:
        for p in ('x/adv/../meta', 'x/adv/%2e%2e/meta', 'x/ADV/meta', 'x/adv/meta/', 'x//adv/meta', 'x/adv/meta%00', 'x/wb/../../rf/access'):
            n = len(calls)
            r = await anon.get('/api/rank/' + p)
            check(f'F1 GET {p} is refused and never sent on', r.status_code in (404, 400) and len(calls) == n, (r.status_code, calls[n:]))
        n = len(calls)
        r = await anon.post('/api/rank/x/adv/estimate', content=b'{"pad":"' + b'a' * (16 * 1024) + b'"}', headers={'Content-Type': 'application/json'})
        check('F2 POST body > 16 KB -> 413, never sent on', r.status_code == 413 and len(calls) == n, (r.status_code, len(calls) - n))
        body = b'{"pad":"' + b'a' * (16 * 1024 - 10) + b'"}'
        r = await anon.post('/api/rank/x/wb/estimate', content=body, headers={'Content-Type': 'application/json'})
        check('F3 POST body exactly 16 KB is relayed', len(body) == 16 * 1024 and r.status_code == 200 and calls[-1][1] == '/rank/x/wb/estimate', (len(body), r.status_code))
        n = len(calls)
        check('F4 GET on a POST-only tool refused', (await anon.get('/api/rank/x/adv/estimate')).status_code == 404 and len(calls) == n)
        check('F5 POST on meta refused', (await anon.post('/api/rank/x/adv/meta', json={})).status_code == 404 and len(calls) == n)
    finally:
        AC._call = real


async def main():
    await reseed()
    anon = client()
    await staff('owner')
    phone = '98124' + str(uuid.uuid4().int)[:5]
    riya = await student(phone)
    rid = await uid_of(phone)
    for part in (lambda: misfire(riya, rid), lambda: my_days(riya, rid), lambda: ceo(anon), lambda: rank_x(anon)):
        try:
            await part()
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            check('part completed without exception', False, repr(e))


async def run():
    try:
        await main()
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
