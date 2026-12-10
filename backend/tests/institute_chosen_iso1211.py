"""TEST-ONLY 11 Dec 2026 (India): Run Your Institute hidden from students, open only for chosen phone numbers (the owner: 7004186276),
and back for everyone with one Super Admin choice. Disposable DB (only this run's test DB is dropped at the end).
Run: cd /app/backend && python tests/institute_chosen_iso1211.py"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from tejas import institute, switches_once as SW  # noqa: E402
from tejas.institute import inst_store as S  # noqa: E402

PUT = '/api/admin/institutes/settings'
BASE = {'drive_gb': 2.0, 'ai_pages_month': 0, 'students_max': None}


async def sees(c):
    """(top bar open, its own institutes list answers, a new institute can be made)"""
    st = body(await c.get('/api/institutes/state'))['open']
    return st, (await c.get('/api/institutes/mine')).status_code


async def main():
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, a_ph = await user('7004186276')
    b, b_id, b_ph = await user()
    iid = body(await b.post('/api/institutes', json={'name': 'Kota Rise', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    check('while open for everyone: a student made an institute', bool(iid))

    check('the one-time hide: done once at the server start', await SW.chosen_once() is True and await SW.chosen_once() is False)
    S.forget()
    s = body(await own.get('/api/admin/institutes/overview'))['settings']
    check('Super Admin shows "Chosen numbers" with the owner\'s number', s['mode'] == 'chosen' and s['phones'] == ['7004186276'], s)
    check("the owner's number: the top bar item and his institutes open", await sees(a) == (True, 200), await sees(a))
    check('any other student: no top bar item, the section answers Not found (404)', await sees(b) == (False, 404), await sees(b))
    check('...not even the institute he made while it was open, nor a new one (404); nothing deleted',
          (await b.get(f'/api/institutes/{iid}')).status_code == 404 and (await b.post('/api/institutes', json={'name': 'Again', 'city': 'Kota', 'exams': ['JEE Main']})).status_code == 404
          and await S.institutes.count_documents({'id': iid, 'status': 'active'}) == 1)
    anon = P.client()
    check('a visitor not signed in: closed', body(await anon.get('/api/institutes/state'))['open'] is False)
    check('Super Admin still lists every institute', any(x['id'] == iid for x in body(await own.get('/api/admin/institutes'))['items']))

    r = await own.put(PUT, json={**BASE, 'mode': 'chosen', 'drive_gb': 3.0})
    S.forget()
    s = body(await own.get('/api/admin/institutes/overview'))['settings']
    check('saving other settings without numbers keeps the list', r.status_code == 200 and s['phones'] == ['7004186276'] and s['drive_gb'] == 3.0, s)
    r = await own.put(PUT, json={**BASE, 'mode': 'chosen', 'phones': ['7004186276', b_ph, b_ph]})
    S.forget()
    check('adding a number: saved once each, he sees it now', r.status_code == 200 and body(r)['settings']['phones'] == sorted({'7004186276', b_ph})
          and await sees(b) == (True, 200), r.text[:200])
    check('"Chosen numbers" with no number: 422', (await own.put(PUT, json={**BASE, 'mode': 'chosen', 'phones': []})).status_code == 422)
    check('a number that is not 10 digits: 422', (await own.put(PUT, json={**BASE, 'mode': 'chosen', 'phones': ['12345']})).status_code == 422)
    check('a student cannot change it (403/401)', (await a.put(PUT, json={**BASE, 'mode': 'all'})).status_code in (401, 403))
    await own.put(PUT, json={**BASE, 'mode': 'chosen', 'phones': ['7004186276']})
    S.forget()
    check('number taken off: closed for him again', await sees(b) == (False, 404))

    await P.mode(own, 'all')
    S.forget()
    check('"Everyone": open for all again, his institute back as it was', await sees(b) == (True, 200) and (await b.get(f'/api/institutes/{iid}')).status_code == 200)
    check('a later start never hides it again', await SW.chosen_once() is False and (await S.settings(fresh=True))['mode'] == 'all')


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


asyncio.run(run())
