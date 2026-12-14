"""TEST-ONLY iteration 309: test pass. The owner's test account takes an upcoming All India day as its own private copy.
The real app in a disposable DB (storage mocked, no AI). Mock 06 of the owner's AITS book is given a day after today and built.
A  nobody gets the door without both marks (test account + "Aage ke AITS"), set by the owner only; the owner's own login gets 404 too.
B  the test account sees every day; the copy is private (its phone only), carries the same 75 questions, and is the same copy again.
C  the real paper, its day and window, the series and other students are untouched: a normal student still cannot see or start the day,
   cannot open the copy, and the catalogue shows it to nobody else.
D  the test account sits the copy (practice, never in the series history), the result arrives and the day shows it.
E  removing a mark closes the door at once; a day without a paper 409; a wrong date 422 / 404.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/test_pass309.py   (drops only its own disposable database)
"""
import asyncio
import hashlib
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from question_records_iso254 import (
    BM,
    DB,
    RESULTS,
    H,
    J,
    aits_slice,
    check,
    drain,
    mkstaff,
    upload,
)
from source_hidden248 import graded, student
from structure_iso173 import start

from tejas import series_admin, structure

SERIES, M, TP = 'all-india-jee-2026-27', '/api/admin/master', '/api/test-pass/aits'


async def me(c):
    d = J(await c.get('/api/auth/me'))
    return d.get('user') or d


async def fingerprint(sid):
    rows = [await DB.tejas_sets.find_one({'id': sid}, {'_id': 0}), await DB.tejas_sets.count_documents({'series_id': SERIES}),
            await BM.find({}, {'_id': 0, 'set_id': 1, 'series_date': 1, 'state': 1}).sort('order', 1).to_list(50)]
    return hashlib.sha256(json.dumps(rows, sort_keys=True, default=str).encode()).hexdigest()


async def setup(own):
    b = await upload(own, aits_slice(), 'TEST_AITS_06_07', section_id='jee-main:aits')
    await own.post(f"/api/admin/books/{b['id']}/complete"); await drain(100000)
    mock = await BM.find_one({'book_id': b['id'], 'label': 'Mock 6'})
    cfg = await DB.tejas_series.find_one({'_id': SERIES})
    day = next(d for d in series_admin.dates(cfg) if series_admin.window(d, cfg)['opens_at'] > time.time() + 86400)
    r = await own.post(f'{M}/series/{SERIES}/assign', json={'kind': 'book_mock', 'id': mock['_id'], 'date': day}); await drain(100000)
    sid = (await BM.find_one({'_id': mock['_id']})).get('set_id')
    check('setup: Mock 06 is given an upcoming day and built for it', r.status_code == 200 and bool(sid), (r.status_code, r.text[:300]))
    return day, sid


async def marks(own, tester, tid, other):
    check('A: before any mark the test door is 404 (list and copy)', (await tester.get(TP)).status_code == 404 and (await tester.post(f'{TP}/2026-12-10')).status_code == 404)
    r = await own.post(f'/api/admin/students/{tid}/test-pass')
    check('A: "Aage ke AITS" needs the test account first (409)', r.status_code == 409 and 'Test account' in J(r).get('error', {}).get('message', r.text), r.text[:200])
    await own.post(f'/api/admin/students/{tid}/test-account')
    check('A: with the test account the door is still 404', (await tester.get(TP)).status_code == 404)
    r = await own.post(f'/api/admin/students/{tid}/test-pass')
    rows = J(await own.get('/api/admin/students', params={'q': (await me(tester))['phone']}))['items']
    check('A: owner gives "Aage ke AITS"; the student list shows both marks', r.status_code == 200 and rows and rows[0]['test_pass'] is True and rows[0]['test_account'] is True, (r.status_code, rows[:1]))
    s = await other.post(f'/api/admin/students/{tid}/test-pass')
    check('A: a student cannot give the mark (403/401)', s.status_code in (401, 403), s.status_code)
    check('A: the owner\'s own login gets 404 on the test door', (await own.get(TP)).status_code == 404)
    check('A: audit written for the mark', await DB.tejas_audits.count_documents({'action': 'owner_test_pass_on', 'resource': tid}) == 1)


async def copies(tester, other, day, sid, before):
    r = await tester.get(TP); d = J(r)
    mine = next((x for x in d.get('days', []) if x['date'] == day), {})
    check('B: the test account sees all 50 days; its day is upcoming and ready, no copy yet', r.status_code == 200 and len(d['days']) == 50
          and mine.get('state') == 'upcoming' and mine.get('ready') is True and mine.get('copy_id') is None
          and sum(x['ready'] for x in d['days']) == 1, (r.status_code, mine))
    check('B: a normal student gets 404 on the list and on a copy', (await other.get(TP)).status_code == 404 and (await other.post(f'{TP}/{day}')).status_code == 404)
    r1, r2 = await tester.post(f'{TP}/{day}'), await tester.post(f'{TP}/{day}')
    cid = J(r1).get('set_id')
    check('B: the copy is made, and the same copy again', r1.status_code == 200 and cid and cid.startswith('testpass-') and J(r2).get('set_id') == cid, (r1.status_code, r1.text[:200]))
    c, real = await DB.tejas_sets.find_one({'id': cid}, {'_id': 0}), await DB.tejas_sets.find_one({'id': sid}, {'_id': 0})
    phone = (await me(tester))['phone']
    check('B: the copy is private to this phone, published, out of every series, section and book',
          c['audience'] == 'restricted' and c['allowed_phones'] == [phone] and c['status'] == 'published' and c['title'].startswith('TEST · ')
          and not any(k in c for k in ('series_id', 'series_date', 'series_window', 'start_at', 'end_at', 'catalog_section_id', 'book_import_id', 'competition')),
          {k: c.get(k) for k in ('audience', 'allowed_phones', 'status', 'title')})
    check('B: the copy holds the same 75 questions, answers and rules', [(q['id'], q.get('answer')) for q in c['questions']] == [(q['id'], q.get('answer')) for q in real['questions']]
          and len(c['questions']) == 75 and c['rules'] == real['rules'])
    check('C: the real paper, the series days and the book mocks are byte for byte as before', await fingerprint(sid) == before)
    sched = J(await other.get(f'/api/series/{SERIES}/schedule'))
    slot = next((x for x in sched.get('slots', []) if x['date'] == day), {})
    check('C: a normal student still sees the day closed (no paper) and cannot start the real paper',
          slot.get('set_id') is None and slot.get('ready') is False and (await start(other, sid)).status_code in (404, 409), slot)
    check('C: a normal student cannot open or start the copy', (await other.get(f'/api/my/sets/{cid}')).status_code == 404 and (await start(other, cid)).status_code == 404)
    theirs = J(await other.get('/api/my/sets', params={'q': 'TEST'})).get('items', [])
    public = J(await H.client_anon.get('/api/sets', params={'q': 'TEST'})).get('items', []) if hasattr(H, 'client_anon') else []
    check('C: the copy is in no one else\'s catalogue (another student, signed out)', not any(x.get('id') == cid for x in theirs + public)
          and (await other.get(f'/api/sets/{cid}')).status_code == 404)
    return cid


async def sit(tester, cid, day):
    check('D: the test account opens its copy', (await tester.get(f'/api/my/sets/{cid}')).status_code == 200)
    r = await start(tester, cid); a = J(r); aid = a.get('id')
    check('D: it starts as practice with 75 questions', r.status_code == 200 and a.get('mode') == 'practice' and len(a.get('questions', [])) == 75, (r.status_code, r.text[:200]))
    if not aid:
        return
    await tester.post(f'/api/attempts/{aid}/begin')
    q = a['questions'][0]
    real = next(x for x in (await DB.tejas_sets.find_one({'id': cid}))['questions'] if x['id'] == q['id'])
    await tester.put(f"/api/attempts/{aid}/answers/{q['id']}", json={'value': real['answer'], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())})
    s = await tester.post(f'/api/attempts/{aid}/submit')
    r, res = await graded(tester, aid)
    check('D: submit and the result arrive (+4)', s.status_code in (200, 202) and r.status_code == 200 and (res.get('summary') or {}).get('score') == 4, (s.status_code, res.get('summary')))
    row = next(x for x in J(await tester.get(TP))['days'] if x['date'] == day)
    check('D: the day shows the copy and its result', row['copy_id'] == cid and (row['attempt'] or {}).get('id') == aid and row['attempt']['score'] == 4, row)
    hist = J(await tester.get(f'/api/series/{SERIES}/history'))
    check('D: the copy never enters the series history', hist.get('total') == 0, hist.get('total'))


async def closing(own, tester, tid):
    r = await tester.post(f'{TP}/2026-12-10x')
    check('E: a wrong date is 422; a date outside the series 404; a day without a paper 409',
          r.status_code == 422 and (await tester.post(f'{TP}/2030-01-01')).status_code == 404
          and (await tester.post(f'{TP}/2026-12-30')).status_code == 409, r.status_code)
    await own.delete(f'/api/admin/students/{tid}/test-pass')
    check('E: "Aage ke AITS hatao" closes the door at once', (await tester.get(TP)).status_code == 404)
    await own.post(f'/api/admin/students/{tid}/test-pass'); await own.delete(f'/api/admin/students/{tid}/test-account')
    check('E: taking the test account off closes it too, even with the pass still set', (await tester.get(TP)).status_code == 404)
    check('E: the copy was made once and audited', await DB.tejas_sets.count_documents({'test_pass.user_id': tid}) == 1
          and await DB.tejas_audits.count_documents({'action': 'test_pass_copy_made'}) == 1)


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await structure.seed()
    try:
        own, _ = await mkstaff('owner', 'c309')
        day, sid = await setup(own)
        if sid:
            before = await fingerprint(sid)
            tester, other = await student(), await student()
            tid = (await me(tester))['id']
            await marks(own, tester, tid, other)
            cid = await copies(tester, other, day, sid, before)
            if cid:
                await sit(tester, cid, day)
                check('C: after the test account sat its copy the real paper is still as before', await fingerprint(sid) == before)
            await closing(own, tester, tid)
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [n for n, ok in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
