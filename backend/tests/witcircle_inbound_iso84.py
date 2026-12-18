"""TEST-ONLY Phase 84 (REQ-429–445, JRN-399–408): the Witcircle inbound relays on a disposable isolated NEET database against the
stand-in Witcircle server (tests/witcircle_inbound_standin.py, an in-process transport). The TEST key and address exist only here.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/witcircle_inbound_iso84.py
"""
import asyncio, json, os, re, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from witcircle_inbound_standin import StandIn  # noqa: E402
from tejas import structure  # noqa: E402
from tejas import feed_core as FC, witcircle_relay as WR  # noqa: E402

TEST_KEY = 'TEST-witcircle-key-' + uuid.uuid4().hex
DOORS = [('GET', '/api/witcircle/rank/meta', None), ('POST', '/api/witcircle/rank/predict', {'score': 600, 'category': 'General'}),
         ('GET', '/api/witcircle/dream', None), ('GET', '/api/witcircle/mission', None), ('GET', '/api/witcircle/rapid-fire', None)]
WORDS = re.compile(r'\b(JEE|IIT|JoSAA|BITSAT|Maths|Mathematics|shift)\b', re.I)


def unwrap(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) and 'data' in j and 'error' in j else j


async def call(c, m, p, b):
    return await (c.post(p, json=b) if m == 'POST' else c.get(p))


def reset_breaker():
    WR._state['fails'].clear(); WR._state['open_until'] = 0.0


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own84')
    kid = await student('F84A')
    anon = client()
    prof = await H.TDB.tejas_phone_profiles.find_one({'name': 'TEST F84A'}) or {}
    si = StandIn(TEST_KEY)
    WR._http.clear(); WR._http['transport'] = si.transport()
    os.environ.pop(WR.URL_ENV, None); os.environ.pop(FC.KEY_ENV, None); os.environ.pop('WITCIRCLE_APP_API', None)   # Phase 109: the shell may carry the real Rank address

    # JRN-400 / JRN-405: nothing set — Off, calm, 409, 403
    st = unwrap(await anon.get('/api/witcircle/status'))
    check('preview-like (no address, no key): Rank and Rapid Fire entries Off (status false)', st == {'rank': False, 'rapid_fire': False}, st)
    rs = [await call(kid, m, p, b) for m, p, b in DOORS]
    check('every relay door is a calm 503 {off: true, message} — never 401, never data', all(r.status_code == 503 and r.json().get('off') is True
          and r.json()['message'] == WR.CALM for r in rs) and not si.seen, [(r.status_code, r.text[:60]) for r in rs])
    for body in ({'rank': True}, {'rapid_fire': True}):
        r = await own.put('/api/admin/witcircle-relays', json=body)
        check(f'turning {list(body)[0]} On with no server or key: 409 (says why)', r.status_code == 409 and 'WITCIRCLE_SERVER_URL' in r.text, r.text[:120])
    os.environ[FC.KEY_ENV] = TEST_KEY
    check('key but no address: still 409', (await own.put('/api/admin/witcircle-relays', json={'rank': True})).status_code == 409)
    os.environ[WR.URL_ENV] = 'https://witcircle.test'
    check('a student calling the owner relay settings gets 403 (and the card 403)', (await kid.put('/api/admin/witcircle-relays', json={'rank': False})).status_code == 403
          and (await kid.get('/api/admin/witcircle-feed')).status_code == 403 and (await anon.put('/api/admin/witcircle-relays', json={'rank': False})).status_code == 401)
    c = unwrap(await own.get('/api/admin/witcircle-feed'))['relays']
    check('owner card: Rank and Rapid Fire switches Off, "Server: set", relay errors and breaker state', c['rank'] is False and c['rapid_fire'] is False
          and c['server_set'] is True and c['relay_errors_24h'] == 0 and c['breaker']['state'] == 'closed', c)
    r = await own.put('/api/admin/witcircle-relays', json={'rank': True})
    check('with address + key the owner turns Rank On (audited); Rapid Fire stays Off', r.status_code == 200 and unwrap(r)['rank'] is True and unwrap(r)['rapid_fire'] is False
          and await H.TDB.tejas_audits.count_documents({'action': 'Witcircle relay switch', 'detail': 'on'}) == 1, r.text[:200])
    st = unwrap(await kid.get('/api/witcircle/status'))
    check('status: Rank shown, Rapid Fire hidden', st == {'rank': True, 'rapid_fire': False}, st)
    r = await kid.get('/api/witcircle/rapid-fire')
    check('Rapid Fire Off: its door is the calm off shell, Witcircle never asked', r.status_code == 503 and r.json()['off'] is True and not si.seen)

    # JRN-402: connected
    got = {p: await call(kid, m, p, b) for m, p, b in DOORS[:4]}
    meta, pred, dream, mission = (unwrap(got[p]) for _, p, _ in DOORS[:4])
    check('connected: rank meta for neet-ug, 0–720', got[DOORS[0][1]].status_code == 200 and meta['exam'] == 'neet-ug' and meta['max'] == 720, meta)
    check('connected: the NEET rank band and college list', pred['rank']['expected'] == 4800 and len(pred['colleges']) == 2, pred)
    check('connected: the Dream meter on a 0–720 scale', dream['meter'] == {'score': 612, 'max': 720, 'mocks': 3}, dream)
    check('connected: Mission counts', mission['counts'] == {'shared': 4, 'joined': 2, 'playing': 1}, mission)
    check('no JEE / IIT / JoSAA / BITSAT / Maths / shift words in what the website got', not WORDS.search(json.dumps([meta, pred, dream, mission])))
    # JRN-404: what NeetLive sends
    sent = json.dumps(si.seen)
    p_ok = all(re.fullmatch(r'student=p_[0-9a-f]{32}', x['query']) for x in si.seen if x['path'].endswith(('dream', 'mission')))
    pii = [w for w in (prof.get('id', 'x' * 30), prof.get('phone', 'x' * 30), 'TEST F84A', 'access_token', 'Cookie', 'cookie') if w and w in sent]
    check('every relay request is signed (stand-in\'s own HMAC) and names the student only by the p_ pseudonym; no id, phone, name, session or cookie',
          si.seen and si.bad_sig == 0 and p_ok and not pii, (si.bad_sig, pii))
    import httpx as _hx
    bad = _hx.Request('GET', 'https://witcircle.test/inbound/v1/neet-ug/dream?student=p_x', headers=WR.signed('GET', '/inbound/v1/neet-ug/dream', {'student': 'p_x'}))
    good_sig = si.check(bad)
    real_key = FC.key(); os.environ[FC.KEY_ENV] = 'TEST-wrong-key'
    wrong = _hx.Request('GET', 'https://witcircle.test/inbound/v1/neet-ug/dream?student=p_x', headers=WR.signed('GET', '/inbound/v1/neet-ug/dream', {'student': 'p_x'}))
    os.environ[FC.KEY_ENV] = real_key
    check('the stand-in\'s own signature check is not lenient: right key accepted, wrong key refused', good_sig and not si.check(wrong))
    si.mode = 'leaky'
    leaky = [unwrap(await call(kid, m, p, b)) for m, p, b in DOORS[1:4]]
    flat = json.dumps(leaky)
    check('a reply with a phone, another student\'s name and a JEE row: none of it reaches the website (the rest does)',
          '9876543210' not in flat and 'Riya' not in flat and 'nearby' not in flat and 'contact' not in flat and 'IIT' not in flat and 'JoSAA' not in flat and leaky[0]['rank']['expected'] == 4800
          and len(leaky[0]['colleges']) == 2 and leaky[1]['meter']['score'] == 612, [w for w in ('9876543210', 'Riya', 'IIT', 'JoSAA', 'nearby', 'contact') if w in flat] + [len(leaky[0].get('colleges', [])), leaky[1].get('meter')])

    si.mode = 'ok'
    codes = [(await anon.post('/api/witcircle/rank/predict', json={'score': 500})).status_code for _ in range(32)]
    check('the public predictor is limited per address (30 a minute, then a calm 429)', codes.count(429) >= 1 and codes[0] == 200, codes[-5:])
    WR._hits.clear()
    # JRN-401 / JRN-403 / Q-8 / Q-10: the fault matrix, 20 each
    me0 = (await kid.get('/api/auth/me')).status_code
    out = {}
    for mode in ('hang', '5xx', 'garbage', 'badsig'):
        si.mode, res, ms = mode, [], []
        for _ in range(20):
            reset_breaker()
            t0 = time.perf_counter()
            r = await kid.get('/api/witcircle/dream')
            ms.append((time.perf_counter() - t0) * 1000)
            res.append(r.status_code == 503 and r.json().get('retry') is True and r.json()['message'] == WR.CALM)
        out[mode] = (sum(res), round(max(ms)))
    me1 = (await kid.get('/api/auth/me')).status_code
    check('fault matrix (hang, 5xx, garbage, bad signature) × 20: every one a calm 503 "try again"', all(v[0] == 20 for v in out.values()), out)
    check('Q-10: with Witcircle hanging, the calm answer comes within 3.5 s every time (timeout 3 s)', out['hang'][1] <= 3500, out['hang'])
    check('Q-8: 0 sign-outs — the student\'s session still answers 200 after 80 failures', me0 == me1 == 200, (me0, me1))
    reset_breaker(); si.mode = '5xx'
    for _ in range(5):
        await kid.get('/api/witcircle/dream')
    n0 = len(si.seen); si.mode = 'ok'
    t0 = time.perf_counter()
    r = await kid.get('/api/witcircle/dream')
    fast = (time.perf_counter() - t0) * 1000
    check(f'breaker: after 5 failures in 60 s it opens and answers 503 at once ({fast:.1f} ms < 50 ms) without calling Witcircle', r.status_code == 503
          and fast < 50 and len(si.seen) == n0 and WR.breaker()['state'] == 'open', (r.status_code, fast))
    c = unwrap(await own.get('/api/admin/witcircle-feed'))['relays']
    check('owner card: relay errors (24 h) counted, breaker shown open', c['relay_errors_24h'] >= 85 and c['breaker']['state'] == 'open', (c['relay_errors_24h'], c['breaker']))
    WR._state['open_until'] = time.time() - 1   # 30 s later
    r = await kid.get('/api/witcircle/dream')
    check('after 30 s it tries Witcircle again and works', r.status_code == 200 and unwrap(r)['meter']['max'] == 720 and len(si.seen) == n0 + 1, r.text[:120])
    logs = json.dumps(await H.TDB.tejas_relay_log.find({}, {'_id': 0}).to_list(None), default=str)
    check('relay log has door + reason only: no key, signature, pseudonym or phone', TEST_KEY not in logs and not re.search(r'p_[0-9a-f]{32}', logs) and not re.search(r'[0-9a-f]{64}', logs))

    # JRN-406: Rapid Fire On, then Off
    r = await own.put('/api/admin/witcircle-relays', json={'rapid_fire': True})
    rf = await kid.get('/api/witcircle/rapid-fire')
    st = unwrap(await kid.get('/api/witcircle/status'))
    check('Rapid Fire On: the entry shows and opens through the relay (an https play link)', st['rapid_fire'] is True and rf.status_code == 200
          and unwrap(rf)['play_url'].startswith('https://'), rf.text[:150])
    await own.put('/api/admin/witcircle-relays', json={'rapid_fire': False})
    st = unwrap(await kid.get('/api/witcircle/status'))
    check('Rapid Fire Off again: hidden', st['rapid_fire'] is False and (await kid.get('/api/witcircle/rapid-fire')).json()['off'] is True)

    # Q-11: student answer saves while relays fail nonstop (the server's own relay work), interleaved, ≥ 200 samples each
    qs = [{'id': str(uuid.uuid5(uuid.NAMESPACE_URL, f'p84-{i}')), 'number': i, 'type': 'mcq', 'subject': ['Physics', 'Chemistry', 'Botany', 'Zoology'][(i - 1) // 45],
           'options': {k: k for k in 'ABCD'}, 'answer': 'A', 'text': f'Q{i}'} for i in range(1, 181)]
    await H.TDB.tejas_sets.insert_one({'id': 'P84', 'status': 'published', 'audience': 'all', 'title': 'NEET Relay Mock', 'version': 1, 'revision': 1, 'exam': 'NEET UG',
                                      'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'questions': qs, 'source': 'TEST', 'attribution': 'TEST', 'rights_confirmed': True,
                                      'rules': {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0, 'navigation': 'free', 'numeric_policy': 'integer_exact', 'solution_release': 'after_submit'}})
    ids = []
    for i in range(3):
        x = unwrap(await kid.post('/api/sets/P84/start', json={'start_key': f'k84-{i}-' + uuid.uuid4().hex[:8], 'device_checked': True}))
        ids.append(x['id'])
    jobs = [(a, q['id']) for a in ids for q in qs][:480]
    quiet, busy, run = [], [], {'on': False}
    si.mode = '5xx'

    async def failing():
        while run['on']:
            await WR.rank_meta()
            await asyncio.sleep(0.02)
    for blk in range(0, len(jobs), 20):
        on = (blk // 20) % 2 == 1
        task = None
        if on:
            run['on'] = True; task = asyncio.create_task(failing())
        for a, q in jobs[blk:blk + 20]:
            t0 = time.perf_counter()
            await kid.put(f'/api/attempts/{a}/answers/{q}', json={'value': 'A', 'revision': 1, 'request_id': str(uuid.uuid4())})
            (busy if on else quiet).append((time.perf_counter() - t0) * 1000)
        if task:
            run['on'] = False; await task
    p95 = lambda v: sorted(v)[int(len(v) * 0.95) - 1]  # noqa: E731
    print('SAVE p95 quiet / busy', round(p95(quiet), 1), round(p95(busy), 1), len(quiet), len(busy))
    check('Q-11: student saves while relays fail nonstop: p95 within +5 % of quiet (240 samples each)', len(quiet) >= 200 and p95(busy) <= p95(quiet) * 1.05,
          (round(p95(quiet), 1), round(p95(busy), 1)))
    check('no real model call (spend 0)', not H.AI_CALLS.get('ask') and not H.AI_CALLS.get('solve'), dict(H.AI_CALLS))


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        os.environ.pop(FC.KEY_ENV, None); os.environ.pop(WR.URL_ENV, None)
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
