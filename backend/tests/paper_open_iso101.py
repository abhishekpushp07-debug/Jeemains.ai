"""TEST-ONLY Phase 101 named item 2 (Q-65): DB reads per paper open at 200 and 1,000 students, explained by collection.
4 real workers (capacity_iso91 --worker, as Phase 93 measured), one disposable NEET DB, the pack path (X-NL-Pack). For each N:
  A  "as measured in Phase 93": profiler on from the moment the starts return, the N paper opens at 50 in flight, 0.4 s settle
  B  quiet: wait until the DB has been idle 2 s, then the same N opens
Every profiled read is grouped by collection + shape, so a read that does not come from the open shows itself: the extra ones are the
session check's per-worker cache refresh (tejas_sessions + tejas_phone_profiles, auth.STUDENT_SESSION_SECONDS), reported apart.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/paper_open_iso101.py"""
import asyncio, json, os, secrets, subprocess, sys, time, uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_po101' + secrets.token_hex(3))
sys.path.insert(0, str(HERE))
import httpx  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS  # noqa: E402
from live_day_iso98 import day_paper, ist_day  # noqa: E402
from tejas import structure  # noqa: E402

PORTS = [9180 + i for i in range(4)]
OUT = {}


def is_read(d):
    op, c = d.get('op'), d.get('command') or {}
    return op in ('query', 'getmore') or (op == 'command' and any(k in c for k in ('aggregate', 'count', 'distinct', 'find')))


async def reads(since, until):
    by = Counter()
    async for d in H.TDB['system.profile'].find({'ns': {'$regex': f'^{H.TEST_DB}\\.(?!system)'}, 'ts': {'$gte': since, '$lt': until}}):
        if is_read(d):
            c = d.get('command') or {}
            f = c.get('filter') or c.get('query') or next((s['$match'] for s in c.get('pipeline') or [] if '$match' in s), {})
            by[f"{d['ns'].split('.', 1)[1]} {sorted(f)[:3]}"] += 1
    return by


async def idle(sec=2.0, limit=60):
    end = time.time() + limit
    while time.time() < end:
        t = datetime.now(timezone.utc)
        await asyncio.sleep(sec)
        if not await H.TDB['system.profile'].count_documents({'ts': {'$gte': t}, 'ns': {'$regex': f'^{H.TEST_DB}\\.(?!system)'}}):
            return True
    return False


async def run_n(c, sid, n):
    sem = asyncio.Semaphore(50)

    async def go(method, path, **kw):
        async with sem:
            return await c.request(method, f'http://127.0.0.1:{PORTS[hash(path) % 4]}{path}', **kw)
    jars = []
    for r in await asyncio.gather(*[go('POST', '/api/auth/phone/signup', json={'phone': '94' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'}) for _ in range(n)]):
        jars.append({'Cookie': '; '.join(f'{k}={v}' for k, v in r.cookies.items())})
    await asyncio.gather(*[go('POST', f'/api/sets/{sid}/preflight', json={}, headers=j) for j in jars])
    rs = await asyncio.gather(*[go('POST', f'/api/sets/{sid}/start', headers={**j, 'X-NL-Pack': '1'}, json={'start_key': 'po-' + uuid.uuid4().hex[:10], 'device_checked': True}) for j in jars])
    aids = [(r.json().get('data') or r.json())['id'] for r in rs]
    res = {}
    for mode in ('A', 'B'):
        if mode == 'B':
            res['quiet'] = await idle()
        t0 = datetime.now(timezone.utc)
        out = await asyncio.gather(*[go('GET', f'/api/attempts/{a}', headers={**j, 'X-NL-Pack': '1'}) for a, j in zip(aids, jars)])
        await asyncio.sleep(0.4)
        by = await reads(t0, datetime.now(timezone.utc))
        sess = sum(v for k, v in by.items() if k.startswith(('tejas_sessions', 'tejas_phone_profiles')))
        res[mode] = {'ok': sum(r.status_code == 200 for r in out), 'reads_per_open': round(sum(by.values()) / n, 2),
                     'open_only': round((sum(by.values()) - sess) / n, 2), 'session_refresh': round(sess / n, 2), 'by': dict(by.most_common(8))}
        print(n, mode, json.dumps(res[mode])[:600], flush=True)
    return res


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    t = time.time()
    procs = [subprocess.Popen([sys.executable, '-u', str(HERE / 'capacity_iso91.py'), '--worker', str(p)], env=dict(os.environ), cwd=str(HERE.parent),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for p in PORTS]
    try:
        for p in PORTS:
            for _ in range(200):
                try:
                    if httpx.get(f'http://127.0.0.1:{p}/api/health', timeout=2).status_code == 200:
                        break
                except Exception:  # noqa: BLE001
                    time.sleep(0.25)
        await H.TDB.command({'profile': 0}); await H.TDB.drop_collection('system.profile')
        await H.TDB.create_collection('system.profile', capped=True, size=256 * 1024 * 1024)
        await H.TDB.command({'profile': 2, 'slowms': 0})
        async with httpx.AsyncClient(timeout=60, limits=httpx.Limits(max_connections=100)) as c:
            for n in (200, 1000):
                sid = await day_paper(ist_day(t + 86400 * (n // 200)), {'opens_at': t - 3600, 'last_start_at': t + 7200, 'closes_at': t + 9000, 'archive_at': t + 9900}, f'PO{n}')
                OUT[n] = await run_n(c, sid, n)
        await H.TDB.command({'profile': 0})
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            p.wait(10)
    # (a) Q-65 Plan on the open itself; (b) the total incl. the sign-in / session layer vs the Must 3.01 and the Phase 101 before 2.06
    for n, r in OUT.items():
        check(f'Q-65 (a) ({n} students): paper-open reads excluding the sign-in / session layer ≤ 1.1 (quiet DB)', r['B']['ok'] == n and r['B']['open_only'] <= 1.1, r['B'])
        check(f'Q-65 (b) ({n} students): total reads per open incl. sessions ≤ 3.01 (Must) and ≤ 2.06 (before); as-measured-in-P93 ≤ 3.01',
              r['B']['reads_per_open'] <= min(3.01, 2.06) and r['A']['reads_per_open'] <= 3.01, (r['A']['reads_per_open'], r['B']['reads_per_open']))
        print(f"MEASURED {n}: open_only {r['B']['open_only']} · total quiet {r['B']['reads_per_open']} (session {r['B']['session_refresh']}) · total as-P93 {r['A']['reads_per_open']}", flush=True)
    Path('/root/p2/p101_paper_open.json').write_text(json.dumps(OUT, indent=1))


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
