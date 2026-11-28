"""TEST-ONLY iteration 244: JEE Main chapter-wise time by the ratio (app list A4), on a throw-away isolated DB (dropped at the end).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/chapter_time244.py
"""
import asyncio, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, check, RESULTS, qset  # noqa: E402
from misfire_iso240 import reseed, student  # noqa: E402
from tejas import chapter_time as CT  # noqa: E402


async def minutes(sid):
    return (await T.tejas_sets.find_one({'id': sid}, {'rules.minutes': 1}))['rules']['minutes']


async def main():
    assert not H.leftover_real_handles()
    await reseed()
    big = qset('TEST_MBIG', 'Mathematics', 30, 60, 15)
    draft = qset('TEST_CDRAFT', 'Chemistry', 31, 2, 0, status='draft')
    nosub = qset('TEST_NOSUB', 'Physics', 32, 3, 0)
    nosub.pop('chapter_subject')
    await T.tejas_sets.insert_many([big, draft, nosub])
    riya = await student('9811124401')
    r = await riya.post('/api/sets/TEST_P1/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    running = r.json()
    check('before: a running attempt on the old 60 min clock', r.status_code == 200 and running['deadline'] - running['started_at'] == 60 * 60, running.get('deadline'))
    check('rule: 50 Physics = 120, 25 Chemistry = 40, 10 Maths = 32, 16 Physics = 39 (38.4 up)',
          (CT.chapter_minutes('Physics', 50), CT.chapter_minutes('Chemistry', 25), CT.chapter_minutes('Mathematics', 10), CT.chapter_minutes('Physics', 16)) == (120, 40, 32, 39))
    check('rule: 75 Maths = 240 -> held at 180; 2 Chemistry = 4; 0 or unknown subject = none',
          CT.chapter_minutes('Mathematics', 75) == 180 and CT.chapter_minutes('Chemistry', 2) == 4 and CT.chapter_minutes('Physics', 0) is None and
          CT.chapter_minutes('English', 10) is None)
    n = await CT.apply_ratio()
    want = {'TEST_P1': 120, 'TEST_P2': 39, 'TEST_C1': 40, 'TEST_C2': 21, 'TEST_M1': 103, 'TEST_M2': 32, 'TEST_PL': 144, 'TEST_PO': 8,
            'TEST_MBIG': 180, 'TEST_CDRAFT': 4, 'TEST_NOSUB': 8, 'TEST_P9': 15, 'TEST_P8': 15}
    got = {sid: await minutes(sid) for sid in want}
    check('applied: every JEE Main chapter test by the ratio (draft, archived, no-subject included)', got == want, got)
    check('BITSAT chapter test untouched (60)', await minutes('TEST_B1') == 60)
    p1 = await T.tejas_sets.find_one({'id': 'TEST_P1'})
    check('mark and old time kept; revision +1; version same', p1['minutes_rule'] == 'ratio-v1' and p1['minutes_before_rule'] == 60 and p1['revision'] == 2 and
          p1['version'] == 1, {k: p1.get(k) for k in ('minutes_rule', 'minutes_before_rule', 'revision', 'version')})
    check('second run changes nothing', await CT.apply_ratio() == 0 and n == len(want))
    await T.tejas_sets.update_one({'id': 'TEST_C1'}, {'$set': {'rules.minutes': 55}})
    check('owner sets a time by hand later: never overwritten', await CT.apply_ratio() == 0 and await minutes('TEST_C1') == 55)
    a = await T.tejas_attempts.find_one({'id': running['id']})
    check('the running attempt keeps its 60 min clock', a['rules']['minutes'] == 60 and a['deadline'] - a['started_at'] == 3600)
    r = await riya.get('/api/sets/TEST_P1')
    check('paper page shows 120 min', r.status_code == 200 and r.json()['rules']['minutes'] == 120, r.text[:200])
    arjun = await student('9811124402')
    r = await arjun.post('/api/sets/TEST_P1/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    b = r.json()
    check('a new attempt gets 120 min', r.status_code == 200 and b['deadline'] - b['started_at'] == 120 * 60, (r.status_code, b.get('deadline')))
    r = await riya.get('/api/exam-navigation/jee-main/catalogue', params={'kind': 'chapters', 'per_page': 100})
    items = {i['id']: i for i in r.json().get('items', [])}
    check('chapter list shows the new times', r.status_code == 200 and items.get('TEST_M1', {}).get('rules', {}).get('minutes', items.get('TEST_M1', {}).get('minutes')) == 103,
          items.get('TEST_M1'))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
