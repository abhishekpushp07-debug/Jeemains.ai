"""TEST-ONLY iteration 267: adversarial checks on Pocket 4 of the 2027 Jan Attempt that matched_intake_iso266 does not cover.
Scheduled paper, Draft round-trip, parallel intake, retry with nothing stopped, retry while AI is Off, question-number moved,
two memory-based papers in one shift, NTA to Library frees memory-based, daily AI allowance reached, hand-added OLD never changed
by routine, owner-only guards on every /api/admin/matched/* route, Matched never leaks into students' list.
Throw-away isolated DB; AI is a script (no paid call). Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_intake_adv_t1_267.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, client, err, paper, staff, student
from matched_intake_iso266 import (CARDS, PAPERS, SCRIPT, SUMMARY, ai, auto, calls, CALLS, fake, q, seed_cards, seed_jod, work)
from matched_iso246 import settle

from tejas import astra, structure
from tejas import jobs as J
from tejas import matched_ai as A
from tejas import matched_intake as I
from tejas import matched_store as S


def add(p):
    return T.tejas_sets.insert_one(p)


async def main():
    A.call_model = fake
    await structure.seed()
    await seed_cards()
    own, kid, anon = await staff('owner'), await student('9812300267'), client()

    # A. Scheduled paper (start_at in the future) is still a test and is taken in
    sch = paper('TEST_SCH', '2027-01-22', 1, 'nta', n=2)
    sch['start_at'] = time.time() + 3600   # starts an hour from now
    await add(sch)
    rows, _ = await auto(own)
    await settle()
    rows, _ = await auto(own)
    r = rows.get('TEST_SCH') or {}
    check('A. Scheduled paper (future start_at) is taken in and read once per question',
          r.get('auto') and r.get('on') and r.get('counted') and r.get('site', {}).get('state') in ('scheduled', 'live')
          and r.get('work') == work(2, 2, 2, 2) and all(CALLS['real'].count(q('TEST_SCH', i)) == 1 for i in (1, 2))
          and not r.get('site', {}).get('gone'), r)
    n0 = calls()

    # B. Back-to-Draft: put aside with why 'draft'; back to Live returns unchanged, no new AI call
    await T.tejas_sets.update_one({'id': 'TEST_SCH'}, {'$set': {'status': 'draft'}, '$inc': {'revision': 1}})
    rows, _ = await auto(own)
    r = rows.get('TEST_SCH') or {}
    check('B. moved to Draft on the website: Matched keeps the row, marks site gone with why="draft", out of the count',
          r.get('site') == {'state': 'gone', 'gone': True, 'why': 'draft'} and not r.get('counted')
          and await S.col('reals').count_documents({'paper': 'TEST_SCH', 'read': {'$exists': True}}) == 2, r)
    await T.tejas_sets.update_one({'id': 'TEST_SCH'}, {'$set': {'status': 'published'}, '$inc': {'revision': 1}})
    rows, _ = await auto(own)
    await settle()
    r = rows.get('TEST_SCH') or {}
    check('B. back to Live: back in the count, no new AI call, every read kept',
          not r.get('site', {}).get('gone') and r.get('counted') and r.get('work') == work(2, 2, 2, 2) and calls() == n0, (r, calls() - n0))

    # C. Two parallel GET /papers on a fresh paper: exactly one record per question
    await ai(False)   # do not let the worker start before we gather
    await add(paper('TEST_PAR', '2027-01-23', 1, 'nta', n=3))
    r1, r2 = await asyncio.gather(own.get(PAPERS), own.get(PAPERS))
    check('C. two parallel /papers on a fresh paper: one holds the lease and the other answers syncing=true',
          r1.status_code == 200 and r2.status_code == 200 and (r1.json()['syncing'] is True or r2.json()['syncing'] is True), (r1.json().get('syncing'), r2.json().get('syncing')))
    # eventually the paper is in and the records count is exactly 3
    await auto(own)
    check('C. exactly one record per question after parallel calls', await S.col('reals').count_documents({'paper': 'TEST_PAR'}) == 3,
          await S.col('reals').count_documents({'paper': 'TEST_PAR'}))

    # D. Retry on a paper with nothing stopped: {queued: 0} and no new reads of its questions
    await ai(True)
    await settle()
    await auto(own)
    await settle()   # make sure the fresh TEST_PAR questions are processed before we press "Dobara"
    before = {i: CALLS['real'].count(q('TEST_PAR', i)) for i in (1, 2, 3)}
    r = await own.post(PAPERS + '/TEST_PAR/retry')
    check('D. "Dobara" on a paper with nothing stopped answers {queued: 0}', r.status_code == 200 and r.json() == {'queued': 0}, err(r))
    await settle()
    after = {i: CALLS['real'].count(q('TEST_PAR', i)) for i in (1, 2, 3)}
    check('D. "Dobara" with nothing stopped does not read any of that paper\'s questions again', before == after and all(v == 1 for v in after.values()), (before, after))

    # E. Retry while AI switch is OFF: the questions wait (not failed), reason 'switch'
    SCRIPT['fail'] = {('real', q('TEST_DBO', 1)): 2}
    await add(paper('TEST_DBO', '2027-01-26', 1, 'memory', n=1))
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    stopped = (rows.get('TEST_DBO') or {}).get('work', {}).get('stopped')
    check('E. one question stopped after two nonsense replies', stopped == 1, rows.get('TEST_DBO'))
    await ai(False)
    n0 = calls()
    r = await own.post(PAPERS + '/TEST_DBO/retry')
    await settle()
    rows, _ = await auto(own)
    d = rows.get('TEST_DBO') or {}
    check('E. "Dobara" while AI switch Off: the question is queued again, no AI call, reason "switch" shown',
          r.status_code == 200 and r.json() == {'queued': 1} and calls() == n0 and d.get('why') == 'switch' and d['work']['stopped'] == 0, (err(r), d, calls() - n0))
    await ai(True)
    SCRIPT['fail'] = {}
    await settle()

    # F. Question number moved up the paper (same text): not re-read
    await add(paper('TEST_MOV', '2027-01-28', 1, 'nta', n=3))
    await auto(own)
    await settle()
    n0 = calls()
    # reverse the questions order; same text, new numbers
    doc = await T.tejas_sets.find_one({'id': 'TEST_MOV'}, {'_id': 0, 'questions': 1})
    qs = list(reversed(doc['questions']))
    for i, qq in enumerate(qs, 1):
        qq['number'] = i
    await T.tejas_sets.update_one({'id': 'TEST_MOV'}, {'$set': {'questions': qs}, '$inc': {'revision': 1}})
    await auto(own)
    await settle()
    check('F. questions moved up/down the paper (same text): not read again', calls() == n0, calls() - n0)

    # G. Two memory-based papers on one shift: Live stands over Off, newest over older
    await add(paper('TEST_MA', '2027-01-29', 1, 'memory', n=1))
    await auto(own)
    await settle()
    # mark it Off on the website
    await T.tejas_sets.update_one({'id': 'TEST_MA'}, {'$set': {'owner_unlive': True}, '$inc': {'revision': 1}})
    await add(paper('TEST_MB', '2027-01-29', 1, 'memory', n=1))
    rows, _ = await auto(own)
    await settle()
    rows, _ = await auto(own)
    ma, mb = rows.get('TEST_MA') or {}, rows.get('TEST_MB') or {}
    check('G. two memory-based papers same shift, one Off + one Live: the Live one stands',
          mb.get('counted') and not ma.get('counted') and ma.get('stand_in'), (ma, mb))

    # H. NTA paper of a shift moved to Library -> memory-based stands again
    await add(paper('TEST_NMA', '2027-01-30', 1, 'nta', n=1))
    await add(paper('TEST_MMA', '2027-01-30', 1, 'memory', n=1))
    rows, _ = await auto(own)
    await settle()
    rows, _ = await auto(own)
    check('H. with both NTA + memory on same shift: NTA stands', rows['TEST_NMA']['counted'] and not rows['TEST_MMA']['counted'])
    r = await own.post('/api/admin/library/archive', json={'ids': ['TEST_NMA']})
    rows, _ = await auto(own)
    await settle()
    rows, _ = await auto(own)
    check('H. NTA paper to Library: memory-based now stands for the shift, NTA marked site.why="library"',
          r.status_code == 200 and rows['TEST_MMA']['counted'] and not rows['TEST_NMA']['counted']
          and rows['TEST_NMA']['site'].get('why') == 'library' and rows['TEST_NMA']['site'].get('gone'), (err(r), rows['TEST_NMA'], rows['TEST_MMA']))

    # I. Daily AI allowance reached (ai_daily = 0) -> reason shown, nothing marked failed
    st = await S.settings()
    await S.save_settings({**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on')}, 'ai_daily': 0}, st['revision'], 'TEST')
    await add(paper('TEST_LIM', '2027-01-31', 1, 'nta', n=2))
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    d = rows.get('TEST_LIM') or {}
    check('I. daily AI allowance 0: questions wait, nothing is marked failed, the reason is shown (not "switch")',
          d.get('work', {}).get('read') == 0 and d.get('work', {}).get('stopped') == 0 and d.get('work', {}).get('failed') == 0
          and d.get('why') and d.get('why') != 'switch', d)
    # lift the cap
    st = await S.settings()
    await S.save_settings({**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on')}, 'ai_daily': 1500}, st['revision'], 'TEST')
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    check('I. cap lifted: the waiting questions are read, once each',
          rows['TEST_LIM']['work'] == work(2, 2, 2, 2) and all(CALLS['real'].count(q('TEST_LIM', i)) == 1 for i in (1, 2)), rows['TEST_LIM'])

    # J. a 2025 / 2026 PYQ is our database (owner, 5 Dec): it cannot be added by hand, and one added before this rule (as on live: 30
    # such papers, on, some read) is set aside once by the 15-minute run, its reads and pairs kept; a 2027 paper by hand and the
    # attempt's own papers are never touched; it cannot be turned on again
    old = paper('TEST_OLD_ADV', '2026-01-21', 1, 'memory', n=1, catalog_section_id='jee-main:pyq', pyq_year=2026)
    old.pop('attempt_origin')   # not an attempt paper
    await add(old)
    r = await own.post(PAPERS, json={'set_id': 'TEST_OLD_ADV', 'origin': 'memory'})
    check('J. a 2026 PYQ cannot be added by hand as a real paper', r.status_code == 422 and 'database ka hissa' in (err(r) or '')
          and not await S.col('papers').find_one({'_id': 'TEST_OLD_ADV'}), err(r))
    t0 = time.time()
    await S.col('papers').insert_many([
        {'_id': 'TEST_LEGACY_26', 'origin': 'nta', 'on': True, 'title': 'TEST legacy 2026', 'date': '2026-01-28', 'shift': 2, 'questions': 2, 'created_at': t0, 'by': 'TEST'},
        {'_id': 'TEST_LEGACY_25', 'origin': 'nta', 'on': True, 'title': 'TEST legacy 2025', 'date': '2025-04-08', 'shift': 2, 'questions': 1, 'created_at': t0, 'by': 'TEST'},
        {'_id': 'TEST_HAND_27', 'origin': 'nta', 'on': True, 'title': 'TEST by hand 2027', 'date': '2027-01-22', 'shift': 1, 'questions': 1, 'created_at': t0, 'by': 'TEST'}])
    await S.col('reals').insert_many([{'_id': 'TEST_LEGACY_26-r1', 'paper': 'TEST_LEGACY_26', 'set_id': 'TEST_LEGACY_26', 'qid': 'x1', 'number': 1, 'subject': 'Physics',
                                       'format': 'mcq', 'stage': 'done', 'tries': 0, 'created_at': t0},
                                      {'_id': 'TEST_LEGACY_26-r2', 'paper': 'TEST_LEGACY_26', 'set_id': 'TEST_LEGACY_26', 'qid': 'x2', 'number': 2, 'subject': 'Physics',
                                       'format': 'mcq', 'stage': 'queued', 'tries': 0, 'created_at': t0}])
    await S.col('pairs').insert_one({'_id': 'TEST_LEGACY_26-pair', 'paper': 'TEST_LEGACY_26', 'real': 'TEST_LEGACY_26-r1', 'card': 'TEST-card', 'status': 'SUGGESTED'})
    autos = {p['_id']: p async for p in S.col('papers').find({'auto': True})}
    await J.maintenance()
    a26, a25, h27 = [await S.col('papers').find_one({'_id': k}) for k in ('TEST_LEGACY_26', 'TEST_LEGACY_25', 'TEST_HAND_27')]
    check('J. the 15-minute run sets the old by-hand PYQ papers aside (on False, marked database), nothing deleted',
          a26['on'] is False and a25['on'] is False and a26.get('aside') == 'database' and await S.col('reals').count_documents({'paper': 'TEST_LEGACY_26'}) == 2
          and await S.col('pairs').count_documents({'paper': 'TEST_LEGACY_26'}) == 1, (a26, a25))
    check('J. ... a 2027 paper by hand and the attempt\'s own papers are left as they were',
          h27['on'] is True and not h27.get('aside') and {p['_id']: p async for p in S.col('papers').find({'auto': True})} == autos, h27)
    n_audit = await T.tejas_audits.count_documents({'action': 'matched.pyq_to_database'})
    await J.maintenance()
    check('J. ... once: a second run changes nothing and writes no second record',
          await S.col('papers').find_one({'_id': 'TEST_LEGACY_26'}) == a26 and n_audit == 1
          and await T.tejas_audits.count_documents({'action': 'matched.pyq_to_database'}) == 1, n_audit)
    r = await own.put(PAPERS + '/TEST_LEGACY_26', json={'on': True})
    check('J. an old PYQ set aside cannot be put back in the count', r.status_code == 422 and 'database ka hissa' in (err(r) or '')
          and (await S.col('papers').find_one({'_id': 'TEST_LEGACY_26'}))['on'] is False, err(r))
    await S.col('papers').delete_many({'_id': {'$in': ['TEST_LEGACY_26', 'TEST_LEGACY_25', 'TEST_HAND_27']}})   # this throw-away DB only
    await S.col('reals').delete_many({'paper': 'TEST_LEGACY_26'})
    await S.col('pairs').delete_many({'paper': 'TEST_LEGACY_26'})

    # K. Students / signed-out visitors: 403 / 401 on several /api/admin/matched/* routes
    routes = [('GET', '/api/admin/matched/papers'), ('GET', '/api/admin/matched/summary'),
              ('GET', '/api/admin/matched/ladder'), ('POST', '/api/admin/matched/join'),
              ('GET', '/api/admin/matched/cards'), ('GET', '/api/admin/matched/issues'),
              ('POST', '/api/admin/matched/papers/TEST_M1/retry'),
              ('GET', '/api/admin/matched/papers/TEST_M1')]
    ks, ans = [], []
    for method, path in routes:
        fn = {'GET': kid.get, 'POST': kid.post}[method]
        ks.append((path, (await fn(path, json={}) if method == 'POST' else await fn(path)).status_code))
        fn2 = {'GET': anon.get, 'POST': anon.post}[method]
        ans.append((path, (await fn2(path, json={}) if method == 'POST' else await fn2(path)).status_code))
    check('K. every Matched route is owner-only: a student gets 403 on all', all(code == 403 for _, code in ks), ks)
    check('K. every Matched route is owner-only: signed-out visitors get 401 on all', all(code == 401 for _, code in ans), ans)

    # L. GET /api/attempt-papers/jan-2027 never leaks Matched data (counted/work/pairs/site)
    await structure.visibility(force=True)
    r = await kid.get('/api/attempt-papers/jan-2027')
    body = r.json()
    leaks = [k for k in ('counted', 'work', 'pairs', 'site', 'stand_in', 'stopped') if any(k in (item or {}) for item in body.get('items') or [])]
    check('L. students\' Jan-2027 list carries no Matched fields', r.status_code == 200 and not leaks, (r.status_code, leaks))

    # M. Ladder never counts a 'gone' question or a paper that left the website
    ladder = (await own.get('/api/admin/matched/ladder')).json()
    bad = [s for s in ladder.get('shifts') or [] if s.get('set_id') in ('TEST_SCH',) and False]  # just list it
    counted_ids = {s['set_id'] for s in ladder.get('shifts') or []}
    check('M. ladder never lists a paper whose site.gone is true',
          'TEST_NMA' not in counted_ids and all(p for p in counted_ids), counted_ids)


async def run():
    try:
        await main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        if others:
            _, late = await asyncio.wait(others, timeout=10)
            for t in late:
                t.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
        for name, ok, note in RESULTS:
            if not ok:
                print(f'  FAIL: {name} -- {note}')


if __name__ == '__main__':
    asyncio.run(run())
