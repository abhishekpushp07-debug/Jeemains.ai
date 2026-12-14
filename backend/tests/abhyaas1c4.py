"""TEST-ONLY pockets 1C.4 + 1C.4c (4 Dec): Matched > Abhyaas. The owner picks a published JEE Main shift; it is matched against Yaad as if
held today, every Yaad card holding one of its own questions left out; the AI calls are shown before it starts; one run at a time; saved
apart (no Publish, never in the students' Matched list); hidden and brought back, never deleted; a run stopped by the limit carries on by
the 15-minute upkeep; "Roko" ends it. Isolated test DB (kept), stand-in AI (bank327's), no real AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/abhyaas1c4.py
"""
import asyncio
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import abhyaas as AB  # noqa: E402
from tejas import jobs  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

DB = H.TDB
ADM = '/api/admin/matched'
TODAY = datetime.now(UTC).date().isoformat()
X2 = 'A convex lens of focal length 15 cm forms a real image at 45 cm. Find the object distance'
X3 = 'A block slides down a rough incline of angle 37 degrees. Find its acceleration'


async def done(rid, status='done'):
    for _ in range(400):
        r = await DB.tejas_abhyaas_runs.find_one({'_id': rid}, {'status': 1})
        if r and r['status'] == status and not AB._state['running']:
            return True
        await asyncio.sleep(0.05)
    return False


async def idle():
    for _ in range(400):
        if not AB._state['running']:
            return
        await asyncio.sleep(0.05)


async def main():
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    own, _ = await mkstaff('owner', 'abhyaas1c4')
    stu = client()
    await B.fixtures()
    await DB.tejas_sets.insert_many([
        {'id': 'TEST_abh', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'pyq', 'title': 'JEE Main PYQ \u00b7 04 Apr 2026 \u00b7 Shift 1', 'published_at': B.BEFORE,
         'questions': [B.q('x1', 1, B.PROJ, ['2 s', '4 s', '6 s', '8 s'], 'B'), B.q('x2', 2, X2, ['15 cm', '30 cm', '45 cm', '60 cm'], 'B'),
                       B.q('x3', 3, X3, ['1', '2', '3', '4'], 'B')]},
        {'id': 'TEST_pyqT', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'pyq', 'title': 'TEST shift copy', 'published_at': B.BEFORE,
         'questions': [B.q('t1', 1, X3, ['1', '2', '3', '4'], 'B')]}])

    check('signed out: Abhyaas cannot be opened or started', (await stu.get(ADM + '/abhyaas')).status_code in (401, 403)
          and (await stu.post(ADM + '/abhyaas/TEST_abh/start')).status_code in (401, 403))
    r = await own.post(ADM + '/abhyaas/TEST_abh/start')
    check('Yaad not brought in yet: it says to press "Taaza karo" first, nothing starts', r.status_code == 409 and 'Taaza karo' in r.text
          and not await DB.tejas_abhyaas_runs.count_documents({}), r.text[:200])
    await own.post(ADM + '/yaad/sync')
    mine = {c['_id'] async for c in DB.tejas_yaad_cards.find({'locations.set_id': 'TEST_abh'}, {'_id': 1})}
    c1 = await DB.tejas_yaad_cards.find_one({'locations.set_id': {'$all': ['TEST_abh', 'TEST_ch1']}})
    check('setup: the shift\'s first question is the same as a chapter test\'s (one card, both places)', len(mine) == 3 and c1 is not None, len(mine))

    v = B.J(await own.get(ADM + '/abhyaas'))
    ids = [s['set_id'] for s in v['shifts']]
    check('the published shifts are offered (never a TEST one, never a chapter test)', 'TEST_abh' in ids and 'TEST_pyq1' in ids and 'TEST_pyqT' not in ids
          and 'TEST_ch1' not in ids, ids)
    p = B.J(await own.get(ADM + '/abhyaas/plan/TEST_abh'))
    check('before it starts: 3 questions, 3 own cards left out, 3 to read, 12\u201324 AI calls', (p['questions'], p['left_out'], p['reads'], p['low'], p['high']) == (3, 3, 3, 12, 24), p)
    check('... and showing that spent nothing', not B.SENT)
    check('an unknown shift: 404', (await own.get(ADM + '/abhyaas/plan/TEST_nope')).status_code == 404)

    sent0 = len(B.SENT)
    rs = await asyncio.gather(*[own.post(ADM + '/abhyaas/TEST_abh/start') for _ in range(3)])
    got = [B.J(x) for x in rs]
    rid = next((g['run'] for g in got if g.get('started')), None)
    check('three presses at once: one run starts, the others are told one is going', sum(1 for g in got if g.get('started')) == 1
          and all(g['run'] == rid for g in got) and await DB.tejas_abhyaas_runs.count_documents({}) == 1, got)
    check('the run finishes', await done(rid))
    run = await DB.tejas_abhyaas_runs.find_one({'_id': rid})
    check('its AI calls are counted on it', run['calls'] == len(B.SENT) - sent0 and run['calls'] > 0, (run['calls'], len(B.SENT) - sent0))
    check('... and its time', isinstance(run.get('seconds'), int) and run['finished_at'] >= run['started_at'])
    check('the shift\'s own cards were read first (Yaad readings, kept)', await DB.tejas_yaad_cards.count_documents({'_id': {'$in': list(mine)}, 'read.state': 'done'}) == 3)

    seen = set()
    async for b in DB.tejas_abhyaas_reals.find({'run': rid}):
        seen |= {x['card'] for x in b.get('candidates') or []}
    pc = {x['card'] async for x in DB.tejas_abhyaas_pairs.find({'paper': rid})}
    check('no card of the shift\'s own questions was looked at (the book copy of question 1 included)', seen and not (seen | pc) & mine and c1['_id'] not in seen | pc,
          sorted(seen | pc)[:8])
    late = await DB.tejas_yaad_cards.find_one({'locations.set_id': 'TEST_late'}, {'_id': 1})
    check('as if held today: a question published after today is not used', late['_id'] not in seen | pc)

    w = B.J(await own.get(ADM + '/abhyaas/run/' + rid))
    real = B.J(await own.get(ADM + '/bank/TEST_real'))
    check('the result: the five checks, the same as a real shift', [m.get('name') or m.get('key') for m in w['checks']] == [m.get('name') or m.get('key') for m in real['checks']]
          and len(w['checks']) == 5, [m.get('name') for m in w['checks']])
    check('... the same 38\u201351 limits', w['limits'] == real['limits'], (w['limits'], real['limits']))
    rows = {x['number']: x for x in w['rows']}
    check('... the nearest matches per question (at most 4)', len(rows) == 3 and all(len(x['nearest']) <= 4 for x in rows.values()))
    lens = [m for m in rows[2]['nearest'] if m['by'] == 'ai']
    check('... question 2 is matched to the AITS lens question by the AI', lens and any('AITS' in ' '.join(m['sources']) for m in lens), rows[2]['nearest'][:2])
    check('... the time taken and the AI calls used', w['seconds'] == run['seconds'] and w['calls'] == run['calls'] and w['status'] == 'done')

    check('kept apart: nothing in the real-shift work', not await DB.tejas_bank_reals.count_documents({'paper': rid}) and not await DB.tejas_bank_pairs.count_documents({'paper': rid}))
    check('... no shift for students (Matched list / app)', not await DB.tejas_matched_shifts.count_documents({}) and B.J(await stu.get('/api/matched')).get('shifts', []) == [])
    check('... and no Publish for it', (await own.post(ADM + f'/bank/{rid}/publish', json={})).status_code != 200)

    r = await own.put(ADM + f'/abhyaas/run/{rid}/hidden', json={'hidden': True})
    lst = {x['id']: x for x in B.J(await own.get(ADM + '/abhyaas'))['runs']}
    check('"Abhyaas hatao" hides it (still kept)', r.status_code == 200 and lst[rid]['hidden'] is True and await DB.tejas_abhyaas_reals.count_documents({'run': rid}) == 3)
    r = await own.put(ADM + f'/abhyaas/run/{rid}/hidden', json={'hidden': False})
    check('"Wapas lo" brings it back', r.status_code == 200 and B.J(await own.get(ADM + '/abhyaas'))['runs'][0]['hidden'] is False)

    # the limit stops a run; the upkeep carries it on; "Roko"
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'calls_a_day': 2}})
    await DB.tejas_yaad_daily.update_one({'_id': TODAY}, {'$set': {'taken': 1}}, upsert=True)
    r2 = B.J(await own.post(ADM + '/abhyaas/TEST_pyq1/start'))
    await idle()
    run2 = await DB.tejas_abhyaas_runs.find_one({'_id': r2['run']})
    check('Yaad\'s daily limit reached mid-run: it stops with the reason, still running', r2['started'] and run2['status'] == 'running'
          and run2['note'].startswith('Aaj ki Yaad seema') and run2['calls'] == 1, (run2['status'], run2['note'], run2['calls']))
    check('... a second press does nothing', B.J(await own.post(ADM + '/abhyaas/TEST_abh/start')) == {**B.J(await own.post(ADM + '/abhyaas/TEST_abh/start')), 'started': False}
          and await DB.tejas_abhyaas_runs.count_documents({}) == 2)
    r = await own.put(ADM + f"/abhyaas/run/{r2['run']}/hidden", json={'hidden': True})
    check('... a running Abhyaas cannot be hidden', r.status_code == 409)
    await DB.tejas_yaad_daily.update_one({'_id': TODAY}, {'$set': {'taken': 0}})   # the next day
    await jobs.maintenance()
    check('next day: the 15-minute upkeep carries it on to the end', await done(r2['run']))

    await DB.tejas_yaad_daily.update_one({'_id': TODAY}, {'$set': {'taken': 2}})
    r3 = B.J(await own.post(ADM + '/abhyaas/TEST_abh/start'))
    await idle()
    r = B.J(await own.post(ADM + f"/abhyaas/run/{r3['run']}/stop"))
    run3 = await DB.tejas_abhyaas_runs.find_one({'_id': r3['run']})
    check('"Roko" ends a run; what it made is kept; a new one can start', r['stopped'] and run3['status'] == 'stopped'
          and (await DB.tejas_yaad_settings.find_one({'_id': 'abhyaas'}))['active'] is None, (r, run3['status']))
    check('... the upkeep never starts a stopped run', await AB.resume() is False)

    keep = AB.resume

    async def broken():
        raise RuntimeError('TEST: abhyaas resume broken')
    AB.resume = broken
    try:
        await DB.tejas_operations.update_one({'id': 'maintenance'}, {'$set': {'last_run': 1}})
        await jobs.maintenance()
    finally:
        AB.resume = keep
    check('fenced: a broken Abhyaas resume does not stop the upkeep', (await DB.tejas_operations.find_one({'id': 'maintenance'}))['last_run'] > 1)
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
            kept.write(f'{H.TEST_DB} abhyaas1c4 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
