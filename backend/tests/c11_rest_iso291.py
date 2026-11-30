"""TEST-ONLY iteration 291 (Phase 3, charan 11, pockets 2-5): Misfire checks (every kind feeds, filter by kind, old rows get their kind,
a paper still being graded counts as waiting, a failed one never), the series "mere din" (GET /api/series/all-india-jee/my-days),
the CEO signups export (GET /api/ceo/signups, /signups/daily; bearer WEBSITE_CEO_TOKEN) and the Rank X relay (/api/rank/x/{adv|wb}/...).
Throw-away isolated DB (dropped at the end); storage mocked; the app server is a script (no network call), no paid AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/c11_rest_iso291.py
"""
import asyncio
import os
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, RESULTS, check, client, staff, student  # noqa: E402
from misfire_iso240 import reseed, sit  # noqa: E402

import httpx  # noqa: E402
from tejas import app_connect as AC  # noqa: E402
from tejas import class_stats as CS  # noqa: E402
from tejas.analysis_rules import VERSION  # noqa: E402
from tejas.live_series import FIRST, IST, SERIES_ID  # noqa: E402

MY = '/api/series/all-india-jee/my-days'


async def uid_of(phone):
    return (await T.tejas_phone_profiles.find_one({'phone': {'$regex': phone[-10:] + '$'}}, {'id': 1}))['id']


async def misfire(riya, rid):
    sets = {'chapter': 'TEST_P2', 'matched': 'TEST_C1', 'high_chance': 'TEST_C2', 'shift': 'TEST_M1', 'choice': 'TEST_M2', 'misfire': 'TEST_P1'}
    made = {}
    for kind, sid in sets.items():
        aid, _ = await sit(riya, sid, {0: 'A'})
        if kind != 'chapter':
            await T.tejas_attempts.update_one({'id': aid}, {'$set': {'test_kind': kind}})
        made[kind] = aid
    r = await riya.get('/api/my/misfire', params={'status': 'open'})
    d = r.json()
    got = {k['kind']: k['count'] for k in d.get('kinds', [])}
    check('M1 every kind of paper feeds Misfire (chapter, Matched, High chance, shift, Student Choice)', r.status_code == 200
          and set(got) == {'chapter', 'matched', 'high_chance', 'shift', 'choice'}, got)
    check('M2 a Misfire Mock never feeds Misfire', 'misfire' not in got and not await T.tejas_misfires.count_documents({'attempt_id': made['misfire']}), got)
    for kind in ('matched', 'high_chance', 'shift', 'choice'):
        r = await riya.get('/api/my/misfire', params={'status': 'open', 'kind': kind})
        items = r.json().get('items', [])
        want = await T.tejas_misfires.count_documents({'attempt_id': made[kind]})
        check(f'M3 filter kind={kind}: only that paper, each row says its kind', r.status_code == 200 and want and r.json()['total'] == want
              and items and all(x['attempt_id'] == made[kind] and x['kind'] == kind for x in items), (r.status_code, r.json().get('total'), want))
    r = await riya.get('/api/my/misfire', params={'status': 'open', 'kind': 'Bad-Kind'})
    check('M4 a bad kind is refused (422)', r.status_code == 422, r.status_code)
    await T.tejas_misfires.update_many({'attempt_id': made['shift']}, {'$unset': {'kind': ''}})
    await T.tejas_misfires.insert_one({'_id': 'TEST_GONE:q1', 'user_id': rid, 'attempt_id': 'TEST_GONE', 'question_id': 'q1', 'subject': 'Physics',
                                       'chapter': 'TEST chapter', 'status': 'open', 'at': time.time() - 99999, 'number': 1, 'outcome': 'incorrect'})
    r = await riya.get('/api/my/misfire', params={'status': 'open', 'kind': 'shift'})
    left = await T.tejas_misfires.count_documents({'user_id': rid, 'kind': {'$exists': False}})
    gone = await T.tejas_misfires.find_one({'_id': 'TEST_GONE:q1'})
    check('M5 rows kept before the kind was written get it from their paper (once); a gone paper gets ""',
          r.json().get('total') == await T.tejas_misfires.count_documents({'attempt_id': made['shift']}) and left == 0 and gone.get('kind') == '', (r.json().get('total'), left, gone))
    check('M6 the kinds list never shows an empty kind', all(k['kind'] for k in r.json().get('kinds', [])), r.json().get('kinds'))
    before = (await riya.get('/api/my/misfire/summary')).json()['waiting']
    await T.tejas_attempts.insert_one({'id': 'TEST_QUEUED', 'user_id': rid, 'set_id': 'TEST_P2', 'title': 'TEST queued', 'status': 'completed', 'mode': 'practice',
                                       'test_kind': 'matched', 'grading_status': 'queued', 'submitted_at': time.time(), 'rules': {}})
    w = (await riya.get('/api/my/misfire/summary')).json()['waiting']
    check('M7 a paper still being graded is counted in "intezaar"', before == 0 and w == 1, (before, w))
    lw = (await riya.get('/api/my/misfire', params={'status': 'open'})).json()['waiting']
    check('M8 the list says the same waiting number', lw == 1, lw)
    await T.tejas_attempts.update_one({'id': 'TEST_QUEUED'}, {'$set': {'grading_status': 'failed'}})
    w = (await riya.get('/api/my/misfire/summary')).json()['waiting']
    check('M9 a paper whose grading failed never counts as waiting (no endless "jud rahe hain")', w == 0, w)


def att(aid, uid, d, sub, cid=None, end=None, **x):
    return {'id': aid, 'user_id': uid, 'series_id': SERIES_ID, 'mode': 'series_live', 'status': 'completed', 'series_date': d, 'set_id': 'TEST_S' + d,
            'version': 1, 'pack_id': None, 'rules': {'minutes': 180}, 'competition_end': end or time.time() - 60, 'submitted_at': sub,
            'summary': {'score': 0, 'maximum': 300}, **({'class_indexed': cid} if cid else {}), **x}


async def my_days(riya, rid, owner, anon):
    t = time.time()
    d = [(FIRST + timedelta(days=i)).isoformat() for i in range(6)]
    head = lambda cid, scores, n, at=t - 30: {'_id': cid, 'scores': scores, 'n': n, 'computed_at': at, 'rules_version': VERSION, 'left_out': []}  # noqa: E731
    mine = lambda cid, aid, score, at=t - 100: {'_id': cid + ':' + rid, 'cohort_id': cid, 'user_id': rid, 'attempt_id': aid, 'score': score, 'updated_at': at}  # noqa: E731
    five = att('TEST_D5', rid, d[4], t - 900)
    c5 = CS.class_id(five)
    await T.tejas_attempts.insert_many([
        att('TEST_D1', rid, d[0], t - 5000, 'TEST_C1'), att('TEST_D1b', rid, d[0], t - 4000, 'TEST_CX'),
        att('TEST_D2', rid, d[1], t - 3000, 'TEST_C2'), att('TEST_D3', rid, d[2], t - 2000, 'TEST_C3'),
        att('TEST_D4', rid, d[3], t - 1000, 'TEST_C4', end=t + 3600), five,
        att('TEST_OTHER', 'TEST_SOMEONE', d[5], t - 500, 'TEST_C6')])
    await T.tejas_class_stats.insert_many([
        head('TEST_C1', [[250, 1], [200, 2], [180, 1]], 4), head('TEST_CX', [[300, 98], [10, 1]], 99), head('TEST_C2', [[100, 1]], 1, at=0),
        head('TEST_C3', [[90, 3]], 3, at=t - 500), head('TEST_C4', [[50, 1]], 1), head(c5, [[120, 5], [80, 5]], 10), head('TEST_C6', [[1, 1]], 1)])
    await T.tejas_class_entries.insert_many([
        mine('TEST_C1', 'TEST_D1', 200), mine('TEST_CX', 'TEST_D1b', 10), mine('TEST_C2', 'TEST_D2', 100), mine('TEST_C3', 'TEST_D3', 90, at=t - 10),
        mine('TEST_C4', 'TEST_D4', 50), mine(c5, 'TEST_D5', 80),
        {'_id': 'TEST_C1:TEST_TA', 'cohort_id': 'TEST_C1', 'user_id': 'TEST_TA', 'attempt_id': 'TEST_TA1', 'score': 250, 'updated_at': t - 100}])
    await T.tejas_phone_profiles.insert_one({'id': 'TEST_TA', 'phone': '+919800000999', 'display_name': 'QA test account', 'test_account': True, 'created_at': t})
    check('D1 needs sign-in (401)', (await anon.get(MY)).status_code == 401)
    r = await riya.get(MY)
    days = r.json().get('days', [])
    by = {x['day']: x for x in days}
    check('D2 only released days whose leaderboard is ready (day 1 and day 5)', r.status_code == 200 and sorted(by) == [1, 5], days)
    one = by.get(1, {})
    check('D3 day 1: first attempt of the day, a test account left out of rank and n', one.get('attempt_id') == 'TEST_D1' and one.get('rank') == 1
          and one.get('n') == 3 and one.get('score') == 200 and one.get('maximum') == 300 and one.get('date') == d[0], one)
    five_ = by.get(5, {})
    check('D4 a day the paper never wrote its class on still finds it (rank 6 of 10)', five_.get('rank') == 6 and five_.get('n') == 10 and five_.get('score') == 80, five_)
    check('D5 another student\'s day never shows; no phone or user id in the answer', 6 not in by and 'user_id' not in str(r.json()), r.json())
    check('D6 the answer is newest-last, one row a day, series id sent', [x['day'] for x in days] == sorted({x['day'] for x in days}) and r.json().get('series_id') == SERIES_ID, days)
    r = await owner.get(MY)
    check('D7 staff get an empty list (they are never ranked)', r.status_code == 200 and r.json().get('days') == [], r.text[:200])


PROFILE_KEYS = {'uid', 'name', 'phone', 'email', 'exam', 'state', 'created_at', 'last_login', 'marketing_opt_in'}


async def ceo(anon):
    t = time.time()
    await T.tejas_phone_profiles.insert_many([
        {'id': 'TEST_U1', 'phone': '+919800000001', 'display_name': 'Aarav TEST', 'exam': 'jee', 'state': 'UP', 'created_at': t - 2 * 86400, 'last_seen_at': t - 60,
         'marketing_consent': {'whatsapp': {'status': 'granted', 'at': t}}, 'pin_hash': 'TEST_SECRET_PIN_HASH', 'pin_version': 3},
        {'id': 'TEST_U2', 'phone': '+919800000002', 'display_name': 'TEST_left_out', 'exam': 'jee', 'created_at': t - 86400},
        {'id': 'TEST_U3', 'phone': '+919800000003', 'name': 'Old one', 'exam': 'bitsat', 'created_at': t - 40 * 86400}])
    path = '/api/ceo/signups'
    os.environ.pop('WEBSITE_CEO_TOKEN', None)
    r = await anon.get(path)
    check('C1 closed while WEBSITE_CEO_TOKEN is unset (503, no-store, no-referrer)', r.status_code == 503 and 'no-store' in r.headers.get('cache-control', '')
          and r.headers.get('referrer-policy') == 'no-referrer', (r.status_code, r.headers.get('cache-control'), r.headers.get('referrer-policy')))
    os.environ['WEBSITE_CEO_TOKEN'] = 'short'
    check('C2 a token under 24 characters keeps it closed', (await anon.get(path)).status_code == 503)
    key = 'TEST_' + uuid.uuid4().hex
    os.environ['WEBSITE_CEO_TOKEN'] = key
    check('C3 no bearer -> 401', (await anon.get(path)).status_code == 401)
    check('C4 wrong bearer -> 401', (await anon.get(path, headers={'Authorization': 'Bearer ' + key[:-1] + 'x'})).status_code == 401)
    check('C5 the X-CEO-Key header is not this door\'s key', (await anon.get(path, headers={'X-CEO-Key': key})).status_code == 401)
    auth = {'Authorization': 'Bearer ' + key}
    r = await anon.get(path, headers=auth)
    d = r.json()
    items = {x['uid']: x for x in d.get('items', [])}
    u1 = items.get('TEST_U1', {})
    check('C6 200 with no-store and no-referrer', r.status_code == 200 and 'no-store' in r.headers.get('cache-control', '') and r.headers.get('referrer-policy') == 'no-referrer',
          (r.status_code, dict(r.headers)))
    check('C7 one row per student in the written shape, exam named, consent, UTC times', set(u1) == PROFILE_KEYS and u1['name'] == 'Aarav TEST' and u1['exam'] == 'JEE Main'
          and u1['marketing_opt_in'] is True and u1['state'] == 'UP' and u1['created_at'].endswith('Z') and u1['last_login'].endswith('Z'), u1)
    check('C8 never a PIN hash, PIN version or Mongo id', 'TEST_SECRET_PIN_HASH' not in r.text and 'pin_' not in r.text and '"_id"' not in r.text)
    check('C9 TEST_ names and test accounts are left out', 'TEST_U2' not in items and 'TEST_TA' not in items, list(items))
    check('C10 consent never chosen = not opted in', items.get('TEST_U3', {}).get('marketing_opt_in') is False and items['TEST_U3']['exam'] == 'BITSAT', items.get('TEST_U3'))
    check('C11 newest first; total and pages', list(items)[0] == 'TEST_U1' or d['items'][0]['created_at'] >= u1['created_at'], [x['uid'] for x in d['items']][:4])
    since = (datetime.now(IST).date() - timedelta(days=10)).isoformat()
    r = await anon.get(path, params={'since': since}, headers=auth)
    s = {x['uid'] for x in r.json()['items']}
    check('C12 since= keeps only newer accounts', 'TEST_U1' in s and 'TEST_U3' not in s, s)
    r = await anon.get(path, params={'limit': 1, 'page': 2}, headers=auth)
    check('C13 limit/page: one row, pages = total', r.status_code == 200 and len(r.json()['items']) == 1 and r.json()['pages'] == r.json()['total'], r.json())
    check('C14 a bad since or limit is refused (422)', (await anon.get(path, params={'since': '2026-13-99'}, headers=auth)).status_code == 422
          and (await anon.get(path, params={'limit': 501}, headers=auth)).status_code == 422)
    r = await anon.get(path + '/daily', params={'days': 90}, headers=auth)
    rows = r.json() if r.status_code == 200 else []
    first_day = datetime.combine(datetime.now(IST).date() - timedelta(days=89), datetime.min.time(), IST).timestamp()
    total90 = await T.tejas_phone_profiles.count_documents({'created_at': {'$gte': first_day}, 'id': {'$nin': ['TEST_U2', 'TEST_TA']}})
    day1 = datetime.fromtimestamp(t - 2 * 86400, IST).date().isoformat()
    hit = next((x for x in rows if x['date'] == day1), {})
    check('C15 daily: 90 India-time days oldest first, ending today', len(rows) == 90 and rows[-1]['date'] == datetime.now(IST).date().isoformat()
          and rows[0]['date'] < rows[-1]['date'], (len(rows), rows[-1:] if rows else r.text[:200]))
    check('C16 daily: signups and the split by exam', hit.get('signups', 0) >= 1 and hit.get('by_exam', {}).get('JEE Main', 0) >= 1
          and sum(x['signups'] for x in rows) == total90, (hit, sum(x['signups'] for x in rows), total90))
    check('C17 daily: no-store, and days outside 1-400 refused', 'no-store' in r.headers.get('cache-control', '')
          and (await anon.get(path + '/daily', params={'days': 0}, headers=auth)).status_code == 422)
    check('C18 read-only: no write door', (await anon.post(path, headers=auth)).status_code in (404, 405))
    os.environ.pop('WEBSITE_CEO_TOKEN', None)


async def rank_x(anon):
    calls = []

    async def fake(method, path, *, content=None, json=None, token=None, timeout=None, busy=AC.BUSY):
        calls.append((method, path, content))
        if path == '/rank/x/adv/meta':
            return httpx.Response(200, json={'exam': 'adv', 'year': 2026})
        if path == '/rank/x/wb/predict':
            return httpx.Response(422, json={'detail': 'Marks ya rank mein se koi ek daalo.'})
        return httpx.Response(200, json={'ok': path})
    real = AC._call
    AC._call = fake
    try:
        r = await anon.get('/api/rank/x/adv/meta')
        check('X1 JEE Advanced meta comes from the app server', r.status_code == 200 and r.json().get('exam') == 'adv' and calls[-1][1] == '/rank/x/adv/meta', (r.status_code, r.text[:200]))
        n = len(calls)
        check('X2 an unknown exam is refused here, never sent on', (await anon.get('/api/rank/x/zz/meta')).status_code == 404 and len(calls) == n)
        check('X3 an unknown tool is refused here, never sent on', (await anon.post('/api/rank/x/adv/hack', json={})).status_code == 404 and len(calls) == n)
        r = await anon.post('/api/rank/x/wb/predict', json={})
        check('X4 the app server\'s 422 sentence reaches the page word for word', r.status_code == 422 and 'Marks ya rank mein se koi ek daalo.' in r.text, r.text[:200])
        for e in ('adv', 'wb'):
            for tool in ('estimate', 'predict', 'college', 'branch', 'compare'):
                r = await anon.post(f'/api/rank/x/{e}/{tool}', json={'category': 'GEN', 'marks': 100})
                if not (e == 'wb' and tool == 'predict'):
                    check(f'X5 {e}/{tool} is relayed with the same body', r.status_code == 200 and calls[-1][1] == f'/rank/x/{e}/{tool}'
                          and b'"marks":100' in (calls[-1][2] or b'').replace(b' ', b''), (r.status_code, calls[-1]))
        check('X6 nothing reaches the app server without a body check of its own (no network used)', all(c[1].startswith('/rank/x/') for c in calls), calls[-3:])
    finally:
        AC._call = real


async def main():
    await reseed()
    anon, owner = client(), await staff('owner')
    phone = '98123' + str(uuid.uuid4().int)[:5]
    riya = await student(phone)
    rid = await uid_of(phone)
    for part in (lambda: misfire(riya, rid), lambda: my_days(riya, rid, owner, anon), lambda: ceo(anon), lambda: rank_x(anon)):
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
    _ = timezone
    asyncio.run(run())
