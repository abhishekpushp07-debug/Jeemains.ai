"""TEST-ONLY Phase 96 (REQ-524…533; JRN-469…473, 476): the live board on a disposable NEET DB, against a full computation from the attempts.
One 180-question TEST paper, N students (default 300; pass 1000 for the full proof) with many tied scores, an owner who sits it (staff), a test
account, a key correction (v1 → v2) with students before and after it, and the regrade. "Truth" is computed here from the attempts alone
(first released attempt per student, latest-key score, staff / test accounts out, 1 + number of better scores). Checks:
- every board (rows, around, you, n), Compare with a student and the result's place: live == truth, and == the old per-request path on fresh stats
- 50 more students graded one by one: the counts move by exactly that one entry each time, places == truth after each
- the key correction: halfway through the regrade every board is the old one, unchanged; when it ends all switch at once, places == truth (v2)
- a series day sealed before release, correct after; no phone / PIN / session in a board; the owner's checker 0 differences, a student 403
- cache off / counts lost: still correct (the old way, then rebuilt); CPU and DB ops of a middle student's warm board read
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/board_live_iso96.py [N]"""
import asyncio, json, os, random, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from key_latest_iso46 import paper  # noqa: E402
from answer_batch_iso94 import student, start, BH, body  # noqa: E402
from tejas import structure, exam_site, test_accounts, class_stats, board_live, corrections  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
REPORT = {}


def item(qid, v):
    return {'question_id': qid, 'value': v, 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())}


async def sit(sid, k, w, c=None, series=False):
    """k correct then w wrong answers (score 4k − w): few distinct scores, so many ties."""
    c = c or await student()
    a = await start(c, sid)
    qs = (await H.TDB.tejas_sets.find_one({'id': sid}, {'questions': 1}))['questions']
    items = [item(q['id'], q['answer']) for q in qs[:k]] + [item(q['id'], 'ABCD'[('ABCD'.index(q['answer']) + 1) % 4]) for q in qs[k:k + w]]
    if items:
        r = await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': items}, headers=BH)
        assert r.status_code == 200, r.text
    if series:
        await H.TDB.tejas_attempts.update_one({'id': a['id']}, {'$set': {'mode': 'series_live', 'competition_end': time.time() + 3600}})
    r = await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
    assert r.status_code in (200, 202), r.text
    d = await H.TDB.tejas_attempts.find_one({'id': a['id']}, {'user_id': 1})
    return {'c': c, 'aid': a['id'], 'uid': d['user_id'], 'test': False}


async def truth(sid, viewer=None):
    """From the attempts alone: (n, place(score), order of handles)."""
    staff = set(await H.TDB.tejas_users.distinct('id'))
    tests = set(await test_accounts.ids()) - ({viewer} if viewer else set())
    first = {}
    async for a in H.TDB.tejas_attempts.find({'set_id': sid, 'status': 'completed', 'mode': 'practice'}, {'user_id': 1, 'submitted_at': 1, 'summary': 1}):
        if a['user_id'] in staff or a['user_id'] in tests:
            continue
        if a['user_id'] not in first or a['submitted_at'] < first[a['user_id']]['submitted_at']:
            first[a['user_id']] = a
    scores = [a['summary']['score'] for a in first.values()]
    order = [class_stats.handle(sid, u) for u, a in sorted(first.items(), key=lambda x: (-x[1]['summary']['score'], x[1]['submitted_at']))]
    return len(scores), (lambda s: 1 + sum(1 for x in scores if x > s)), order, {class_stats.handle(sid, u): a['summary']['score'] for u, a in first.items()}


async def board(c, aid, q=''):
    for _ in range(60):
        r = await c.get(f'/api/attempts/{aid}/leaderboard' + (f'?q={q}' if q else ''))
        lb = body(r)
        if lb.get('state') == 'ready':
            return lb
        await asyncio.sleep(0.3)
    return lb


def strip(lb):
    return json.dumps(lb, sort_keys=True)


async def agree(sid, viewers, label):
    """Every board of these viewers against the truth."""
    bad = []
    for v in viewers:
        n, place, order, by = await truth(sid, v['uid'] if v['test'] else None)
        lb = await board(v['c'], v['aid'])
        rows = lb.get('rows') or []
        if lb.get('n') != n:
            bad.append(('n', v['aid'][:6], lb.get('n'), n))
        for r in rows + (lb.get('around') or []) + ([lb['you']] if lb.get('you') else []):
            if r['rank'] != place(r['score']) or by.get(r['handle']) != r['score']:
                bad.append(('place', v['aid'][:6], r['handle'][:6], r['score'], r['rank'], place(r['score'])))
                break
        if [r['handle'] for r in rows] != order[:50]:
            bad.append(('order', v['aid'][:6]))
    check(f'{label}: {len(viewers)} boards == the full computation (n, places, ties, order, you, around)', not bad, bad[:4])
    return not bad


async def fresh_stats(cid):
    """The class statistics rebuilt now (what the old path reads its places from)."""
    jid = 'p96-cs-' + uuid.uuid4().hex[:6]
    await H.TDB.tejas_jobs.insert_one({'id': jid, 'kind': 'class_stats', 'status': 'running', 'lease': 'L96', 'lease_until': time.time() + 600, 'payload': {'cohort_id': cid}})
    await class_stats.refresh({'id': jid, 'lease': 'L96', 'payload': {'cohort_id': cid}})


async def same_as_old(viewers, cid, label):
    await fresh_stats(cid)
    diff = []
    for v in viewers:
        live = await board(v['c'], v['aid'])
        exam_site.SITE['board_live'] = False
        old = await board(v['c'], v['aid'])
        exam_site.SITE['board_live'] = True
        if strip(live) != strip(old):
            diff.append((v['aid'][:6], [k for k in live if live.get(k) != old.get(k)]))
    check(f'REQ-524 {label}: on fresh class stats the live board is byte-identical to the old per-request board ({len(viewers)} viewers)', not diff, diff[:3])


async def overview(c, aid, compare=None):
    q = {'mode': 'comparative', 'compare': f'user:{compare}'} if compare else {}
    return body(await c.get(f'/api/attempts/{aid}/analysis', params=q))


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    for k, v in (('start_limit', None), ('batch_limit', None), ('batch_save', True)):
        exam_site.SITE[k] = v
    check('the NeetLive profile has board_live on', exam_site.SITE.get('board_live') is True)
    own, _ = await mkstaff('owner', 'own96')
    sid, qs = await paper()
    rnd = random.Random(96)
    t0 = time.time()
    S = []
    for i in range(N):
        S.append(await sit(sid, rnd.choice(range(0, 61, 4)), rnd.choice([0, 2, 6])))
    await sit(sid, 70, 0, c=own)   # staff: an owner's run is a check, never on a board
    tst = S[7]; tst['test'] = True
    await H.TDB.tejas_phone_profiles.update_one({'id': tst['uid']}, {'$set': {'test_account': True}}); test_accounts.forget()
    await class_stats.recount(tst['uid'])
    REPORT['setup_s'] = round(time.time() - t0)
    cid = (await H.TDB.tejas_attempts.find_one({'id': S[0]['aid']}))['class_indexed']
    n, place, order, by = await truth(sid)
    check(f'set-up: {N} students graded, {len(set(by.values()))} distinct scores (ties), the owner and the test account not counted', n == N - 1 and len(set(by.values())) <= 60, (n, len(set(by.values()))))
    viewers = S[:: max(1, N // 40)] + [tst]
    await agree(sid, viewers, 'JRN-469 v1')
    await same_as_old(viewers[:25] + [tst], cid, 'v1')
    staff_h = {class_stats.handle(sid, i) for i in await H.TDB.tejas_users.distinct('id')}
    staff_on = any(r['handle'] in staff_h for r in (await board(S[0]['c'], S[0]['aid']))['rows'])
    check('K: the owner\'s run is on no board', not staff_on)

    # I + H: Compare with a student and the result's own place (class statistics) agree with the board, live == old path
    v = S[3]; lb = await board(v['c'], v['aid'])
    target = next(r for r in lb['rows'] if not r['is_you'])
    live_c = (await overview(v['c'], v['aid'], target['handle'])).get('compare') or {}
    live_o = (await overview(v['c'], v['aid'])).get('overview') or {}
    exam_site.SITE['board_live'] = False
    old_c = (await overview(v['c'], v['aid'], target['handle'])).get('compare') or {}
    old_o = (await overview(v['c'], v['aid'])).get('overview') or {}
    exam_site.SITE['board_live'] = True
    keys = ('rank', 'of', 'percentile')
    check('I: Compare with a student: the same place as on the board, and as the old path', live_c.get('rank') == target['rank'] == old_c.get('rank') and live_c.get('of') == old_c.get('of'),
          ({k: live_c.get(k) for k in keys}, target['rank'], {k: old_c.get(k) for k in keys}))
    check('H: the result\'s place (class statistics) == truth and == the old path', live_o.get('rank') == place(by[class_stats.handle(sid, v['uid'])]) and
          {k: live_o.get(k) for k in keys} == {k: old_o.get(k) for k in keys}, ({k: live_o.get(k) for k in keys}, {k: old_o.get(k) for k in keys}))

    # JRN-472: a middle student's warm board read
    mid = sorted(S, key=lambda x: by.get(class_stats.handle(sid, x['uid']), -99))[len(S) // 2]
    await board(mid['c'], mid['aid'])
    await H.TDB.command('profile', 2)
    p0, ts = time.process_time(), time.time()
    lb = await board(mid['c'], mid['aid'])
    cpu = (time.process_time() - p0) * 1000
    await H.TDB.command('profile', 0)
    ops = await H.TDB['system.profile'].count_documents({'ts': {'$gte': __import__('datetime').datetime.fromtimestamp(ts - 0.05, __import__('datetime').timezone.utc)},
                                                         'ns': {'$not': {'$regex': r'system\.profile$'}}})
    await H.TDB['system.profile'].drop()
    REPORT['middle_read'] = {'cpu_ms_in_process': round(cpu, 1), 'db_ops': ops, 'place': lb['you']['rank'], 'of': lb['n']}
    check('JRN-472: a middle student\'s place + tie number right; warm read within Must (≤ 95.9 ms CPU, ≤ 23 DB ops)',
          lb['you']['rank'] == place(lb['you']['score']) and cpu <= 95.9 and ops <= 23, REPORT['middle_read'])

    # JRN-470: 50 more, one by one — the counts move by exactly that entry
    hist0 = {r['s']: r['c'] async for r in H.TDB.tejas_board_counts.find({'cid': cid})}
    bad = []
    for i in range(50):
        m0 = (await H.TDB.tejas_board_meta.find_one({'_id': cid})) or {}
        x = await sit(sid, rnd.choice(range(0, 61, 4)), rnd.choice([0, 2, 6]))
        e = await H.TDB.tejas_class_entries.find_one({'cohort_id': cid, 'attempt_id': x['aid']})
        hist = {r['s']: r['c'] async for r in H.TDB.tejas_board_counts.find({'cid': cid})}
        moved = {s: hist.get(s, 0) - hist0.get(s, 0) for s in set(hist) | set(hist0) if hist.get(s, 0) != hist0.get(s, 0)}
        m1 = await H.TDB.tejas_board_meta.find_one({'_id': cid})
        n, place, _, _ = await truth(sid)
        lb = await board(x['c'], x['aid'])
        if moved != {e['score']: 1} or m1.get('v') != m0.get('v', 0) + 1 or lb['you']['rank'] != place(lb['you']['score']) or lb['n'] != n:
            bad.append((i, moved, m0.get('v'), m1.get('v'), lb['you']['rank'], place(lb['you']['score'])))
        hist0 = hist
        S.append(x)
    check('JRN-470 / REQ-525: 50 graded one by one, each moves only its own count (+1, version +1), its place == truth at once', not bad, bad[:3])
    await agree(sid, S[:: max(1, len(S) // 30)] + [tst], 'JRN-470 after 50')

    # JRN-471 / REQ-526: the key correction (v1 → v2). Halfway through the regrade every board is the old one; then all switch at once.
    exam_site.SITE['released_holds'] = ['publication', 'regrade']
    sample = S[:: max(1, len(S) // 25)] + [tst]
    before = {v['aid']: strip(await board(v['c'], v['aid'])) for v in sample}
    half, go, seen = asyncio.Event(), asyncio.Event(), {'n': 0}
    real = class_stats.record

    async def paused(a, *k, **kw):
        out = await real(a, *k, **kw)
        seen['n'] += 1
        if seen['n'] == len(S) // 2:
            half.set(); await go.wait()
        return out
    class_stats.record = paused
    post = asyncio.create_task(own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': qs[1]['id'], 'disposition': 'bonus_all'}], 'note': 'TEST P96 v2'}))
    await asyncio.wait_for(half.wait(), 600)
    moved = await H.TDB.tejas_attempts.count_documents({'set_id': sid, 'class_prev': {'$exists': True}})
    during = {v['aid']: strip(await board(v['c'], v['aid'])) for v in sample}
    changed = [a[:6] for a in before if before[a] != during[a]]
    check(f'JRN-471: halfway ({moved} attempts already regraded) every board is the old one, unchanged ({len(sample)} viewers)', moved > 0 and not changed, changed[:4])
    go.set(); r = await post; class_stats.record = real
    check('set-up: key correction v2 saved', r.status_code == 200, r.text[:200])
    for _ in range(100):
        if not await H.TDB.tejas_jobs.find_one({'kind': 'regrade', 'set_id': sid, 'status': {'$in': ['queued', 'running']}}):
            break
        await asyncio.sleep(0.2)
    await asyncio.sleep(1.5)
    after_cids = set(await H.TDB.tejas_class_entries.distinct('cohort_id', {'attempt_id': {'$in': [x['aid'] for x in S]}}))
    check('after the regrade: one class (v2), the old class rows gone, no attempt left half-moved', len(after_cids) == 1 and cid not in after_cids
          and not await H.TDB.tejas_attempts.count_documents({'set_id': sid, 'class_prev': {'$exists': True}}), (len(after_cids), cid in after_cids))
    cid2 = next(iter(after_cids))
    for _ in range(5):   # students who sit on v2 (the second key version)
        S.append(await sit(sid, rnd.choice(range(0, 61, 4)), rnd.choice([0, 2, 6])))
    await agree(sid, S[:: max(1, len(S) // 40)] + [tst], 'JRN-471 v2 (the latest key)')
    await same_as_old(S[:: max(1, len(S) // 20)] + [tst], cid2, 'v2')

    # JRN-473 / REQ-529: a series day sealed until its release
    sid3, _ = await paper()
    day = [await sit(sid3, k, 0, series=True) for k in (10, 10, 5)]
    live = []
    for x in day:
        r = await x['c'].get(f"/api/attempts/{x['aid']}/leaderboard")
        live.append((r.status_code, (r.json() or {}).get('error'), ((r.json() or {}).get('data') or {}).get('rows')))
    exam_site.SITE['board_live'] = False
    old = []
    for x in day:
        r = await x['c'].get(f"/api/attempts/{x['aid']}/leaderboard")
        old.append((r.status_code, (r.json() or {}).get('error'), ((r.json() or {}).get('data') or {}).get('rows')))
    exam_site.SITE['board_live'] = True
    check('JRN-473: before release the series board stays shut for each (no rows), the same answer as the old path', live == old and all(not x[2] for x in live), live)
    await H.TDB.tejas_attempts.update_many({'id': {'$in': [x['aid'] for x in day]}}, {'$set': {'competition_end': time.time() - 1}})
    opened = [await board(x['c'], x['aid']) for x in day]
    check('JRN-473: after release it is correct: 40, 40 share #1, 20 is #3', all(sorted((r['rank'], r['score']) for r in b.get('rows') or []) == [(1, 40), (1, 40), (3, 20)] for b in opened),
          [[(r['rank'], r['score']) for r in b.get('rows') or []] for b in opened])

    # JRN-474 / REQ-530: no phone, PIN or session in a board
    text = json.dumps(await board(S[1]['c'], S[1]['aid'], q='1'))
    check('REQ-530: a board carries no phone / pin / session / token field', not any(f'"{k}"' in text for k in ('phone', 'pin', 'session', 'token', 'user_id', 'attempt_id')))

    # JRN-476 / REQ-533: the owner's checker (read-only), a student refused
    v_before = (await H.TDB.tejas_board_meta.find_one({'_id': cid2}))['v']
    rc = await own.get(f'/api/admin/boards/{sid}/check'); ck = body(rc)
    check('JRN-476: the owner\'s checker: 0 differences on every class of the paper, nothing written', rc.status_code == 200 and ck.get('differences') == 0 and ck['classes']
          and (await H.TDB.tejas_board_meta.find_one({'_id': cid2}))['v'] == v_before, (rc.status_code, ck.get('differences'), [c['differences'] for c in ck.get('classes', [])][:2]))
    rs = await S[2]['c'].get(f'/api/admin/boards/{sid}/check')
    check('JRN-476: a student gets 403', rs.status_code == 403, rs.status_code)

    # Q / REQ-532: cache off, then the counts lost: still correct
    board_live.TTL = 0
    await agree(sid, S[:: max(1, len(S) // 15)] + [tst], 'Q cache off (every read from MongoDB)')
    board_live.TTL = 2.0
    await H.TDB.tejas_board_counts.delete_many({'cid': cid2}); await H.TDB.tejas_board_meta.delete_one({'_id': cid2})
    await H.TDB.tejas_class_entries.update_many({'cohort_id': cid2}, {'$unset': {'counted': ''}})
    board_live._snap.clear()
    await fresh_stats(cid2)
    await agree(sid, S[:: max(1, len(S) // 15)] + [tst], 'Q counts lost: read the old way on fresh stats')
    for _ in range(100):
        m = await H.TDB.tejas_board_meta.find_one({'_id': cid2})
        if m and m.get('ready'):
            break
        await asyncio.sleep(0.2)
    ck = body(await own.get(f'/api/admin/boards/{sid}/check'))
    check('Q: the counts are rebuilt in the background, then 0 differences again', bool(m and m.get('ready')) and ck.get('differences') == 0, ck.get('differences'))
    await agree(sid, S[:: max(1, len(S) // 15)] + [tst], 'Q after the rebuild')

    # flag off (JeeLive): nothing counted, the old path
    exam_site.SITE['board_live'] = False
    x = await sit(sid, 8, 0)
    e0 = await H.TDB.tejas_class_entries.find_one({'attempt_id': x['aid']})
    await board(x['c'], x['aid'])
    e = await H.TDB.tejas_class_entries.find_one({'attempt_id': x['aid']})
    check('flag Off (JeeLive): no entry at grading, the entry made on the first board read as before, never counted', e0 is None and e and 'counted' not in e, (e0 is None, bool(e)))
    exam_site.SITE['board_live'] = True
    print('BOARD96', json.dumps(REPORT))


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
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
