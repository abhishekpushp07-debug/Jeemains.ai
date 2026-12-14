"""TEST-ONLY iteration 272 (Phase 1, charan 2): the whole-series leaderboard, the owner's test account, the speed of an analysis and the
series' three confirmations. The real app in an isolated test DB (kept after the run; its name in /root/p2/kept_test_dbs.txt); storage
in memory; no AI. On top of tests/levels_iso271.py's class of 11 (a chapter test with a day leaderboard), it writes All India live
attempts by hand: two days whose result is out, one whose result is not, a second attempt on a day, a practice attempt and a staff one.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/series_board_iso272.py
"""
import asyncio
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import H, T, RESULTS, check, build, analysis, H_client, keep_db as _keep  # noqa: F401

from tejas import ceo, live_series as LS, series_board as SB, test_accounts as TA
from tejas.class_stats import handle as handle_of

API, ADMIN = '/api/series/all-india-jee/leaderboard', '/api/admin/students'
SID = LS.SERIES_ID
DAYS = ['2026-12-09', '2026-12-10', '2026-12-11']


async def uid(c):
    return (await c.get('/api/auth/session')).json()['user']['id']


async def live(user, day, score, at, ended=True, mode='series_live', mx=300):
    t = time.time()
    await T.tejas_attempts.insert_one({'id': 'TEST-sa-' + uuid.uuid4().hex[:12], 'user_id': user, 'set_id': 'TEST-S-' + day, 'series_id': SID, 'series_date': day,
                                       'exam': 'JEE Main', 'title': 'TEST All India · ' + day, 'version': 1, 'count': 75, 'deadline': at, 'answers': {},
                                       'mode': mode, 'status': 'completed', 'grading_status': 'ready', 'start_key': 'TEST' + uuid.uuid4().hex,
                                       'started_at': at - 3000, 'submitted_at': at, 'competition_end': t - 3600 if ended else t + 3600,
                                       'summary': {'score': score, 'maximum': mx, 'correct': max(0, score // 4), 'attempted': max(1, score // 4 + 2), 'total_seconds': 3000}})


async def board(c, q=''):
    SB._seen.clear()   # TEST: as a minute passing; the saved table is still what answers
    r = await c.get(API, params={'q': q} if q else None)
    return r, r.json() if r.status_code == 200 else {}


def order(d, key='rows'):
    return [(r['handle'], r['rank'], r['score'], r['days']) for r in d.get(key, [])]


async def main():
    os.makedirs('/root/p2/series272', exist_ok=True)
    assert not H.leftover_real_handles()
    x = await build()
    own, riya, arjun = x['own'], x['riya'], x['arjun']
    c3, c4 = H_client(), H_client()
    for c, phone in ((c3, '9811127301'), (c4, '9811127302')):
        assert (await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
    A, B, C, D = [await uid(c) for c in (riya, arjun, c3, c4)]
    E = await uid(x['rev'])   # a reviewer: staff, never counted
    hd = {u: handle_of(SID, u) for u in (A, B, C, D)}

    # ---------------- nothing released yet
    r, d = await board(riya)
    check('no sign-in: 401; signed in with no day out yet: an empty answer, state "none"', (await H_client().get(API)).status_code == 401 and r.status_code == 200
          and d['state'] == 'none' and d['rows'] == [] and d['days_counted'] == 0, r.text[:200])

    t2 = time.time() - 7200
    t1 = t2 - 86400
    for u, s in ((A, 100), (B, 120), (C, 100), (D, 200), (E, 290)):
        await live(u, DAYS[0], s, t1 + 10)
    for u, s, dt in ((A, 50, 100), (B, 30, 50), (C, 50, 200), (D, 10, 20)):
        await live(u, DAYS[1], s, t2 + dt)
    await live(A, DAYS[1], 250, t2 + 900)                       # a second live attempt that day: not counted
    await live(C, DAYS[1], 280, t2 + 950, mode='series_practice')   # practice: not counted
    await live(A, DAYS[2], 300, time.time() - 60, ended=False)  # its day's result is not out yet

    # ---------------- the board
    r, d = await board(riya)
    want = [(hd[D], 1, 210, 2), (hd[B], 2, 150, 2), (hd[A], 2, 150, 2), (hd[C], 2, 150, 2)]
    check('board: live attempts of the 2 days whose result is out; a student\'s first attempt of a day; practice, a staff attempt and the day not out are left out',
          d.get('state') == 'ready' and order(d) == want and d['n'] == 4 and d['days_counted'] == 2 and d['maximum'] == 600, (order(d), d.get('n'), d.get('days_counted'), d.get('maximum')))
    check('board: equal totals share a rank; among them the one who finished his last counted day first is listed first (the day board\'s rule)',
          [r_['rank'] for r_ in d['rows']] == [1, 2, 2, 2] and [r_['handle'] for r_ in d['rows'][1:]] == [hd[B], hd[A], hd[C]], order(d))
    you = d['you']
    check('board: my own row as "you", with my rank, total, days, accuracy and time', you and you['is_you'] and you['handle'] == hd[A] and you['rank'] == 2 and you['score'] == 150
          and you['days'] == 2 and you['attempted'] == (25 + 2) + (12 + 2) and you['time'] == 6000 and sum(r_['is_you'] for r_ in d['rows']) == 1, you)
    check('board: one handle a student for the whole series (not his account id); a name or "Learner XXXXXXXX"; no phone number anywhere in the answer',
          all(r_['handle'] == hd[u] for r_, u in zip(d['rows'], (D, B, A, C))) and all(h != u for u, h in hd.items()) and '98111' not in r.text and A not in r.text
          and all(r_['name'] == 'Learner ' + r_['handle'][:8].upper() for r_ in d['rows'] if not r_['named']), r.text[:300])
    meta = await T.tejas_series_board_meta.find_one({'_id': SID})
    built = SB.build

    calls = []

    async def counted(t):
        calls.append(t)
        return await built(t)
    SB.build = counted
    await board(riya)
    await board(arjun)
    check('saved table: the next reads (two students) are answered from the table; it is not counted again', not calls
          and (await T.tejas_series_board_meta.find_one({'_id': SID}))['gen'] == meta['gen'], calls)

    # ---------------- search
    r = await riya.put('/api/profile/display-name', json={'name': 'Riya Sharma'})
    _, d = await board(arjun, 'riya')
    _, d2 = await board(arjun, '3')
    _, d3 = await board(arjun, 'learner ' + hd[C][:6])
    check('search: by name, by Rank and by the "Learner" code each find the row', r.status_code == 200 and [f['handle'] for f in d['found']] == [hd[A]] and d['found'][0]['name'] == 'Riya Sharma'
          and [f['handle'] for f in d2['found']] == [hd[A]] and [f['handle'] for f in d3['found']] == [hd[C]], (order(d, 'found'), order(d2, 'found'), order(d3, 'found')))

    # ---------------- the owner's test account
    r = await own.post(f'{ADMIN}/{D}/test-account')
    again = await own.post(f'{ADMIN}/{D}/test-account')
    lst = {s['id']: s for s in (await own.get(ADMIN)).json()['items']}
    bad = [(await riya.post(f'{ADMIN}/{D}/test-account')).status_code, (await x['rev'].post(f'{ADMIN}/{D}/test-account')).status_code,
           (await H_client().post(f'{ADMIN}/{D}/test-account')).status_code, (await own.post(f'{ADMIN}/nobody/test-account')).status_code]
    check('test account: only the owner marks it (student and reviewer 403, no sign-in 401, unknown 404); a second press writes nothing; the list shows it; no PIN anywhere',
          r.status_code == 200 and again.status_code == 200 and lst[D]['test_account'] is True and lst[A]['test_account'] is False and bad == [403, 403, 401, 404]
          and await T.tejas_audits.count_documents({'action': 'owner_test_account_on', 'resource': D}) == 1 and 'pin' not in str(await T.tejas_phone_profiles.find_one({'id': D}, {'_id': 0, 'test_account': 1, 'test_account_by': 1})), (r.text[:200], bad))
    TA.forget()
    _, d = await board(riya)
    _, mine = await board(c4)
    check('test account: not on another student\'s series board (and not in its ranks or count); on its own it sees itself at its place',
          order(d) == [(hd[B], 1, 150, 2), (hd[A], 1, 150, 2), (hd[C], 1, 150, 2)] and d['n'] == 3 and hd[D] not in str(d)
          and order(mine) == want and mine['n'] == 4 and mine['you']['handle'] == hd[D] and mine['you']['rank'] == 1, (order(d), order(mine)))
    _, d = await board(riya, '1')
    check('test account: a search by Rank or name never finds it for another student', [f['handle'] for f in d['found']] == [hd[B]], order(d, 'found'))
    day1 = {a['user_id']: a['id'] async for a in T.tejas_attempts.find({'series_date': DAYS[0], 'mode': 'series_live'})}
    ra = (await riya.get(f"/api/attempts/{day1[A]}/series-rank")).json()
    rd = (await c4.get(f"/api/attempts/{day1[D]}/series-rank")).json()
    check('test account: the day\'s series rank of another student does not count it; its own rank still does', (ra['state'], ra['rank'], ra['total']) == ('ready', 3, 4)
          and (rd['state'], rd['rank'], rd['total']) == ('ready', 2, 5), (ra, rd))
    ceo._cache.clear()
    out = await ceo.left_out()
    check('test account: left out of the CEO\'s counts', D in out['students'] and A not in out['students'], out['students'])
    arjun_aid = (await T.tejas_attempts.find_one({'user_id': B, 'set_id': 'TEST_C2'}))['id']
    await analysis(riya, x['aid'])   # the class is counted (as a student opening his analysis does)
    await analysis(arjun, arjun_aid)
    b0 = (await riya.get(f"/api/attempts/{x['aid']}/leaderboard")).json()
    await own.post(f'{ADMIN}/{B}/test-account')   # arjun: the chapter test's topper
    TA.forget()
    b1 = (await riya.get(f"/api/attempts/{x['aid']}/leaderboard")).json()
    b2 = (await arjun.get(f"/api/attempts/{arjun_aid}/leaderboard")).json()
    hb = [r_['handle'] for r_ in b0['rows'] if r_['rank'] == 1]
    check('test account on a day leaderboard: not in another student\'s rows, its ranks or its count; it still sees itself first',
          b0['n'] == 11 and b1['n'] == 10 and len(hb) == 1 and hb[0] not in [r_['handle'] for r_ in b1['rows']] and b1['rows'][0]['rank'] == 1
          and [r_['rank'] for r_ in b1['rows']] == [r_['rank'] - 1 for r_ in b0['rows'][1:]] and b1['you']['rank'] == b0['you']['rank'] - 1
          and b2['n'] == 11 and b2['you']['rank'] == 1 and b2['rows'][0]['is_you'], (b0['n'], b1['n'], b1.get('you'), b2.get('you')))
    await own.delete(f'{ADMIN}/{B}/test-account')
    await own.delete(f'{ADMIN}/{D}/test-account')
    TA.forget()
    _, d = await board(riya)
    check('test account taken off: it is counted with everyone again', order(d) == want and d['n'] == 4, order(d))

    # ---------------- the table is made again
    await T.tejas_attempts.update_many({'series_date': DAYS[2]}, {'$set': {'competition_end': time.time() - 5}})
    await board(riya)   # sees the day's result open: makes the table again (after this answer)
    _, d = await board(riya)
    check('a day\'s result opens: the table is made again once; Riya\'s day 3 is counted (450 over 3 days); 3 days, 900 marks', len(calls) == 1 and order(d)[0] == (hd[A], 1, 450, 3)
          and d['days_counted'] == 3 and d['maximum'] == 900, (len(calls), order(d)))
    await T.tejas_attempts.update_one({'id': day1[C]}, {'$set': {'summary.score': 400}})   # TEST: as a fixed score
    await SB.touch()
    await board(riya)
    _, d = await board(riya)
    check('a score is fixed (integrity marks the table): the next read makes it again; C now leads with 450 + ... = 450', len(calls) == 2 and order(d)[0][0] in (hd[C], hd[A])
          and dict((h, s) for h, _, s, _ in order(d))[hd[C]] == 450 and [r_['rank'] for r_ in d['rows']][:2] == [1, 1], order(d))
    SB.build = built
    rows = await T.tejas_series_board.count_documents({})
    check('old rows are never deleted: the table keeps one row a student, read by its newest mark only', rows == 4, rows)

    # ---------------- speed (in-process numbers, not over the internet)
    await T.tejas_analysis.update_many({'attempt_id': x['aid']}, {'$set': {'attempt_id': 'TEST-cold-' + x['aid']}})   # TEST: the saved copy set aside (not deleted)
    t = time.perf_counter()
    r, _ = await analysis(riya, x['aid'])
    cold = time.perf_counter() - t
    t = time.perf_counter()
    r, _ = await analysis(riya, x['aid'])
    warm = time.perf_counter() - t
    t = time.perf_counter()
    lb = await riya.get(f"/api/attempts/{x['aid']}/leaderboard")
    board_t = time.perf_counter() - t
    t = time.perf_counter()
    await board(riya)
    series_t = time.perf_counter() - t
    print(f'SPEED analysis cold {cold:.3f}s warm {warm:.3f}s day board {board_t:.3f}s series board {series_t:.3f}s', flush=True)
    check('speed: a saved analysis answers under 1 s; a fresh one under 3 s; both leaderboards under 1 s (in-process)', warm < 1 and cold < 3 and board_t < 1 and series_t < 1
          and lb.status_code == 200, (cold, warm, board_t, series_t))

    # ---------------- the series' three confirmations
    w = LS.window(DAYS[0])
    paper = {'series_id': SID, 'series_date': DAYS[0]}
    check('confirmation 1: a past day\'s slot opens later as practice (series_practice after the day), live inside its window',
          LS.series_mode(paper, w['opens_at'] + 60) == 'series_live' and LS.series_mode(paper, w['archive_at'] + 60) == 'series_practice', w)
    await live(A, '2026-12-12', 120, time.time() - 30, ended=False)
    sealed = await T.tejas_attempts.find_one({'series_date': '2026-12-12'})
    r1 = (await riya.get(f"/api/attempts/{sealed['id']}/series-rank")).json()
    await T.tejas_attempts.update_one({'id': sealed['id']}, {'$set': {'competition_end': time.time() - 1}})
    r2 = (await riya.get(f"/api/attempts/{sealed['id']}/series-rank")).json()
    check('confirmation 2: a live attempt is "sealed" (held) until its day\'s result opens, then its rank is ready', r1['state'] == 'sealed' and r1['release_at'] and r2['state'] == 'ready', (r1, r2))
    src = Path('/app/frontend/src/features/Player.js').read_text()
    check('confirmation 3: the get-ready screen is shown for every paper, a past day\'s practice paper too (the player has no mode condition on it)',
          'const readying = ready > 0;' in src and 'series_practice' not in src and 'if (readying) return <GetReady' in src, '')
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} series_board_iso272 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
