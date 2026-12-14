"""TEST-ONLY Phase 55 adversarial checks (testing agent) on the owner's date editor, on a disposable NEET DB with a fixed clock.
Auth (signed out / student / reviewer), bad dates, duplicate days, bad last_start, extra fields, wrong series id,
removing the last day with a paper, removing a middle day, shifting two future days (index swap), year-span words.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/series_dates_adversarial_iso55.py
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
URL = f'{M}/series/{SC.ID}/dates'


async def _fixed_now():
    return CLOCK[0]


for _m in list(sys.modules.values()):
    if getattr(_m, '__name__', '').startswith('tejas') and hasattr(_m, 'database_now'):
        _m.database_now = _fixed_now


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'adv55')
    rev, _ = await mkstaff('reviewer', 'rev55')
    anon = client()
    stu = client(); await stu.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    good = {'dates': ['2027-02-01', '2027-02-02', '2027-02-03']}
    for name, c in (('signed out', anon), ('student', stu), ('reviewer', rev)):
        r = await c.put(URL, json=good)
        g = await c.get(URL)
        check(f'AUTH {name}: PUT and GET editor refused (401/403)', r.status_code in (401, 403) and g.status_code in (401, 403), (r.status_code, g.status_code))
    doc = await DB.tejas_series_schedule.find_one({'_id': SC.ID})
    check('AUTH refused writes left the schedule untouched (still placeholder)', doc is None or doc.get('placeholder') is True, doc and doc.get('placeholder'))
    bad = {
        'not a real date 2027-02-30': {'dates': ['2027-02-01', '2027-02-30']},
        'garbage string': {'dates': ['2027-02-01', 'tomorrow']},
        'duplicate day': {'dates': ['2027-02-01', '2027-02-01']},
        'empty list': {'dates': []},
        'extra field': {'dates': ['2027-02-01'], 'placeholder': True},
        'last_start before open 00:00': {'dates': ['2027-02-01'], 'last_start': '00:00'},
        'last_start bad pattern': {'dates': ['2027-02-01'], 'last_start': '9pm'},
        'last_start 25:99': {'dates': ['2027-02-01'], 'last_start': '25:99'},
        'dates not a list': {'dates': '2027-02-01'},
    }
    for name, body in bad.items():
        r = await own.put(URL, json=body)
        check(f'VALIDATION {name} -> 422', r.status_code == 422, (r.status_code, r.text[:150]))
    # non-canonical ISO forms Python 3.11 date.fromisoformat accepts
    for name, d in (('basic ISO 20270201', '20270201'), ('week date 2027-W05-1', '2027-W05-1')):
        r = await own.put(URL, json={'dates': [d, '2027-03-01']})
        doc = await DB.tejas_series_schedule.find_one({'_id': SC.ID})
        OUT[name] = (r.status_code, doc and doc.get('dates'))
        check(f'VALIDATION non-canonical date {name} refused (422) or stored canonical', r.status_code == 422 or (doc and all(__import__('re').fullmatch(r'\d{4}-\d{2}-\d{2}', x) for x in doc['dates'])), OUT[name])
        if r.status_code == 200:   # restore placeholder-like state for the following checks (not possible: TBC is cleared); continue
            pass
    r = await own.put(f'{M}/series/some-other-series/dates', json=good)
    check('wrong series id -> 404', r.status_code == 404, (r.status_code, r.text[:120]))
    # set 4 days, papers on days 2, 3, 4
    four = ['2027-02-01', '2027-02-02', '2027-02-03', '2027-02-04']
    r = await own.put(URL, json={'dates': four})
    check('save 4 days', r.status_code == 200, r.text[:200])
    qs = paper(); ids = {}
    for n, day in ((2, four[1]), (3, four[2]), (4, four[3])):
        sid = await mkset(f'ADV55{n}', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                          title=f'TEST All India NEET · Adv {n}', questions=qs, rules=dict(RULES), live_enabled=True)
        r = await own.post(f'{M}/series/{SC.ID}/assign', json={'kind': 'set', 'id': sid, 'date': day})
        check(f'TEST paper takes day {n} ({day})', r.status_code == 200, r.text[:200]); ids[n] = sid
    # shift days 2 and 3 forward together (day 2 -> old day 3's date): papers keep their day number, no collision
    shifted = ['2027-02-01', '2027-02-03', '2027-02-05', '2027-02-06']
    try:
        r = await own.put(URL, json={'dates': shifted})
    except Exception as e:   # noqa: BLE001  (in-process ASGI raises what the server would answer as 500)
        class _R: status_code = 500; text = repr(e)[:200]
        r = _R()
        print('INFO shift raised', repr(e)[:160], flush=True)
    sched = (await DB.tejas_series_schedule.find_one({'_id': SC.ID}))['dates']
    print('INFO schedule after failed shift', sched, flush=True)
    got = {n: (await DB.tejas_sets.find_one({'id': ids[n]}, {'_id': 0, 'series_date': 1}))['series_date'] for n in ids}
    OUT['shift'] = got
    check('SWAP-like shift: day 2 takes day 3\'s old date, each paper moves with its own day (no collision)', r.status_code == 200 and got == {2: '2027-02-03', 3: '2027-02-05', 4: '2027-02-06'}, (r.status_code, got))
    if r.status_code != 200:   # align the TEST DB so the following checks can run (papers on days 2,3,4 of 'shifted')
        for n, d in ((4, shifted[3]), (3, shifted[2]), (2, shifted[1])):
            await DB.tejas_sets.update_one({'id': ids[n]}, {'$set': {'series_date': d}})
        await DB.tejas_series_schedule.update_one({'_id': SC.ID}, {'$set': {'dates': shifted}}); SD.CUR['read_at'] = 0
    # postpone the whole series by one day (every day +1) - the common 'push back' case
    # remove the last day (it has a paper)
    r = await own.put(URL, json={'dates': shifted[:3]})
    s4 = await DB.tejas_sets.find_one({'id': ids[4]}, {'_id': 0, 'series_id': 1, 'series_date': 1})
    OUT['remove_last'] = (r.status_code, J(r).get('message'), s4)
    check('REMOVE LAST DAY with a paper: accepted, message says 1 paper lost its day, the paper has no series day', r.status_code == 200 and 'lost their day' in J(r).get('message', '') and not s4.get('series_date') and not s4.get('series_id'), OUT['remove_last'])
    # remove a middle day (day 2): index semantics -> day 3's paper becomes day 2
    r = await own.put(URL, json={'dates': ['2027-02-01', '2027-02-05']})
    got = {n: (await DB.tejas_sets.find_one({'id': ids[n]}, {'_id': 0, 'series_date': 1})) for n in (2, 3)}
    OUT['remove_middle'] = (r.status_code, J(r).get('message'), got)
    print('INFO remove-middle semantics', OUT['remove_middle'], flush=True)
    check('REMOVE MIDDLE (by index): accepted, no two papers share one day', r.status_code == 200 and len({(v or {}).get('series_date') for v in got.values() if (v or {}).get('series_date')}) == len([v for v in got.values() if (v or {}).get('series_date')]), OUT['remove_middle'])
    # year-span words
    r = await own.put(URL, json={'dates': ['2027-02-01', '2027-12-31', '2028-01-02']})
    days = J(await anon.get('/api/series/all-india-neet/days'))
    OUT['words'] = days.get('words')
    check('WORDS across years: "1 Feb 2027 – 2 Jan 2028", no TBC', r.status_code == 200 and days['words']['dates'] == '1 Feb 2027 – 2 Jan 2028' and days['placeholder'] is False, (r.status_code, days.get('words')))
    # no-op save
    r = await own.put(URL, json={'dates': ['2027-02-01', '2027-12-31', '2028-01-02']})
    check('NO-OP save -> 422 "Nothing to change"', r.status_code == 422 and 'Nothing' in r.text, r.text[:150])
    ed = J(await own.get(URL))
    check('AUDIT has one row per accepted save, newest first', len(ed['audit']) >= 5 and ed['audit'][0]['changes'][-1]['new'] == '2028-01-02', len(ed.get('audit', [])))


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
