"""TEST-ONLY T1 adversarial (10 Dec 2026) for yaad_auto: throw-away isolated DB (dropped at the end), scripted model (no paid call).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_auto_adv_t1.py
"""
import asyncio
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaad_auto_iso1210 as B  # noqa: E402  (patches the model with the script, no real call)
from choice_iso229 import RESULTS, H, T, check  # noqa: E402

from tejas import yaad_auto as YA  # noqa: E402
from tejas import yaad_padhai as YP  # noqa: E402

SEEN, MODE = B.SEEN, B.MODE


async def runs_of(kind):
    return await T.tejas_yaad_runs.count_documents({'kind': kind})


async def approve_sample_by_hand():
    await YP.start('sample', 'owner')
    v = await B.settle()
    ids = (await T.tejas_yaad_runs.find_one({'kind': 'sample'}, sort=[('started_at', -1)]))['ids']
    await T.tejas_yaad_cards.update_many({'_id': {'$in': ids[:YP.NEED_OK]}}, {'$set': {'review': {'ok': True, 'by': 'owner', 'at': time.time()}}})
    return v


async def main():
    await B.seed()
    YP.SAMPLE, YA.NIGHT_HOUR = 12, 0
    YP.TARGET = datetime.now(UTC).date()
    from tejas import yaad_fill as YF
    from tejas import yaad_sync as YS
    await YS.sync()
    await YF.fill()
    await T.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'filled_at': time.time()}}, upsert=True)

    # A. preview + owner approved a sample by hand -> the autopilot must NOT start a full run
    await B.reset()
    YA.FULL['on'] = False
    await approve_sample_by_hand()
    n0 = len(SEEN)
    v, st = await B.tick()
    check('A preview (FULL off) + owner hand-approved sample: no full run is started by the autopilot',
          await runs_of('full') == 0 and len(SEEN) == n0, (st.get('stage'), await runs_of('full'), len(SEEN) - n0))
    YA.FULL['on'] = True

    # B. live: owner hand-approved sample before autopilot -> straight to full, no auto sample
    await B.reset()
    await approve_sample_by_hand()
    v, st = await B.tick()
    check('B owner\'s 10 Theek before autopilot: straight to full (no auto sample), judged by owner',
          await runs_of('sample') == 1 and await runs_of('full') == 1 and st.get('stage') == 'full'
          and (st.get('judged') or {}).get('by') == 'owner', (st.get('stage'), await runs_of('sample'), await runs_of('full')))

    # C. judge: fewer comparable cards than MIN_COMPARE pass as "kam data" even when all mismatch
    await B.reset()
    YA.MIN_COMPARE = 1000
    MODE['chapter'] = 'TEST other chapter'
    await YP.start('sample', 'owner')
    await B.settle()
    rid = (await T.tejas_yaad_runs.find_one({'kind': 'sample'}))['_id']
    j = await YA.judge(rid)
    ch = {c['key']: c for c in j['checks']}['chapter']
    check('C chapter mismatches but n < MIN_COMPARE: check passes ("kam data" in line? value shown)', ch['ok'] and ch['n'] > 0, (ch, j['line']))
    YA.MIN_COMPARE = 1
    j = await YA.judge(rid)
    check('C same sample with MIN_COMPARE=1: chapter check fails', not {c['key']: c for c in j['checks']}['chapter']['ok'], j['line'])
    MODE['chapter'] = B.CH

    # D. stuck: 100 ids, 6 stuck fails, 5 passes
    await B.reset()
    ids = [c['_id'] async for c in T.tejas_yaad_cards.find({}, {'_id': 1}).limit(50)]
    await T.tejas_yaad_cards.update_many({'_id': {'$in': ids}}, {'$set': {'ai_read': {'state': 'done'}}})
    fake = ids + [f'TEST_missing_{i}' for i in range(100 - len(ids))]
    await T.tejas_yaad_runs.insert_one({'_id': 'TEST_run100', 'kind': 'sample', 'ids': fake, 'state': 'done', 'started_at': 0})
    await T.tejas_yaad_cards.update_many({'_id': {'$in': ids[:6]}}, {'$set': {'ai_read': {'state': 'failed', 'why': 'TEST'}}})
    s6 = {c['key']: c for c in (await YA.judge('TEST_run100'))['checks']}['stuck']
    await T.tejas_yaad_cards.update_one({'_id': ids[0]}, {'$set': {'ai_read': {'state': 'done'}}})
    s5 = {c['key']: c for c in (await YA.judge('TEST_run100'))['checks']}['stuck']
    check('D 6 of 100 stuck fails check 4; 5 of 100 passes', not s6['ok'] and s6['value'] == 6 and s5['ok'] and s5['need'] == 5, (s6, s5))
    await T.tejas_yaad_runs.delete_one({'_id': 'TEST_run100'})

    # E. owner "Roko" during the auto sample: never resumed
    await B.reset()
    MODE['sleep'] = 0.3
    await YA.tick()
    await asyncio.sleep(0.5)
    await YP.stop('owner')
    v = await B.settle()
    MODE['sleep'] = 0.0
    await T.tejas_yaad_runs.update_one({'_id': v['run']['_id']}, {'$set': {'finished_at': time.time() - 7200}})
    n0 = len(SEEN)
    for _ in range(2):
        v, st = await B.tick()
    check('E Roko during the auto sample: stays stopped, no full run, no new sample', v['run']['state'] == 'stopped' and len(SEEN) == n0
          and await runs_of('full') == 0 and await runs_of('sample') == 1 and st.get('held') == 'owner', (v['run'].get('state'), st.get('held')))

    # F. resume keeps cap_x/pace/care; cap after an auto resume vs the original
    await B.reset()
    await T.tejas_yaad_settings.update_one({'_id': 'auto'}, {'$set': {'stage': 'full', 'passed': True, 'care': True}}, upsert=True)
    MODE['broke'] = False
    MODE['sleep'] = 0.0
    MODE['cost'] = 0.1
    # stop it via balance after a few cards
    orig = YP._may_read
    cnt = {'n': 0}

    async def flaky(r):
        cnt['n'] += 1
        if cnt['n'] == 4:
            MODE['broke'] = True
        return await orig(r)
    YP._may_read = flaky
    v, st = await B.tick()
    YP._may_read = orig
    MODE['broke'] = False
    run = await T.tejas_yaad_runs.find_one({'_id': v['run']['_id']})
    cap0 = run['estimate']['cap']
    check('F full run (care from state): stopped on balance with cap_x 1.2, pace, care', run['kind'] == 'full' and run['why'] == 'balance'
          and run['cap_x'] == 1.2 and run['pace'] is True and run['care'] is True, {k: run.get(k) for k in ('kind', 'why', 'cap_x', 'pace', 'care')})
    await T.tejas_yaad_runs.update_one({'_id': run['_id']}, {'$set': {'finished_at': time.time() - 3700}})
    MODE['cost'] = 0.0
    MODE['sleep'] = 0.2
    await YA.tick()
    await asyncio.sleep(0.1)
    r2 = await T.tejas_yaad_runs.find_one({'_id': run['_id']})
    MODE['sleep'] = 0.0
    await B.settle()
    check('F auto resume after the balance hour: same run, cap_x/pace/care kept', r2.get('resumed_at') and r2['cap_x'] == 1.2 and r2['pace'] and r2['care'],
          {k: r2.get(k) for k in ('cap_x', 'pace', 'care', 'resumed_at')})
    print(f'INFO cap before resume {cap0}, after resume {r2["estimate"]["cap"]}, spent before {run.get("cost")}')
    check('F resumed cap never above the original 1.2x estimate (cap not re-based upward on resume)', r2['estimate']['cap'] <= cap0 + 1e-6,
          (cap0, r2['estimate']['cap'], run.get('cost')))

    # G. aits_writing boundaries
    day = datetime.now(YA.IST).date().isoformat()
    yday = (datetime.now(YA.IST).date() - timedelta(days=1)).isoformat()
    await T.tejas_sets.insert_many([B.tset('TEST_aits_t', 'mock', [], series_id='x', series_date=day),
                                    B.tset('TEST_aits_y', 'mock', [], series_id='x', series_date=yday),
                                    B.tset('TEST_noseries', 'mock', [], series_date=day)])

    async def cnt_with(rows):
        await T.tejas_attempts.delete_many({'id': {'$regex': '^TEST_g'}})
        if rows:
            await T.tejas_attempts.insert_many(rows)
        YP._seen['at'] = -1e9
        return await YP.aits_writing()
    mk = lambda i, sid='TEST_aits_t', st='active', ago=60: {'id': f'TEST_g{sid}{i}', 'set_id': sid, 'status': st, 'user_id': f'u{i}', 'started_at': time.time() - ago}  # noqa: E731
    n19 = await cnt_with([mk(i) for i in range(19)])
    n_old = await cnt_with([mk(i) for i in range(10)] + [mk(i + 50, ago=5 * 3600) for i in range(15)])
    n_y = await cnt_with([mk(i, 'TEST_aits_y') for i in range(25)])
    n_ns = await cnt_with([mk(i, 'TEST_noseries') for i in range(25)])
    n_sub = await cnt_with([mk(i, st='submitted') for i in range(25)])
    check('G aits_writing counts only active, <4h, today IST, series sets', (n19, n_old, n_y, n_ns, n_sub) == (19, 10, 0, 0, 0), (n19, n_old, n_y, n_ns, n_sub))
    await cnt_with([mk(i) for i in range(19)])

    class R(dict):
        pass
    try:
        await YP._may_read({'pace': False})
        ok19 = True
    except Exception:  # noqa: BLE001
        ok19 = False
    await cnt_with([mk(i) for i in range(20)])
    try:
        await YP._may_read({'pace': False})
        p20 = False
    except Exception as e:  # noqa: BLE001
        p20 = 'AITS' in str(e)
    check('G _may_read: 19 writing reads on, 20 pauses with the AITS reason', ok19 and p20, (ok19, p20))
    await cnt_with([])

    # H. share_today math
    YP.TARGET = datetime.now(UTC).date() + timedelta(days=4)
    done, share = await YP.share_today()
    todo = await T.tejas_yaad_cards.count_documents(YP.TODO)
    check('H share_today = ceil((todo + read today)/days to target incl. today)', share == -(-(todo + done) // 5), (done, share, todo))
    YP.TARGET = datetime.now(UTC).date() - timedelta(days=3)
    done, share = await YP.share_today()
    check('H past the target: the share is everything left (days floors at 1)', share == todo + done, (done, share, todo))
    YP.TARGET = datetime.now(UTC).date()

    # I. tick never raises; respects the lock
    real = YP.view

    async def boom():
        raise RuntimeError('TEST boom')
    YP.view = boom
    try:
        await YA.tick()
        raised = False
    except Exception:  # noqa: BLE001
        raised = True
    YP.view = real
    lk = await T.tejas_locks.find_one({'_id': YA.LOCK}) if hasattr(T, 'tejas_locks') else None
    token = await YA.S.take(YA.LOCK, 60)
    check('I tick swallows an internal error and releases its lock', not raised and bool(token), (raised, lk))
    if token:
        await YA.S.release(YA.LOCK, token)

    # J. night reset only once per IST day
    await B.reset()
    c = await T.tejas_yaad_cards.find_one({})
    await T.tejas_yaad_cards.update_one({'_id': c['_id']}, {'$set': {'ai_read': {'state': 'failed', 'why': 'TEST'}, 'ai_nights': 2}})
    await YA._night({'night': '2000-01-01'})
    st = await YA.state()
    c1 = await T.tejas_yaad_cards.find_one({'_id': c['_id']})
    await T.tejas_yaad_cards.update_one({'_id': c['_id']}, {'$set': {'ai_read': {'state': 'failed', 'why': 'TEST'}}})
    await YA._night(st)
    c2 = await T.tejas_yaad_cards.find_one({'_id': c['_id']})
    check('J night: back in line once (nights 2->3), same IST day not again; night stamped IST date',
          'ai_read' not in c1 and c1['ai_nights'] == 3 and c2['ai_read']['state'] == 'failed' and st.get('night') == datetime.now(YA.IST).date().isoformat(),
          (c1.get('ai_nights'), c2.get('ai_read'), st.get('night')))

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
