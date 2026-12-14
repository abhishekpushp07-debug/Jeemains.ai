"""TEST-ONLY Phase 55b (REQ-370, JRN-344): the live window rule on NEET (180-minute papers), on a disposable DB. One TEST series paper; its
day window is set around the real now (the start reads the database's own clock), one fresh TEST student per case:
before open → refused kindly + the hub's countdown data; inside → series_live, the full 180 minutes; just before the last start → still the
full 180 minutes; after the last start → refused kindly; after the day (archive) → marked practice; the maintenance cron finishes an expired attempt.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/series_window_iso55.py
"""
import asyncio, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import J, paper, RULES  # noqa: E402
from tejas import structure, series_const as SC  # noqa: E402

DB, M, MIN = H.TDB, '/api/admin/master', 180 * 60
OUT = {}


async def student():
    c = client(); await c.post('/api/auth/phone/signup', json={'phone': '94' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    return c


async def place(sid, opens, last, closes):
    w = {'opens_at': opens, 'last_start_at': last, 'closes_at': closes, 'archive_at': closes + 60}
    await DB.tejas_sets.update_one({'id': sid}, {'$set': {'series_window': w, 'start_at': opens, 'end_at': closes}, '$inc': {'revision': 1}})


async def start(c, sid):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'w55-' + uuid.uuid4().hex[:8], 'device_checked': True})
    a = J(r) if r.status_code == 200 else {}
    doc = await DB.tejas_attempts.find_one({'id': a.get('id')}, {'_id': 0, 'id': 1, 'mode': 1, 'deadline': 1, 'started_at': 1, 'ready_until': 1}) if a.get('id') else None
    return r, (doc or a)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own55b')
    qs = paper()
    sid = await mkset('AITS55w', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                      title='TEST All India NEET · Test 01', questions=qs, rules=dict(RULES), live_enabled=True)
    r = await own.post(f'{M}/series/{SC.ID}/assign', json={'kind': 'set', 'id': sid, 'date': '2027-02-01'})
    check('set-up: the TEST paper takes day 1; the series is set Live on the TEST DB', r.status_code == 200 and (await own.put(f'{M}/series/{SC.ID}', json={'shown': True})).status_code == 200, r.text[:200])
    n = time.time()
    await place(sid, n + 3600, n + 7200, n + 7200 + MIN)
    r, _ = await start(await student(), sid)
    check('JRN-344 before open: no start (the paper is not open yet: 404 "not available to start", no attempt made)', r.status_code in (404, 409) and ('not available to start' in r.text or 'Live starts are allowed from' in r.text), r.text[:200])
    from tejas.live_series import phase, set_window
    s = await DB.tejas_sets.find_one({'id': sid})
    check('JRN-344 before open: the day is "upcoming" with its opens_at (the hub\'s countdown)', phase(s['series_date'], time.time(), set_window(s)) == 'upcoming' and set_window(s)['opens_at'] > time.time())
    n = time.time()
    await place(sid, n - 60, n + 3600, n + 3600 + MIN)
    r, a = await start(await student(), sid)
    OUT['inside'] = {'mode': a.get('mode'), 'full': round(a.get('deadline', 0) - a.get('started_at', 0) - (a.get('ready_until', a.get('started_at', 0)) - a.get('started_at', 0)))}
    check('JRN-344 inside the window: series_live with the full 180 minutes', r.status_code == 200 and a.get('mode') == 'series_live' and OUT['inside']['full'] == MIN, OUT['inside'])
    inside_id = a.get('id')
    n = time.time()
    await place(sid, n - 20000, n + 25, n + 25 + MIN)   # the last start in 25 s; the close is last start + 180 min
    r, a = await start(await student(), sid)
    left = a.get('deadline', 0) - a.get('ready_until', a.get('started_at', 0))
    OUT['last_minute'] = {'mode': a.get('mode'), 'minutes': round(left / 60, 2)}
    check('JRN-344 a start just before the last start still gets the full 180 minutes', r.status_code == 200 and a.get('mode') == 'series_live' and abs(left - MIN) < 2, OUT['last_minute'])
    n = time.time()
    await place(sid, n - 20000, n - 60, n + 5000)
    r, _ = await start(await student(), sid)
    check('JRN-344 after the last start: refused kindly (409), nobody gets a short paper', r.status_code == 409 and 'Live starts are allowed from' in r.text, r.text[:200])
    n = time.time()
    await place(sid, n - 90000, n - 80000, n - 3000)   # the day ended (archive)
    r, a = await start(await student(), sid)
    check('JRN-344 after the day: the attempt is marked practice (series_practice)', r.status_code == 200 and a.get('mode') == 'series_practice', (r.status_code, a.get('mode'), r.text[:120]))
    await DB.tejas_attempts.update_one({'id': inside_id}, {'$set': {'deadline': time.time() - 5}})
    from tejas import jobs
    await jobs.maintenance()
    done = await DB.tejas_attempts.find_one({'id': inside_id}, {'_id': 0, 'status': 1, 'submitted_at': 1, 'deadline': 1})
    check('JRN-344 the maintenance cron finishes the expired attempt (completed at its deadline)', done and done['status'] == 'completed' and abs(done['submitted_at'] - done['deadline']) < 1, done)
    # JRN-347: day 2 missed, day 3 taken — the series days are not back to back here (a calendar gap between day 2 and day 3)
    from datetime import datetime, timedelta
    from tejas import series_days as SD
    from tejas.live_series import IST, window
    today = datetime.fromtimestamp(time.time(), IST).date()
    ds = [(today - timedelta(days=k)).isoformat() for k in (5, 4, 1)]
    await DB.tejas_series_schedule.update_one({'_id': SC.ID}, {'$set': {'dates': ds, 'placeholder': False}}); SD.CUR['read_at'] = 0
    gap, full = await student(), await student()
    for c, taken in ((gap, (0, 2)), (full, (0, 1, 2))):
        me = J(await c.get('/api/auth/me')); uid = (me.get('user') or me)['id']
        for i in taken:
            at = window(ds[i])['opens_at'] + 3600
            await DB.tejas_attempts.insert_one({'id': str(uuid.uuid4()), 'user_id': uid, 'series_id': SC.ID, 'mode': 'series_live', 'status': 'completed', 'series_date': ds[i],
                                                'set_id': sid, 'start_key': 'w347-' + uuid.uuid4().hex[:8], 'submitted_at': at, 'started_at': at - 600, 'deadline': at + MIN, 'parent_attempt': None, 'competition_end': window(ds[i])['closes_at']})
    sg, sf = J(await gap.get('/api/series/all-india-neet/streak')), J(await full.get('/api/series/all-india-neet/streak'))
    OUT['gap'] = {'states': [d['state'] for d in sg.get('days', [])], 'current': sg.get('current_streak', sg.get('current_count')), 'best': sg.get('best_streak')}
    OUT['full'] = {'states': [d['state'] for d in sf.get('days', [])], 'current': sf.get('current_streak', sf.get('current_count')), 'best': sf.get('best_streak')}
    check('JRN-347 day 2 missed, day 3 taken: the streak shows completed · missed · completed, current 1, best 1', OUT['gap'] == {'states': ['completed', 'missed', 'completed'], 'current': 1, 'best': 1}, OUT['gap'])
    check('JRN-347 all three taken: the run walks over series days (the calendar gap is not a missed day) — current 3', OUT['full'] == {'states': ['completed'] * 3, 'current': 3, 'best': 3}, OUT['full'])
    r = await gap.get('/api/series/all-india-neet/my-days')
    check('JRN-347 /my-days answers and never lists the missed day 2 (graded days with a ready class appear there: the bridge walk covers that)',
          r.status_code == 200 and ds[1] not in r.text, r.text[:200])


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, 'OUT', OUT, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
