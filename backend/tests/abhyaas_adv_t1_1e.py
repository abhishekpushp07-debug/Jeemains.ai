"""TEST-ONLY T1 adversarial checks for Phase 1 (1C.2 Yaad limit, 1C.4 Abhyaas): a start that fails after taking the one-run lock,
stop-then-start, bad ids/bodies, the Yaad calls-a-day limit validation. Isolated test DB (kept), stand-in AI (bank327's), no real AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/abhyaas_adv_t1_1e.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, mkstaff  # noqa: E402
from tejas import abhyaas as AB  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

DB = H.TDB
ADM = '/api/admin/matched'


async def wait_status(rid, status, n=200):
    for _ in range(n):
        r = await DB.tejas_abhyaas_runs.find_one({'_id': rid}, {'status': 1})
        if r and r['status'] == status and not AB._state['running']:
            return True
        await asyncio.sleep(0.05)
    return False


async def main():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    own, _ = await mkstaff('owner', 'abhadv1e')
    await B.fixtures()
    await DB.tejas_sets.insert_one({'id': 'TEST_abq', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'pyq', 'title': 'JEE Main PYQ 05 Apr 2026 Shift 2',
                                    'published_at': B.BEFORE, 'questions': [B.q('z1', 1, B.PROJ, ['2 s', '4 s', '6 s', '8 s'], 'B')]})
    await own.post(ADM + '/yaad/sync')

    # Yaad calls-a-day validation (1C.2)
    for bad in (0, 5001, -1):
        r = await own.put(ADM + '/yaad/limits', json={'low': 38, 'high': 51, 'calls_a_day': bad})
        check(f'Yaad calls_a_day={bad}: 422', r.status_code == 422, r.status_code)
    r = await own.put(ADM + '/yaad/limits', json={'low': 38, 'high': 51, 'calls_a_day': 900})
    check('Yaad calls_a_day=900 saved and shown back', r.status_code == 200 and B.J(r).get('calls_a_day') == 900, r.text[:200])
    r = await own.put(ADM + '/yaad/limits', json={'low': 38, 'high': 51})
    check('limits without calls_a_day keep the saved 900', r.status_code == 200 and B.J(r).get('calls_a_day') == 900, r.text[:200])
    yv = B.J(await own.get(ADM + '/yaad'))
    check('Yaad page shows the cost block with a_day=900', (yv.get('cost') or {}).get('a_day') == 900, yv.get('cost'))

    # bad ids / bodies
    check('run id of wrong shape: 422', (await own.get(ADM + '/abhyaas/run/notanid')).status_code == 422)
    check('unknown run id: 404', (await own.get(ADM + '/abhyaas/run/A0123456789abcdef')).status_code == 404)
    r = await own.post(ADM + '/abhyaas/run/A0123456789abcdef/stop')
    check('stop an unknown run: 200 stopped False', r.status_code == 200 and B.J(r)['stopped'] is False, r.text[:200])
    check('hide an unknown run: 404', (await own.put(ADM + '/abhyaas/run/A0123456789abcdef/hidden', json={'hidden': True})).status_code == 404)
    check('hide with a bad body: 422', (await own.put(ADM + '/abhyaas/run/A0123456789abcdef/hidden', json={'hidden': 'x', 'extra': 1})).status_code == 422)
    check('publish an Abhyaas-like id: 404 (never 500)', (await own.post(ADM + '/bank/A0123456789abcdef/publish', json={})).status_code == 404)

    # a start that fails after taking the one-run lock (the shift unpublished at that moment) must not leave the lock held
    keep, calls = AB._paper, {'n': 0}

    async def flaky(set_id):
        calls['n'] += 1
        if calls['n'] == 2:   # plan() is the first call, the second is inside start() after the lock was taken
            raise LookupError('TEST: shift unpublished meanwhile')
        return await keep(set_id)
    AB._paper = flaky
    try:
        r = await own.post(ADM + '/abhyaas/TEST_abq/start')
    finally:
        AB._paper = keep
    check('start failing after the lock: an error (404), no run saved', r.status_code == 404 and not await DB.tejas_abhyaas_runs.count_documents({}), r.status_code)
    active = ((await DB.tejas_yaad_settings.find_one({'_id': 'abhyaas'})) or {}).get('active')
    check('... the one-run lock is released (not stuck on a run that does not exist)', active is None, active)
    r = B.J(await own.post(ADM + '/abhyaas/TEST_abq/start'))
    check('... and the next press starts a real run', r.get('started') is True and await DB.tejas_abhyaas_runs.find_one({'_id': r.get('run')}) is not None, r)
    if r.get('run') and not r.get('started'):   # leave a clean state for the next checks
        await DB.tejas_yaad_settings.update_one({'_id': 'abhyaas'}, {'$set': {'active': None}})
    elif r.get('run'):
        await wait_status(r['run'], 'done')

    # stop then start at once: the new run should carry on without waiting for the 15-minute upkeep
    await DB.tejas_yaad_settings.update_one({'_id': 'abhyaas'}, {'$set': {'active': None}})
    slow = B.stand_in

    def slower(*a, **k):
        time.sleep(0.4)
        return slow(*a, **k)
    YR.CALLS.update(opus=slower, second=slower)
    r1 = B.J(await own.post(ADM + '/abhyaas/TEST_abq/start'))
    await asyncio.sleep(0.2)
    s1 = B.J(await own.post(ADM + f"/abhyaas/run/{r1['run']}/stop"))
    r2 = B.J(await own.post(ADM + '/abhyaas/TEST_abq/start'))
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in)
    check('stop then start: the second press starts a new run', s1.get('stopped') and r2.get('started') and r2['run'] != r1['run'], (s1, r2))
    ok = await wait_status(r2['run'], 'done', 120)
    st = (await DB.tejas_abhyaas_runs.find_one({'_id': r2['run']}, {'status': 1, 'note': 1})) or {}
    check('... and it finishes within 6 s on its own (no 15-minute wait)', ok, st)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} abhyaas_adv_t1_1e {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
