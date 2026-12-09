"""TEST-ONLY Phase 9 live preview checks (JRN-92 Q-25 ack timing, JRN-93 401, JRN-96 key files, JRN-97 IndexNow skipped). Prints statuses only, never secrets."""
import os, time, secrets, asyncio, subprocess
import requests
from motor.motor_asyncio import AsyncIOMotorClient


def env(path, name):
    for line in open(path).read().splitlines():
        if line.startswith(name + '='):
            return line.split('=', 1)[1].strip().strip('"')
    return ''


BASE = env('/app/frontend/.env', 'REACT_APP_BACKEND_URL').rstrip('/')
SEC = env('/app/backend/.env', 'WEBHOOK_CRON_SECRET')
KEY = env('/app/backend/.env', 'INDEXNOW_KEY')
MONGO, DBN = env('/app/backend/.env', 'MONGO_URL'), env('/app/backend/.env', 'DB_NAME')
db = AsyncIOMotorClient(MONGO)[DBN]
P, F = 0, 0


def check(name, ok, info=''):
    global P, F
    P, F = P + ok, F + (not ok)
    print(('PASS ' if ok else 'FAIL ') + name, info)


def post(path, auth, rid):
    h = {'Authorization': auth} if auth else {}
    t = time.perf_counter()
    r = requests.post(BASE + path, json={'event': 'schedule.triggered', 'run_id': rid}, headers=h, timeout=30)
    return r, int((time.perf_counter() - t) * 1000)


async def main():
    # JRN-92
    rids, times, codes = [], [], []
    for i in range(10):
        rid = f'TEST-t1-p9-{secrets.token_hex(4)}'
        r, ms = post('/api/cron/maintenance', 'Bearer ' + SEC, rid)
        rids.append(rid); times.append(ms); codes.append(r.status_code)
        time.sleep(0.3)
    print('JRN92 codes', codes, 'ms', times)
    check('JRN-92 all 2xx <=1000ms', all(200 <= c < 300 for c in codes) and max(times) <= 1000, f'max={max(times)} median={sorted(times)[5]}')
    for _ in range(60):
        rows = await db.tejas_cron_receipts.find({'_id': {'$in': rids}}, {'result': 1}).to_list(20)
        if len(rows) == 10 and all(r.get('result') for r in rows):
            break
        await asyncio.sleep(2)
    res = {r['_id']: r.get('result') for r in rows}
    from collections import Counter
    print('JRN92 results', Counter(res.values()), 'rows', len(rows))
    check('JRN-92 receipts ran/skipped', len(rows) == 10 and all(v in ('ran', 'skipped') for v in res.values()))
    # JRN-93
    out = []
    before = await db.tejas_cron_receipts.count_documents({})
    bad_rids = []
    for p in ('/api/cron/maintenance', '/api/cron/indexnow'):
        for a in (None, 'Bearer ' + secrets.token_urlsafe(40), 'Bearer'):
            rid = f'TEST-t1-bad-{secrets.token_hex(4)}'; bad_rids.append(rid)
            out.append(post(p, a, rid)[0].status_code)
    n = await db.tejas_cron_receipts.count_documents({'$or': [{'_id': {'$in': bad_rids}}, {'_id': {'$in': ['indexnow:' + x for x in bad_rids]}}]})
    check('JRN-93 401 x6 no receipt', out == [401] * 6 and n == 0, f'{out} rows={n}')
    # JRN-96
    r1 = requests.get(BASE + '/a32d1aaef965f4a45233cd0c11928cf1.txt', timeout=20)
    r2 = requests.get(BASE + f'/{KEY}.txt', timeout=20)
    check('JRN-96 old key 404', r1.status_code == 404, f'{r1.status_code} body_has_oldkey={"a32d1aaef965" in r1.text}')
    check('JRN-96 new key 200 exact', r2.status_code == 200 and r2.text.strip() == KEY, f'{r2.status_code} len={len(r2.text)} exact={r2.text == KEY} ctype={r2.headers.get("content-type")}')
    check('JRN-96 archive', os.path.exists('/app/docs/jeelive_archive/a32d1aaef965f4a45233cd0c11928cf1.txt'))
    # JRN-97
    rid = f'TEST-t1-ix-{secrets.token_hex(4)}'
    r, ms = post('/api/cron/indexnow', 'Bearer ' + SEC, rid)
    row = None
    for _ in range(20):
        row = await db.tejas_cron_receipts.find_one({'_id': 'indexnow:' + rid})
        if row and row.get('result'):
            break
        await asyncio.sleep(1)
    time.sleep(1)
    log = subprocess.run('tail -n 400 /var/log/supervisor/backend.err.log /var/log/supervisor/backend.out.log 2>/dev/null | grep -c "IndexNow skipped"', shell=True, capture_output=True, text=True).stdout.strip()
    check('JRN-97 indexnow 200 skipped', r.status_code == 200 and row and row.get('result') == 'skipped', f'{r.status_code} {ms}ms result={row and row.get("result")} log_lines={log}')
    # secret never in receipts
    allrows = await db.tejas_cron_receipts.find({'_id': {'$regex': 'TEST-t1'}}).to_list(100)
    check('no secret in receipts', SEC not in str(allrows))
    print(f'TOTAL {P} passed {F} failed')


asyncio.run(main())
