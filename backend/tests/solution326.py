"""TEST-ONLY iteration 326 (Phase 6): the Solution button during a JEE Main paper, server side, end to end. Isolated test DB (kept), storage in
memory, no AI. Papers: High Chance Random mocks of a machine-cut label book (every question has its solution page picture).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/solution326.py
"""
import asyncio
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, client, drain, mkstaff, upload  # noqa: E402
from hc_label_book324 import book_pdf  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import solution_rules as S  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
ADMIN = '/api/admin/high-chance/jee-main'


def J(r):
    try:
        b = r.json() or {}
        return b.get('data', b) if isinstance(b, dict) and b.get('_enveloped') else b
    except Exception:  # noqa: BLE001
        return {}


def E(r):
    try:
        return (json.loads(r.text) or {}).get('error') or {}
    except Exception:  # noqa: BLE001
        return {}


def K():
    return 'TEST' + uuid.uuid4().hex


async def signup(tag):
    c = client()
    r = await c.post('/api/auth/phone/signup', json={'phone': '95' + str(uuid.uuid4().int)[:8], 'pin': '4826', 'confirm_pin': '4826'})
    me = J(await c.get('/api/auth/me'))
    uid = me.get('id') or (me.get('user') or {}).get('id')
    check(f'{tag} signup (isolated)', r.status_code == 200 and bool(uid), r.text[:120])
    return c, uid


async def paper(stu, n=3, get_ready=False):
    r = await stu.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'TESTs326' + uuid.uuid4().hex[:8], 'mode': 'random',
                                                       'counts': {'Physics': n, 'Chemistry': 0, 'Mathematics': 0}})
    st = await stu.post(f"/api/sets/{J(r).get('set_id')}/start", json={'start_key': K(), **({'get_ready': True} if get_ready else {})})
    return J(st)


async def switch(own, **kinds):
    rev = J(await own.get('/api/admin/solution')).get('revision', 0)
    return await own.put('/api/admin/solution/switches', json={'switches': kinds, 'expected_revision': rev})


async def save(stu, aid, qid, value, rev, marked=False):
    return await stu.put(f'/api/attempts/{aid}/answers/{qid}', json={'value': value, 'marked': marked, 'revision': rev, 'request_id': K()})


def pure():
    base = {'exam': 'JEE Main', 'rules': {'minutes': 180}, 'mode': 'practice', 'test_kind': 'chapter'}
    cases = [({**base}, 'chapter'), ({**base, 'exam': 'bitsat'}, 'exam'), ({**base, 'series_id': 'x'}, 'aits'), ({**base, 'test_pass': True}, 'test_copy'),
             ({**base, 'mode': 'series_live'}, 'live'), ({**base, 'competition_end': 5}, 'live'), ({**base, 'rules': {'minutes': 180, 'bonus_rule': {'after': 130}}}, 'bonus'),
             ({**base, 'mode': 'preview'}, 'preview'), ({**base, 'mode': 'retry'}, 'retry'), ({**base, 'test_kind': 'high_chance'}, 'choice'),
             ({**base, 'test_kind': 'shift'}, 'pyq'), ({**base, 'test_kind': 'score200'}, 'score200'), ({**base, 'test_kind': None}, 'practice')]
    got = [(S.kind_of(a)[0] or S.kind_of(a)[1]) for a, _ in cases]
    check('which paper: JEE Main kinds map to their switch; AITS, TEST copy, live, competition, bonus and other exams never', got == [w for _, w in cases], got)
    a = {'rules': {'minutes': 180}, 'deadline': 1000.0, 'live_solution': {}}
    p = S.opening(a, 'q', 400.0)
    check('clock: open at 400 with 600 s paper left: sheet 600 s, end time 1600 (paper clock stopped)', p == {'until': 1000.0, 'paper_left': 600.0, 'ends_paper': False,
                                                                                                          'deadline': 1600.0}, p)
    used, dl = S.closing({'qid': 'q', 'opened_at': 400.0, 'until': 1000.0, 'paper_left': 600.0, 'ends_paper': False}, 520.0)
    check('clock: close after 120 s: 120 s used, end time 520 + 600 = 1120 (the unused 480 s given back)', (used, dl) == (120.0, 1120.0), (used, dl))
    a2 = {'rules': {'minutes': 180}, 'deadline': 1000.0, 'live_solution': {'spent': 7200 - 100, 'used': {}}}
    p2 = S.opening(a2, 'q', 400.0)
    check('clock: only 100 s of the 2 h total left: sheet 100 s and the paper ends with it (end time 500)', p2['ends_paper'] and p2['deadline'] == 500.0, p2)
    check('clock: a question whose 10 minutes are used up, a seen question, or no total left: refused', S.opening({**a, 'live_solution': {'used': {'q': 600}}}, 'q', 1) == 'question_time_over'
          and S.opening({**a, 'live_solution': {'locked': ['q']}}, 'q', 1) == 'already_seen'
          and S.opening({**a, 'live_solution': {'spent': 7200}}, 'q', 1) == 'total_time_over')
    check('untimed (Mistake retry): no clock', S.opening({'rules': {'minutes': 0}, 'deadline': 0}, 'q', 5)['until'] is None)
    check('has a solution: written, pictures or saved AI; a key-only question has none', [S.has_solution(q) for q in (
        {'solution': 'x'}, {'s_refs': [1]}, {'ai_solution': {'a': 1}}, {'solution': 'Supplied answer key: B', 'solution_kind': 'answer_key_only'}, {})]
          == [True, True, True, False, False])
    check('mark only: same answer and confidence', S.mark_only({'normalized_value': 'A', 'confidence': None}, {'value': 'A', 'marked': True})
          and S.mark_only({}, {'value': '', 'marked': True}) and not S.mark_only({'normalized_value': 'A'}, {'value': 'B'}))


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())

    async def no_ai(*a, **k):
        raise AssertionError('no AI here')
    R.ASK[0] = no_ai
    pure()
    await structure.seed()
    own, _ = await mkstaff('owner', 'sol326')
    b = await upload(own, book_pdf(), 'TEST_SOL book', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(60):
        await drain(100000)
        if (await DB.tejas_books.find_one({'_id': b['id']}))['state'] in ('published', 'failed'):
            break
    await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': J(await own.get(ADMIN))['revision']})
    stu, sid = await signup('student')
    tst, tid = await signup('test account')
    r = await own.post(f'/api/admin/students/{tid}/test-account')
    check('owner marks the second student as a test account', r.status_code == 200, r.text[:120])

    a = await paper(tst)
    aid, qs = a['id'], [q['id'] for q in a['questions']]
    sb = a.get('solution') or {}
    check('the start reply itself carries the Solution block (the button shows as the paper opens, owner 5 Dec): offered, every question has its solution',
          sb.get('offered') is True and set(sb.get('questions') or {}) == set(qs) and all(v.get('has') for v in sb['questions'].values()), sb)
    again = J(await tst.post(f"/api/sets/{a['set_id']}/start", json={'start_key': K()}))
    check('starting the same paper again (resume) also carries the block', again.get('id') == aid and (again.get('solution') or {}).get('offered') is True
          and set(again['solution'].get('questions') or {}) == set(qs), (again.get('id'), again.get('solution')))
    g = J(await tst.get(f'/api/attempts/{aid}'))
    o0 = J(await own.get('/api/admin/solution'))
    check('nothing saved by the owner: every type counts as Everyone (owner\'s decision, 4 Dec), the paper offers Solution',
          g.get('solution', {}).get('offered') is True and len(o0['kinds']) == 9 and all(k['state'] == 'all' for k in o0['kinds']), (g.get('solution', {}).get('reason'), o0['kinds']))
    r = await switch(own, choice='off')
    o1 = {k['key']: k['state'] for k in J(r)['kinds']}
    check('the owner saves Off for one type: his choice wins for that type only, the rest stay Everyone',
          o1['choice'] == 'off' and all(v == 'all' for k, v in o1.items() if k != 'choice'), o1)
    g = J(await tst.get(f'/api/attempts/{aid}'))
    check('saved Off: the paper says no Solution, reason switch_off', g.get('solution', {}).get('offered') is False
          and g['solution']['reason'] == 'switch_off' and g['solution'].get('reason_text'), g.get('solution'))
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0], 'request_key': K()})
    check('open with the switch Off: 403 switch_off, Hinglish sentence, end time and server_now', r.status_code == 403 and E(r).get('code') == 'switch_off'
          and E(r).get('message') == S.REFUSE['switch_off'][1] and E(r).get('deadline') and E(r).get('server_now'), r.text[:200])
    r = await switch(own, choice='test')
    check('owner: Student Choice + High Chance switch -> test accounts only', r.status_code == 200 and next(k for k in J(r)['kinds'] if k['key'] == 'choice')['state'] == 'test',
          r.text[:200])
    a2 = await paper(stu)
    g2 = J(await stu.get(f"/api/attempts/{a2['id']}"))
    check('a normal student still sees no Solution (switch on test accounts only)', g2['solution']['offered'] is False and g2['solution']['reason'] == 'switch_off')
    g = J(await tst.get(f'/api/attempts/{aid}'))
    blk = g['solution']
    check('the test account sees Solution: per question has / locked / time used, 10 minutes each, total = 5 h - paper time',
          blk['offered'] and set(blk['questions']) == set(qs) and all(v['has'] and not v['locked'] for v in blk['questions'].values())
          and blk['per_question_seconds'] == 600 and blk['total_seconds'] == 5 * 3600 - g['rules']['minutes'] * 60 and blk['open'] is None, blk)
    r = await save(tst, aid, qs[0], 'A', 1)
    check('answer save receipt carries the end time', r.status_code == 200 and J(r).get('deadline') == g['deadline'], r.text[:150])
    d0 = g['deadline']
    key = K()
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0], 'request_key': key})
    o = J(r)
    print('OPEN', {k: o.get(k) for k in ('deadline', 'server_now')}, o.get('solution', {}).get('answer'), o.get('state', {}).get('open'), flush=True)
    check('open Q1: its solution (answer + its solution page picture), Q1 locked, end time moved by the whole sheet (paper clock stopped)',
          r.status_code == 200 and o['solution']['answer'] == 'B' and len(o['solution']['pictures']) == 1 and o['state']['questions'][qs[0]]['locked']
          and o['state']['open']['question_id'] == qs[0] and abs(o['deadline'] - (d0 + 600)) < 3 and abs(o['state']['open']['paper_left'] - (d0 - o['server_now'])) < 1,
          (r.status_code, o.get('deadline'), d0))
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0], 'request_key': key})
    check('the same request key again: the same open sheet, nothing moves (duplicate)', r.status_code == 200 and J(r)['duplicate'] and J(r)['deadline'] == o['deadline'])
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[1], 'request_key': K()})
    check('a second solution while one is open: 409 solution_open naming the open one', r.status_code == 409 and E(r).get('code') == 'solution_open'
          and E(r).get('open_question_id') == qs[0], r.text[:200])
    r1, r2 = await save(tst, aid, qs[1], 'C', 1), await save(tst, aid, qs[0], 'D', 2)
    check('while a solution is open no answer changes (Q2 new answer, Q1 change): 409 solution_open', r1.status_code == r2.status_code == 409
          and E(r1).get('code') == E(r2).get('code') == 'solution_open', (r1.text[:120], r2.text[:120]))
    r = await save(tst, aid, qs[1], '', 1, marked=True)
    v = await tst.post(f'/api/attempts/{aid}/visit', json={'question_id': qs[1]})
    check('still works while open: Mark for review (mark-only save) and question open (visit, with end time)', r.status_code == 200 and v.status_code == 200
          and J(v).get('deadline') == o['deadline'] and J(v).get('server_now'), (r.text[:120], v.text[:120]))
    p1 = await tst.get(f'/api/attempts/{aid}/questions/{qs[0]}/asset/solution/0')
    p2 = await tst.get(f'/api/attempts/{aid}/questions/{qs[1]}/asset/solution/0')
    c1, c2 = await tst.get(f'/api/attempts/{aid}/solution/{qs[0]}'), await tst.get(f'/api/attempts/{aid}/solution/{qs[1]}')
    check('pictures and content: only the open question\'s, through the private picture route', p1.status_code == 200 and p1.headers.get('content-type', '').startswith('image')
          and p2.status_code == 403 and c1.status_code == 200 and c2.status_code == 409 and E(c2).get('code') == 'closed', (p1.status_code, p2.status_code, c2.text[:100]))
    await asyncio.sleep(1.2)
    r = await tst.post(f'/api/attempts/{aid}/solution/close', json={'question_id': qs[0]})
    c = J(r)
    check('close: the unused time comes back (end time = close time + paper time left at open), seconds counted',
          r.status_code == 200 and c['closed'] and 1 <= c['seconds'] < 5 and abs(c['deadline'] - (c['server_now'] + o['state']['open']['paper_left'])) < 1
          and c['state']['open'] is None and c['state']['questions'][qs[0]]['locked'], c)
    r = await tst.post(f'/api/attempts/{aid}/solution/close', json={'question_id': qs[0]})
    check('close again: nothing to close, no error', r.status_code == 200 and J(r)['closed'] is False)
    r1, r2 = await save(tst, aid, qs[0], 'D', 2), await save(tst, aid, qs[0], 'A', 2, marked=True)
    check('after the solution: Q1 answer stays (409 answer_locked), its Mark for review still changes', r1.status_code == 409 and E(r1).get('code') == 'answer_locked'
          and r2.status_code == 200, (r1.text[:150], r2.text[:150]))
    r = await save(tst, aid, qs[1], 'C', 2)
    check('other questions answer normally again', r.status_code == 200, r.text[:120])
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {f'live_solution.used.{qs[1]}': 600}})
    r0 = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[0], 'request_key': K()})
    check('a question whose solution was seen and closed: it does not open again in this test (409 already_seen)', r0.status_code == 409
          and E(r0).get('code') == 'already_seen' and E(r0).get('message') == S.REFUSE['already_seen'][1], r0.text[:150])
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[1], 'request_key': K()})
    check('a question whose 10 minutes are used: 409 question_time_over', r.status_code == 409 and E(r).get('code') == 'question_time_over', r.text[:150])
    allow = 5 * 3600 - g['rules']['minutes'] * 60
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {'live_solution.spent': allow - 30}})
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[2], 'request_key': K()})
    o3 = J(r)
    check('30 s of the total left: the sheet gets 30 s and the paper ends with it (end time = sheet end)', r.status_code == 200 and o3['state']['open']['ends_paper']
          and abs(o3['deadline'] - o3['state']['open']['until']) < .01 and abs(o3['state']['open']['question_left'] - 30) < 2, o3.get('state', {}).get('open'))
    t = time.time()
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {'live_solution.open.until': t - 2, 'deadline': t - 2}})   # time passes
    g = J(await tst.get(f'/api/attempts/{aid}'))
    check('total used up: the paper submitted by itself at that moment (time_limit)', g['status'] == 'completed' and g['reason'] == 'time_limit', (g['status'], g.get('reason')))
    res = {}
    for _ in range(30):
        res = J(await tst.get(f'/api/attempts/{aid}/results'))
        if res.get('status') == 'completed' and res.get('summary'):
            break
        await drain(100000)
        await asyncio.sleep(.2)
    sq = {q['id']: q for q in res.get('questions', [])}
    print('SEEN', res.get('solution_seen'), [(q['solution_seen_in_test'], q['solution_seen_seconds']) for q in sq.values()], flush=True)
    check('result: "solution time over" mark, 2 solutions seen, seconds per question', res.get('solution_seen', {}).get('solution_time_over') is True
          and res['solution_seen']['count'] == 2 and sq[qs[0]]['solution_seen_in_test'] and sq[qs[2]]['solution_seen_in_test']
          and not sq[qs[1]]['solution_seen_in_test'] and sq[qs[0]]['solution_seen_seconds'] > 0, res.get('solution_seen'))
    check('result: the locked Q1 answer is the one saved before the solution (A, marked wrong; the key is B)', (sq[qs[0]].get('response') or sq[qs[0]].get('normalized_value')
                                                                                                         or (res.get('answers') or {}).get(qs[0], {}).get('normalized_value')) == 'A',
          {k: sq[qs[0]].get(k) for k in ('response', 'outcome')})
    r = await tst.post(f'/api/attempts/{aid}/solution/open', json={'question_id': qs[1], 'request_key': K()})
    check('after submit: 409 submitted', r.status_code == 409 and E(r).get('code') == 'submitted', r.text[:120])

    b2 = await paper(tst)
    r = await tst.post(f"/api/attempts/{b2['id']}/submit", json={'auto': True})
    check('automatic submit before the real end time: refused 409 not_yet_ended with the end time', r.status_code == 409 and E(r).get('code') == 'not_yet_ended'
          and E(r).get('deadline') and E(r).get('server_now'), r.text[:200])
    r = await tst.post(f"/api/attempts/{b2['id']}/solution/open", json={'question_id': b2['questions'][0]['id'], 'request_key': K()})
    d1 = J(r)['deadline']
    await switch(own, choice='off')
    g = J(await tst.get(f"/api/attempts/{b2['id']}"))
    check('switch Off while a solution is open: it closes on the next read and its unused time comes back', g['solution']['offered'] is False
          and g['deadline'] < d1 - 500, (g['deadline'], d1))
    ev = (await DB.tejas_attempts.find_one({'id': b2['id']}))['live_solution']['events']
    check('that close is written down as switch_off', [e['why'] for e in ev] == ['switch_off'], ev)
    await DB.tejas_attempts.update_one({'id': b2['id']}, {'$set': {'live_solution.past_deadlines': [time.time() - 3]}})   # an old phone at its old end time
    r = await tst.post(f"/api/attempts/{b2['id']}/submit", json={})
    check('an old phone submitting at an old end time (no auto mark): refused not_yet_ended with the real end time', r.status_code == 409
          and E(r).get('code') == 'not_yet_ended' and abs(E(r).get('deadline', 0) - g['deadline']) < 1, r.text[:200])
    await DB.tejas_attempts.update_one({'id': b2['id']}, {'$set': {'live_solution.past_deadlines': []}})
    r = await tst.post(f"/api/attempts/{b2['id']}/submit", json={})
    check('a normal submit works as before', r.status_code in (200, 202), r.text[:120])

    await switch(own, choice='test')
    c3 = await paper(tst, get_ready=True)
    r = await tst.post(f"/api/attempts/{c3['id']}/solution/open", json={'question_id': c3['questions'][0]['id'], 'request_key': K()})
    check('during the get-ready minute: 409 not_ready', r.status_code == 409 and E(r).get('code') == 'not_ready', r.text[:120])

    for _ in range(30):
        rr = J(await tst.get(f'/api/attempts/{aid}/results'))
        if rr.get('summary'):
            break
        await drain(100000)
    rt = await tst.post(f'/api/attempts/{aid}/retry', json={'start_key': K()})
    ra = J(rt)
    if rt.status_code == 200 and ra.get('id'):
        ra = J(await tst.get(f"/api/attempts/{ra['id']}"))
    print('RETRY', rt.status_code, ra.get('rules'), len(ra.get('questions') or []), flush=True)
    if rt.status_code == 200 and ra.get('questions'):
        check('a Mistake retry starts clean: nothing of the first paper\'s solutions carried over', not (ra.get('solution') or {}).get('questions', {}).get(
            ra['questions'][0]['id'], {}).get('locked') and not (await DB.tejas_attempts.find_one({'id': ra['id']})).get('live_solution'), ra.get('solution'))
        await switch(own, retry='test')
        q0 = ra['questions'][0]['id']
        r = await tst.post(f"/api/attempts/{ra['id']}/solution/open", json={'question_id': q0, 'request_key': K()})
        check('Mistake retry (untimed): the solution simply opens, no clock, answer locked', r.status_code == 200 and J(r)['state']['open']['until'] is None
              and J(r)['state']['questions'][q0]['locked'], r.text[:200])
        await asyncio.sleep(.5)
        r = await tst.post(f"/api/attempts/{ra['id']}/solution/close", json={'question_id': q0})
        check('Mistake retry: close counts the seconds', r.status_code == 200 and J(r)['closed'] and J(r)['seconds'] > 0, r.text[:150])
    else:
        check('Mistake retry starts', False, rt.text[:200])

    ov = J(await own.get('/api/admin/solution'))
    print('OWNER', {k: ov.get(k) for k in ('opens_today', 'opens_total')}, ov.get('top', [])[:2], flush=True)
    check('owner page: every kind with its sentence and state, opens today and total, most opened questions', len(ov.get('kinds', [])) == len(S.KINDS)
          and ov['opens_total'] >= 3 and ov['opens_today'] >= 3 and ov['top'] and ov['top'][0]['opens'] >= 1, ov)
    x = await own.put('/api/admin/solution/switches', json={'switches': {'choice': 'all'}, 'expected_revision': 0})
    y = await own.put('/api/admin/solution/switches', json={'switches': {'nope': 'all'}, 'expected_revision': ov['revision']})
    z = await stu.put('/api/admin/solution/switches', json={'switches': {'choice': 'all'}, 'expected_revision': ov['revision']})
    check('owner switches: stale page 409, unknown kind 422, a student 401/403', x.status_code == 409 and y.status_code == 422 and z.status_code in (401, 403),
          (x.status_code, y.status_code, z.status_code))
    check('switches written in the audit trail', await DB.tejas_audits.count_documents({'action': 'Solution switches'}) >= 3)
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
            kept.write(f'{H.TEST_DB} solution326 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
