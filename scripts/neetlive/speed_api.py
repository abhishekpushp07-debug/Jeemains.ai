"""TEST-ONLY (NeetLive Phase 4): API speed baseline on the bridge (preview pod, dev build). 50 trials each:
health, catalogue (/api/exam-navigation/<home exam>/catalogue, the site's home exam from backend/assets/exams/site.json; Phase 30: NeetLive neet-ug, a real 200), start, answer save, submit, result. Writes /root/p2/speed_api.json."""
import asyncio, json, os, statistics, time, uuid
import httpx
from pymongo import MongoClient

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
assert os.environ['BRIDGE_DB'].startswith('tejas_isolated_')
DB = MongoClient('mongodb://localhost:27017')[os.environ['BRIDGE_DB']]
SET = DB.tejas_sets.find_one({'title': os.environ['SPEED_SET']} if os.environ.get('SPEED_SET') else {}, {'id': 1, 'questions': 1})   # Phase 23: SPEED_SET picks the 180-question NEET paper
N = 50
HOME = json.load(open('/app/backend/assets/exams/site.json')).get('home', 'jee-main')
T = {k: [] for k in ('health', 'catalogue', 'start', 'save', 'submit', 'result')}
codes = {k: {} for k in T}


async def timed(name, coro):
    t = time.perf_counter(); r = await coro; T[name].append((time.perf_counter() - t) * 1000)
    codes[name][r.status_code] = codes[name].get(r.status_code, 0) + 1
    return r


async def main():
    async with httpx.AsyncClient(base_url=API, headers={'Origin': BASE}, timeout=60) as c:
        r = await c.post('/api/auth/phone', json={'phone': B['phones'][1 if len(B['phones']) > 1 else 0], 'pin': B['pin']})
        print('signin', r.status_code)
        c.headers['cookie'] = '; '.join(f"{h.split('=', 1)[0]}={h.split('=', 1)[1].split(';', 1)[0]}" for h in r.headers.get_list('set-cookie'))
        for _ in range(N):
            await timed('health', c.get('/api/health'))
            await timed('catalogue', c.get(f"/api/exam-navigation/{os.environ.get('SPEED_EXAM') or HOME}/catalogue"))
        for i in range(N):
            if i and i % 10 == 0:   # Phase 93: a fresh TEST student every 10 starts (the per-student start limit is 10 a minute); both sides alike
                r = await c.post('/api/auth/phone/signup', json={'phone': '94' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
                if r.status_code == 200:
                    c.headers['cookie'] = '; '.join(f"{h.split('=', 1)[0]}={h.split('=', 1)[1].split(';', 1)[0]}" for h in r.headers.get_list('set-cookie'))
            r = await timed('start', c.post(f"/api/sets/{SET['id']}/start", json={'start_key': str(uuid.uuid4())}))
            a = (r.json().get('data') or {}) if r.status_code < 300 else {}
            aid = a.get('id'); qs = a.get('questions') or []
            if not aid:
                continue
            q = qs[0]
            await timed('save', c.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': 'A', 'revision': 1, 'request_id': str(uuid.uuid4())}))
            await timed('submit', c.post(f'/api/attempts/{aid}/submit'))
            for _ in range(20):
                r = await timed('result', c.get(f'/api/attempts/{aid}/results'))
                if (r.json().get('data') or {}).get('summary') is not None or r.status_code >= 400:
                    break
                T['result'].pop(); await asyncio.sleep(0.25)
    out = {}
    for k, v in T.items():
        v = sorted(v)
        out[k] = {'n': len(v), 'p50_ms': round(statistics.median(v), 1) if v else None,
                  'p95_ms': round(v[max(0, int(len(v) * 0.95) - 1)], 1) if v else None, 'max_ms': round(v[-1], 1) if v else None, 'codes': codes[k],
                  'mean_ms': round(statistics.mean(v), 2) if v else None, 'samples': [round(x, 2) for x in v]}
    out['questions_in_paper'] = len(SET.get('questions') or [])
    json.dump(out, open(os.environ.get('SPEED_OUT', '/root/p2/speed_api.json'), 'w'), indent=1); print(json.dumps(out))


asyncio.run(main())
