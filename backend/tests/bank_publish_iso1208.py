"""TEST-ONLY 8 Dec 2026, Matched engine pocket 7: "Naya Matched students ko" (automatic, gated publication), removal and undo.
Isolated test DB (kept), stand-in AI only (no paid call), the website fixtures of bank327. Proves: Off (the start) sends nothing new to
students; On sends a shift only when all five checks are green, never writes when nothing changed, keeps the old page when a check fails;
a removed match never comes back (nor is it replaced); a whole question and a whole paper can be taken off and put back; a source taken
off the website leaves the students' page; the NTA paper hides the memory-based one, and taking the NTA one off brings the memory-based
one back; "Sirf ek AI se bhejo" asks the first checker only; "Ruke sawaal chhod kar bhejo" is the owner's alone.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/bank_publish_iso1208.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank327 as B  # noqa: E402
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402
from tejas import bank_api as BA  # noqa: E402
from tejas import bank_match as BM  # noqa: E402
from tejas import yaad_read as YR  # noqa: E402

DB, J, SID = B.DB, B.J, '2027-01-21-s1'
SECOND = []


def second(system, text, images=()):
    SECOND.append(system)
    return B.stand_in(system, text, images)


async def drain_all():
    for _ in range(4):
        await B.drain()
        if not await DB.tejas_bank_reals.count_documents({'stage': {'$in': ['queued', 'listed', 'shortlisted']}}) \
                and not await DB.tejas_yaad_cards.count_documents({'read.state': 'unread'}):
            return


async def shift():
    return await DB.tejas_matched_shifts.find_one({'_id': SID}) or {}


def cards_of(doc, n=None):
    return [o['question_key'] for it in doc.get('items') or [] if n is None or it['n'] == n for o in it['ours']]


async def main():
    print('DB', H.TEST_DB, 'leftover', H.leftover_real_handles())
    YR.CALLS.update(opus=B.stand_in, second=second, figure=B.stand_in)
    await B.fixtures()
    own, _ = await mkstaff('owner', 'pub1208')
    stu = client()
    await stu.post('/api/auth/phone/signup', json={'phone': '9512345611', 'pin': '4826', 'confirm_pin': '4826'})
    await own.post('/api/admin/matched/yaad/sync')
    await own.put('/api/admin/matched/yaad/limits', json={'low': 2, 'high': 3})
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    await drain_all()
    lst = J(await own.get('/api/admin/matched/bank'))
    v = J(await own.get('/api/admin/matched/bank/TEST_real'))
    check('the start: "Naya Matched students ko" is Off, the shift is green', lst.get('auto') is False and v.get('green'), (lst.get('auto'), v.get('checks')))
    await BA.auto_round()
    check('Off: nothing reaches students by itself', not (await shift()).get('published') and (await stu.get(f'/api/matched/{SID}')).status_code != 200)

    r = await own.put('/api/admin/matched/bank/auto', json={'on': True})
    doc = await shift()
    pub = J(await stu.get(f'/api/matched/{SID}'))
    check('On: the green shift goes to students by itself (marked automatic)', r.status_code == 200 and doc.get('published') and doc.get('auto') is True
          and doc.get('by') == 'auto' and pub.get('items'), (r.text[:200], doc.get('by')))
    rev = doc.get('revision')
    lst_s = {s['id']: s for s in J(await stu.get('/api/matched')).get('shifts', [])}
    secs = pub.get('sections') or {}
    check('students see the paper\'s kind (Asli / Memory) and how many matches came from each section',
          pub.get('origin') == 'nta' and lst_s.get(SID, {}).get('origin') == 'nta' and sum(secs.values()) == sum(len(it['ours']) for it in pub['items'])
          and all(len(it['ours']) <= 4 for it in pub['items']) and 'AI' not in str(pub.get('headline')), (pub.get('origin'), secs))
    await BA.auto_round()
    check('again with nothing changed: nothing written (same revision)', (await shift()).get('revision') == rev, ((await shift()).get('revision'), rev))

    rows = {x['number']: x for x in v['rows']}
    q1 = rows[1]
    shown_before, top = [m['card'] for m in q1['nearest']], q1['nearest'][0]['card']
    r = await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q1['real'], 'card': top, 'on': True})
    v2 = J(await own.get('/api/admin/matched/bank/TEST_real'))
    n1 = {x['number']: x for x in v2['rows']}[1]
    doc = await shift()
    check('"Hatao": the match leaves the owner list and the students\' page; nothing new takes its place',
          r.status_code == 200 and top not in [m['card'] for m in n1['nearest']] and set(m['card'] for m in n1['nearest']) <= set(shown_before)
          and top not in cards_of(doc, 1) and [x['card'] for x in n1['removed']] == [top], (shown_before, [m['card'] for m in n1['nearest']], cards_of(doc, 1)))
    await own.post('/api/admin/matched/yaad/sync')
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    await drain_all()
    await BA.auto_round()
    check('a removed match never comes back after another run', top not in cards_of(await shift(), 1))
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q1['real'], 'card': top, 'on': False})
    check('"Wapas lo": it is back for students', top in cards_of(await shift(), 1), cards_of(await shift(), 1))

    q2 = rows[2]
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q2['real'], 'card': '*', 'on': True})
    n2 = {x['number']: x for x in J(await own.get('/api/admin/matched/bank/TEST_real'))['rows']}[2]
    check('"Saare hatao": every match of that question is gone (owner and students)', n2['all_removed'] and not n2['nearest'] and not cards_of(await shift(), 2))
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q2['real'], 'card': '*', 'on': False})
    check('"Saare wapas lo": they are back', bool(cards_of(await shift(), 2)))

    aits = next((m['card'] for m in q2['nearest'] if m['sources'][0].startswith('AITS')), None)
    await DB.tejas_sets.update_one({'id': 'TEST_aits1'}, {'$set': {'status': 'draft'}})
    await BA.auto_round()
    check('a source taken off the website: its match leaves the students\' page', aits and aits not in cards_of(await shift()), (aits, cards_of(await shift())))
    await DB.tejas_sets.update_one({'id': 'TEST_aits1'}, {'$set': {'status': 'published'}})
    await BA.auto_round()

    rev = (await shift()).get('revision')
    await own.put('/api/admin/matched/yaad/limits', json={'low': 5, 'high': 6})
    await BA.auto_round()
    p = await DB.tejas_matched_papers.find_one({'_id': 'TEST_real'})
    check('a check fails: the page students already see stays as it was, the reason is kept for the owner',
          (await shift()).get('published') and (await shift()).get('revision') == rev and 'seema' in (p.get('auto_note') or ''), p.get('auto_note'))
    await own.put('/api/admin/matched/yaad/limits', json={'low': 2, 'high': 3})

    await DB.tejas_matched_papers.insert_one({'_id': 'TEST_mem', 'on': True, 'origin': 'memory', 'date': '2027-01-21', 'shift': 1, 'questions': 4,
                                              'title': 'JEE Main 2027 · 21 Jan S1 (memory)'})
    async for r_ in DB.tejas_matched_reals.find({'paper': 'TEST_real'}):
        await DB.tejas_matched_reals.insert_one({**r_, '_id': r_['_id'].replace('TEST_real', 'TEST_mem'), 'paper': 'TEST_mem', 'set_id': None, 'qid': None})
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    await drain_all()
    await BA.auto_round()
    check('NTA and memory-based for one shift: the NTA one stands', (await shift()).get('set_id') == 'TEST_real')
    r = await own.post('/api/admin/matched/bank/TEST_real/hide', json={'on': True})
    doc = await shift()
    mem_grades = {m['rung'] for x in J(await own.get('/api/admin/matched/bank/TEST_mem'))['rows'] for m in x['nearest']}
    check('"Poora paper hatao" on the NTA paper: the memory-based one comes back for students (never a Same question)',
          r.status_code == 200 and doc.get('published') and doc.get('set_id') == 'TEST_mem' and 'A' not in mem_grades, (doc.get('set_id'), mem_grades))
    r = await own.post('/api/admin/matched/bank/TEST_real/hide', json={'on': False})
    check('NTA paper back: it hides the memory-based one again', r.status_code == 200 and (await shift()).get('set_id') == 'TEST_real')
    await DB.tejas_matched_papers.update_one({'_id': 'TEST_mem'}, {'$set': {'on': False}})

    await own.post('/api/admin/matched/bank/TEST_real/one-ai', json={'on': True})
    await DB.tejas_sets.insert_one({'id': 'TEST_ch9', 'exam': 'JEE Main', 'status': 'published', 'test_kind': 'chapter', 'title': 'Projectile 9', 'published_at': B.BEFORE,
                                    'questions': [B.q('z1', 1, 'A stone is thrown at 30 degrees with speed 10 m/s. Its time of flight is', ['1 s', '2 s', '3 s', '4 s'], 'A')]})
    await own.post('/api/admin/matched/yaad/sync')
    deep_before = len(SECOND)
    await DB.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': True}})
    await drain_all()
    z = await DB.tejas_yaad_cards.find_one({'locations.set_id': 'TEST_ch9'}, {'_id': 1})
    pz = await DB.tejas_bank_pairs.find_one({'paper': 'TEST_real', 'card': z['_id']}) if z else None
    check('"Sirf ek AI se bhejo": the new pair is checked by the first AI only', pz and not pz.get('model2') and BM.DEEP not in SECOND[deep_before:], (pz or {}).get('agree'))
    await own.post('/api/admin/matched/bank/TEST_real/one-ai', json={'on': False})

    await DB.tejas_bank_reals.update_one({'paper': 'TEST_real', 'number': 4}, {'$set': {'stage': 'failed'}})
    rev = (await shift()).get('revision')
    await BA.auto_round()
    r1 = await own.post('/api/admin/matched/bank/TEST_real/publish', json={})
    r2 = await own.post('/api/admin/matched/bank/TEST_real/publish', json={'skip_stuck': True})
    check('a stuck question: never sent by itself; "Ruke sawaal chhod kar bhejo" is the owner\'s choice',
          (await DB.tejas_matched_papers.find_one({'_id': 'TEST_real'})).get('auto_note') and r1.status_code == 409 and r2.status_code == 200
          and (await shift()).get('notes', {}).get('skip_stuck') is True, (r1.status_code, r2.status_code, rev))

    r = await own.put('/api/admin/matched/bank/auto', json={'on': False})
    rev = (await shift()).get('revision')
    await DB.tejas_bank_reals.update_one({'paper': 'TEST_real', 'number': 4}, {'$set': {'stage': 'done'}})
    await own.post('/api/admin/matched/bank/TEST_real/remove', json={'real': q1['real'], 'card': top, 'on': True})
    check('Off again: nothing new reaches students by itself', r.status_code == 200 and (await shift()).get('revision') == rev)
    sr = [await stu.put('/api/admin/matched/bank/auto', json={'on': True}), await stu.post('/api/admin/matched/bank/TEST_real/hide', json={'on': True}),
          await stu.post('/api/admin/matched/bank/TEST_real/one-ai', json={'on': True})]
    check('a student cannot use any of the new owner doors', all(x.status_code in (401, 403) for x in sr), [x.status_code for x in sr])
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
            kept.write(f'{H.TEST_DB} bank_publish_iso1208 {int(time.time())}\n')
        f = [n for n, ok, _ in RESULTS if not ok]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
