"""TEST-ONLY Phase 101 named item 4 (JRN-522): the calm 503 capacity_busy on a public read under a burst. One real worker (capacity_iso91
--worker), one disposable NEET DB. 3 rounds of 300 public reads at once (series schedule, guides, PYQ index, mixed) while 100 TEST students
save answers. Counts 503 capacity_busy per path and reports the read lane's own counters (admission snapshot via the owner's runtime card).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/capacity_busy_iso101.py"""
import asyncio, json, os, secrets, subprocess, sys, time, uuid
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_cb101' + secrets.token_hex(3))
sys.path.insert(0, str(HERE))
import httpx  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS  # noqa: E402
from live_day_iso98 import day_paper, qs, item, ist_day  # noqa: E402
from tejas import structure  # noqa: E402

PORT = 9190
OUT = {}
PATHS = ['/api/series/all-india-jee', '/api/guides', '/api/public/pyq']


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    t = time.time()
    sid = await day_paper(ist_day(t), {'opens_at': t - 3600, 'last_start_at': t + 7200, 'closes_at': t + 9000, 'archive_at': t + 9900}, 'CB')
    pr = subprocess.Popen([sys.executable, '-u', str(HERE / 'capacity_iso91.py'), '--worker', str(PORT)], env=dict(os.environ), cwd=str(HERE.parent),
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{PORT}'
    try:
        for _ in range(200):
            try:
                if httpx.get(base + '/api/health', timeout=2).status_code == 200:
                    break
            except Exception:  # noqa: BLE001
                time.sleep(0.25)
        async with httpx.AsyncClient(base_url=base, timeout=60, limits=httpx.Limits(max_connections=600)) as c:
            jars, aids = [], []
            for _ in range(100):
                r = await c.post('/api/auth/phone/signup', json={'phone': '91' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
                j = {'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())}
                await c.post(f'/api/sets/{sid}/preflight', json={}, headers=j)
                r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'cb-' + uuid.uuid4().hex[:8], 'device_checked': True}, headers=j)
                jars.append(j); aids.append((r.json().get('data') or r.json())['id'])
            codes, lat = Counter(), []
            for rnd in range(3):
                async def read(p):
                    t0 = time.perf_counter(); r = await c.get(p); lat.append((time.perf_counter() - t0) * 1000)
                    codes[f'{p} {r.status_code}'] += 1
                saves = [c.post(f'/api/attempts/{a}/answers/batch', json={'batch_id': str(uuid.uuid4()), 'answers': [item(q['id'], q['answer']) for q in qs('CB')[rnd * 10:rnd * 10 + 10]]},
                                headers={**j, 'X-NL-Batch': '1'}) for a, j in zip(aids, jars)]
                await asyncio.gather(*[read(PATHS[i % 3]) for i in range(300)], *saves)
            OUT['codes'] = dict(sorted(codes.items()))
            OUT['busy_503'] = sum(v for k, v in codes.items() if k.endswith(' 503'))
            OUT['p95_ms'] = round(sorted(lat)[int(len(lat) * .95)], 1)
            print('CB101', json.dumps(OUT), flush=True)
    finally:
        pr.terminate(); pr.wait(10)
    check(f"JRN-522: 900 public reads in 3 bursts of 300 on one worker while 100 students save: 503 capacity_busy = {OUT.get('busy_503')}",
          OUT.get('busy_503') == 0, OUT)
    Path('/root/p2/p101_capacity_busy.json').write_text(json.dumps(OUT, indent=1))


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
