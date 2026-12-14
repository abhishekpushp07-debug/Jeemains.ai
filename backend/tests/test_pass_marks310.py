"""TEST-ONLY iteration 310: the TEST copy's sign and that it is counted nowhere (pockets 1 and 2), same harness as tests/test_pass309.py.
P1 the copy's paper, its attempt (start, read) and its result say test_pass: true and result_release: "immediate"; a normal attempt does not.
P2 the copy's attempt (and its retry) stays out of the attempt list, My Tests, the exam history, Misfire, the Dream meter's attempts,
   the class figures and the series history; it opens only from the "Aage ke AITS" page.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/test_pass_marks310.py   (drops only its own disposable database)
"""
import asyncio
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_pass309 import SERIES, TP, copies, fingerprint, marks, me, setup  # noqa: E402
from question_records_iso254 import DB, RESULTS, H, J, check, mkstaff  # noqa: E402
from source_hidden248 import graded, student  # noqa: E402
from structure_iso173 import start  # noqa: E402

from tejas import structure  # noqa: E402


def sign(d):
    return d.get('test_pass') is True and d.get('result_release') == 'immediate'


async def sit(tester, cid):
    d = J(await tester.get(f'/api/my/sets/{cid}'))
    check('P1: the copy paper says test_pass true, result immediate', sign(d), {k: d.get(k) for k in ('test_pass', 'result_release')})
    r = await start(tester, cid); a = J(r); aid = a.get('id')
    check('P1: the started attempt says the same', r.status_code == 200 and sign(a), r.text[:200])
    check('P1: reading the attempt again says the same', sign(J(await tester.get(f'/api/attempts/{aid}'))))
    await tester.post(f'/api/attempts/{aid}/begin')
    real = {x['id']: x for x in (await DB.tejas_sets.find_one({'id': cid}))['questions']}
    mcq = [q for q in a['questions'] if real[q['id']].get('type') == 'mcq']
    right, wrong = mcq[0], mcq[1]
    other = next(x for x in 'ABCD' if x != str(real[wrong['id']].get('answer')))
    for q, v in ((right, real[right['id']]['answer']), (wrong, other)):
        await tester.put(f"/api/attempts/{aid}/answers/{q['id']}", json={'value': v, 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())})
    await tester.post(f'/api/attempts/{aid}/submit')
    r, res = await graded(tester, aid)
    check('P1: the result is out at once and says test_pass true, result immediate', r.status_code == 200 and sign(res)
          and (res.get('summary') or {}).get('score') == 3, (r.status_code, res.get('summary'), res.get('test_pass')))
    return aid


async def nowhere(tester, tid, aid):
    from tejas import class_stats, dreams
    from tejas.attempts import attempt_view
    doc = await DB.tejas_attempts.find_one({'id': aid}, {'_id': 0})
    check('P2: the attempt carries test_pass in the database', doc.get('test_pass') is True)
    hist = J(await tester.get('/api/attempts'))
    check('P2: not in the attempt list', not any(x['id'] == aid for x in hist.get('items', [])), len(hist.get('items', [])))
    mt = J(await tester.get('/api/my/tests', params={'tab': 'completed'}))
    ids = [x.get('id') or x.get('attempt_id') for x in mt.get('items', [])]
    check('P2: not in My Tests (completed tab and the counts)', aid not in ids and (mt.get('counts') or {}).get('completed') == 0, (mt.get('counts'), ids[:3]))
    nav = J(await tester.get('/api/exam-navigation/jee-main/history'))
    check('P2: not in the JEE Main history', not any(aid in str(x) for x in nav.get('items', [])) and nav.get('total', 0) == 0, nav.get('total'))
    await tester.get('/api/my/misfire/summary')
    check('P2: its wrong answer is not a Misfire', await DB.tejas_misfires.count_documents({'user_id': tid}) == 0
          if 'tejas_misfires' in await DB.list_collection_names() else True)
    check('P2: not among the Dream meter\'s attempts', not any(x.get('id') == aid for x in await dreams.released_attempts(tid)))
    check('P2: not in the class figures', await class_stats.record(doc) is None)
    sh = J(await tester.get(f'/api/series/{SERIES}/history'))
    check('P2: not in the series history', sh.get('total') == 0, sh.get('total'))
    check('P1: a normal attempt has no test_pass sign', 'test_pass' not in attempt_view({'questions': []}) and 'result_release' not in attempt_view({'questions': []}))
    r = await tester.post(f'/api/attempts/{aid}/retry', json={'start_key': str(uuid.uuid4())})
    rid = J(r).get('id')
    rdoc = await DB.tejas_attempts.find_one({'id': rid}, {'_id': 0, 'test_pass': 1, 'mode': 1}) if rid else None
    check('P2: its mistake retry is a TEST attempt too and stays out of the list', r.status_code == 200 and rdoc and rdoc.get('test_pass') is True
          and not any(x['id'] == rid for x in J(await tester.get('/api/attempts')).get('items', [])), (r.status_code, r.text[:200]))
    row = next(x for x in J(await tester.get(TP))['days'] if x.get('attempt'))
    check('P2: the "Aage ke AITS" page still shows the copy\'s result', (row['attempt'] or {}).get('id') in (aid, rid), row.get('attempt'))


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await structure.seed()
    try:
        own, _ = await mkstaff('owner', 'c310')
        day, sid = await setup(own)
        if sid:
            before = await fingerprint(sid)
            tester, other = await student(), await student()
            tid = (await me(tester))['id']
            await marks(own, tester, tid, other)
            cid = await copies(tester, other, day, sid, before)
            if cid:
                aid = await sit(tester, cid)
                if aid:
                    await nowhere(tester, tid, aid)
                check('P2: the real paper is still byte for byte as before', await fingerprint(sid) == before)
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # this run's throw-away DB only
        print('dropped', H.TEST_DB, flush=True)
        bad = [n for n, ok in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
