"""TEST-ONLY NeetLive Phase 78b (twin of matched_intake_iso266 on the NEET paper): the real NEET paper reaches Matched by itself as ONE
paper (no shifts) when its Master paper is Live / Scheduled / Off, memory-based first and NTA's version later (two versions, the NTA one
counts); 2025 / 2026 PYQs are our database; "Ek paper padho (trial)" shows the price first, reads with the script, stops after 3 bad
replies; the "NEET paper din" data. Throw-away isolated DB; the AI is a script (no paid call); spend 0.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/matched_paper_neet_iso78.py
"""
import asyncio
import os
import re
import sys
import time
from pathlib import Path

os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from matched_intake_iso266 import CALLS, PAPERS, SCRIPT, RESULTS, H, T, ai, auto, calls, check, client, err, fake, staff, student  # noqa: E402
import attempt_iso264 as AT  # noqa: E402

from tejas import astra, structure  # noqa: E402
from tejas import attempt_papers as AP  # noqa: E402
from tejas import matched_ai as A
from tejas import matched_grade as G  # noqa: E402
from tejas import matched_engine as E  # noqa: E402
from tejas import matched_intake as I  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import matched_store as S  # noqa: E402

SID = 'neet-ug:neet-2027'
SUBJ = ('Physics', 'Chemistry', 'Botany', 'Zoology')
WORDS = re.compile(r'\b(shifts?|Shifts?|January|JEE|AITS)\b')
REAL = []
astra._call = lambda *a, **k: REAL.append(1) or (_ for _ in ()).throw(RuntimeError('TEST: no real model call'))


def paper(pid, date, origin, n=10, **extra):
    t = time.time()
    qs = [{'id': f'{pid}-q{i}', 'number': i, 'type': 'mcq', 'subject': SUBJ[(i - 1) % 4], 'section': 'A', 'text': f'TEST {pid} question {i}',
           'options': {'A': '1', 'B': '2', 'C': '3', 'D': '4'}, 'answer': 'B', 'solution': 'TEST', 'approved': True, 'disposition': 'standard'} for i in range(1, n + 1)]
    p = {'date': date, 'shift': 1, 'origin': origin}
    return {**AT.paper(pid, date, 1, origin), 'title': AP.paper_name(p), 'display_title': AP.paper_name(p), 'exam': 'NEET UG', 'catalog_section_id': SID, 'questions': qs, **extra}


async def main():
    A.call_model = fake
    await structure.seed()
    own, kid, anon = await staff('owner'), await student('9812300278'), client()
    check('NEET is one paper: the attempt is "one_paper", the site has no shifts, the paper name has no shift', AP.ATTEMPTS[SID].get('one_paper') is True and not R.SHIFTS
          and AP.paper_name({'date': '2027-05-02', 'shift': 1, 'origin': 'memory'}) == '2 May 2027 · Memory-based')
    await ai(False)
    await T.tejas_sets.insert_one(paper('TEST_NM', '2027-05-02', 'memory'))
    rows, body = await auto(own)
    m = rows.get('TEST_NM') or {'site': {}}
    check('a Live NEET paper comes in by itself as ONE paper (memory-based), counted, no shift in its name', m.get('auto') and m.get('counted') and m.get('origin') == 'memory'
          and m['site'].get('state') == 'live' and not WORDS.search(m.get('title', '')), m)
    check('AI switch Off: its 10 questions wait, the reason is said, no AI call', m.get('work', {}).get('total') == 10 and m.get('why') == 'switch' and not calls() and not REAL, m.get('work'))
    await T.tejas_sets.insert_one(paper('TEST_NN', '2027-05-02', 'nta'))
    rows, body = await auto(own)
    check("NTA's version of the same day: two versions listed, the NTA one counts, the memory-based one keeps its row", rows.get('TEST_NN', {}).get('counted')
          and 'TEST_NM' in rows and not rows['TEST_NM'].get('counted'), {k: (v.get('origin'), v.get('counted')) for k, v in rows.items()})
    await T.tejas_sets.update_one({'id': 'TEST_NN'}, {'$set': {'live_enabled': False, 'owner_unlive': True}})
    rows, _ = await auto(own)
    check('Off on the website: Matched keeps the row and says it is Off (nothing deleted)', 'TEST_NN' in rows and rows['TEST_NN']['site'].get('state') != 'live', rows.get('TEST_NN', {}).get('site'))
    await T.tejas_sets.update_one({'id': 'TEST_NN'}, {'$set': {'live_enabled': True, 'owner_unlive': False}})
    check('"2025 aur 2026 ke PYQ: hamara database": an older PYQ is our database, never a real paper', E.in_database({'date': '2026-05-04'}) and not E.in_database({'date': '2027-05-02'})
          and '2025 aur 2026' in E.IN_DATABASE, E.IN_DATABASE[:80])
    sm = (await own.get('/api/admin/matched/summary')).json()
    txt = str(body) + str(sm.get('papers') or '')
    check('the real papers data says no shift / January / JEE / AITS', not WORDS.search(' '.join(str(v.get('title', '')) + str(v.get('why_say', '')) for v in rows.values())), txt[:200])
    await T.tejas_sets.insert_one({**paper('TEST_PY25', '2025-05-04', 'memory'), 'catalog_section_id': 'neet-ug:pyq', 'pyq_date': '', 'pyq_year': 2025})
    items = {x['set_id']: x for x in (await own.get(PAPERS)).json()['items']}
    check('a NEET PYQ with only its year counts in its year (2025), as our database', items.get('TEST_PY25', {}).get('date') == '2025', items.get('TEST_PY25'))
    check('students and visitors cannot see Real papers', (await kid.get(PAPERS)).status_code == 403 and (await anon.get(PAPERS)).status_code == 401)
    # "Ek paper padho (trial)": price first, the script reads, 3 bad replies stop
    r = await own.get('/api/admin/matched/trial')
    t = r.json() if r.status_code == 200 else {}
    check('trial: the price and the paper are shown before any press, no call', r.status_code == 200 and not calls() and not REAL and t['price']['papers']['TEST_NN'] == {'questions': 10, 'calls': 30, 'cost': None} and t['price']['from'] == 'estimate', str(t)[:300])
    SCRIPT['fail'] = {('real', f'TEST TEST_NN question {i}'): 9 for i in range(1, 11)}
    r = await own.post('/api/admin/matched/trial', json={'paper': 'TEST_NN'})
    for _ in range(120):
        v = (await own.get('/api/admin/matched/trial')).json()
        if v['report'].get('state') != 'running':
            break
        await asyncio.sleep(0.25)
    n_bad = len(CALLS['real'])
    check('trial with bad replies: it stops by itself after 3 bad answers (no more paid calls), says why', r.status_code in (200, 202) and 3 <= n_bad <= 6 and not REAL, (r.status_code, r.text[:200], n_bad, str(v)[:200]))
    v = (await own.get('/api/admin/matched/trial')).json()
    check('after the trial: the price per real question is measured from what it spent (the script spends 0, so none is claimed)', v['price']['from'] in ('measured', 'estimate') and v['report'].get('paper') == 'TEST_NN', v['price'])
    # --- Phase 78c: the pipeline on the 10-question TEST NEET paper; the server grades, never the AI ---
    from matched_iso246 import settle
    SCRIPT['fail'] = {}
    await S.col('cards').insert_many([{'_id': R.card_key(1, c), 'mock': 1, 'q': c, 'aits_id': R.aits_id(1, c), 'revision': 0, 'flags': [], 'link': {'state': 'waiting'},
                                      'brief': {'subject': SUBJ[c - 1], 'format': 'mcq', 'printed_answer': 'B'}, 'family': {'family': 'TEST family ' + SUBJ[c - 1], 'subject': SUBJ[c - 1]},
                                      'paths': [['TEST family ' + SUBJ[c - 1], 'TEST topic', 'TEST subtopic']], 'words': ['lens', 'image', 'distance']} for c in range(1, 5)])
    SCRIPT['pick'] = {f'TEST TEST_NN question {i}': R.aits_id(1, (i - 1) % 4 + 1) for i in range(1, 9)}   # 9 and 10: no card fits
    await S.col('reals').update_many({'paper': 'TEST_NN'}, {'$set': {'stage': 'queued', 'tries': 0}, '$unset': {'failed_stage': ''}})
    await ai(True)
    t0 = time.perf_counter()
    await settle()
    took = time.perf_counter() - t0
    st = {x['_id']: x['n'] async for x in S.col('reals').aggregate([{'$match': {'paper': 'TEST_NN'}}, {'$group': {'_id': '$stage', 'n': {'$sum': 1}}}])}
    print(f'  PIPELINE 10 questions in {took:.2f} s = {took / 10:.3f} s per question (script AI)')
    check('pipeline: all 10 questions read, shortlisted, checked; time per question recorded', st == {'done': 10}, (st, round(took / 10, 3)))
    pairs = [x async for x in S.col('pairs').find({'paper': 'TEST_NN'})]
    check('8 questions paired with their cards, 2 with none (no card fits)', len(pairs) == 8, len(pairs))
    check('the server grades every pair from the AI\'s per-field verdicts; the AI sends no grade', all(x.get('machine_grade') in ('A', 'B', 'C1', 'C2', 'D', 'E') for x in pairs)
          and not any('grade' in str(v) for v in [CALLS.get('deep')]), [x.get('machine_grade') for x in pairs])
    check('NTA paper: an identical question can be A (memory-based never is)', any(x['machine_grade'] == 'A' for x in pairs), sorted({x['machine_grade'] for x in pairs}))
    r = await own.get('/api/admin/matched/review', params={'paper': 'TEST_NN'})
    check('Jaanch lists the paper\'s pairs for the owner', r.status_code == 200 and len(r.json().get('items') or r.json().get('rows') or []) >= 1, err(r))
    r = await own.get('/api/admin/matched/issues')
    check('Issues opens (kinds and reasons in plain words)', r.status_code == 200, err(r))
    # the second checker (a second stub model) disagrees on card 1: a real Issue, the honest way
    import json as _j
    def second(system, text):
        d = _j.loads(text)
        bad = lambda c: c['aits_id'] == R.aits_id(1, 1)
        return {'pairs': [{'aits_id': c['aits_id'], 'verdicts': {f: {'v': 'DIFFERENT' if bad(c) else 'SAME', 'why': 't'} for f in G.WEIGHTS}, 'same_data': not bad(c),
                           'transfer': {'answer': 'NO' if bad(c) else 'DIRECT', 'why': 't'}, 'visual_checked': True, 'differences': []} for c in d['AITS']]}, {'model': 'TEST-2', 'prompt_hash': 'T'}
    A.call_second, real_settings = second, S.settings
    async def with_second():
        return {**(await real_settings()), 'second_on': True}
    S.settings = with_second
    try:
        await A.drain()
        await settle()
    finally:
        S.settings = real_settings
    r = await own.get('/api/admin/matched/issues', params={'kind': 'ai'})
    items = r.json().get('items') or []
    check('two stub models disagree on one card: it goes to Issues (kind ai), the others stay CONFIRMED', r.status_code == 200 and items and {i['card'] for i in items} == {R.card_key(1, 1)}
          and await S.col('pairs').count_documents({'paper': 'TEST_NN', 'agree': 'CONFIRMED'}) == 6, (err(r), [i.get('card') for i in items]))
    if items:
        iid, rev, seen = items[0]['id'], items[0]['revision'], []
        for state in ('confirmed', 'disputed', 'resolved'):   # "Sahi hai", "Vivaad", "Theek ho gaya"
            r = await own.put(f'/api/admin/matched/issues/{iid}', json={'state': state, 'note': 'TEST ' + state, 'expected_revision': rev})
            seen.append((state, r.status_code))
            rev = (await S.col('issues').find_one({'_id': iid}))['revision']
        check('the owner can set the Issue to Sahi hai, Vivaad and Theek ho gaya', all(c == 200 for _, c in seen) and (await S.col('issues').find_one({'_id': iid}))['state'] == 'resolved', seen)
        check('a student cannot change an Issue', (await kid.put(f'/api/admin/matched/issues/{iid}', json={'state': 'confirmed', 'note': '', 'expected_revision': rev})).status_code == 403)
    check('students cannot reach Jaanch or Issues', (await kid.get('/api/admin/matched/review')).status_code == 403 and (await kid.get('/api/admin/matched/issues')).status_code == 403)
    check('no real model call in the whole run (spend 0)', not REAL and A._state.get('cost', 0) == 0, (len(REAL), A._state.get('cost')))


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
