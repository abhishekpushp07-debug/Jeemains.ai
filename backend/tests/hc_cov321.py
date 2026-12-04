"""TEST-ONLY iteration 321 (High Chance 900, coverage "48% list dekh li"): per open subject, of today's list how many came in a High
Chance mock the student started (all started mocks, Random ones too; made but never started does not count; a removed question leaves
the list and the count), per student, behind the chapter-wise switch, reads only. Isolated test DB (kept), no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_cov321.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from hc_cw320 import ask, ch, make, rev, seed, switch  # noqa: E402
from tejas import structure  # noqa: E402
from tejas.hc_coverage import percent  # noqa: E402

COV = '/api/high-chance/coverage'


async def cov(c):
    r = await c.get(COV)
    return r.status_code, J(r).get('subjects', {})


async def start(c, pid):
    r = await c.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    return r.status_code == 200


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    check('percent: 0 -> 0, 1 of 300 -> 1, 144 of 300 -> 48, 299 of 300 -> 99, 300 of 300 -> 100, empty list -> 0',
          [percent(0, 300), percent(1, 300), percent(144, 300), percent(299, 300), percent(300, 300), percent(0, 0)] == [0, 1, 48, 99, 100, 0])
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc321c')
    stu, other = client(), client()
    for c in (stu, other):
        r = await c.post('/api/auth/phone/signup', json={'phone': '97' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
        check('student signup (isolated)', r.status_code == 200, r.text[:150])
    await seed()
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': True, 'Mathematics': False}, 'expected_revision': await rev(own)})
    check('setup: Physics and Chemistry open', r.status_code == 200, r.text[:150])
    check('never saved by the owner: coverage open to students ("Sab students", owner\'s decision 4 Dec)', (await cov(stu))[0] == 200)
    await switch(own, 'off')
    check('switch saved Off: coverage 403 (nothing shown)', (await cov(stu))[0] == 403)
    await switch(own, 'test')
    check('switch "Sirf test account": a plain student 403', (await cov(stu))[0] == 403)
    await switch(own, 'all')
    code, c0 = await cov(stu)
    check('coverage at the start: open subjects only, the list as the student list shows it (Physics 24, Chemistry 15), 0 seen, 0%',
          code == 200 and c0 == {'Physics': {'total': 24, 'seen': 0, 'percent': 0}, 'Chemistry': {'total': 15, 'seen': 0, 'percent': 0}}, c0)
    three = [ch('Physics', 'TEST Kinematics'), ch('Physics', 'TEST Optics'), ch('Physics', 'TEST Rotation')]
    r, _ = await make(stu, ask(three, total=10))
    pid = J(r)['set_id']
    check('a mock made but not started does not count', (await cov(stu))[1]['Physics']['seen'] == 0)
    check('started: its 10 questions count (10 of 24 -> 41%)', await start(stu, pid) and (await cov(stu))[1]['Physics'] == {'total': 24, 'seen': 10, 'percent': 41})
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TESTcov321r' + uuid.uuid4().hex[:6], 'mode': 'random',
                                                       'counts': {'Physics': 0, 'Chemistry': 3, 'Mathematics': 0}})
    check('a started Random mock counts too (Chemistry 3 of 15 -> 20%)', r.status_code == 200 and await start(stu, J(r)['set_id'])
          and (await cov(stu))[1]['Chemistry'] == {'total': 15, 'seen': 3, 'percent': 20}, r.text[:150])
    p = await DB.tejas_choice_papers.find_one({'id': pid})
    gone = p['items'][0]['hc_id']
    await own.post(f'{ADMIN}/items/{gone}/remove', json={'removed': True, 'expected_revision': await rev(own)})
    check('a question taken off the list leaves the list and the count (9 of 23 -> 39%)', (await cov(stu))[1]['Physics'] == {'total': 23, 'seen': 9, 'percent': 39},
          (await cov(stu))[1].get('Physics'))
    code, c2 = await cov(other)
    check("another student's coverage is his own (0)", code == 200 and c2['Physics']['seen'] == 0 and c2['Chemistry']['seen'] == 0, c2)
    before = await DB.tejas_choice_papers.count_documents({})
    await cov(stu)
    check('coverage reads only (nothing written)', await DB.tejas_choice_papers.count_documents({}) == before)
    check('coverage needs a sign-in (401)', (await client().get(COV)).status_code == 401)
    check('another exam: 422', (await stu.get(COV + '?exam=neet')).status_code == 422)
    await switch(own, 'off')
    check('switch back Off: coverage 403 at once', (await cov(stu))[0] == 403)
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
            kept.write(f'{H.TEST_DB} hc_cov321 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
