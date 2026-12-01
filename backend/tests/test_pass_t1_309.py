"""TEST-ONLY T1 extra checks for the test pass (iteration 309), same isolated harness as tests/test_pass309.py (disposable tejas_isolated_* DB).
F  owner mark/unmark: staff refused, unknown id 404, both idempotent with one audit each, anonymous 401 on the test door.
G  after "Aage ke AITS hatao" (or Test account off / blocked): can the holder still open/start the already made private copy of an upcoming day?
H  the copy is not in the owner's admin set list, nor in the holder's own catalogue list; owner's start of the real upcoming paper unaffected.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/test_pass_t1_309.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from question_records_iso254 import DB, RESULTS, H, J, check, client, mkstaff  # noqa: E402
from source_hidden248 import student  # noqa: E402
from structure_iso173 import start  # noqa: E402
from test_pass309 import TP, me, setup  # noqa: E402

from tejas import structure  # noqa: E402


async def owner_controls(own, tid):
    for role in ('reviewer',):
        st, _ = await mkstaff(role, 't1' + role[:3])
        r1, r2 = await st.post(f'/api/admin/students/{tid}/test-pass'), await st.delete(f'/api/admin/students/{tid}/test-pass')
        check(f'F: {role} cannot give or take the mark', r1.status_code in (401, 403) and r2.status_code in (401, 403), (r1.status_code, r2.status_code))
    r1, r2 = await own.post('/api/admin/students/nope-xyz/test-pass'), await own.delete('/api/admin/students/nope-xyz/test-pass')
    check('F: unknown id 404 on both', r1.status_code == 404 and r2.status_code == 404, (r1.status_code, r2.status_code))
    anon = client()
    a1, a2 = await anon.get(TP), await anon.post(f'{TP}/2026-12-10')
    check('F: anonymous 401 on the test door', a1.status_code == 401 and a2.status_code == 401, (a1.status_code, a2.status_code))
    await own.post(f'/api/admin/students/{tid}/test-account')
    r1, r2 = await own.post(f'/api/admin/students/{tid}/test-pass'), await own.post(f'/api/admin/students/{tid}/test-pass')
    check('F: mark twice -> 200 twice, one audit', r1.status_code == 200 and r2.status_code == 200
          and await DB.tejas_audits.count_documents({'action': 'owner_test_pass_on', 'resource': tid}) == 1, (r1.status_code, r2.status_code))


async def after_close(own, tester, other, tid, day, sid):
    r = await tester.post(f'{TP}/{day}'); cid = J(r).get('set_id')
    check('G: copy made', r.status_code == 200 and bool(cid), r.text[:200])
    if not cid:
        return
    adm = J(await own.get('/api/admin/sets', params={'q': 'TEST'}))
    items = adm.get('items', adm if isinstance(adm, list) else [])
    check('H: copy is not in the owner admin set list', not any((x or {}).get('id') == cid for x in items), len(items))
    mine = J(await tester.get('/api/my/sets', params={'q': 'Mock'})).get('items', [])
    print('INFO holder catalogue shows copy:', any(x.get('id') == cid for x in mine), flush=True)
    check('H: another student still cannot start the real paper', (await start(other, sid)).status_code in (404, 409))
    # Close the pass, then see whether the copy itself is still reachable.
    d1, d2 = await own.delete(f'/api/admin/students/{tid}/test-pass'), await own.delete(f'/api/admin/students/{tid}/test-pass')
    check('F: unmark twice -> 200 twice, one audit', d1.status_code == 200 and d2.status_code == 200
          and await DB.tejas_audits.count_documents({'action': 'owner_test_pass_off', 'resource': tid}) == 1, (d1.status_code, d2.status_code))
    g = await tester.get(f'/api/my/sets/{cid}')
    s = await start(tester, cid)
    check('G: after "Aage ke AITS hatao" the holder can no longer open/start the upcoming-day copy',
          g.status_code == 404 and s.status_code in (403, 404, 409), (g.status_code, s.status_code, s.text[:160]))
    await own.post(f'/api/admin/students/{tid}/test-pass'); await own.delete(f'/api/admin/students/{tid}/test-account')
    rows = J(await own.get('/api/admin/students', params={'q': (await me(tester))['phone']}))['items']
    print('INFO after Test account off, directory row test_pass =', rows[0].get('test_pass') if rows else None, flush=True)
    await own.post(f'/api/admin/students/{tid}/test-account')
    check('G: re-adding only "Test account" does NOT silently re-open the pass', (await tester.get(TP)).status_code == 404,
          'test_pass flag survived Test account removal; door re-opened')
    check('I: with only "Test account" back the old copy still 404 (open)', (await tester.get(f'/api/my/sets/{cid}')).status_code == 404)
    await extra(own, tester, other, tid, cid)


async def extra(own, tester, other, tid, cid):
    # I: owner presses "Aage ke AITS" again -> door and the same copy re-open
    r = await own.post(f'/api/admin/students/{tid}/test-pass')
    g = await tester.get(f'/api/my/sets/{cid}')
    check('I: re-grant re-opens door and the same copy', r.status_code == 200 and (await tester.get(TP)).status_code == 200 and g.status_code == 200,
          (r.status_code, g.status_code))
    mine = J(await tester.get('/api/my/sets')).get('items', [])
    check('I: holder catalogue (no q) does not list the copy', not any(x.get('id') == cid for x in mine), len(mine))
    # J: another account, itself carrying both marks, still cannot open this account's copy
    oid = (await me(other))['id']
    await own.post(f'/api/admin/students/{oid}/test-account'); await own.post(f'/api/admin/students/{oid}/test-pass')
    g2, s2 = await other.get(f'/api/my/sets/{cid}'), await start(other, cid)
    check('J: other marked test account cannot open/start the copy', g2.status_code == 404 and s2.status_code in (403, 404),
          (g2.status_code, s2.status_code))
    # J2: same phone, different account id (direct isolated-DB write) -> still_holds False
    from tejas.test_pass import still_holds
    cp = await DB.tejas_sets.find_one({'id': cid}, {'_id': 0, 'test_pass': 1})
    tp = (await me(tester))['phone']
    check('J: still_holds for owner-of-copy id is True', await still_holds(cp, {'id': tid, 'phone': tp}))
    check('J: still_holds for same phone different id is False', not await still_holds(cp, {'id': oid, 'phone': tp}))
    check('J: still_holds for anonymous is False', not await still_holds(cp, None))
    # K: blocked holder loses the copy at once
    await DB.tejas_phone_profiles.update_one({'id': tid}, {'$set': {'blocked_at': 1}})
    g3 = await tester.get(f'/api/my/sets/{cid}')
    print('INFO blocked holder copy status', g3.status_code, flush=True)
    check('K: blocked holder cannot open the copy', g3.status_code in (401, 403, 404), g3.status_code)
    await DB.tejas_phone_profiles.update_one({'id': tid}, {'$set': {'blocked_at': None}})


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await structure.seed()
    try:
        own, _ = await mkstaff('owner', 'c309t1')
        day, sid = await setup(own)
        tester, other = await student(), await student()
        tid = (await me(tester))['id']
        await owner_controls(own, tid)
        if sid:
            await after_close(own, tester, other, tid, day, sid)
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [n for n, ok in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
