"""TEST-ONLY 8 Dec 2026, "Hataye hue" (removed matches log): one owner screen listing every match, whole question and whole paper taken
off the students' page and not put back, with undo through the doors that already exist. Isolated test DB (kept), stand-in AI only (no
paid call), the website fixtures of bank327. Proves: empty at the start; each kind shows with what the owner needs (paper, shift, kind,
question number, grade, source, words, time), newest first; reading the log writes nothing; "Wapas lo" takes it off the log and back
into the shift; owner only.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/bank_removed_iso1208.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import matched_grade as G  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

DB, J = B.DB, B.J
LOG = '/api/admin/matched/bank-removed'


async def snapshot():
    return ([x async for x in DB.tejas_bank_removed.find({}).sort('_id', 1)],
            [p async for p in DB.tejas_matched_papers.find({}).sort('_id', 1)])


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    YR.CALLS.update(opus=B.stand_in, second=B.stand_in, figure=B.stand_in)
    await B.fixtures()
    own, _ = await mkstaff('owner', 'rem1208')
    stu, anon = client(), client()
    await stu.post('/api/auth/phone/signup', json={'phone': '9512345612', 'pin': '4826', 'confirm_pin': '4826'})
    await own.post('/api/admin/matched/yaad/sync')
    await own.put('/api/admin/matched/yaad/limits', json={'low': 2, 'high': 3})
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    await B.drain()

    r = await own.get(LOG)
    d = J(r)
    check('at the start the log is empty', r.status_code == 200 and d.get('papers') == [] and d.get('matches') == []
          and d.get('counts') == {'papers': 0, 'questions': 0, 'matches': 0}, d)

    rows = {x['number']: x for x in J(await own.get('/api/admin/matched/bank/TEST_real'))['rows']}
    q1, q2 = rows[1], rows[2]
    top = q1['nearest'][0]
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q1['real'], 'card': top['card'], 'on': True})
    await asyncio.sleep(0.01)
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q2['real'], 'card': '*', 'on': True})
    await own.post('/api/admin/matched/bank/TEST_real/hide', json={'on': True})

    before = await snapshot()
    d = J(await own.get(LOG))
    after = await snapshot()
    check('reading the log writes nothing', before == after)
    ms, ps = d.get('matches') or [], d.get('papers') or []
    check('counts: one whole paper, one whole question, one match', d.get('counts') == {'papers': 1, 'questions': 1, 'matches': 1}, d.get('counts'))
    p = ps[0] if ps else {}
    check('the whole paper shows its name, shift and kind', p.get('set_id') == 'TEST_real' and p.get('shift_id') == '2027-01-21-s1'
          and p.get('origin') == 'nta' and p.get('title') and p.get('at'), p)
    check('newest first: the whole question (removed later) comes before the match', [m['whole_question'] for m in ms] == [True, False], ms)
    w, m = (ms + [{}, {}])[:2]
    check('the whole question shows its paper and number, no card words', w.get('real') == q2['real'] and w.get('card') == '*' and w.get('number') == 2
          and w.get('set_id') == 'TEST_real' and w.get('text') == '' and w.get('sources') == [], w)
    check('the match shows its number, grade, source and words', m.get('real') == q1['real'] and m.get('card') == top['card'] and m.get('number') == 1
          and m.get('grade') == top['name'] and m.get('grade') in G.NAMES.values() and m.get('sources') and m['sources'][0] == top['sources'][0]
          and len(m.get('text') or '') > 10 and m.get('subject') and m.get('at'), m)

    sr = [await stu.get(LOG), await anon.get(LOG)]
    check('a student and a visitor cannot open the log', sr[0].status_code == 403 and sr[1].status_code == 401, [x.status_code for x in sr])

    u1 = await own.post(f"/api/admin/matched/bank/{m['set_id']}/remove", json={'real': m['real'], 'card': m['card'], 'on': False})
    u2 = await own.post(f"/api/admin/matched/bank/{w['set_id']}/remove", json={'real': w['real'], 'card': w['card'], 'on': False})
    u3 = await own.post(f"/api/admin/matched/bank/{p['set_id']}/hide", json={'on': False})
    d = J(await own.get(LOG))
    rows = {x['number']: x for x in J(await own.get('/api/admin/matched/bank/TEST_real'))['rows']}
    v = J(await own.get('/api/admin/matched/bank/TEST_real'))
    check('"Wapas lo" (the same doors as the shift screen): the log is empty again', all(x.status_code == 200 for x in (u1, u2, u3))
          and d.get('counts') == {'papers': 0, 'questions': 0, 'matches': 0}, d.get('counts'))
    check('and everything is back in the shift', top['card'] in [x['card'] for x in rows[1]['nearest']] and not rows[2]['all_removed']
          and rows[2]['nearest'] and not v.get('student_hidden'), (rows[1]['nearest'], rows[2]['all_removed']))

    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q1['real'], 'card': top['card'], 'on': True})
    once = J(await own.get(LOG))['counts']
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q1['real'], 'card': top['card'], 'on': True})
    check('removing the same match twice lists it once', once == J(await own.get(LOG))['counts'] == {'papers': 0, 'questions': 0, 'matches': 1})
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
            kept.write(f'{H.TEST_DB} bank_removed_iso1208 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
