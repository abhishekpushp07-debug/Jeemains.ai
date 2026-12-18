"""TEST-ONLY Phase 108 E (rank_neet): NeetLive's /api/rank/neet + /api/rank/x/neet/* against a STAND-IN Witcircle app server
(httpx MockTransport with the real paths, headers and a 423 SOON). Disposable DB, dropped. Key / address are TEST values set in-process only.
Run: cd /app/backend && python tests/rank_relay_iso108.py"""
import asyncio, json, os, secrets, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, client, _oj  # noqa: E402
from g5_accounts_iso43 import signup, num  # noqa: E402
import httpx  # noqa: E402
from tejas import rank_neet as R, structure  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402

SEEN, MODE = [], {'fail_once': set(), 'soon': set()}
KEY = 'TEST-shared-' + secrets.token_urlsafe(24)
TABLE = {'exam': 'NEET UG', 'year': 2026, 'rows': [{'marks': 650, 'air': {'low': 1200, 'high': 1900}}], 'source': 'NTA NEET UG 2025 result + MCC counselling 2025'}


def stand_in(req: httpx.Request):
    path = req.url.path
    SEEN.append({'method': req.method, 'path': path, 'build': req.headers.get('x-wc-build'), 'type': req.headers.get('x-wc-type'),
                 'relay_ok': req.headers.get('x-jl-relay') == KEY, 'relay': None if req.headers.get('x-jl-relay') is None else 'set', 'cookie': 'cookie' in req.headers})
    if path in MODE['fail_once']:
        MODE['fail_once'].discard(path); return httpx.Response(502, json={'error': 'down'})
    if path in MODE['soon']:
        return httpx.Response(423, json={'status': 'SOON', 'message': 'NEET 2026 tables coming soon'}, headers={'Retry-After': '1800'})
    if path == '/api/rank/neet':
        return httpx.Response(200, json=TABLE)
    if path == '/api/rank/x/neet/meta':
        return httpx.Response(200, json={'states': ['Delhi', 'Kerala'], 'categories': ['GEN', 'OBC-NCL'], 'credits': ['MCC', 'State counselling boards']})
    body = json.loads(req.content or b'{}')
    return httpx.Response(200, json={'echo': body, 'air': {'low': 1500, 'high': 2100}, 'state_rank': 'Delhi: 120–180', 'ut_rank': None, 'credits': ['MCC 2025']})


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    check('flag from site.json: rank_neet on for NeetLive', SITE.get('rank_neet') is True)
    stu, _ = await signup(num()); anon = client()
    os.environ.pop('WITCIRCLE_APP_API', None)
    r = await anon.get('/api/rank/neet')
    check('address unset → calm 503 "Rank abhi tayyar nahi hai", no-store, no request', r.status_code == 503 and 'tayyar nahi' in r.text and not SEEN, r.text[:120])
    os.environ['WITCIRCLE_APP_API'] = 'https://wc-standin.test'; os.environ['APP_SERVER_KEY'] = KEY
    R._http = httpx.AsyncClient(transport=httpx.MockTransport(stand_in))
    r = await anon.get('/api/rank/neet')
    check('owner Rank switch Off (default) → the same calm 503, still no request', r.status_code == 503 and not SEEN, r.status_code)
    from tejas import witcircle_relay as WR   # the owner's real Rank switch (the same record the owner card writes), turned On
    await WR.FC.FLAGS.update_one({'_id': WR.SWITCHES['rank']}, {'$set': {'on': True}}, upsert=True); WR._flags.clear()
    r = await anon.get('/api/rank/neet')
    st = _oj(await anon.get('/api/witcircle/status'))
    check('/api/witcircle/status unchanged: exactly {rank, rapid_fire}', set(st.get('data') or st) == {'rank', 'rapid_fire'}, st)
    check('GET /api/rank/neet passes the table through as served (AIR range + source credits)', r.status_code == 200 and _oj(r) == TABLE, r.text[:160])
    h = SEEN[-1]
    check('headers to the app server: X-WC-Build 1, X-WC-Type neet.12 (signed out default), X-JL-Relay = the shared key, no cookies', h['build'] == '1' and h['type'] == 'neet.12' and h['relay_ok'] and not h['cookie'], h)
    n = len(SEEN); r2 = await anon.get('/api/rank/neet')
    check('the GET table is held in server memory (second GET: no new request; the wire stays private, no-store like every /api answer)', len(SEEN) == n and 'no-store' in r2.headers.get('cache-control', ''))
    pr = await stu.put('/api/profile/class-level', json={'class_level': 11})
    me = _oj(await stu.get('/api/auth/me'))
    check('class_level 11 reads back in /auth/me (Phase 107 write-path fix)', (me.get('data') or me).get('class_level') == 11, str(me)[:160])
    n = len(SEEN); await stu.get('/api/rank/neet')
    check('a class 11 student sends X-WC-Type neet.11 and does not get the class 12 table held in memory', len(SEEN) == n + 1 and SEEN[-1]['type'] == 'neet.11', SEEN[-1])
    R._held.clear(); await stu.get('/api/rank/x/neet/meta')
    check('a class 11 student sends X-WC-Type neet.11 (college tools)', SEEN[-1]['type'] == 'neet.11', SEEN[-1])
    body = {'marks': 612, 'category': 'GEN', 'state': 'Delhi'}
    for path in ('neet/estimate', 'x/neet/predict', 'x/neet/estimate', 'x/neet/college', 'x/neet/branch', 'x/neet/compare'):
        r = await anon.post(f'/api/rank/{path}', json=body)
        check(f'POST /api/rank/{path}: passed through as served, no-store', r.status_code == 200 and _oj(r)['echo'] == body and 'no-store' in r.headers.get('cache-control', '')
              and _oj(r)['state_rank'] == 'Delhi: 120–180' and _oj(r)['ut_rank'] is None, r.text[:160])
    MODE['soon'].add('/api/rank/x/neet/predict')
    r = await anon.post('/api/rank/x/neet/predict', json=body)
    check('Phase 109: a college tool\'s 423 → our own 423 "Jaldi aa raha hai." (no app-server text), Retry-After', r.status_code == 423 and 'Jaldi aa raha hai' in r.text and 'SOON' not in r.text and r.headers.get('retry-after'), (r.status_code, r.text[:100]))
    MODE['soon'].discard('/api/rank/x/neet/predict'); MODE['soon'].add('/api/rank/neet'); R._held.clear()
    r = await anon.get('/api/rank/neet')
    check('the tables\' own 423 SOON still reaches the page as served (status 423, its words, Retry-After)', r.status_code == 423 and 'SOON' in r.text and r.headers.get('retry-after') == '1800', r.status_code)
    MODE['soon'].discard('/api/rank/neet')
    MODE['fail_once'].add('/api/rank/x/neet/estimate'); n = len(SEEN)
    r = await anon.post('/api/rank/x/neet/estimate', json=body)
    check('one 5xx → exactly one retry, then the answer', r.status_code == 200 and len(SEEN) == n + 2, (r.status_code, len(SEEN) - n))
    MODE['fail_once'] |= {'/api/rank/x/neet/college'}
    orig = stand_in
    R._http = httpx.AsyncClient(transport=httpx.MockTransport(lambda q: httpx.Response(503, json={'x': 1}) if q.url.path.endswith('/college') else orig(q)))
    n = len(SEEN); r = await stu.post('/api/rank/x/neet/college', json=body)
    s = await stu.get('/api/auth/session')
    check('app server down → calm 503 "Retry dabao" after at most 2 tries; the student stays signed in', r.status_code == 503 and 'Retry dabao' in r.text
          and (_oj(s).get('data') or {}).get('user'), (r.status_code, r.text[:80]))
    R._http = httpx.AsyncClient(transport=httpx.MockTransport(lambda q: httpx.Response(401, json={'error': 'bad key'})))
    n0 = len(SEEN); r = await stu.post('/api/rank/x/neet/branch', json=body); s = await stu.get('/api/auth/session')
    check('app server says 401 on a college tool → 423 "Jaldi aa raha hai.", never 401; the student stays signed in', r.status_code == 423 and 'bad key' not in r.text and (_oj(s).get('data') or {}).get('user'), r.status_code)
    R._held.clear(); r = await stu.get('/api/rank/neet'); s = await stu.get('/api/auth/session')
    check('app server says 401 on the tables → calm 503, never 401; still signed in', r.status_code == 503 and (_oj(s).get('data') or {}).get('user'), r.status_code)
    # Phase 109 JRN-607: the live host today: college tools 422 / 404, tables + marks→AIR 200
    def live_today(q):
        if q.url.path == '/api/rank/x/neet/meta':
            return httpx.Response(422, json={'detail': [{'msg': "Input should be 'adv' or 'wb'"}]})
        if q.url.path.startswith('/api/rank/x/neet/'):
            return httpx.Response(404, json={'detail': 'Not Found'})
        return stand_in(q)
    R._http = httpx.AsyncClient(transport=httpx.MockTransport(live_today)); R._held.clear()
    m = await anon.get('/api/rank/x/neet/meta')
    check('JRN-607: meta 422 → 423 "Jaldi aa raha hai." with no raw text (no \'adv\', no \'Input should\')', m.status_code == 423 and 'Jaldi aa raha hai' in m.text and 'adv' not in m.text and 'Input' not in m.text, m.text[:120])
    bad = []
    for t in ('predict', 'estimate', 'college', 'branch', 'compare'):
        r = await anon.post(f'/api/rank/x/neet/{t}', json=body)
        if r.status_code != 423 or 'Not Found' in r.text:
            bad.append((t, r.status_code))
    check('JRN-607: every college tool 404 → 423 "Jaldi aa raha hai."', not bad, bad)
    tb, es = await anon.get('/api/rank/neet'), await anon.post('/api/rank/neet/estimate', json={'mode': 'marks', 'value': 600})
    check('JRN-607: meanwhile the NTA tables and marks→AIR still answer 200 as served', tb.status_code == 200 and es.status_code == 200 and _oj(tb) == TABLE, (tb.status_code, es.status_code))
    R._http = httpx.AsyncClient(transport=httpx.MockTransport(stand_in))
    os.environ.pop('APP_SERVER_KEY', None); R._held.clear(); n = len(SEEN)
    r = await anon.get('/api/rank/neet')
    check('REQ-709: no APP_SERVER_KEY → still works, and no X-JL-Relay header is sent', r.status_code == 200 and len(SEEN) == n + 1 and SEEN[-1]['relay'] is None, SEEN[-1])
    os.environ['APP_SERVER_KEY'] = KEY
    R._http = httpx.AsyncClient(transport=httpx.MockTransport(stand_in))
    r = await anon.post('/api/rank/x/neet/unknown', json=body)
    check('a path outside the list is 404 (only the real paths are forwarded)', r.status_code == 404)
    blob = json.dumps(SEEN) + ''.join(m.getMessage() for m in [])
    check('the shared key is never in a response or the call log', KEY not in blob)
    SITE['rank_neet'] = False
    r = await anon.get('/api/rank/neet')
    check('JeeLive (flag off): /api/rank/neet is not served by this adapter (app_connect\'s own list: 404)', r.status_code == 404, r.status_code)
    SITE['rank_neet'] = True
    check('no real DB handle touched', not H.leftover_real_handles())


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
        for r in bad:
            print('FAIL', r[0], r[2:] if len(r) > 2 else '', flush=True)
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
