"""TEST-ONLY (testing agent, iteration 328): adversarial checks of the Solution doors - races between two opens, open vs answer save,
request-key reuse, unknown question, bad bodies, and the manual (flagless) submit near an earlier end time. Isolated DB (kept), no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/solution_adv_t1_328.py
"""
import asyncio
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import solution326 as B  # noqa: E402  (its helpers; importing it does not run its main)
from book_publishing_iso170 import H, RESULTS, check, drain, mkstaff, upload  # noqa: E402
from hc_label_book324 import book_pdf  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
J, E, K = B.J, B.E, B.K


async def setup():
    async def no_ai(*a, **k):
        raise AssertionError('no AI here')
    B.R.ASK[0] = no_ai
    await structure.seed()
    own, _ = await mkstaff('owner', 'adv328')
    b = await upload(own, book_pdf(), 'TEST_SOLADV book', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(60):
        await drain(100000)
        if (await DB.tejas_books.find_one({'_id': b['id']}))['state'] in ('published', 'failed'):
            break
    await own.put(B.ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False},
                                               'expected_revision': J(await own.get(B.ADMIN))['revision']})
    tst, tid = await B.signup('test account')
    await own.post(f'/api/admin/students/{tid}/test-account')
    await B.switch(own, choice='test')
    return own, tst


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    own, tst = await setup()
    a = await B.paper(tst)
    aid, qs = a['id'], [q['id'] for q in a['questions']]
    mcq = [q['id'] for q in a['questions'] if q.get('type') == 'mcq']

    # race: two opens on different questions at the same moment -> exactly one sheet
    r1, r2 = await asyncio.gather(tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0], 'request_key': K()}),
                                  tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[1], 'request_key': K()}))
    doc = await DB.tejas_attempts.find_one({'id': aid})
    ls = doc.get('live_solution') or {}
    print('RACE', r1.status_code, r2.status_code, E(r1).get('code'), E(r2).get('code'), ls.get('locked'), flush=True)
    check('race: two simultaneous opens -> one 200, one 409, exactly one question locked',
          sorted([r1.status_code, r2.status_code]) == [200, 409] and len(ls.get('locked') or []) == 1, (r1.status_code, r2.status_code, ls.get('locked')))
    openq = (ls.get('open') or {}).get('qid')
    await tst.post(f'/api/attempts/{aid}/solution/close', json={'question_id': openq})

    # race: open Q3 and change Q3's answer at the same moment -> never an accepted change after the lock
    other = [q for q in qs if q != openq][-1]
    isint = other not in mcq
    v1, v2 = ('3', '7') if isint else ('A', 'C')
    rs = await B.save(tst, aid, other, v1, 1)
    check('save before race ok', rs.status_code == 200, rs.text[:120])
    ro, rv = await asyncio.gather(tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': other, 'request_key': K()}),
                                  B.save(tst, aid, other, v2, 2))
    doc = await DB.tejas_attempts.find_one({'id': aid})
    ans = (doc.get('answers') or {}).get(other, {}).get('normalized_value')
    opened = ro.status_code == 200
    print('OPEN-vs-SAVE', ro.status_code, rv.status_code, E(rv).get('code'), ans, flush=True)
    check('race: open vs answer change -> if the save won it happened before the open (answer shown in sheet is the locked one)',
          (opened and rv.status_code == 409 and ans == v1) or (opened and rv.status_code == 200 and ans == v2) or (not opened and rv.status_code == 200),
          (ro.status_code, rv.status_code, ans))
    if opened:
        await tst.post(f'/api/attempts/{aid}/solution/close', json={'question_id': other})

    # request key reused for another question
    k = K()
    free = [q for q in qs if q not in ((await DB.tejas_attempts.find_one({'id': aid}))['live_solution'].get('locked') or [])]
    if free:
        r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': free[0], 'request_key': k})
        await tst.post(f'/api/attempts/{aid}/solution/close', json={'question_id': free[0]})
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0] if not free or free[0] != qs[0] else qs[1], 'request_key': k})
    print('REUSED', r.status_code, E(r), flush=True)
    check('request key reused for another question: 409 request_key_reused', r.status_code == 409 and E(r).get('code') == 'request_key_reused', r.text[:200])
    check('doc 2.7 says every refusal carries deadline: request_key_reused carries deadline', 'deadline' in E(r), sorted(E(r)))

    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': str(uuid.uuid4()), 'request_key': K()})
    check('unknown question: 404 unknown_question', r.status_code == 404 and E(r).get('code') == 'unknown_question', r.text[:150])
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': 'not-a-uuid', 'request_key': K()})
    check('bad question id: 422', r.status_code == 422, r.status_code)
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0], 'request_key': 'short'})
    check('short request key: 422', r.status_code == 422, r.status_code)
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0], 'request_key': K(), 'x': 1})
    check('extra field: 422', r.status_code == 422, r.status_code)
    r = await tst.post(f'/api/attempts/{uuid.uuid4()}/solution/open', json={'question_id': qs[0], 'request_key': K()})
    check('another attempt id: 404', r.status_code == 404, r.status_code)

    # manual submit (the website's own Submit button sends {} or {timeline}) shortly after an earlier end time, with time still left
    b2 = await B.paper(tst)
    bid = b2['id']
    r = await tst.post(f"/api/attempts/{bid}/solution/open", json={'question_id': b2['questions'][0]['id'], 'request_key': K()})
    await tst.post(f"/api/attempts/{bid}/solution/close", json={'question_id': b2['questions'][0]['id']})
    t = time.time()
    # the shape after time passes: the old end time p was 10 s ago, the real end time is 110 s ahead (the sheet was open 2 min)
    await DB.tejas_attempts.update_one({'id': bid}, {'$set': {'live_solution.past_deadlines': [t - 10], 'deadline': t + 110}})
    r = await tst.post(f"/api/attempts/{bid}/submit", json={})
    check('an old build\'s flagless {} near the old end time is still held back (old phones never lose minutes)', r.status_code == 409
          and B.E(r).get('code') == 'not_yet_ended', r.text[:200])
    r = await tst.post(f"/api/attempts/{bid}/submit", json={'manual': True})
    print('MANUAL SUBMIT', r.status_code, r.text[:200], flush=True)
    check('a student pressing Submit himself (manual: true, as the website and the new app send) 10 s after the old end time is accepted',
          r.status_code in (200, 202), r.text[:200])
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
            kept.write(f'{H.TEST_DB} solution_adv_t1_328 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
