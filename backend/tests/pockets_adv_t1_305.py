"""TEST-ONLY iteration 305, testing agent's adversarial checks: compare handles, review mark on deleted / purged students, the 180 cap
through the API, Misfire's own limit next to unlimited Choice + High chance, old clients sending daily_limit, the ceiling with an old key,
first-of-the-day racing papers. On levels_iso271's world in an isolated test DB (kept, /root/p2/kept_test_dbs.txt). Storage in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/pockets_adv_t1_305.py
"""
import asyncio
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import RESULTS, H, T, build, check, mk, settings, student
from pockets_iso305 import MIN, H_client, friend, minutes_of, pick, uid
from tags_made_iso304 import seed_hc

from tejas import choice
from tejas.class_stats import handle as handle_of
from tejas.live_series import SERIES_ID


async def compare_handles(x):
    riya = x['riya']
    hb = handle_of(SERIES_ID, await uid(x['arjun']))
    C = lambda w, c=riya: c.get('/api/series/all-india-jee/compare', params={'with': w})  # noqa: E731
    low, up, sp = await C(hb), await C(hb.upper()), await C(f'  {hb}  ')
    check('ADV compare: UPPERCASE handle and handle with spaces around find the same friend',
          low.status_code == 200 and up.status_code == 200 and sp.status_code == 200 and up.json()['them'] == low.json()['them'] == sp.json()['them'],
          (low.status_code, up.status_code, sp.status_code))
    weird = {w: (await C(w)).status_code for w in ('a' * 40, hb + 'x', hb[:-1], 'ज' * 16, '../' + hb, hb + ' ' + hb, '%00' + hb)}
    check('ADV compare: weird handles (40 chars, 17 hex, 15 hex, unicode, path, two handles, NUL) are 404, never 500', all(v == 404 for v in weird.values()), weird)
    long = await C('a' * 41)
    check('ADV compare: a 41+ char handle is refused (4xx, not 500)', 400 <= long.status_code < 500 and long.status_code != 401, (long.status_code, long.text[:200]))
    check('INFO compare: 41+ char handle status (404 would match the other plain-words answers)', True, long.status_code)
    print('   41-char handle ->', long.status_code, long.text[:160])
    own = await C(hb, x['own'])
    check('ADV compare: the owner (staff, no series days) asking is not a 500', own.status_code in (200, 401, 403, 404), (own.status_code, own.text[:200]))
    print('   owner compare ->', own.status_code, own.text[:160])
    fresh = await student('9811130551')
    f = await C(hb, fresh)
    check('ADV compare: a student who never sat the series compares with arjun: 200, own days empty, his days listed',
          f.status_code == 200 and f.json()['you']['days'] == [] and len(f.json()['them']['days']) == 3, (f.status_code, f.text[:200]))
    print('   fresh you side ->', f.json().get('you') if f.status_code == 200 else f.text[:120])


async def review_edges(x):
    own = x['own']
    gone = await student('9811130552')
    G = await uid(gone)
    d = await gone.post('/api/me/account/delete', json={'pin': '8261'})
    mark = await own.post(f'/api/admin/students/{G}/review-account')
    p = await T.tejas_phone_profiles.find_one({'id': G}, {'_id': 0, 'deleted_at': 1, 'review_account': 1, 'purge_after': 1})
    check('ADV review mark on an already deleted student: refused (4xx), or if accepted the delete is not silently kept/undone',
          d.status_code == 200 and (400 <= mark.status_code < 500 or (mark.status_code == 200 and p.get('deleted_at'))), (mark.status_code, mark.text[:200], p))
    print('   mark deleted student ->', mark.status_code, mark.text[:160], '| profile', p)
    if mark.status_code == 200:
        await own.delete(f'/api/admin/students/{G}/review-account')
    twice = [(await own.post(f'/api/admin/students/{await uid(x["arjun"])}/review-account')).status_code for _ in range(2)]
    a = await T.tejas_admin_audit.count_documents({'action': 'owner_review_account_on', 'target': await uid(x['arjun'])}) if 'tejas_admin_audit' in await T.list_collection_names() else None
    check('ADV review mark twice is idempotent (200, 200)', twice == [200, 200], twice)
    await own.delete(f'/api/admin/students/{await uid(x["arjun"])}/review-account')
    off_twice = (await own.delete(f'/api/admin/students/{await uid(x["arjun"])}/review-account')).status_code
    check('ADV taking off a mark that is not there is 200 (idempotent), not 500', off_twice == 200, off_twice)
    print('   audit rows for arjun on:', a)
    rv = await student('9811130553')
    R_ = await uid(rv)
    await own.post(f'/api/admin/students/{R_}/review-account')
    bad = await rv.post('/api/me/account/delete', json={'pin': '0000'})
    still = (await rv.get('/api/choice/home')).status_code
    check('ADV review account with a wrong PIN: 403 and still signed in (PIN rule unchanged)', bad.status_code == 403 and still == 200, (bad.status_code, still))
    ok1 = await rv.post('/api/me/account/delete', json={'pin': '8261'})
    again = H_client()
    login = await again.post('/api/auth/phone', json={'phone': '9811130553', 'pin': '8261'})
    ok2 = await again.post('/api/me/account/delete', json={'pin': '8261'})
    p = await T.tejas_phone_profiles.find_one({'id': R_}, {'_id': 0, 'deleted_at': 1})
    check('ADV the reviewer deletes, signs in, deletes again: both 200, account still there', ok1.status_code == 200 and login.status_code == 200
          and ok2.status_code == 200 and not p.get('deleted_at'), (ok1.status_code, login.status_code, ok2.status_code, p))
    student_view = (await x['riya'].get('/api/admin/students')).status_code
    lst = (await own.get('/api/admin/students')).json()['items']
    check('ADV students list: only the owner, review_account only true on the marked one', student_view in (401, 403)
          and [s['id'] for s in lst if s.get('review_account')] == [R_], (student_view, [s['id'] for s in lst if s.get('review_account')]))


async def cap_api(x):
    own, riya = x['own'], x['riya']
    r = await settings(own, pick=True, misfire=True, minutes_per_question={'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 10})
    check('ADV setup: owner sets Maths 10 min a question', r.status_code == 200, r.text[:200])
    m = await pick(riya, 30, sid='TEST_M1')
    mm = await minutes_of(m.json().get('set_id')) if m.status_code == 200 else None
    check('ADV Choice 30 Maths at 10 min = 300 -> paper 180 min', m.status_code == 200 and mm == 180, (m.status_code, m.text[:200], mm))
    r = await settings(own, pick=True, misfire=True, minutes_per_question=MIN)
    check('ADV rule: 75 Maths at 3.2 = 240 -> 180; 1 Physics = 3 (2.4 rounded up); 0 questions = 0',
          choice.paper_minutes({'Physics': 0, 'Chemistry': 0, 'Mathematics': 75}, MIN) == 180 and choice.paper_minutes({'Physics': 1}, MIN) == 3
          and choice.paper_minutes({}, MIN) == 0, (choice.paper_minutes({'Mathematics': 75}, MIN), choice.paper_minutes({'Physics': 1}, MIN)))
    m = await pick(riya, 10, sid='TEST_M1')
    check('ADV Choice 10 Maths at 3.2 = 32 min', m.status_code == 200 and await minutes_of(m.json()['set_id']) == 32, m.text[:200])


async def limits(x):
    own, riya = x['own'], x['riya']
    kid = await student('9811130554')
    r = await settings(own, pick=True, misfire=True, misfire_daily_limit=1)
    check('ADV setup: Misfire limit 1', r.status_code == 200, r.text[:200])
    a = await mk(riya, counts={'Physics': 1, 'Chemistry': 0, 'Mathematics': 0}, chapters={'Physics': ['TEST PYQ topic']})
    ch = [await pick(riya, 2) for _ in range(3)]
    ids = await seed_hc()
    hc = await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids[:1]})
    check('ADV same day: Misfire past its limit is 429, Student Choice and High chance keep making papers', a.status_code == 429
          and all(c.status_code == 200 for c in ch) and hc.status_code == 200, (a.status_code, [c.status_code for c in ch], hc.status_code, hc.text[:150]))
    rid, day = await uid(riya), choice.ist_day(time.time())
    old_key = 'TEST-old-key-305adv'
    first = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': old_key, 'mode': 'pick',
                                                        'question_ids': [t['token'] for t in sorted((v for v in (await choice.pool())['questions'].values() if v['set_id'] == 'TEST_P1'), key=lambda v: v['number'])[:2]]})
    await T.tejas_choice_days.update_one({'_id': f'{rid}:{day}'}, {'$set': {'count': choice.CEILING}})
    again = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': old_key, 'mode': 'pick', 'question_ids': ['x']})
    hc2 = await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids[:1]})
    check('ADV at the Choice ceiling an already-made key still returns its paper; High chance has its own count', first.status_code == 200
          and again.status_code == 200 and again.json().get('set_id') == first.json().get('set_id') and hc2.status_code == 200, (again.status_code, hc2.status_code))
    await T.tejas_choice_days.update_one({'_id': f'{rid}:{day}{":hc"}'}, {'$set': {'count': choice.CEILING}})
    hc3 = await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids[:1]})
    check('ADV High chance ceiling 100 -> 429', hc3.status_code == 429, (hc3.status_code, hc3.text[:150]))
    await T.tejas_choice_days.update_one({'_id': f'{rid}:{day}'}, {'$set': {'count': 3}})
    await T.tejas_choice_days.update_one({'_id': f'{rid}:{day}:hc'}, {'$set': {'count': 3}})
    # old clients: daily_limit in both owner saves
    olds = {}
    for v in (0, 5, -1, 1000):
        r = await settings(own, pick=True, misfire=True, misfire_daily_limit=5, daily_limit=v)
        olds[v] = r.status_code
    s = (await own.get('/api/admin/choice/jee-main')).json()['settings']
    check('ADV old client daily_limit 0 / 5 / -1 / 1000 in PUT /api/admin/choice/jee-main: accepted and ignored', all(c == 200 for c in olds.values()) and 'daily_limit' not in s, (olds, s))
    hco = {}
    for v in (5, 0, 100):
        page = (await own.get('/api/admin/high-chance/jee-main')).json()
        r = await own.put('/api/admin/high-chance/jee-main/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'daily_limit': v, 'expected_revision': page['revision']})
        hco[v] = (r.status_code, r.text[:120])
    cfg = await T.tejas_hc_settings.find_one({'_id': 'jee-main'})
    check('ADV old client daily_limit 5 in PUT /api/admin/high-chance/jee-main/settings: accepted and not stored', hco[5][0] == 200 and 'daily_limit' not in cfg, (hco, cfg))
    check('ADV old client daily_limit 0 / 100 to High chance is also accepted and ignored (like Student Choice)', hco[0][0] == 200 and hco[100][0] == 200, hco)
    # first-of-the-day race: a fresh student, 6 different keys at once
    toks = [t['token'] for t in sorted((v for v in (await choice.pool())['questions'].values() if v['set_id'] == 'TEST_P1'), key=lambda v: v['number'])[:2]]
    lost, tries = [], 0
    for n in range(5):
        k = kid if n == 0 else await student(f'98111306{n:02d}')
        rs = await asyncio.gather(*[k.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'question_ids': toks}) for _ in range(6)])
        tries += len(rs)
        lost += [(r.status_code, r.text[:90]) for r in rs if r.status_code != 200]
    print('   choice first-of-day race: lost', len(lost), 'of', tries, lost[:3])
    check('ADV race: 5 fresh students x 6 first papers of the day at once (different keys) are all made (no false 429)', not lost, (len(lost), tries, lost[:3]))
    lost = []
    for n in range(4):
      kid2 = await student(f'98111307{n:02d}')
      rs = await asyncio.gather(*[kid2.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids[:1]}) for _ in range(6)])
      lost += [(r.status_code, r.text[:90]) for r in rs if r.status_code != 200]
    print('   hc first-of-day race: lost', len(lost), 'of 24', lost[:3])
    check('ADV race: High chance, 4 fresh students x 6 first mocks at once are all made (no false 429)', not lost, (len(lost), lost[:3]))


async def main():
    assert not H.leftover_real_handles()
    x = await build()
    x['anon'] = H_client()
    await friend(x)
    for f in (compare_handles, review_edges, cap_api, limits):
        try:
            await f(x)
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            check(f'{f.__name__} completed without exception', False, repr(e)[:300])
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
            kept.write(f'{H.TEST_DB} pockets_adv_t1_305 {int(time.time())}\n')
        print('TEST DB KEPT:', H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
