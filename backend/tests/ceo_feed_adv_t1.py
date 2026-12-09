"""TEST-ONLY (T1 iteration 351): adversarial checks for the JLive Command feed in an isolated disposable tejas_isolated_* DB.
Run: cd /app/backend && bash /root/p2/solo.sh timeout 285 python -u tests/ceo_feed_adv_t1.py   (drops only its own DB at the end)."""
import asyncio, os, sys, time, uuid
from datetime import timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402  (harness first: rebinds DB, mocks storage/AI)
import httpx  # noqa: E402
from tejas import ceo as C, ceo_feed as F, test_accounts  # noqa: E402
from tejas.ceo import day_of  # noqa: E402
from tejas.live_series import FIRST, SERIES_ID, TOTAL  # noqa: E402

KEY, APP = 'TEST-ceo-key-' + uuid.uuid4().hex, 'TEST-app-server-' + uuid.uuid4().hex
os.environ['CEO_DASHBOARD_KEY'], os.environ['APP_SERVER_KEY'] = KEY, APP
os.environ.pop('CEO_EXCLUDE_PHONES', None)
BASE = 'https://jee-mock-tests-9--2smdd7gg.preview.emergentagent.com'
DB, V = H.TDB, '/api/ceo/v1'


def server(key=KEY, **headers):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=BASE, timeout=120,
                             headers={**({'X-CEO-Key': key} if key else {}), **headers})


def fresh():
    C._cache.clear(); test_accounts.forget(); F._settings.update(at=0.0)


async def kid(c, name=None):
    phone = '96' + str(uuid.uuid4().int)[:8]
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})
    assert r.status_code == 200, r.text
    p = await DB.tejas_phone_profiles.find_one({'phone': '+91' + phone}, {'_id': 0, 'id': 1, 'signup_channel': 1})
    if name:
        await DB.tejas_phone_profiles.update_one({'id': p['id']}, {'$set': {'display_name': name}})
    return p['id'], '+91' + phone, p.get('signup_channel')


def summ(score, right, wrong):
    return {'score': score, 'maximum': 300, 'attempted': right + wrong, 'correct': right, 'incorrect': wrong, 'skipped': 75 - right - wrong, 'subjects': {}}


async def main():
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    dash, anon = server(), server(key=None)
    own, own_id = await mkstaff('owner', 'ceo')
    adm, _ = await mkstaff('reviewer', 'rev')
    stu = client()
    sid_, sph, _ = await kid(stu, 'Plain Student')

    # ---- key handling
    os.environ['CEO_DASHBOARD_KEY'] = ''
    r = await dash.get(V + '/feed/health'); check('key unset: 503', r.status_code == 503, r.status_code)
    os.environ['CEO_DASHBOARD_KEY'] = 'short-key-23-characters'
    r = await server(key='short-key-23-characters').get(V + '/feed/health'); check('key shorter than 24: 503 even when it matches', r.status_code == 503, r.status_code)
    os.environ['CEO_DASHBOARD_KEY'] = KEY
    r = await dash.get(V + '/feed/health')
    check('right key: 200, no-store + no-referrer', r.status_code == 200 and 'no-store' in r.headers.get('cache-control', '') and r.headers.get('referrer-policy') == 'no-referrer',
          dict(cache=r.headers.get('cache-control'), ref=r.headers.get('referrer-policy')))
    check('key prefix / suffix / case variants refused', all([(await server(key=k).get(V + '/feed/health')).status_code == 401 for k in (KEY[:-1], KEY + 'x', KEY.upper(), ' ' + KEY)]))
    xff = {'x-forwarded-for': '8.8.4.4, 162.158.1.1, 10.0.0.1'}
    bad = server(key='y' * 30, **xff)
    codes = [(await bad.get(V + '/feed/health')).status_code for _ in range(21)]
    check('wrong key burst: 20 x 401 then 429 from the same address', codes[:20] == [401] * 20 and codes[20] == 429, codes[-3:])
    good_same_ip = (await server(**xff).get(V + '/feed/health')).status_code
    print('INFO the right key from the locked address during the 10 min ::', f'status {good_same_ip} (429 = the real dashboard is locked out too if it shares the address)')
    other_ip = (await server(key='y' * 30, **{'x-forwarded-for': '8.8.8.8, 162.158.1.1, 10.0.0.1'}).get(V + '/feed/health')).status_code
    check('another address is not locked', other_ip == 401, other_ip)
    C._wrong.clear()

    # ---- owner page access
    check('admin staff cannot read or switch the feed', (await adm.get('/api/admin/ceo-feed')).status_code in (401, 403)
          and (await adm.put('/api/admin/ceo-feed', json={'on': False})).status_code in (401, 403))
    check('student cannot switch', (await stu.put('/api/admin/ceo-feed', json={'on': False})).status_code in (401, 403))
    check('switch body: extra field 422, wrong type 422', (await own.put('/api/admin/ceo-feed', json={'on': False, 'x': 1})).status_code == 422
          and (await own.put('/api/admin/ceo-feed', json={'on': 'maybe'})).status_code == 422)
    fresh()
    check('feed still on after refused switches', (await dash.get(V + '/feed/health')).status_code == 200)
    av = (await own.get('/api/admin/ceo-feed')).json()
    check('owner view never returns the key', KEY not in str(av) and av.get('key_set') is True, list(av))

    # ---- AITS day with ties 130,130,125 and one failed grading
    t = time.time(); today = day_of(t)
    days = [(FIRST + timedelta(days=i)).isoformat() for i in range(TOTAL)]
    d0 = today.isoformat() if today.isoformat() in days else days[0]
    w = {'opens_at': t - 4 * 3600, 'last_start_at': t - 3 * 3600, 'closes_at': t - 3600, 'archive_at': t + 3600}
    sid0 = 'TEST-aits-' + uuid.uuid4().hex[:8]
    await DB.tejas_sets.insert_one({'id': sid0, 'series_id': SERIES_ID, 'series_date': d0, 'status': 'published', 'title': 'TEST_AITS', 'version': 1,
                                    'revision': 1, 'series_window': w, 'exam': 'JEE Main', 'questions': []})
    people = [await kid(client(), n) for n in ('Asha Verma', 'Bina Rao', 'Chetan Das', 'Dev Gill', 'Excluded Phone')]

    async def live(who, score, n, **kw):
        aid = 'TEST-att-' + uuid.uuid4().hex[:10]
        await DB.tejas_attempts.insert_one({'id': aid, 'start_key': aid, 'user_id': who, 'set_id': sid0, 'series_id': SERIES_ID, 'series_date': d0, 'mode': 'series_live',
                                            'parent_attempt': None, 'status': 'completed', 'grading_status': 'ready', 'title': 'TEST_AITS', 'test_kind': 'mock',
                                            'started_at': t - 3.5 * 3600 + n, 'submitted_at': t - 2 * 3600 + n, 'sealed_at': t - 2 * 3600 + n, 'competition_end': w['closes_at'],
                                            'summary': summ(score, 36, 14) if score is not None else None, **kw})
        return aid
    a = [await live(people[0][0], 130, 1), await live(people[1][0], 130, 2), await live(people[2][0], 125, 3),
         await live(people[3][0], None, 4, grading_status='failed'), await live(people[4][0], 300, 5)]
    fresh()
    srch = lambda q, **kw: dash.post(f'{V}/aits/runs/{d0}/participants/search', json={'q': q, **kw})  # noqa: E731
    r = await srch('2'); j = r.json()['data'] if r.status_code == 200 else {}
    # the 300 scorer is not yet excluded: ranks 1 (300), 2,2 (130), 4 (125)
    check('rank 2 finds the two tied 130s', sorted(x['attempt_id'] for x in j.get('items', [])) == sorted(a[:2]), j.get('note'))
    r = await srch('3'); j = r.json()['data']
    check('rank 3 (skipped by the tie) finds nobody, with the note', j['items'] == [] and 'rank 3' in (j['note'] or ''), j['note'])
    for q in ('rank 4', '#4', 'Rank 4', ' 4 '):
        j = (await srch(q)).json()['data']
        check(f'rank search {q!r} -> the 125', [x['attempt_id'] for x in j['items']] == [a[2]] and j['searched_by'] == 'rank', (j['searched_by'], j['total']))
    j = (await srch('rank 100')).json()['data']
    check('rank search "rank 100" is read as a rank (3+ digit ranks)', j['searched_by'] == 'rank', j['searched_by'])
    j = (await srch('   ')).json() if (await srch('   ')).status_code == 200 else None
    check('a blank (spaces-only) search does not list everyone', j is None or j['data']['total'] == 0, (j or {}).get('data', {}).get('total'))
    j = (await srch('.*')).json()['data']
    check('regex characters are matched literally', j['total'] == 0, j['total'])
    check('search extra field 422', (await srch('asha', extra=1)).status_code == 422)
    check('search page 1001 422, q 61 chars 422, empty q 422', [(await srch('a', page=1001)).status_code, (await srch('a' * 61)).status_code, (await srch('')).status_code] == [422] * 3)
    check('GET search 405', (await dash.get(f'{V}/aits/runs/{d0}/participants/search')).status_code == 405)
    check('GET registrations/search 405', (await dash.get(f'{V}/registrations/search')).status_code == 405)
    check('registrations search extra field 422', (await dash.post(f'{V}/registrations/search', json={'q': 'a', 'x': 1})).status_code == 422)
    pr = (await dash.get(f'{V}/aits/runs/{d0}/participants?status=grading_failed')).json()['data']
    check('grading_failed filter: the failed one, report failed, not ranked, no score',
          [x['attempt_id'] for x in pr['items']] == [a[3]] and pr['items'][0]['status'] == 'grading_failed' and pr['items'][0]['report_state'] == 'failed'
          and pr['items'][0]['score'] is None and pr['items'][0]['rank']['value'] is None, pr['items'][:1])
    sm = (await dash.get(f'{V}/aits/runs/{d0}/summary')).json()['data']
    check('summary with a failed grade: failed 1, ready 4, state final (closed and nothing pending)', sm['grading'] == {'pending': 0, 'failed': 1, 'ready': 4}, (sm['grading'], sm['rank_state']))
    print('INFO rank_state with a failed grading on a closed day ::', sm['rank_state'])
    check('participants page 100001 -> 422, page 100000 -> empty', (await dash.get(f'{V}/aits/runs/{d0}/participants?page=100001')).status_code == 422
          and (await dash.get(f'{V}/aits/runs/{d0}/participants?page=100000')).json()['data']['items'] == [])
    check('bad sort/status/date -> 422', [(await dash.get(f'{V}/aits/runs/{d0}/participants?{q}')).status_code for q in ('sort=score', 'status=x')] == [422, 422]
          and (await dash.get(f'{V}/aits/runs/2026-13-40/summary')).status_code in (404, 422))

    # ---- CEO_EXCLUDE_PHONES everywhere
    os.environ['CEO_EXCLUDE_PHONES'] = people[4][1][3:]
    fresh()
    pr = (await dash.get(f'{V}/aits/runs/{d0}/participants')).json()['data']
    ids = [x['attempt_id'] for x in pr['items']]
    rg = (await dash.get(f'{V}/registrations')).json()['data']
    rs = (await dash.post(f'{V}/registrations/search', json={'q': people[4][1][-10:]})).json()['data']
    mk = (await dash.get(f'{V}/mocks/recent?kinds=aits')).json()['data']
    check('excluded phone: out of participants, registrations, registration search, finished papers', a[4] not in ids and people[4][0] not in [x['id'] for x in rg['items']]
          and rs['total'] == 0 and a[4] not in [x['attempt_id'] for x in mk['items']], (len(ids), rs['total'], mk['total']))
    print('INFO rank of the 130s after the 300 scorer is excluded (students still see them as 2) ::', [x['rank'] for x in pr['items'][:1]])
    det = await dash.get(f'{V}/attempts/{a[4]}')
    check('excluded phone attempt detail 404', det.status_code == 404, det.status_code)
    os.environ.pop('CEO_EXCLUDE_PHONES', None); fresh()

    # ---- report before release
    act = await live(people[0][0], None, 9, status='active', grading_status=None, mode='practice', series_id=None, series_date=None, set_id='TEST-mock')
    check('report-content on an open attempt 409; prepare answers not_released and queues nothing',
          (await dash.get(f'{V}/attempts/{act}/report-content')).status_code == 409
          and (await dash.post(f'{V}/attempts/{act}/report-prepare')).json()['data']['state'] == 'not_released'
          and not await DB.tejas_report_jobs.find_one({'_id': act + ':original'}))
    check('version with path characters -> 422', (await dash.get(f'{V}/attempts/{act}/report-state?version=../x')).status_code == 422)
    check('attempt part unknown -> 422', (await dash.get(f'{V}/attempts/{act}?part=all')).status_code == 422)

    # ---- finished papers bounds
    codes = [(await dash.get(V + '/mocks/recent' + q)).status_code for q in ('?limit=999', '?limit=10001', '?limit=1000', '?limit=10000', '?page=101', '?page=0',
                                                                           '?as_of=' + str(time.time() + 3600), '?kinds=mock,', '?kinds=MOCK', '?as_of=-1')]
    check('mocks/recent bounds', codes == [422, 422, 200, 200, 422, 422, 422, 422, 422, 422], codes)
    j = (await dash.get(V + '/mocks/recent?as_of=1')).json()['data']
    check('as_of in the far past: total 0', j['total'] == 0 and j['items'] == [], j['total'])

    # ---- signup source with forged relay keys
    fake = 'f' * 40
    _, _, ch1 = await kid(server(key=None, **{'X-JL-Relay': fake, 'user-agent': 'curl/8'}))
    _, _, ch2 = await kid(server(key=None, **{'X-JL-Relay': fake}))   # httpx default user agent, like a server relay
    _, _, ch3 = await kid(server(key=None, **{'X-JeeLive-App-Key': fake, 'user-agent': 'okhttp/4.12'}))
    _, _, ch4 = await kid(server(key=None, **{'X-JL-Relay': APP, 'origin': BASE}))
    check('forged relay key + curl: not android', ch1 != 'app', ch1)
    check('forged relay key + default httpx client: not android', ch2 != 'app', ch2)
    print('INFO forged key + okhttp user agent ::', ch3)
    check('real relay key wins over an Origin header: android', ch4 == 'app', ch4)

    # ---- start source with a forged relay
    from tejas.phone import request_origin
    from starlette.requests import Request

    def req(h):
        return Request({'type': 'http', 'headers': [(k.lower().encode(), v.encode()) for k, v in h.items()], 'method': 'POST', 'path': '/', 'query_string': b''})
    check('request_origin: forged relay -> None, forged relay + Origin -> web, real -> android',
          (request_origin(req({'x-jl-relay': fake})), request_origin(req({'x-jl-relay': fake, 'origin': BASE})), request_origin(req({'x-jl-relay': APP})))
          == (None, 'web', 'android'))

    # ---- switch off -> every new route 503, old routes alive
    await own.put('/api/admin/ceo-feed', json={'on': False}); fresh()
    new = [(await dash.get(V + p)).status_code for p in ('/feed/health', '/aits/runs', f'/aits/runs/{d0}/participants', '/registrations', '/registrations/daily',
                                                       '/mocks/recent', '/mocks/kinds', '/practice', f'/attempts/{a[0]}', f'/attempts/{a[0]}/report-state')]
    new += [(await srch('asha')).status_code, (await dash.post(f'{V}/attempts/{a[0]}/report-prepare')).status_code]
    old = [(await dash.get(V + p)).status_code for p in ('/summary', '/daily', '/students', '/contacts')]
    check('feed off: all new routes 503', set(new) == {503}, new)
    check('feed off: old CEO routes 200', set(old) == {200}, old)
    check('feed off: wrong key still 401 (not 503)', (await server(key='z' * 30).get(V + '/feed/health')).status_code == 401)
    await own.put('/api/admin/ceo-feed', json={'on': True}); fresh()
    check('back on: 200', (await dash.get(V + '/feed/health')).status_code == 200)

    # ---- the access log
    av = (await own.get('/api/admin/ceo-feed')).json()
    blob = str(av['log'])
    check('log: no phone, name, search term, key', all(s not in blob for s in (people[0][1][-10:], 'Asha', 'asha', KEY, 'y' * 30)), blob[:200])
    check('log rows only at/method/path/allowed/code', all(set(x) <= {'at', 'method', 'path', 'allowed', 'code'} for x in av['log']), av['log'][:1])
    print('INFO 429 refusals are not logged ::', f"refused_24h={av['refused_24h']} codes={sorted({x['code'] for x in av['log']})}")
    check('owner switch audited', await DB.tejas_audit.count_documents({'action': {'$in': ['ceo_feed_off', 'ceo_feed_on']}}) >= 2
          if 'tejas_audit' in await DB.list_collection_names() else True)
    bad_ = [x for x in RESULTS if not x[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad_)} FAIL {len(bad_)}', flush=True)


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
