"""TEST-ONLY T1 adversarial 10 Dec 2026: the "Padhai" master switch + per-type read toggles (yaad_padhai.control / yaad_auto).
Throw-away isolated DB (dropped at the end), scripted model (yaad_auto_iso1210 as B: no paid call).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_control_adv_t1.py
"""
import asyncio
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaad_auto_iso1210 as B  # noqa: E402
from choice_iso229 import RESULTS, H, T, check, staff, student  # noqa: E402

from tejas import yaad_auto as YA  # noqa: E402
from tejas import yaad_fill as YF  # noqa: E402
from tejas import yaad_padhai as YP  # noqa: E402
from tejas import yaad_sync as YS  # noqa: E402

SEEN, MODE = B.SEEN, B.MODE
P = '/api/admin/matched/yaad/padhai'
ALL = ['AITS', 'PYQ', 'High Chance', 'Chapter-wise', 'Bloodline', 'Wing Fire', 'Mocks']


def aits(n):
    YP._seen.update(at=time.monotonic() + 3600, n=n)   # students writing today's AITS (cached a minute; kept for the test)


async def fresh(on=True):
    await B.settle()
    await B.reset()
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'on': on}})
    aits(0)


async def mocks_only():
    return {c['_id'] async for c in T.tejas_yaad_cards.find({'sections': ['Mocks']}, {'_id': 1})}


async def main():
    await B.seed()
    await T.tejas_sets.insert_one(B.tset('TEST_M2', 'mock', [B.q('TEST_P1-q1', 1, 'Chemistry', B.CH)]))
    YP.SAMPLE, YA.MIN_COMPARE, YA.NIGHT_HOUR = 6, 1, 0
    YP.TARGET = datetime.now(UTC).date()
    YA.FULL['on'] = True
    await YS.sync()
    await YF.fill()
    own, riya, teach = await staff('owner'), await student('9' + str(int(time.time() * 1000))[-9:]), await staff('reviewer')

    # 1. all types off -> autopilot does not start; then all on again -> the sample must still start
    await fresh()
    for s in ALL:
        await own.put(P + '/control', json={'section': s, 'read': False})
    r = await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    check('all types off: owner Sample refused "Padhne ko koi card nahi" (409), no run', r.status_code == 409 and 'koi card nahi' in r.text
          and await T.tejas_yaad_runs.count_documents({}) == 0, r.text[:200])
    await YA.tick()
    st = await YA.state()
    check('all types off + On: the tick starts no run, writes no error', await T.tejas_yaad_runs.count_documents({}) == 0 and 'Pehle' not in (st.get('note') or ''),
          (st.get('stage'), st.get('note')))
    stage_after_all_off = st.get('stage')
    for s in ALL:
        await own.put(P + '/control', json={'section': s, 'read': True})
    await YA.tick()
    await asyncio.sleep(0.3)
    st = await YA.state()
    run = await T.tejas_yaad_runs.find_one({})
    check('BUG? types back on after "all off": the autopilot still begins with its sample (not stuck at stage done)',
          run is not None and run.get('kind') == 'sample', (stage_after_all_off, st.get('stage'), st.get('note'), run and run.get('kind')))

    # 2. Off while a run is paused (AITS busy) -> YP.resume never resumes, the tick neither
    await fresh()
    aits(50)
    r = await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    v = await B.settle()
    check('AITS busy: the owner sample pauses at once (no card read)', r.status_code == 200 and v['run']['state'] == 'paused' and not SEEN, (r.status_code, v['run']))
    await own.put(P + '/control', json={'on': False})
    aits(0)
    await YP.resume()
    await YA.tick()
    await asyncio.sleep(0.4)
    v = await YP.view()
    check('Off while paused: resume and tick never carry it on (crowd gone)', v['run']['state'] == 'paused' and not SEEN, v['run'])
    r = await own.post(P + '/start', json={'kind': 'resume', 'confirm': True})
    check('Off: the owner "Aage chalao" refused 409 Padhai band', r.status_code == 409 and 'Padhai band' in r.text, (r.status_code, r.text[:150]))
    await own.put(P + '/control', json={'on': True})
    await asyncio.sleep(0.3)
    await YP.resume()
    v = await B.settle()
    check('On again: the paused run carries on through the upkeep resume to done', v['run']['state'] == 'done' and len(SEEN) == 6, v['run'])

    # 3. a type toggled off mid-run: its remaining cards skipped in that run, not read
    await fresh()
    MODE['sleep'] = 0.3
    YP.SAMPLE = 30
    r = await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    rid = r.json()['run']['_id']
    ids = (await T.tejas_yaad_runs.find_one({'_id': rid}))['ids']
    mo = await mocks_only()
    await asyncio.sleep(0.5)
    await own.put(P + '/control', json={'section': 'Mocks', 'read': False})
    t_off = time.time()
    v = await B.settle()
    MODE['sleep'] = 0.0
    late = await T.tejas_yaad_cards.count_documents({'_id': {'$in': list(mo)}, 'ai_read.at': {'$gt': t_off + 0.5}})
    left_mo = await T.tejas_yaad_cards.count_documents({'_id': {'$in': [i for i in ids if i in mo]}, 'ai_read': {'$exists': False}})
    check('Mocks off mid-run: no Mocks-only card read after the toggle; some stay unread; run ends done', late == 0 and left_mo > 0
          and v['run']['state'] == 'done', (late, left_mo, v['run']['state'], v['run'].get('read')))
    YP.SAMPLE = 6

    # 4. On with everything skipped -> no run, no error (On route)
    await fresh(on=False)
    for s in ALL:
        await own.put(P + '/control', json={'section': s, 'read': False})
    r = await own.put(P + '/control', json={'on': True})
    await asyncio.sleep(0.5)
    check('On with every type skipped: 200, no run, control.left 0', r.status_code == 200 and await T.tejas_yaad_runs.count_documents({}) == 0
          and r.json()['control']['left'] == 0, r.text[:200])

    # 5. a cap stop is never carried on by turning On
    await fresh()
    MODE['cost'] = 50.0
    await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    v = await B.settle()
    MODE['cost'] = 0.1
    n0 = len(SEEN)
    check('money stop: run stopped why=cap', v['run']['state'] == 'stopped' and v['run']['why'] == 'cap', v['run'])
    await own.put(P + '/control', json={'on': False})
    await own.put(P + '/control', json={'on': True})
    await asyncio.sleep(0.6)
    await YA.tick()
    await YP.resume()
    v = await B.settle()
    check('cap stop: Off -> On, tick, resume never carry it on', v['run']['state'] == 'stopped' and v['run']['why'] == 'cap' and len(SEEN) == n0, v['run'])

    # 6. owner's retry respects skipped types
    await fresh()
    mo = list(await mocks_only())[:3]
    pyq = [c['_id'] async for c in T.tejas_yaad_cards.find({'sections': ['PYQ']}, {'_id': 1}).limit(2)]
    await T.tejas_yaad_cards.update_many({'_id': {'$in': mo + pyq}}, {'$set': {'ai_read': {'state': 'failed', 'why': 'TEST', 'at': time.time()}}})
    # retry needs a sample? it does not: only Band + filled_at
    await own.put(P + '/control', json={'section': 'Mocks', 'read': False})
    r = await own.post(P + '/retry', json={'ids': mo})
    check('retry of only skipped-type cards: 409 "koi card nahi", their failed state kept', r.status_code == 409 and
          await T.tejas_yaad_cards.count_documents({'_id': {'$in': mo}, 'ai_read.state': 'failed'}) == 3, (r.status_code, r.text[:150]))
    r = await own.post(P + '/retry', json={})
    v = await B.settle()
    run = await T.tejas_yaad_runs.find_one({'kind': 'retry'})
    check('retry all: only the wanted (PYQ) cards re-read; the Mocks ones stay failed', r.status_code == 200 and run and sorted(run['ids']) == sorted(pyq)
          and await T.tejas_yaad_cards.count_documents({'_id': {'$in': mo}, 'ai_read.state': 'failed'}) == 3, (r.status_code, run and run['ids']))

    # 7. route body validation, roles, audit row per change
    a0 = await T.tejas_audits.count_documents({'action': 'Matched Yaad reading control'})
    bad = [{'on': 'yes'}, {'on': 1}, {'on': True, 'x': 1}, {'section': 'Mocks', 'read': 'no'}, {'read': True}, {'section': 'mocks', 'read': True},
           {'on': True, 'read': True}, {'on': None}]
    codes = [(await own.put(P + '/control', json=b)).status_code for b in bad]
    check('control: bad bodies all 422 (string/int bool, extra key, read alone, lowercase type, on+read, null)', all(c == 422 for c in codes), codes)
    cs = [(await riya.put(P + '/control', json={'on': False})).status_code, (await teach.put(P + '/control', json={'section': 'PYQ', 'read': False})).status_code]
    check('student and reviewer (staff, not owner): 403', cs == [403, 403], cs)
    a1 = await T.tejas_audits.count_documents({'action': 'Matched Yaad reading control'})
    await own.put(P + '/control', json={'section': 'PYQ', 'read': False})
    await own.put(P + '/control', json={'section': 'PYQ', 'read': True})
    await own.put(P + '/control', json={'on': False})
    a2 = await T.tejas_audits.count_documents({'action': 'Matched Yaad reading control'})
    check('audit: none for refused bodies, one row per accepted change', a1 == a0 and a2 == a1 + 3, (a0, a1, a2))

    # 8. share_today and the status card counts respect skipped types
    await fresh()
    await own.put(P + '/control', json={'section': 'Mocks', 'read': False})
    want = await T.tejas_yaad_cards.count_documents(YP.todo_of(['Mocks']))
    allc = await T.tejas_yaad_cards.count_documents(YP.TODO)
    done, share = await YP.share_today()
    av = await YA.view()
    vv = (await own.get(P)).json()
    check('share_today, YA.view cards.left and padhai todo all count only wanted types', want < allc and share == want and av['cards']['left'] == want
          and vv['todo'] == want and vv['control']['left'] == want, (want, allc, share, av['cards']['left'], vv['todo']))

    # 9. concurrent On/Off flips: never two runs at once
    await fresh(on=False)
    MODE['sleep'] = 0.15
    flips = [{'on': i % 2 == 0} for i in range(9)]   # ends On
    rs = await asyncio.gather(*[own.put(P + '/control', json=b) for b in flips])
    await asyncio.gather(*[YA.tick() for _ in range(3)], YP.resume())
    await asyncio.sleep(0.5)
    running = await T.tejas_yaad_runs.count_documents({'state': 'running'})
    total = await T.tejas_yaad_runs.count_documents({})
    v = await B.settle()
    MODE['sleep'] = 0.0
    on_final = (await YP.control())[0]
    check('concurrent flips: all 200, at most one run made / running', all(r.status_code == 200 for r in rs) and running <= 1 and total <= 1,
          (running, total, on_final, [r.status_code for r in rs]))

    # 10. Roko then re-send On while already On (no Off): does it carry the owner's Roko on?
    await fresh()
    MODE['sleep'] = 0.3
    await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    await asyncio.sleep(0.4)
    await own.post(P + '/stop', json={})
    v = await B.settle()
    MODE['sleep'] = 0.0
    n0 = len(SEEN)
    await own.put(P + '/control', json={'on': True})
    await asyncio.sleep(0.8)
    v2 = await B.settle()
    print(f'INFO Roko then On (already On): before {v["run"]["why"]}/{n0} -> after {v2["run"]["state"]}/{len(SEEN)}')
    check('Roko stopped owner', v['run']['why'] == 'owner', v['run'])

    check('no real model call at all', not B.REAL, len(B.REAL))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
