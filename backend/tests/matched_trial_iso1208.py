"""TEST-ONLY 8 Dec 2026: Matched one-paper trial (owner-approved paid reading of ONE PYQ paper) and the reader's money guards.
Trial = reads only (no AITS card, no shortlist, no deep check), one paper, its time / calls / money and the Google-page gate. Guards: a
source-only question whose picture cannot come is never sent to the AI; 3 useless replies in a row stop the AI (drain and trial) instead of
failing the whole line; each stop keeps a short reason. Throw-away isolated DB (dropped at the end); the model is a script (no paid call).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_trial_iso1208.py
"""
import asyncio
import importlib
import inspect
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, client, err, paper, staff, student  # noqa: E402

from tejas import astra, structure  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas.book_store import identity  # noqa: E402

TRIAL = '/api/admin/matched/trial'
ORIG_CALL = astra._call
FP = {'F1': 'thin lens image distance', 'F2': 'object before a convex lens', 'F3': 'NUMBERS', 'F4': 'image position', 'F5': 'VALUE',
      'F6': 'lens formula, sign convention', 'F7': 'apply the lens formula', 'F8': 'one over f', 'F9': 'none', 'F10': 'STANDARD'}
CALLS = []
MODE = {'kind': 'ok', 'disagree': set()}


class E400(Exception):
    status_code = 400


def fake_call(system, text, images, schema, max_tokens, timeout=80, runner=None, costs=None):
    """astra._call, scripted: real matched_ai.call_model runs around it (so its money count is tested)."""
    d = json.loads(text)
    CALLS.append((system == A.READ_REAL and 'real' or system == A.READ_AITS and 'aits' or 'other', d.get('question_text') or d.get('id')))
    if MODE['kind'] == 'fast400':
        raise astra.provider_failure(E400('TEST bad request'))
    if costs is not None:
        costs.append(0.1)
    if MODE['kind'] == 'junk':
        raise astra.provider_failure(ValueError('TEST not json'))
    name = d['question_text']
    return {'stem': name, 'options': ['1', '2', '3', '4'], 'visual': {'type': 'None'}, 'key_agrees': name not in MODE['disagree'],
            'solution': {'concept': 'x', 'steps': [{'title': 'TEST step', 'work': 'TEST work'}], 'answer': 'B'},
            'paths': [{'family': 'TEST family ' + d['subject'], 'topic': 'TEST topic', 'subtopic_family': 'TEST sub', 'is_new': False}],
            'alt_families': [], 'fingerprint': FP, 'problems': []}, {'model': astra.MODEL, 'prompt_hash': 'TEST'}


async def pyq(pid, n, on=False, picture_at=()):
    p = paper(pid, '2026-01-28', 2, 'nta', n=n, catalog_section_id='jee-main:pyq', pyq_year=2026)
    p.pop('attempt_origin')
    for q in p['questions']:
        if q['number'] in picture_at:
            q.update(render_mode='source', text=f'Question {q["number"]}. Read the original source region.',
                     q_refs=[{'file_id': 'TEST_missing_file', 'page': 1, 'rect': [0, 0, 10, 10]}])
    await T.tejas_sets.insert_one(p)
    t = 1000.0
    await S.col('papers').insert_one({'_id': pid, 'origin': 'nta', 'on': on, 'title': p['title'], 'date': '2026-01-28', 'shift': 2, 'questions': n, 'created_at': t})
    await S.col('reals').insert_many([{'_id': identity('matched-real', pid, q['id']), 'paper': pid, 'set_id': pid, 'qid': q['id'], 'number': q['number'],
                                       'subject': q['subject'], 'format': 'mcq', 'answer': 'B', 'stage': 'queued', 'tries': 0, 'created_at': t} for q in p['questions']])
    return p


async def stages(pid):
    return {r['number']: (r['stage'], r.get('tries'), r.get('why')) async for r in S.col('reals').find({'paper': pid})}


async def finish(c):
    for _ in range(400):
        r = await c.get(TRIAL)
        if r.json()['report'].get('state') != 'running':
            return r.json()
        await asyncio.sleep(0.05)
    return r.json()


async def main():
    astra._call = fake_call   # before any request: the app may start its worker by itself
    importlib.reload(A)       # the harness blocks matched_ai.call_model; this suite tests the real one around the scripted astra._call
    await structure.seed()
    own, kid, anon = await staff('owner'), await student('9812301208'), client()
    p = inspect.signature(ORIG_CALL).parameters
    check('0. other callers of the shared model call are unchanged: costs is an optional last argument, default None',
          list(p)[-1] == 'costs' and p['costs'].default is None and p['runner'].default is asyncio.run, list(p))
    await S.col('cards').insert_one({'_id': 'M01-Q01', 'mock': 1, 'q': 1, 'link': {'state': 'attached', 'read_key': 'TEST-k1', 'record': 'TEST-rec'},
                                     'brief': {'subject': 'Physics', 'format': 'mcq'}})

    # A. owner only
    check('A. a student 403, no sign-in 401 (view and start)', (await kid.get(TRIAL)).status_code == 403 and (await anon.get(TRIAL)).status_code == 401
          and (await kid.post(TRIAL, json={'paper': 'x'})).status_code == 403 and (await anon.post(TRIAL, json={'paper': 'x'})).status_code == 401)
    r = await own.post(TRIAL, json={'paper': 'TEST_NOPE'})
    check('A. an unknown paper 404, an empty name 422', r.status_code == 404 and (await own.post(TRIAL, json={'paper': ''})).status_code == 422, err(r))

    # B. one paper read: reads only, its numbers, the gate; the AITS card waiting is not read; nothing else runs
    await pyq('TEST_P1', 6, picture_at=(2,))
    MODE['disagree'] = {'TEST TEST_P1 question 4'}
    v = (await own.get(TRIAL)).json()
    check('B. the paper list counts what is left to read', v['papers'].get('TEST_P1') == {'total': 6, 'read': 0, 'todo': 6} and not v['busy'], v['papers'])
    r = await own.post(TRIAL, json={'paper': 'TEST_P1'})
    check('B. start answers at once with the report running', r.status_code == 200 and r.json()['report']['state'] in ('running', 'done'), err(r))
    rep = (await finish(own))['report']
    st = await stages('TEST_P1')
    reads = [x for k, x in CALLS if k == 'real']
    check('B. 5 read, the picture question never sent to the AI: 5 calls, all reads, no AITS / shortlist / deep call', len(CALLS) == 5 and len(reads) == 5
          and all('question 2' not in x for x in reads), CALLS)
    check('B. the picture question stops after 2 tries with its reason; the others stand at "read" (matching stays for later)',
          st[2] == ('failed', 2, 'ValueError:picture') and all(st[i][0] == 'read' for i in (1, 3, 4, 5, 6)), st)
    check('B. report: done, 5 / 6 read, 1 not read, 5 calls, $0.50, seconds counted', (rep['state'], rep['read'], rep['todo'], rep['failed'], rep['calls'], rep['cost'])
          == ('done', 5, 6, 1, 5, 0.5) and isinstance(rep['seconds'], int), rep)
    check('B. the Google-page gate: 4 ready, 1 held for the key, the picture miss named', rep['gate'] == {'ready': 4, 'held': {'key': 1}, 'misses': {'ValueError:picture': 1}}, rep.get('gate'))
    card = await S.col('cards').find_one({'_id': 'M01-Q01'})
    check('B. the AITS card waiting in the line was not read, the lease is free', 'read' not in card and not (await own.get(TRIAL)).json()['busy'], card)

    # C. nothing left -> 422; the trial never reads twice
    n = len(CALLS)
    await S.col('reals').update_one({'paper': 'TEST_P1', 'number': 2}, {'$set': {'stage': 'gone'}})
    r = await own.post(TRIAL, json={'paper': 'TEST_P1'})
    check('C. all read: 422 with the reason, no call', r.status_code == 422 and 'pehle se padhe' in (err(r) or '') and len(CALLS) == n, err(r))

    # D. the AI answers fast with a request error: stop after 3, not the whole paper
    await pyq('TEST_P2', 8)
    MODE['kind'] = 'fast400'
    n = len(CALLS)
    await own.post(TRIAL, json={'paper': 'TEST_P2'})
    rep = (await finish(own))['report']
    st = await stages('TEST_P2')
    check('D. 3 calls only, then stopped with the reason on the screen', len(CALLS) - n == 3 and rep['state'] == 'stopped' and 'lagatar' in rep['note'] and rep['calls'] == 3, (len(CALLS) - n, rep))
    check('D. question 1 stopped after 2 tries, question 2 had 1 try, 6 wait untouched; the reason is kept (category + HTTP status)',
          st[1] == ('failed', 2, 'reply:provider_response:400') and st[2] == ('queued', 1, 'reply:provider_response:400')
          and all(st[i] == ('queued', 0, None) for i in range(3, 9)), st)
    check('D. no money counted for a request the AI refused', rep['cost'] == 0, rep)

    # E. the AI is back: "dobara" goes on, the stopped one is read again (never read before), nothing read twice
    MODE['kind'] = 'ok'
    n = len(CALLS)
    await own.post(TRIAL, json={'paper': 'TEST_P2'})
    rep = (await finish(own))['report']
    st = await stages('TEST_P2')
    check('E. all 8 read in 8 calls, report done 8 / 8', len(CALLS) - n == 8 and all(s[0] == 'read' for s in st.values()) and (rep['read'], rep['todo'], rep['state']) == (8, 8, 'done'), rep)

    # F. junk replies (the AI answered, not usable): money counted, stops after 3
    await pyq('TEST_P3', 5)
    MODE['kind'] = 'junk'
    await own.post(TRIAL, json={'paper': 'TEST_P3'})
    rep = (await finish(own))['report']
    check('F. junk: stopped after 3 calls, $0.30 counted', (rep['state'], rep['calls'], rep['cost']) == ('stopped', 3, 0.3), rep)

    # G. busy: another run holds the AI -> 409, the view says busy
    token = await S.take('ai', 60)
    r = await own.post(TRIAL, json={'paper': 'TEST_P3'})
    check('G. AI busy: 409 with the reason, the view says busy', r.status_code == 409 and 'doosra kaam' in (err(r) or '') and (await own.get(TRIAL)).json()['busy'], err(r))
    await S.release('ai', token)

    # H. the daily allowance still stops the trial
    MODE['kind'] = 'ok'
    rev = (await S.settings())['revision']
    await S.save_settings({'ai_daily': 0}, rev, 'TEST')
    n = len(CALLS)
    await own.post(TRIAL, json={'paper': 'TEST_P3'})
    rep = (await finish(own))['report']
    check('H. allowance 0: stopped with the allowance note, no call', rep['state'] == 'stopped' and 'seema' in rep['note'] and len(CALLS) == n, rep)
    await S.save_settings({'ai_daily': 1500}, rev + 1, 'TEST')

    # I. the main worker has the same guard: a paper On, the AI refusing fast -> 3 calls, a note, the AITS card still not read
    await pyq('TEST_P4', 6, on=True)
    MODE['kind'] = 'fast400'
    n = len(CALLS)
    await A.drain()
    note = (await S.col('settings').find_one({'_id': 'ai'}) or {}).get('note', '')
    st = await stages('TEST_P4')
    check('I. drain: 3 calls, then the note; 4 questions wait; the AITS card not tried', len(CALLS) - n == 3 and 'lagatar' in note
          and sum(1 for s in st.values() if s == ('queued', 0, None)) == 4 and 'read' not in await S.col('cards').find_one({'_id': 'M01-Q01'}), (len(CALLS) - n, note, st))
    MODE['kind'] = 'ok'
    await S.col('papers').update_one({'_id': 'TEST_P4'}, {'$set': {'on': False}})

    # Z. the shared classification only gained two attributes
    e = astra.provider_failure(E400('x'))
    check('Z. provider_failure: same message as before, plus category and status', A.BAD_REPLY in str(e) and (e.category, e.status) == ('provider_response', 400))
    check('Z. no real DB handle touched', not H.leftover_real_handles())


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
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
