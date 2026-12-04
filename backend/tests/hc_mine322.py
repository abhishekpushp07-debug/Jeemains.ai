"""TEST-ONLY iteration 322 (High Chance 900, Phase 5): "Mere High Chance mocks" door. The student's own HC mocks of every way (an old one
without a way reads Random), newest first in pages, numbered in the order they were made (read, never written), Start -> Resume ->
Result from his last own attempt (a Mistake retry never counts), last and best score, made / taken / best, coverage "all"; another
student sees only his own; behind the chapter-wise switch; reads only; My Tests unchanged. Isolated test DB (kept), no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/hc_mine322.py
"""
import asyncio
import copy
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc_upload311 import ADMIN, DB, H, J, RESULTS, check, client, mkstaff  # noqa: E402
from hc_cw320 import ask, ch, make, results, rev, seed, switch  # noqa: E402
from tejas import structure  # noqa: E402

DOOR = '/api/high-chance/my-mocks'


async def mine(c, **q):
    r = await c.get(DOOR, params=q)
    return r.status_code, J(r)


async def start(c, pid):
    r = await c.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    return J(r) if r.status_code == 200 else {}


async def answer_all(c, a, pid):
    key = {q['id']: q['answer'] for q in (await DB.tejas_choice_papers.find_one({'id': pid}, {'_id': 0, 'questions.id': 1, 'questions.answer': 1}))['questions']}
    got = []
    for q in a.get('questions', []):
        r = await c.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': key[q['id']], 'revision': 1, 'request_id': 'TEST' + uuid.uuid4().hex})
        got.append(r.status_code)
    return got.count(200)  # the seed's made-up MCQs keep list options, so only its numericals can be saved right


def snap(rows):
    return sorted((copy.deepcopy(r) for r in rows), key=lambda r: r['id'])


async def records():
    return snap(await DB.tejas_choice_papers.find({}, {'_id': 0}).to_list(None)), snap(await DB.tejas_attempts.find({}, {'_id': 0}).to_list(None))


async def gates(own, stu):
    await seed()
    r = await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': True, 'Mathematics': False}, 'expected_revision': await rev(own)})
    check('setup: Physics and Chemistry open', r.status_code == 200, r.text[:150])
    check('never saved by the owner: my mocks open to students ("Sab students", owner\'s decision 4 Dec)', (await mine(stu))[0] == 200)
    await switch(own, 'off')
    check('switch saved Off: my mocks 403 (nothing shown)', (await mine(stu))[0] == 403)
    await switch(own, 'test')
    check('switch "Sirf test account": a plain student 403', (await mine(stu))[0] == 403)
    await switch(own, 'all')
    code, d = await mine(stu)
    check('no mocks yet: empty page, made 0, taken 0, no best, 1 page', code == 200 and d['items'] == [] and d['total'] == 0 and d['pages'] == 1
          and d['counts'] == {'made': 0, 'taken': 0, 'best': None} and d['exam'] == 'jee-main' and d['server_now'] > 0, d)


async def made(stu, uid):
    """An old mock without a way (made long ago), then Random (the door the app uses too), Weightage and Khud chuno, in this order."""
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TESTmine322r' + uuid.uuid4().hex[:6], 'mode': 'random',
                                                       'counts': {'Physics': 0, 'Chemistry': 3, 'Mathematics': 0}})
    rnd = J(r)['set_id']
    old = await DB.tejas_choice_papers.find_one({'id': rnd}, {'_id': 0})
    old.update(id='TEST_old322', _id='TEST_old322', request_key='TESTold322', created_at=old['created_at'] - 86400 * 30)
    old.pop('mode', None)
    await DB.tejas_choice_papers.insert_one(old)
    three = [ch('Physics', 'TEST Kinematics'), ch('Physics', 'TEST Optics'), ch('Physics', 'TEST Rotation')]
    r, _ = await make(stu, ask(three, total=10))
    wt = J(r)['set_id']
    d = J(await stu.get('/api/high-chance/chapters'))
    ids = [i for s in d['subjects'] if s['name'] == 'Chemistry' for c in s['chapters'] for i in c['ids']][:2] + \
          [i for s in d['subjects'] if s['name'] == 'Physics' for c in s['chapters'] for i in c['ids']][:1]
    picks = [ch('Chemistry', 'TEST Atomic'), ch('Chemistry', 'TEST Bonding'), ch('Physics', 'TEST Kinematics')]
    r, _ = await make(stu, {**ask(picks, mode='chapter_pick'), 'question_ids': ids})
    pk = J(r).get('set_id')
    check('setup: four mocks made (old, Random, Weightage, Khud chuno)', bool(rnd and wt and pk), r.text[:150])
    return rnd, wt, pk


async def listing(stu, rnd, wt, pk):
    code, p1 = await mine(stu, per_page=2)
    code2, p2 = await mine(stu, per_page=2, page=2)
    got = [(x['number'], x['paper_id'], x['kind']) for x in p1['items'] + p2['items']]
    check('newest first, numbered in the order made: #4 Khud chuno, #3 Weightage, #2 Random, #1 the old one (reads Random)',
          code == code2 == 200 and got == [(4, pk, 'Khud chuno'), (3, wt, 'Weightage'), (2, rnd, 'Random'), (1, 'TEST_old322', 'Random')], got)
    check('pages: 2 per page -> 2 pages, total 4', p1['pages'] == 2 and p1['total'] == 4 and p1['page'] == 1 and p2['page'] == 2 and p1['per_page'] == 2)
    w = p1['items'][1]
    check('a weightage mock says its questions, marks, minutes, subjects and chapters; not started yet -> Start, no attempt, no score',
          w['questions'] == 10 and w['maximum'] == 40 and w['minutes'] and w['subjects'] == {'Physics': 10} and w['chapters'] == 3
          and w['state'] == 'start' and w['attempt'] is None and w['score'] is None and w['best'] is None and w['tries'] == 0, w)
    check('Khud chuno across subjects: its subjects', p1['items'][0]['subjects'] == {'Physics': 1, 'Chemistry': 2}, p1['items'][0]['subjects'])
    check('a page past the end: empty items, same total', (await mine(stu, page=9))[1]['items'] == [] and (await mine(stu, page=9))[1]['total'] == 4)
    for q, bad in (('per_page', 0), ('per_page', 51), ('page', 0)):
        check(f'{q}={bad}: 422', (await stu.get(DOOR, params={q: bad})).status_code == 422)
    check('another exam: 422', (await stu.get(DOOR, params={'exam': 'neet'})).status_code == 422)
    check('needs a sign-in (401)', (await client().get(DOOR)).status_code == 401)


async def states(stu, rnd, wt):
    a = await start(stu, wt)
    code, d = await mine(stu)
    w = next(x for x in d['items'] if x['paper_id'] == wt)
    check('started -> Resume with its attempt and end time ahead', w['state'] == 'resume' and w['attempt']['id'] == a.get('id')
          and w['attempt']['status'] == 'active' and w['attempt']['deadline'] > d['server_now'] and w['tries'] == 1, w)
    right = await answer_all(stu, a, wt)
    await stu.post(f"/api/attempts/{a['id']}/submit")
    await results(stu, a['id'])
    b = await start(stu, rnd)
    await stu.post(f"/api/attempts/{b['id']}/submit")
    await results(stu, b['id'])
    d = (await mine(stu))[1]
    w, r = next(x for x in d['items'] if x['paper_id'] == wt), next(x for x in d['items'] if x['paper_id'] == rnd)
    check(f'{right} answered right and submitted -> Result, completed, score {4 * right}, best the same', right > 0 and w['state'] == 'result'
          and w['attempt']['status'] == 'completed' and w['score'] == 4 * right and w['best'] == 4 * right, w)
    check('nothing answered -> Result with 0', r['state'] == 'result' and r['score'] == 0 and r['best'] == 0, r)
    check(f'counts: made 4, taken 2, best = Mock #3 {4 * right}/40 ({round(right * 10)}%)', d['counts'] == {'made': 4, 'taken': 2, 'best': {
        'number': 3, 'paper_id': wt, 'score': 4 * right, 'maximum': 40, 'percent': round(right * 10)}}, d['counts'])
    rt = await stu.post(f"/api/attempts/{b['id']}/retry", json={'start_key': 'TESTretry' + uuid.uuid4().hex})
    r2 = next(x for x in (await mine(stu))[1]['items'] if x['paper_id'] == rnd)
    check('a Mistake retry ("Galtiyan dobara") never counts: the Random mock still shows its own Result, 1 try',
          rt.status_code == 200 and r2['state'] == 'result' and r2['attempt']['id'] == b['id'] and r2['tries'] == 1, (rt.text[:120], r2))
    return a


async def expired(stu, pk):
    c = await start(stu, pk)
    await DB.tejas_attempts.update_one({'id': c['id']}, {'$set': {'deadline': time.time() - 5}})
    k = next(x for x in (await mine(stu))[1]['items'] if x['paper_id'] == pk)
    check('time over but not yet submitted -> Result ("expired"), taken counts it', k['state'] == 'result' and k['attempt']['status'] == 'expired', k)


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await structure.seed()
    own, _ = await mkstaff('owner', 'hc322m')
    stu, other = client(), client()
    for c in (stu, other):
        r = await c.post('/api/auth/phone/signup', json={'phone': '96' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
        check('student signup (isolated)', r.status_code == 200, r.text[:150])
    uid = J(await stu.get('/api/auth/me')).get('id')
    await gates(own, stu)
    rnd, wt, pk = await made(stu, uid)
    await listing(stu, rnd, wt, pk)
    await states(stu, rnd, wt)
    await expired(stu, pk)
    check('taken now 3 (the expired one too)', (await mine(stu))[1]['counts']['taken'] == 3)
    code, d = await mine(other)
    check("another student sees only his own (none)", code == 200 and d['items'] == [] and d['counts']['made'] == 0, d)
    before = await records()
    mt = J(await stu.get('/api/my/tests', params={'tab': 'completed', 'kind': 'high_chance'}))
    await mine(stu)
    await mine(stu, page=2, per_page=1)
    after = await records()
    mt2 = J(await stu.get('/api/my/tests', params={'tab': 'completed', 'kind': 'high_chance'}))
    check('reads only: every paper and attempt record exactly as before (numbers are never written)', before == after)
    strip = lambda x: {k: v for k, v in x.items() if k != 'server_now'}  # noqa: E731
    check('My Tests unchanged: its High chance rows the same before and after, the retry and both results there',
          strip(mt) == strip(mt2) and len(mt['items']) >= 2, (len(mt.get('items', [])), mt.get('total')))
    cv = J(await stu.get('/api/high-chance/coverage'))
    s = cv.get('subjects', {})
    check('coverage "all" = the open subjects summed (the "out of 900")', cv.get('all') == {
        'total': sum(x['total'] for x in s.values()), 'seen': sum(x['seen'] for x in s.values()),
        'percent': cv['all']['percent'] if cv.get('all') else None} and cv['all']['total'] > 0, cv)
    await switch(own, 'off')
    check('switch back Off: my mocks 403 at once', (await mine(stu))[0] == 403)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} hc_mine322 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
