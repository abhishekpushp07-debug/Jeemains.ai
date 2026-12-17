"""TEST-ONLY Phase 103b E (JRN-564): delete → old PIN refused → owner "Wapas lao" → the same student signs in again and his results are intact.
Disposable tejas_isolated_* DB, dropped at the end. Run: cd /app/backend && python tests/account_iso103b.py"""
import asyncio, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g5_accounts_iso43 as G  # noqa: E402
from g5_accounts_iso43 import H, check, RESULTS, mkstaff, mkset, signup, signin, me, num, DB, DEL, PIN  # noqa: E402
from tejas import structure, analysis_api as AA  # noqa: E402


async def clear_limits():
    for coll in await DB.list_collection_names():
        if 'wrong' in coll or 'limit' in coll:
            await DB[coll].delete_many({})


async def main():
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own103b')
    set_id = await mkset('a103b', exam='NEET UG')
    ph = num(); c, r = await signup(ph); sid = me(r)['id']
    assert (await c.put('/api/profile/display-name', json={'name': 'TEST Riya'})).status_code == 200
    r = await c.post(f'/api/sets/{set_id}/start', json={'start_key': 'TEST-a103b-k', 'device_checked': True}); j = r.json(); aid = ((j.get('data') or j).get('attempt') or j.get('data') or j).get('id')
    await c.post(f'/api/attempts/{aid}/begin', json={})
    r2 = await c.post(f'/api/attempts/{aid}/submit', json={})
    check('JRN-564 set-up: the TEST student takes and submits one paper', bool(aid) and r2.status_code in (200, 202) and 'receipt' in r2.text, (r.text[:160], r2.text[:160]))
    before = await c.get(f'/api/attempts/{aid}')
    r = await c.post(DEL, json={'pin': PIN, 'reason': 'privacy'})
    p = await DB.tejas_phone_profiles.find_one({'id': sid})
    check('JRN-564 delete with the PIN: 200 with the 30-day message', r.status_code == 200 and '30 din' in r.text, r.text[:160])
    check('JRN-564 after delete: marked deleted and the name leaves the board (privacy note)', bool(p.get('deleted_at')) and 'TEST Riya' not in str(await AA.names_for([sid])))
    check('JRN-564 after delete: the old session is gone', not me(await c.get('/api/auth/session')).get('id'))
    _, r = await signin(ph)
    check('JRN-564 the old PIN is refused ("delete ho chuka")', r.status_code == 403 and 'delete' in r.text, r.text[:120])
    r = await own.post(f'/api/admin/students/{sid}/restore')
    check('JRN-564 the owner\'s "Wapas lao" restores it', r.status_code == 200, r.text[:160])
    await clear_limits()
    c2, r = await signin(ph)
    check('JRN-564 the student signs in again with the same PIN, same student id', r.status_code == 200 and me(r).get('id') == sid, r.text[:160])
    after = await c2.get(f'/api/attempts/{aid}')
    def core(x):
        d = dict(x.json().get('data') or {}); d.pop('server_now', None); sol = d.pop('solution', None)
        return d, sorted(sol) if isinstance(sol, dict) else type(sol).__name__
    check('JRN-564 his result is intact (same attempt, answers and score before delete and after restore; only the clock and the per-request solution block differ, its fields are the same)',
          before.status_code == after.status_code == 200 and core(before) == core(after), (before.status_code, after.status_code))
    p = await DB.tejas_phone_profiles.find_one({'id': sid})
    check('JRN-564 name and number are back, the purge is cancelled', p.get('display_name') == 'TEST Riya' and p.get('phone') != 'deleted:' + sid and not p.get('deleted_at'))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        for r in bad:
            print('FAIL', r[0], r[2:] if len(r) > 2 else '', flush=True)
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    _ = time
    asyncio.run(run())
