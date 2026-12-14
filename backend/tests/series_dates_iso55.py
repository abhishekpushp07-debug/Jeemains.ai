"""TEST-ONLY Phase 55a (REQ-368 / 369, JRN-342 / 343): the owner's date editor — ONE source of truth for the home series' days — on a disposable
NEET DB with a fixed clock (a TEST copy: the isolated DB's series, 3 days; the preview series is untouched).
- the editor: 50 LOCAL placeholder days (TBC), last start computed 20:59 (close 23:59 − 180 min), a last start past close refused
- the first save (3 days) clears TBC; a TEST paper takes day 1 and day 3; the owner previews day 1 (a student does not see it)
- day 3 moves: hub, public days / Home words, owner view, streak, insights and the paper itself all agree on the new date; the audit lists it
- after the series starts (day 1 = today): day 1 is locked with a reason, day 3 can still move, nothing can move into today
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/series_dates_iso55.py
"""
import asyncio, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import J, paper, RULES  # noqa: E402
from tejas import structure, live_series, series_const as SC, series_days as SD  # noqa: E402
from datetime import datetime  # noqa: E402

DB, M = H.TDB, '/api/admin/master'
IST = live_series.IST
CLOCK = [datetime(2027, 1, 20, 10, 0, tzinfo=IST).timestamp()]
OUT = {}


async def _fixed_now():
    return CLOCK[0]


for _m in list(sys.modules.values()):
    if getattr(_m, '__name__', '').startswith('tejas') and hasattr(_m, 'database_now'):
        _m.database_now = _fixed_now


async def surfaces(anon, stu, own):
    """Every surface's idea of the series days (the shared 10 s copy of the series papers is waited out by the caller)."""
    hub = J(await anon.get('/api/series/all-india-neet'))
    days = J(await anon.get('/api/series/all-india-neet/days'))
    ov = J(await own.get(f'{M}/series/{SC.ID}'))
    st = J(await stu.get('/api/series/all-india-neet/streak'))
    ins = J(await stu.get('/api/series/all-india-neet/insights'))
    return {'hub': [x['date'] for x in hub.get('slots', [])], 'hub_tbc': hub.get('placeholder_dates'), 'days': [x['date'] for x in days.get('days', [])],
            'words': (days.get('words') or {}).get('dates'), 'owner': [x['date'] for x in ov.get('slots', [])], 'owner_tbc': ov.get('placeholder_dates'),
            'streak': [x['date'] for x in st.get('days', [])], 'streak_total': st.get('total_days'), 'insights_total': ins.get('total_days')}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own55')
    anon = client()
    stu = client(); await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    ed = J(await own.get(f'{M}/series/{SC.ID}/dates'))
    OUT['seed'] = {'n': len(ed.get('days', [])), 'first': (ed.get('days') or [{}])[0].get('date'), 'tbc': ed.get('placeholder'), 'last_start': ed.get('last_start')}
    check('JRN-342 the editor: 50 LOCAL placeholder days from 1 Feb 2027, TBC, last start computed 20:59 (23:59 − 180 min), none locked',
          OUT['seed'] == {'n': 50, 'first': '2027-02-01', 'tbc': True, 'last_start': '20:59'} and not any(d['locked'] for d in ed['days']), OUT['seed'])
    three = ['2027-02-01', '2027-02-02', '2027-02-04']
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': three, 'last_start': '21:30'})
    check('JRN-342 a last start that runs past close is refused (422, the full 180 minutes)', r.status_code == 422 and 'past the close' in r.text and '20:59' in r.text, r.text[:200])
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-02', '2027-02-01']})
    check('dates must go forward (422)', r.status_code == 422, r.text[:120])
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': three})
    check('JRN-342 the first save (3 days) is accepted and clears TBC', r.status_code == 200 and J(r).get('placeholder') is False and 'TBC is cleared' in J(r).get('message', ''), r.text[:200])
    qs = paper()
    s1 = await mkset('AITS55a', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                     title='TEST All India NEET · Test 01', questions=qs, rules=dict(RULES), live_enabled=True)
    s3 = await mkset('AITS55c', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                     title='TEST All India NEET · Test 03', questions=qs, rules=dict(RULES), live_enabled=True)
    for sid, day in ((s1, '2027-02-01'), (s3, '2027-02-04')):
        r = await own.post(f'{M}/series/{SC.ID}/assign', json={'kind': 'set', 'id': sid, 'date': day})
        check(f'a TEST paper takes {day}', r.status_code == 200, r.text[:200])
    r = await own.put(f'{M}/series/{SC.ID}', json={'shown': True})
    await asyncio.sleep(10.5)   # the public read shares one copy of the series papers for up to 10 s
    sched_owner = J(await own.get('/api/series/all-india-neet'))
    sched_anon = J(await anon.get('/api/series/all-india-neet'))
    check('JRN-342 owner preview: the owner sees day 1\'s paper before it opens; a student does not',
          sched_owner['slots'][0].get('set_id') == s1 and sched_owner['slots'][0].get('early') is True and not sched_anon['slots'][0].get('set_id'), (sched_owner['slots'][0], sched_anon['slots'][0]))
    moved = ['2027-02-01', '2027-02-02', '2027-02-06']
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': moved})
    check('JRN-342 day 3 moves to 6 Feb', r.status_code == 200, r.text[:200])
    await asyncio.sleep(10.5)
    got = await surfaces(anon, stu, own)
    OUT['surfaces'] = got
    agree = all(got[k] == moved for k in ('hub', 'days', 'owner', 'streak')) and got['streak_total'] == 3 and got['insights_total'] == 3
    check('JRN-342 every surface agrees on the new day 3 (hub, public days / Home words, owner view, streak, insights)', agree and got['words'] == '1 Feb – 6 Feb 2027', got)
    check('JRN-342 TBC cleared everywhere (hub, owner view, words)', got['hub_tbc'] is False and got['owner_tbc'] is False and 'confirmed' not in got['words'], got)
    p3 = await DB.tejas_sets.find_one({'id': s3}, {'_id': 0, 'series_date': 1, 'series_window': 1})
    check('JRN-342 day 3\'s paper moved with its day (6 Feb, opens 00:01 IST, last start 20:59)', p3['series_date'] == '2027-02-06'
          and datetime.fromtimestamp(p3['series_window']['opens_at'], IST).strftime('%Y-%m-%d %H:%M') == '2027-02-06 00:01'
          and datetime.fromtimestamp(p3['series_window']['last_start_at'], IST).strftime('%H:%M') == '20:59', p3)
    hub = J(await anon.get('/api/series/all-india-neet'))
    check('the hub\'s day 3 slot is the moved paper\'s day', hub['slots'][2]['date'] == '2027-02-06', hub['slots'][2])
    ed = J(await own.get(f'{M}/series/{SC.ID}/dates'))
    a0 = (ed.get('audit') or [{}])[0]
    OUT['audit'] = a0
    check('JRN-342 the audit lists the edit (who, when, old → new)', a0.get('changes') == [{'day': 3, 'old': '2027-02-04', 'new': '2027-02-06'}] and a0.get('by') and a0.get('at') == CLOCK[0]
          and len(ed['audit']) == 2 and ed['audit'][1].get('placeholder_cleared') is True, a0)
    CLOCK[0] = datetime(2027, 2, 1, 10, 0, tzinfo=IST).timestamp()   # the series has started: day 1 is today
    SD.CUR['read_at'] = 0
    ed = J(await own.get(f'{M}/series/{SC.ID}/dates'))
    check('JRN-343 after the start the editor shows day 1 locked with a reason, days 2 and 3 open', [d['locked'] for d in ed['days']] == [True, False, False] and 'already opened' in (ed['days'][0]['reason'] or ''), ed['days'])
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-03', '2027-02-04', '2027-02-08']})
    check('JRN-343 editing day 1 (today) is refused with the reason (409)', r.status_code == 409 and 'Day 1' in r.text and 'Only future days' in r.text, r.text[:200])
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-01', '2027-02-02', '2027-02-07']})
    check('JRN-343 editing day 3 (future) is accepted', r.status_code == 200, r.text[:200])
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-01-25', '2027-02-02', '2027-02-07']})
    check('a future day cannot move into the past / today (409)', r.status_code == 409, r.text[:200])
    # iteration 405: moves never collide on the unique day index (shift forward onto a held day, remove a middle day); strict dates; stale saves
    s2 = await mkset('AITS55b2', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                     title='TEST All India NEET · Test 02', questions=qs, rules=dict(RULES), live_enabled=True)
    s4 = await mkset('AITS55b4', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                     title='TEST All India NEET · Test 04', questions=qs, rules=dict(RULES), live_enabled=True)
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-01', '2027-02-02', '2027-02-07', '2027-02-08']})
    for sid, day in ((s2, '2027-02-02'), (s4, '2027-02-08')):
        await own.post(f'{M}/series/{SC.ID}/assign', json={'kind': 'set', 'id': sid, 'date': day})
    async def where(*ids):
        return [((await DB.tejas_sets.find_one({'id': i}, {'_id': 0, 'series_date': 1})) or {}).get('series_date') for i in ids]
    check('set-up: papers on days 2, 3 and 4', await where(s2, s3, s4) == ['2027-02-02', '2027-02-07', '2027-02-08'], await where(s2, s3, s4))
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-01', '2027-02-07', '2027-02-08', '2027-02-09']})
    check('days 2-4 shift forward onto dates other papers still hold: 200, each paper moves with its day', r.status_code == 200 and await where(s2, s3, s4) == ['2027-02-07', '2027-02-08', '2027-02-09'],
          (r.status_code, r.text[:160], await where(s2, s3, s4)))
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-01', '2027-02-08', '2027-02-09']})
    check('a day removed from the middle: 200, the later papers move along, the last paper loses its day', r.status_code == 200 and await where(s2, s3, s4) == ['2027-02-08', '2027-02-09', None],
          (r.status_code, r.text[:160], await where(s2, s3, s4)))
    for bad in ('20270210', '2027-W06-3'):
        r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-01', '2027-02-08', bad]})
        check(f'a non-canonical date ({bad}) is refused (422)', r.status_code == 422, r.text[:120])
    r = await own.put(f'{M}/series/{SC.ID}/dates', json={'dates': ['2027-02-01', '2027-02-08', '2027-02-10'], 'version': 1})
    check('a stale save (opened on an older version) is refused (409)', r.status_code == 409 and 'another window' in r.text, r.text[:160])
    r = await own.put(f'{M}/series/{SC.ID}', json={'first_date': '2027-03-01'})
    check('the old settings dialog no longer edits dates: it points to the date editor (409)', r.status_code == 409 and 'date editor' in r.text, r.text[:200])


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('OUT', OUT, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
