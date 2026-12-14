"""TEST-ONLY Phase 54 follow-up (root G5 check iteration_6, bugs 1 + 3): one leaderboard per paper on the latest key, on a disposable NEET DB.
Four TEST students on one 180-question NEET paper: A and B submit BEFORE the owner's Key sudhaaro (v1 → v2), C and D AFTER it (v2), then
a second correction (v3, Q101 bonus) regrades all four. Expected (latest key): D 436 (the owner's test account, on top), B 400 = C 400 (a tie), A 360.
- every eligible student is on every board (A, B, C each see A, B, C; D sees all four, the others never see D)
- ties share a rank, different scores never share one (also on the test account's own board), n is the board size
- Compare with a friend agrees with the board; the class is one class, whatever key version an attempt was submitted on
- the one-time start step (class_stats.basis_once); bug 3: /api/mission/me?soft=1 is a calm off, the plain read stays 503
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/board_basis_iso54.py
"""
import asyncio, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, drain  # noqa: E402
from publish_neet_iso35 import sit, student  # noqa: E402
from key_latest_iso46 import paper, unwrap, score  # noqa: E402
from tejas import structure, exam_site, test_accounts  # noqa: E402


async def board(c, aid):
    for _ in range(40):   # the class is rebuilt in the background (a small class within seconds)
        lb = unwrap(await c.get(f'/api/attempts/{aid}/leaderboard'))
        if lb.get('state') == 'ready':
            return lb
        await drain(60); await asyncio.sleep(0.5)
    return lb


def shape(lb):
    return sorted(((x.get('rank'), x.get('score'), x.get('is_you')) for x in lb.get('rows') or []), key=lambda r: (r[0] or 0, -(r[1] or 0)))


def ranks_ok(rows):
    """Ties share a rank, different scores never share one, and a rank is 1 + the number of higher scores on the board."""
    return all(r == 1 + sum(1 for _, s2, _ in rows if s2 > s) for r, s, _ in rows)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own54b')
    sid, qs = await paper()
    a, b, c, d = [await student(n) for n in ('B54A', 'B54B', 'B54C', 'B54D')]
    pick_a = lambda q: ('ABCD'[(q['number'] + 1) % 4] if q['number'] == 50 else q['answer']) if q['number'] <= 90 and q['number'] != 2 else None   # 351 → 356 → 360
    pick_b = lambda q: q['answer'] if q['number'] <= 100 else None                                                                              # 400 → 396 → 400
    _, aid, _ = await sit(a, sid, qs, pick_a)
    _, bid, _ = await sit(b, sid, qs, pick_b)
    await drain(300)
    exam_site.SITE['released_holds'] = ['publication', 'regrade']
    r = await own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': qs[1]['id'], 'disposition': 'bonus_all'}, {'question_id': qs[49]['id'], 'disposition': 'dropped'}], 'note': 'TEST v2'})
    await drain(400)
    check('set-up: key correction v2 saved', r.status_code == 200, r.text[:200])
    qs2 = (await H.TDB.tejas_sets.find_one({'id': sid}))['questions']
    _, cid_, _ = await sit(c, sid, qs2, pick_b)                                                  # after v2: 396 (B's answers) → 400 at v3
    _, did, _ = await sit(d, sid, qs2, lambda q: q['answer'] if q['number'] <= 110 else None)   # after v2: 436 (Q50 dropped), stays 436 at v3
    await drain(300)
    r = await own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': qs[100]['id'], 'disposition': 'bonus_all'}], 'note': 'TEST v3'})
    await drain(500)
    check('set-up: key correction v3 saved (Q101 bonus for all)', r.status_code == 200, r.text[:200])
    who = {'A': (a, aid), 'B': (b, bid), 'C': (c, cid_), 'D': (d, did)}
    got = {k: score(unwrap(await x.get(f'/api/attempts/{i}/results'))) for k, (x, i) in who.items()}
    check('set-up: latest-key results A 360, B 400, C 400, D 436', got == {'A': 360, 'B': 400, 'C': 400, 'D': 436}, got)
    did_user = (await H.TDB.tejas_attempts.find_one({'id': did}))['user_id']
    await H.TDB.tejas_phone_profiles.update_one({'id': did_user}, {'$set': {'test_account': True}}); test_accounts.forget()
    from tejas import class_stats
    await class_stats.recount(did_user)
    classes = await H.TDB.tejas_class_entries.distinct('cohort_id', {'attempt_id': {'$in': [aid, bid, cid_, did]}})
    check('one class for the paper on the latest key (attempts submitted on v1 and v2 alike)', len(classes) == 1, classes)
    boards = {k: await board(x, i) for k, (x, i) in who.items()}
    for k in 'ABC':
        rows = shape(boards[k])
        check(f'{k}\'s board: A, B and C are all on it (never the test account D), n 3', sorted(s for _, s, _ in rows) == [360, 400, 400] and boards[k].get('n') == 3, (rows, boards[k].get('n')))
        check(f'{k}\'s board: the tie 400 / 400 shares #1, 360 is #3', rows == sorted(rows, key=lambda r: (r[0], -r[1])) and [(r, s) for r, s, _ in rows] == [(1, 400), (1, 400), (3, 360)], rows)
    rows = shape(boards['D'])
    check('the test account D sees all four, itself included, n 4', sorted(s for _, s, _ in rows) == [360, 400, 400, 436] and boards['D'].get('n') == 4, (rows, boards['D'].get('n')))
    check('D\'s board (D on top): ranks 1, 2, 2, 4 — two different scores never share a rank', [(r, s) for r, s, _ in rows] == [(1, 436), (2, 400), (2, 400), (4, 360)] and ranks_ok(rows), rows)
    # the one-time start step: an attempt indexed before (old class id, no basis written) is given its basis and counted again
    await H.TDB.tejas_attempts.update_one({'id': aid}, {'$set': {'class_indexed': 'old-class-id', 'cohort_indexed': True}, '$unset': {'graded_version': ''}})
    await H.TDB.tejas_migrations.delete_one({'_id': 'class-basis-latest-key-v1'})
    await class_stats.basis_once()
    m = await H.TDB.tejas_attempts.find_one({'id': aid})
    check('the start step writes the basis of a regraded attempt (v3) and lets it be counted again', m.get('graded_version') == 3 and 'class_indexed' not in m and 'cohort_indexed' not in m,
          {k: m.get(k) for k in ('graded_version', 'class_indexed', 'cohort_indexed')})
    again = await board(a, aid)
    check('after the start step A\'s board is the same one board', [(r, s) for r, s, _ in shape(again)] == [(1, 400), (1, 400), (3, 360)], shape(again))
    # bug 3: the Mission card's read with no app server — a calm "off" when asked softly, the plain 503 kept for anyone else
    from tejas import app_connect
    if not app_connect.APP_API:
        ms, mp = await a.get('/api/mission/me', params={'soft': 1}), await a.get('/api/mission/me')
        check('mission/me?soft=1 answers 200 {off: true}; the plain read stays 503', ms.status_code == 200 and unwrap(ms).get('off') is True and mp.status_code == 503, (ms.status_code, ms.text[:120], mp.status_code))
    hb = next(x['handle'] for x in boards['A']['rows'] if x['score'] == 400 and not x['is_you'])
    fc = unwrap(await a.get(f'/api/attempts/{aid}/analysis', params={'mode': 'comparative', 'compare': f'user:{hb}'}))
    them = (fc.get('compare') or fc.get('comparison') or {})
    check('Compare with a friend from A\'s board picks a 400 and agrees with the board', them.get('available', True) is not False and '400' in str(them)[:4000], str(them)[:300])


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
