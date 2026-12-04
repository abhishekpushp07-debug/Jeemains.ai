"""TEST-ONLY iteration 328: writes the app team's real JSON samples (docs/app_reply_v7/samples) from the actual website code on an isolated
test DB (kept), storage in memory, no AI. Every file: the request, its body, the HTTP status and the exact body the app receives.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/app_pack328.py
"""
import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, RESULTS, check, drain, mkstaff, upload  # noqa: E402
from hc_label_book324 import book_pdf  # noqa: E402
from solution326 import ADMIN, DB, J, K, paper, save, signup, switch  # noqa: E402
from tejas import hc_ai_read as R  # noqa: E402
from tejas import structure  # noqa: E402

OUT = Path('/app/docs/app_reply_v7/samples')
N = [0]


def short(body, keep=2):
    """Long lists cut to their first items so a sample stays readable (the note says so)."""
    if isinstance(body, dict):
        return {k: short(v, keep) for k, v in body.items()}
    if isinstance(body, list):
        return [short(v, keep) for v in body[:keep]] + ([f'... {len(body) - keep} more in the real reply'] if len(body) > keep else [])
    return body


async def rec(name, method, url, c, body=None, keep=3, note=''):
    r = await (c.request(method, url, json=body) if body is not None else c.request(method, url))
    N[0] += 1
    try:
        raw = json.loads(r.text)
    except ValueError:
        raw = {'binary': r.headers.get('content-type'), 'bytes': len(r.content)}
    doc = {'request': f'{method} {url}', 'body': body, 'status': r.status_code, 'response': short(raw, keep),
           **({'note': note} if note else {})}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{N[0]:02d}_{name}.json').write_text(json.dumps(doc, indent=2, ensure_ascii=False))
    return r


async def main():
    async def no_ai(*a, **k):
        raise AssertionError('no AI here')
    R.ASK[0] = no_ai
    for f in OUT.glob('*.json'):
        f.unlink()
    await structure.seed()
    own, _ = await mkstaff('owner', 'pack328')
    b = await upload(own, book_pdf(), 'TEST_PACK book', section_id='jee-main:mocks', high_chance='Physics', hc_whole=True, hc_reader='machine')
    await own.post(f"/api/admin/books/{b['id']}/complete")
    for _ in range(60):
        await drain(100000)
        if (await DB.tejas_books.find_one({'_id': b['id']}))['state'] in ('published', 'failed'):
            break
    await own.put(ADMIN + '/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': J(await own.get(ADMIN))['revision']})
    stu, _ = await signup('student')
    tst, tid = await signup('test account')
    await own.post(f'/api/admin/students/{tid}/test-account')
    await own.post(f'/api/admin/students/{tid}/test-pass')
    await switch(own, choice='test')

    # Solution during a paper (test account; Student Choice + High Chance switch on "test")
    a = await paper(tst)
    aid, qs = a['id'], [q['id'] for q in a['questions']]
    A = f'/api/attempts/{aid}'
    await rec('attempt_with_solution_block', 'GET', A, tst, keep=2, note='GET /attempts/{id}: the paper as today, plus "solution" (A3.4). deadline/server_now are seconds since 1970 (UTC).')
    await rec('solution_state', 'GET', A + '/solution', tst)
    g = J(await tst.get(A))
    r = await rec('answer_save_receipt', 'PUT', f'{A}/answers/{qs[0]}', tst, {'value': 'A', 'marked': False, 'revision': 1, 'request_id': K()},
                  note='Every save receipt now carries deadline and server_now.')
    key = K()
    o = await rec('solution_open', 'POST', A + '/solution/open', tst, {'question_id': qs[0], 'request_key': key},
                  note='Opening locks Q1 (answer stays as saved), stops the paper clock (deadline moves by the sheet time), the sheet gets up to 10 minutes.')
    await rec('solution_open_same_key_again', 'POST', A + '/solution/open', tst, {'question_id': qs[0], 'request_key': key}, note='Retry of the same press: duplicate true, nothing moves.')
    await rec('solution_content', 'GET', f'{A}/solution/{qs[0]}', tst, note='Only while this question\'s sheet is open. Pictures: the same private asset route as the result.')
    await rec('refused_solution_open_second', 'POST', A + '/solution/open', tst, {'question_id': qs[1], 'request_key': K()})
    await rec('refused_answer_while_open', 'PUT', f'{A}/answers/{qs[1]}', tst, {'value': 'C', 'marked': False, 'revision': 1, 'request_id': K()},
              note='While a sheet is open no answer changes on any question; a mark-only save still works.')
    await rec('mark_only_while_open', 'PUT', f'{A}/answers/{qs[1]}', tst, {'value': '', 'marked': True, 'revision': 1, 'request_id': K()})
    await rec('visit_while_open', 'POST', A + '/visit', tst, {'question_id': qs[1]})
    await rec('status_light_clock', 'GET', A + '/status', tst, note='The light clock call: use it on foreground resume and before an automatic submit.')
    await asyncio.sleep(1.2)
    await rec('solution_close', 'POST', A + '/solution/close', tst, {'question_id': qs[0]}, note='Unused sheet time comes back: deadline = close time + paper time left at open.')
    await rec('refused_content_after_close', 'GET', f'{A}/solution/{qs[0]}', tst)
    await rec('refused_answer_locked', 'PUT', f'{A}/answers/{qs[0]}', tst, {'value': 'D', 'marked': False, 'revision': 2, 'request_id': K()},
              note='Not a conflict from another device: show the message as it is; do not reload the paper as for a revision conflict.')
    await rec('mark_only_on_locked', 'PUT', f'{A}/answers/{qs[0]}', tst, {'value': 'A', 'marked': True, 'revision': 2, 'request_id': K()},
              note='A locked question: the same answer with "marked" changed is a mark-only save and works.')
    await rec('refused_already_seen', 'POST', A + '/solution/open', tst, {'question_id': qs[0], 'request_key': K()},
              note='Once a sheet closed, that question\'s solution does not open again in this test (it is in the result).')
    await rec('refused_auto_submit_early', 'POST', A + '/submit', tst, {'auto': True}, note='auto: true = the phone\'s 00:00 submit. Refused while time remains; set the clock to error.deadline.')
    await rec('submit', 'POST', A + '/submit', tst, {'manual': True}, note='The student\'s own Submit press. 202 as before.')
    for _ in range(30):
        res = J(await tst.get(A + '/results'))
        if res.get('summary'):
            break
        await drain(100000)
        await asyncio.sleep(.2)
    await rec('result_solution_flags', 'GET', A + '/results', tst, keep=2, note='Result: solution_seen (count, seconds, time over) and per question solution_seen_in_test / solution_seen_seconds.')
    await rec('refused_open_after_submit', 'POST', A + '/solution/open', tst, {'question_id': qs[1], 'request_key': K()})
    s2 = await paper(stu)
    await rec('normal_student_no_solution', 'GET', f"/api/attempts/{s2['id']}/solution", stu, note='Switch on "test": a normal student sees offered false, reason switch_off. No button.')
    await rec('refused_switch_off', 'POST', f"/api/attempts/{s2['id']}/solution/open", stu, {'question_id': s2['questions'][0]['id'], 'request_key': K()})
    await rec('owner_solution_page', 'GET', '/api/admin/solution', own, note='Owner only. States: off / test / all per kind.')

    # High Chance chapter-wise, coverage and Mere mocks (switch "test": only the phone account with Test account + Aage ke AITS)
    await own.put(ADMIN + '/chapterwise', json={'state': 'off', 'expected_revision': J(await own.get(ADMIN))['revision']})
    await rec('hc_chapterwise_open_closed', 'GET', '/api/high-chance/chapterwise/open?exam=jee-main', tst, note='Chapter-wise switch saved Off by the owner: open false (always 200). Never saved = open for all students.')
    rev = J(await own.get(ADMIN))['revision']
    await own.put(ADMIN + '/chapterwise', json={'state': 'test', 'expected_revision': rev})
    await rec('hc_chapterwise_open', 'GET', '/api/high-chance/chapterwise/open?exam=jee-main', tst)
    await rec('hc_refused_closed_for_normal_student', 'GET', '/api/high-chance/chapters?exam=jee-main', stu)
    ch = await rec('hc_chapters', 'GET', '/api/high-chance/chapters?exam=jee-main', tst, keep=3)
    chs = [c for s in J(ch).get('subjects', []) for c in s['chapters'] if c['total']]
    print('CHAPTERS', [(c['key'], c['total']) for c in chs][:6], flush=True)
    pick = [{'subject': 'Physics', 'key': c['key']} for c in chs[:2]]
    have = sum(c['total'] for c in chs[:2])
    await rec('hc_refused_too_many', 'POST', '/api/high-chance/chapterwise/review', tst, {'exam': 'jee-main', 'mode': 'weightage', 'chapters': pick, 'total': have + 1})
    ask = {'exam': 'jee-main', 'mode': 'weightage', 'chapters': pick, 'total': have}
    rv = await rec('hc_review', 'POST', '/api/high-chance/chapterwise/review', tst, ask, keep=5, note='Makes no paper: what "Haan, mock banao" will make.')
    rows = [{'subject': x['subject'], 'key': x['key'], 'n': x['n']} for x in J(rv).get('rows', []) if x.get('n')]
    await rec('hc_refused_changed', 'POST', '/api/high-chance/chapterwise/papers', tst, {**ask, 'request_key': 'TESTpack' + K()[:10],
              'expected': [{**rows[0], 'n': rows[0]['n'] + 1}] if rows else []}, note='"expected" = the rows the student saw. If the counts changed: 409, show the new review.')
    mk = await rec('hc_make_chapterwise', 'POST', '/api/high-chance/chapterwise/papers', tst, {**ask, 'request_key': 'TESTpack' + K()[:10], 'expected': rows})
    await tst.post(f"/api/sets/{J(mk).get('set_id')}/start", json={'start_key': K()})
    await rec('hc_my_mocks', 'GET', '/api/high-chance/my-mocks?exam=jee-main', tst, keep=3, note='Newest first; state start / resume / result; counts made / taken / best.')
    await rec('hc_coverage', 'GET', '/api/high-chance/coverage?exam=jee-main', tst, note='Unique list questions in started mocks over the whole history; repeats count once.')
    check('samples written', len(list(OUT.glob('*.json'))) >= 30, N[0])
    check('every refused sample is a structured error with code and message', all(
        (d := json.loads(f.read_text()))['status'] < 400 or (d['response'].get('error') or {}).get('message') for f in OUT.glob('*.json')))
    check('every Solution sample with a body carries deadline or an error deadline', all(
        'deadline' in json.dumps(json.loads(f.read_text())['response']) for f in OUT.glob('*solution*.json') if 'owner' not in f.name))
    check('no real DB handle touched', not H.leftover_real_handles())
    print('STATUS', {f.name: json.loads(f.read_text())['status'] for f in sorted(OUT.glob('*.json'))}, flush=True)
    _ = (g, r, o)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
            kept.write(f'{H.TEST_DB} app_pack328 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
