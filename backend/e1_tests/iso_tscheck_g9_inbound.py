"""TEST-ONLY independent stand-in for Witcircle inbound (tester, Phase 84). In-process; no preview env/DB writes
(switch + relay log patched in memory). HMAC verifier written from WITCIRCLE_INBOUND_V1.md text.
Run: cd /app/backend && python e1_tests/iso_tscheck_g9_inbound.py"""
import asyncio, hashlib, hmac, json, os, re, sys, time, uuid
from urllib.parse import urlencode
import httpx
sys.path.insert(0, '/app/backend')
KEY = 'TEST-tscheck-g9in-' + uuid.uuid4().hex
os.environ['WITCIRCLE_SERVER_URL'] = 'https://tscheck-standin.invalid/api'
os.environ['WITCIRCLE_FEED_KEY'] = KEY
from tejas import witcircle_relay as W  # noqa
R = []
def ok(n, c, i=''):
    R.append(c); print(('PASS ' if c else 'FAIL ') + n, '' if c else str(i)[:300])
class Log:
    async def create_index(self, *a, **k): pass
    async def insert_one(self, d): pass
W.RLOG = Log(); W._ready['i'] = True
async def on(name): return True
W.switch = on
seen = []
def verify(req):
    h = req.headers; ts, n = h.get('X-Feed-Timestamp'), h.get('X-Feed-Nonce')
    q = urlencode(sorted((k, v) for k, v in req.url.params.multi_items()))
    text = f'{ts}\n{n}\n{req.method}\n{req.url.path}\n{q}'
    if req.method == 'POST':
        bh = hashlib.sha256(req.content).hexdigest()
        if h.get('X-Feed-Body-SHA256') != bh: return False
        text += '\n' + bh
    good = hmac.new(KEY.encode(), text.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(good, h.get('X-Feed-Signature', '')) and abs(time.time() - int(ts)) < 300
MODE = {'m': 'ok'}
LEAKY = {'exam': 'neet-ug', 'rank': {'low': 9000, 'expected': 10000, 'high': 11000, 'phone': '9876543210'},
         'student_name': 'Other Kid Sharma', 'leaderboard': [{'name': 'Other Kid Sharma'}],
         'colleges': [{'name': 'AIIMS Delhi', 'state': 'Delhi', 'quota': 'AIQ', 'course': 'MBBS', 'closing_rank': 50, 'chance': 'low'},
                      {'name': 'IIT Bombay', 'state': 'MH', 'quota': 'JoSAA', 'course': 'BTech', 'closing_rank': 60, 'chance': 'high', 'exam': 'JEE'},
                      {'name': 'Call 9876543210', 'state': 'X', 'quota': 'AIQ', 'course': 'MBBS', 'closing_rank': 9, 'chance': 'x'}]}
async def handler(req):
    seen.append(req)
    if not verify(req): return httpx.Response(401)
    m = MODE['m']
    if m == 'hang': await asyncio.sleep(10)
    if m == '500': return httpx.Response(500)
    if m == 'garbage': return httpx.Response(200, content=b'<html>nope')
    if req.url.path.endswith('rank/predict'): return httpx.Response(200, json=LEAKY)
    if req.url.path.endswith('dream'):
        return httpx.Response(200, json={'exam': 'neet-ug', 'meter': {'score': 612, 'max': 720, 'mocks': 3}, 'phone': '9123456789'})
    return httpx.Response(404)
W._http['transport'] = httpx.MockTransport(handler)
async def call(coro):
    t = time.perf_counter(); r = await coro; return r.status_code, json.loads(r.body), time.perf_counter() - t
async def main():
    st, b, _ = await call(W.relay('rank/predict', 'rank', 'POST', body={'score': 612, 'category': 'General', 'state': 'Delhi'}))
    s = json.dumps(b)
    ok('leaky predict 200 signed', st == 200 and seen[-1].url.path == '/api/inbound/v1/neet-ug/rank/predict', (st, b))
    ok('no phone / other name / JEE row', not re.search(r'9876543210|Other Kid|IIT|JoSAA|JEE|leaderboard|student_name', s), s)
    ok('AIIMS row kept, rank kept', 'AIIMS Delhi' in s and b['rank']['expected'] == 10000, s)
    st, b, _ = await call(W.relay('dream', 'rank', query={'student': 'p_' + 'a' * 32}))
    rq = seen[-1]
    ok('dream 0-720, phone dropped', st == 200 and b['meter']['max'] == 720 and '9123456789' not in json.dumps(b), b)
    ok('request carries only pseudonym, no cookie', dict(rq.url.params) == {'student': 'p_' + 'a' * 32} and 'cookie' not in rq.headers
       and 'authorization' not in rq.headers, (dict(rq.url.params), dict(rq.headers)))
    for m in ('hang', '500', 'garbage'):
        W._state['fails'].clear(); W._state['open_until'] = 0
        MODE['m'] = m
        st, b, dt = await call(W.relay('dream', 'rank', query={'student': 'p_' + 'b' * 32}))
        ok(f'{m} -> calm 503 <=3.5s ({dt:.2f}s)', st == 503 and b.get('message') == W.CALM and b.get('retry') is True and dt <= 3.5, (st, b, dt))
    W._state['fails'].clear(); W._state['open_until'] = 0; MODE['m'] = '500'
    for _ in range(5): await W.relay('dream', 'rank', query={'student': 'p_' + 'c' * 32})
    n = len(seen); st, b, dt = await call(W.relay('dream', 'rank', query={'student': 'p_' + 'c' * 32}))
    ok(f'breaker open answers fast without call ({dt*1000:.1f}ms)', st == 503 and dt < 0.05 and len(seen) == n, (st, dt))
    W._state['fails'].clear(); W._state['open_until'] = 0; MODE['m'] = 'ok'
    os.environ['WITCIRCLE_FEED_KEY'] = 'TEST-wrong-key'
    st, b, _ = await call(W.relay('dream', 'rank', query={'student': 'p_' + 'd' * 32}))
    ok('bad signature (stand-in 401) -> calm 503 not 401', st == 503 and b.get('retry') is True, (st, b))
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')
asyncio.run(main())
