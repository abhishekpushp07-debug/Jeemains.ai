"""TEST-ONLY 10 Dec 2026: the owner's "Padhai" switch (always there; Off = nothing read, nothing starts by itself) and one toggle per type
(read / not read). Throw-away isolated DB (dropped at the end), scripted model (no paid call).
Proves: Off by default (no cards built, no run, buttons refused); On through the owner's route (audited) starts the no-hands reading
at once; Off during a run stops it before the next card (nothing read after), no upkeep, tick or resume restarts it; On again carries
the same run on; "Roko" then Off -> On carries on too; a type "na padho" is never read (sample and full), a card also in a wanted
type is; the per-type counts and prices; only the owner; bad bodies 422; "AI wale level aur tags" waits while a type is left aside.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_control_iso1210.py
"""
import asyncio
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaad_auto_iso1210 as B  # noqa: E402  (patches the model with the script, no real call)
from choice_iso229 import RESULTS, H, T, check, staff, student  # noqa: E402

from tejas import yaad_auto as YA  # noqa: E402
from tejas import yaad_padhai as YP  # noqa: E402

SEEN, MODE = B.SEEN, B.MODE
P = '/api/admin/matched/yaad/padhai'


async def sections_read():
    out = set()
    async for c in T.tejas_yaad_cards.find({'ai_read.state': 'done'}, {'sections': 1}):
        out.add(tuple(c['sections']))
    return out


async def carried_on(rid):
    """The switch's own tick runs beside the route: wait for it to pick the run up, then for the run to end."""
    for _ in range(50):
        if (await T.tejas_yaad_runs.find_one({'_id': rid}, {'state': 1}))['state'] != 'stopped':
            break
        await asyncio.sleep(0.1)
    return await B.settle()


async def main():
    await B.seed()
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$unset': {'on': ''}})   # a fresh site: the switch never touched
    await T.tejas_sets.insert_one(B.tset('TEST_M2', 'mock', [B.q('TEST_P1-q1', 1, 'Chemistry', B.CH)]))   # same question as a PYQ one: 2 types
    YP.SAMPLE, YA.MIN_COMPARE, YA.NIGHT_HOUR = 6, 1, 0
    YP.TARGET = datetime.now(UTC).date()
    YA.FULL['on'] = True
    own, riya = await staff('owner'), await student('9' + str(int(time.time() * 1000))[-9:])

    await YA.tick()
    v = (await own.get(P)).json()
    check('a fresh site: "Padhai" Band; the tick does nothing (no free cards, no run)', v['control']['on'] is False and v['auto']['on'] is False
          and await T.tejas_yaad_cards.count_documents({}) == 0 and await T.tejas_yaad_runs.count_documents({}) == 0 and not SEEN, v['control'])
    from tejas import yaad_fill as YF
    from tejas import yaad_sync as YS
    await YS.sync()
    await YF.fill()
    r = await own.post(P + '/start', json={'kind': 'sample', 'confirm': True})
    check('Band: the owner\'s own "Sample" refused with the reason (409)', r.status_code == 409 and 'Padhai band' in r.text and not SEEN, r.text[:200])
    await YP.resume()
    check('Band: the upkeep\'s resume does nothing', await T.tejas_yaad_runs.count_documents({}) == 0)

    v = (await own.get(P)).json()['control']
    t = {x['name']: x for x in v['types']}
    check('every type listed with its cards still to read and their price; all "padho" at first', [x['name'] for x in v['types']] ==
          ['AITS', 'PYQ', 'High Chance', 'Chapter-wise', 'Bloodline', 'Wing Fire', 'Mocks'] and all(x['read'] for x in v['types'])
          and t['PYQ']['left'] == 17 and t['Mocks']['left'] == 15 and t['High Chance']['left'] == 8 and t['AITS']['left'] == 0
          and v['left'] == 53 and abs(t['PYQ']['cost'] - 17 * 0.12) < 0.01, v)
    r = await own.put(P + '/control', json={'section': 'Mocks', 'read': False})
    v = r.json()['control']
    check('"Mocks: na padho": saved, its row off, the total drops to cards in wanted types (the shared card stays: it is a PYQ too)',
          r.status_code == 200 and not {x['name']: x for x in v['types']}['Mocks']['read'] and v['left'] == 39 and 'nahi padha' in r.json()['message'], v)
    check('only the owner (a student: 403); a bad type or a mixed body: 422', (await riya.put(P + '/control', json={'on': True})).status_code == 403
          and (await own.put(P + '/control', json={'section': 'Notes', 'read': True})).status_code == 422
          and (await own.put(P + '/control', json={'on': True, 'section': 'PYQ', 'read': True})).status_code == 422
          and (await own.put(P + '/control', json={})).status_code == 422 and (await own.put(P + '/control', json={'section': 'PYQ'})).status_code == 422)

    # On: the no-hands reading starts at once
    MODE['sleep'] = 0.25
    r = await own.put(P + '/control', json={'on': True})
    check('"Padhai" On through the owner\'s route: saved, audited, the reading begins at once (no wait for the upkeep)', r.status_code == 200 and r.json()['control']['on']
          and await T.tejas_audits.count_documents({'action': 'Matched Yaad reading control'}) == 2, r.text[:200])
    for _ in range(60):
        if SEEN:
            break
        await asyncio.sleep(0.1)
    run = await T.tejas_yaad_runs.find_one({'kind': 'sample'})
    mocks_only = {c['_id'] async for c in T.tejas_yaad_cards.find({'sections': ['Mocks']}, {'_id': 1})}
    check('the sample has no card that is only a Mock', run and not mocks_only & set(run['ids']) and len(run['ids']) == 6, run and run['ids'])

    # Off during the run: stops before the next card
    await asyncio.sleep(0.3)
    await own.put(P + '/control', json={'on': False})
    v = await B.settle()
    n0 = len(SEEN)
    check('Off during the run: it stops before the next card ("off"), what was read is kept', v['run']['state'] == 'stopped' and v['run']['why'] == 'off'
          and 0 < v['run']['read'] < 6, v['run'])
    await T.tejas_yaad_runs.update_one({'_id': v['run']['_id']}, {'$set': {'finished_at': time.time() - 7200}})
    await YA.tick()
    await YP.resume()
    await asyncio.sleep(0.5)
    check('Off: no tick, no upkeep resume restarts it (an hour later too)', len(SEEN) == n0 and (await YP.view())['run']['state'] == 'stopped')

    # On again: the same run carries on, then the full run of the wanted types only
    MODE['sleep'] = 0.0
    await own.put(P + '/control', json={'on': True})
    v = await carried_on(run['_id'])
    st = await YA.state()
    check('On again: the same sample carried on to its end', (await T.tejas_yaad_runs.find_one({'_id': run['_id']}))['state'] == 'done', v['run'])
    await YA.tick()
    await B.settle()
    await YA.tick()
    v = await B.settle()
    st = await YA.state()
    left = await T.tejas_yaad_cards.count_documents(YP.TODO)
    check('passed: the full run read every wanted card; the Mocks-only cards wait; the shared PYQ+Mock card was read', st.get('passed') is True
          and (await T.tejas_yaad_cards.find_one({'sections': ['PYQ', 'Mocks']}))['ai_read']['state'] == 'done'
          and ('Mocks',) not in await sections_read() and left == len(mocks_only) and v['control']['left'] == 0, (st.get('stage'), left, len(mocks_only)))
    flag = await T.tejas_site_flags.find_one({'_id': 'card_ai_students'})
    check('"AI wale level aur tags students ko" waits while a type is left aside', not (flag or {}).get('on') and not st.get('students_on_at'), (flag, st.get('stage')))

    # "Mocks: padho" again: read by themselves; then everything read -> the students' switch
    await own.put(P + '/control', json={'section': 'Mocks', 'read': True})
    await YA.tick()
    v = await B.settle()
    await YA.tick()
    flag = await T.tejas_site_flags.find_one({'_id': 'card_ai_students'}) or {}
    check('"Mocks: padho": its cards read by themselves; all read: the students\' switch On once', await T.tejas_yaad_cards.count_documents(YP.TODO) == 0
          and ('Mocks',) in await sections_read() and flag.get('on') is True, (v['run'], flag))

    # "Roko", then the switch Off and On: carries on
    await T.tejas_sets.insert_one(B.tset('TEST_P9', 'pyq', [B.q(f'TEST_P9-q{i}', i, 'Physics', B.CH) for i in range(1, 6)]))
    await YS.sync()
    await YF.fill()
    MODE['sleep'] = 0.3
    await YA.tick()
    await asyncio.sleep(0.4)
    await own.post(P + '/stop', json={})
    v = await B.settle()
    check('"Roko": stopped ("owner")', v['run']['state'] == 'stopped' and v['run']['why'] == 'owner', v['run'])
    await YA.tick()
    n0 = len(SEEN)
    check('"Roko" stays without the switch', len(SEEN) == n0)
    MODE['sleep'] = 0.0
    await own.put(P + '/control', json={'on': False})
    await asyncio.sleep(0.05)
    await own.put(P + '/control', json={'on': True})
    v = await carried_on(v['run']['_id'])
    check('"Padhai" Off then On after "Roko": the owner\'s go, it carries on to the end', v['run']['state'] == 'done' and v['todo'] == 0, v['run'])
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
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
