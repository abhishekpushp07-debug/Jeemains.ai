"""TEST-ONLY iteration 305 (owner, 30 Nov): a made paper is 180 minutes at most (Student Choice and Misfire Mock; each subject's minutes
still decide the time); Student Choice and High chance have no daily limit (Misfire Mock keeps its own); PYQ and BITSAT questions with no
level yet are Medium (website and app field); a full-length Matched paper counts in Dream College; AITS "dost se compare"; a store review
account is never deleted. On levels_iso271's world in an isolated test DB (kept, its name in /root/p2/kept_test_dbs.txt). Storage in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/pockets_iso305.py
"""
import asyncio
import json
import os
import sys
import time
import uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels_iso271 import (
    QID,
    RESULTS,
    H,
    T,
    analysis,
    build,
    check,
    mk,
    settings,
    sit_n,
    student,
)
from tags_made_iso304 import seed_hc

from tejas import choice, dreams, misfire_mock
from tejas import series_board as SB
from tejas.analysis_rules import VERSION
from tejas.class_stats import handle as handle_of
from tejas.live_series import FIRST as DAY1
from tejas.live_series import SERIES_ID

OUT = '/root/p2/pockets305'
MIN = {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}


async def uid(c):
    return (await c.get('/api/auth/session')).json()['user']['id']


async def pick(c, n, sid='TEST_P1', key=None):
    live = await choice.pool()
    ids = sorted((v for v in live['questions'].values() if v['set_id'] == sid), key=lambda v: v['number'])[:n]
    return await c.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': key or str(uuid.uuid4()), 'mode': 'pick', 'question_ids': [v['token'] for v in ids]})


async def minutes_of(sid):
    p = await T.tejas_choice_papers.find_one({'id': sid}, {'_id': 0, 'rules': 1}) if sid else None
    return (p or {}).get('rules', {}).get('minutes')


async def time_cap(x):
    own, riya = x['own'], x['riya']
    P = choice.paper_minutes
    check('A. rule: 25 + 25 + 25 = 180; 3 + 2 + 2 = 17 (each subject\'s minutes, rounded up); 30 Maths = 96; never above 180',
          P({'Physics': 25, 'Chemistry': 25, 'Mathematics': 25}, MIN) == 180 and P({'Physics': 3, 'Chemistry': 2, 'Mathematics': 2}, MIN) == 17
          and P({'Physics': 0, 'Chemistry': 0, 'Mathematics': 30}, MIN) == 96 and P({'Physics': 25, 'Chemistry': 25, 'Mathematics': 25}, {s: 4 for s in MIN}) == 180
          and P({'Physics': 75, 'Chemistry': 0, 'Mathematics': 0}, {s: 10 for s in MIN}) == 180)
    check('A. Misfire Mock uses the same rule; chapter and High chance timing unchanged', misfire_mock.paper_minutes is choice.paper_minutes
          and choice.minutes_for({'Physics': 75}, {'Physics': 10}) == 750)
    r = await settings(own, pick=True, minutes_per_question={'Physics': 10, 'Chemistry': 1.6, 'Mathematics': 3.2})
    assert r.status_code == 200, r.text[:300]
    r1, r2 = await pick(riya, 20), await pick(riya, 15)
    a, b = (r1.json() or {}).get('set_id'), (r2.json() or {}).get('set_id')
    m1, m2 = await minutes_of(a), await minutes_of(b)
    check('A. Student Choice, Physics at 10 min a question: 20 questions would be 200, the paper gets 180; 15 questions get 150 (subject rule kept)',
          r1.status_code == 200 and r2.status_code == 200 and m1 == 180 and m2 == 150, (r1.text[:200], m1, m2))
    st = await riya.post(f'/api/sets/{a}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('A. the student\'s timer on Start is 180 minutes', st.status_code == 200 and (st.json().get('rules') or {}).get('minutes') == 180
          and abs((st.json()['deadline'] - st.json()['started_at']) - 180 * 60) < 5, st.text[:200])
    r = await settings(own, pick=True, misfire=True, minutes_per_question={'Physics': 10, 'Chemistry': 10, 'Mathematics': 3.2})
    m = await mk(riya, counts={'Physics': 3, 'Chemistry': 5, 'Mathematics': 0}, chapters={'Physics': ['TEST PYQ topic'], 'Chemistry': ['TEST Chemistry chapter 2']})
    d = await T.tejas_choice_papers.find_one({'id': m.json().get('set_id')}, {'_id': 0, 'rules': 1, 'counts': 1}) if m.status_code == 200 else {}
    want = choice.paper_minutes(d.get('counts') or {}, {'Physics': 10, 'Chemistry': 10, 'Mathematics': 3.2}) if d else None
    check('A. Misfire Mock: its time is its subjects\' minutes (10 a question here), the same rule', m.status_code == 200 and d['rules']['minutes'] == want
          and want == min(180, 10 * sum(d['counts'].values())), (m.text[:200], d, want))
    r = await settings(own, pick=True, misfire=True, minutes_per_question=MIN)
    assert r.status_code == 200, r.text[:300]


async def no_limit(x):
    own, riya = x['own'], x['riya']
    made = [await pick(riya, 3) for _ in range(7)]
    home = (await riya.get('/api/choice/home')).json()
    check('B. Student Choice: 7 more papers in one day are all made (the old limit was 5)', all(r.status_code == 200 for r in made), [r.status_code for r in made])
    check('B. its page says there is no daily limit (daily_limit null) and counts today\'s papers', home['daily_limit'] is None and home['made_today'] >= 9, home)
    v = (await own.get('/api/admin/choice/jee-main')).json()['settings']
    r = await settings(own, pick=True, misfire=True, daily_limit=2)
    r2 = await own.put('/api/admin/choice/jee-main', json={'pick': True, 'random': False, 'max_questions': 75, 'max_per_subject': None,
                                                           'minutes_per_question': MIN, 'expected_revision': r.json()['settings']['revision']})
    again = await pick(riya, 3)
    check('B. the owner\'s screen no longer has the limit: an old body with daily_limit is accepted and ignored, a body without it saves',
          'daily_limit' not in v and r.status_code == 200 and r2.status_code == 200 and 'daily_limit' not in r2.json()['settings'] and again.status_code == 200, (v, r.text[:200], r2.text[:200]))
    rid, day = await uid(riya), choice.ist_day(time.time())
    await T.tejas_choice_days.update_one({'_id': f'{rid}:{day}'}, {'$set': {'count': choice.CEILING}})
    stop = await pick(riya, 3)
    same = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': 'TEST-same-key-305', 'mode': 'pick',
                                                       'question_ids': [choice.token_of('TEST_P1', QID('TEST_P1-q1'))]})
    check('B. only a runaway client stops: at 100 papers in a day a new one is 429 with plain words', stop.status_code == 429
          and '100' in stop.text and same.status_code == 429, (stop.text[:200], same.status_code))
    await T.tejas_choice_days.update_one({'_id': f'{rid}:{day}'}, {'$set': {'count': 3}})
    first = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': 'TEST-same-key-305', 'mode': 'pick',
                                                        'question_ids': [choice.token_of('TEST_P1', QID('TEST_P1-q1'))]})
    twice = await riya.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': 'TEST-same-key-305', 'mode': 'pick',
                                                        'question_ids': [choice.token_of('TEST_P1', QID('TEST_P1-q1'))]})
    n = (await T.tejas_choice_days.find_one({'_id': f'{rid}:{day}'}))['count']
    check('B. the same request_key is still one paper, counted once', first.status_code == 200 and twice.json().get('set_id') == first.json().get('set_id') and n == 4, (first.text[:100], n))

    ids = await seed_hc()
    hc = [await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids[:1]})
          for _ in range(7)]
    page = (await own.get('/api/admin/high-chance/jee-main')).json()
    s1 = await own.put('/api/admin/high-chance/jee-main/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'expected_revision': page['revision']})
    s2 = await own.put('/api/admin/high-chance/jee-main/settings', json={'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'daily_limit': 1,
                                                                        'expected_revision': page['revision'] + 1})
    more = await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'subject': 'Physics', 'question_ids': ids[:1]})
    cfg = await T.tejas_hc_settings.find_one({'_id': 'jee-main'})
    check('C. High chance: 7 mocks in one day are all made; the owner page has no limit; a save without it (or an old one with it) works and stores none',
          all(r.status_code == 200 for r in hc) and 'daily_limit' not in page and 'choice_daily_limit' not in page and s1.status_code == 200 and s2.status_code == 200
          and more.status_code == 200 and 'daily_limit' not in cfg, ([r.status_code for r in hc], s1.text[:200], s2.text[:200], cfg))

    r = await settings(own, pick=True, misfire=True, misfire_daily_limit=1)
    v = (await own.get('/api/admin/choice/jee-main')).json()['settings']
    m = await mk(riya, counts={'Physics': 1, 'Chemistry': 0, 'Mathematics': 0}, chapters={'Physics': ['TEST PYQ topic']})
    check('D. Misfire Mock keeps its own daily limit (owner sets 1; riya made two today): 429', r.status_code == 200 and v['misfire_daily_limit'] == 1 and m.status_code == 429
          and 'Misfire' in m.text, m.text[:200])
    await settings(own, pick=True, misfire=True, misfire_daily_limit=5)


async def medium(x):
    riya = x['riya']
    _, p = await analysis(riya, x['pyq'], ready=False)
    qs = {q['number']: q for q in p['questions']}
    check('E. PYQ paper: the question with no tag and no students\' level yet is Medium (difficulty moderate, from "none"), the app field says medium',
          qs[3]['difficulty'] == 'moderate' and qs[3]['difficulty_source'] == 'none' and qs[3]['level'] == 'medium', qs.get(3))
    check('E. the tagged ones keep their level, and every question carries the app field (Hard = hard, Moderate = medium)',
          (qs[1]['difficulty'], qs[1]['level'], qs[2]['difficulty'], qs[2]['level']) == ('tough', 'hard', 'moderate', 'medium')
          and all(q.get('level') in ('easy', 'medium', 'hard') for q in p['questions']), [(q['difficulty'], q.get('level')) for q in p['questions']])
    d = p['difficulty']
    check('E. no "Not rated" left: unlock is empty, "medium" says how many and why; three names, no card bands',
          d['unlock'] is None and d['medium']['count'] == 1 and d['medium']['need'] >= 1 and 'bands' not in d and d['all']['unrated']['count'] == 0
          and d['all']['moderate']['count'] == 2 and p['copy']['levels']['moderate'] == 'Moderate', d)
    _, c = await analysis(riya, x['caid'], ready=False)
    _, ch = await analysis(riya, x['aid'])
    check('E. a Student Choice paper and a chapter test (level switches Off) are as before: no app level field',
          all('level' not in q for q in c['questions']) and all('level' not in q for q in ch['questions']) and 'medium' not in ch['difficulty'], [q.get('level') for q in c['questions']])
    b = await T.tejas_sets.find_one({'id': 'TEST_B1'}, {'_id': 0, 'questions': 1})
    await T.tejas_sets.update_one({'id': 'TEST_B1'}, {'$set': {'questions': [{k: v for k, v in q.items() if k != 'difficulty'} for q in b['questions']]}})
    try:
        baid, _ = await sit_n(riya, 'TEST_B1', {1: 'B', 2: 'A'})
        _, bp = await analysis(riya, baid, ready=False)
        check('E. BITSAT test with no level anywhere: every question Medium, the app field on every question',
              {q['difficulty'] for q in bp['questions']} == {'moderate'} and {q.get('level') for q in bp['questions']} == {'medium'}
              and bp['difficulty']['medium']['count'] == len(bp['questions']), [(q['difficulty'], q.get('level')) for q in bp['questions']])
    except AssertionError as e:
        check('E. BITSAT test sat', False, repr(e)[:300])


async def dream(x):
    a = {'test_kind': 'matched', 'exam': 'JEE Main', 'id': 'TEST-m', 'title': 'TEST Matched', 'submitted_at': time.time()}
    full = dreams.mock_of({**a, 'count': 75, 'summary': {'score': 120, 'maximum': 300}})
    short = dreams.mock_of({**a, 'count': 20, 'summary': {'score': 40, 'maximum': 80}})
    check('F. Dream College: a full-length Matched paper (75 Q, 300 marks) counts as a full mock; a short one does not; still no rank anywhere',
          full and full['score'] == 120 and full['max'] == 300 and short is None)
    others = [dreams.is_full('jee', {'test_kind': k, 'count': 75, 'summary': {'maximum': 300}}) for k in ('chapter', 'choice', 'misfire', 'high_chance')]
    check('F. Student Choice, Misfire Mock, High chance and chapter tests still never count', others == [False] * 4, others)


def att(aid, uid_, day, score, sub, cid):
    return {'id': aid, 'user_id': uid_, 'series_id': SERIES_ID, 'mode': 'series_live', 'status': 'completed', 'grading_status': 'ready', 'series_date': day,
            'title': 'TEST All India day ' + day, 'started_at': sub - 3000,
            'set_id': 'TEST_S' + day, 'version': 1, 'pack_id': None, 'rules': {'minutes': 180}, 'competition_end': time.time() - 60, 'submitted_at': sub,
            'exam': 'JEE Main', 'count': 75, 'class_indexed': cid, 'summary': {'score': score, 'maximum': 300, 'correct': score // 4, 'attempted': score // 4 + 1, 'total_seconds': 3000}}


async def friend(x):
    riya, arjun = x['riya'], x['arjun']
    kid = await student('9811130501')
    A, B, C = await uid(riya), await uid(arjun), await uid(kid)
    t = time.time()
    days = [(DAY1 + timedelta(days=i)).isoformat() for i in range(3)]
    rows, heads, entries = [], [], []
    plan = {A: (120, 90, None), B: (100, 150, 60), C: (40, None, None)}
    for k, d in enumerate(days):
        cid = f'TEST_FC{k}'
        scores = sorted([plan[u][k] for u in plan if plan[u][k] is not None], reverse=True)
        heads.append({'_id': cid, 'scores': [[s, 1] for s in scores], 'n': len(scores), 'computed_at': t - 30, 'rules_version': VERSION, 'left_out': []})
        for u in plan:
            if plan[u][k] is not None:
                aid = f'TEST_FC_{u[:6]}_{k}'
                rows.append(att(aid, u, d, plan[u][k], t - 5000 + k * 100, cid))
                entries.append({'_id': cid + ':' + u, 'cohort_id': cid, 'user_id': u, 'attempt_id': aid, 'score': plan[u][k], 'updated_at': t - 100})
    await T.tejas_attempts.insert_many(rows)
    await T.tejas_class_stats.insert_many(heads)
    await T.tejas_class_entries.insert_many(entries)
    SB._seen.clear()
    await riya.get('/api/series/all-india-jee/leaderboard')
    hb, hc = handle_of(SERIES_ID, B), handle_of(SERIES_ID, C)
    r = await riya.get('/api/series/all-india-jee/compare', params={'with': hb})
    d = r.json() if r.status_code == 200 else {}
    you, them = {z['day']: z for z in d.get('you', {}).get('days', [])}, {z['day']: z for z in d.get('them', {}).get('days', [])}
    check('G. compare: riya with arjun (his series handle): day by day both sides\' marks and that day\'s Rank', r.status_code == 200
          and (you[1]['score'], you[1]['rank'], them[1]['score'], them[1]['rank']) == (120, 1, 100, 2) and (you[2]['score'], you[2]['rank'], them[2]['score'], them[2]['rank']) == (90, 2, 150, 1)
          and 3 not in you and (them[3]['score'], them[3]['rank'], them[3]['n']) == (60, 1, 1), (r.text[:400]))
    check('G. names and numbers only: his handle and "Learner" name, never a phone number, account id or his attempt',
          d['them']['handle'] == hb and d['them']['name'].startswith('Learner ') and '98111' not in r.text and B not in r.text and 'attempt_id' not in r.text
          and set(d['you']) == {'handle', 'name', 'days'} and d['you']['handle'] == handle_of(SERIES_ID, A), r.text[:300])
    codes = [(await riya.get('/api/series/all-india-jee/compare', params={'with': w})).status_code for w in ('', 'zz', '0' * 16, handle_of(SERIES_ID, A))]
    anon = (await x['anon'].get('/api/series/all-india-jee/compare', params={'with': hb})).status_code
    check('G. an empty, wrong or unknown handle, and yourself, are 404 with plain words; no sign-in is 401', codes == [404] * 4 and anon == 401, (codes, anon))
    r = await x['own'].post(f'/api/admin/students/{C}/test-account')
    from tejas import test_accounts as TA
    TA.forget()
    hide = (await riya.get('/api/series/all-india-jee/compare', params={'with': hc})).status_code
    own_view = await kid.get('/api/series/all-india-jee/compare', params={'with': hb})
    k1 = {z['day']: z for z in own_view.json()['them']['days']} if own_view.status_code == 200 else {}
    check('G. a test account is never found by others (404); the test account itself still compares with arjun',
          r.status_code == 200 and hide == 404 and own_view.status_code == 200 and k1.get(1, {}).get('rank') == 2, (hide, own_view.text[:200]))
    md = (await riya.get('/api/series/all-india-jee/my-days')).json()
    check('G. my-days answers as before (riya: days 1 and 2 with their attempt)', [z['day'] for z in md['days']] == [1, 2] and md['days'][0]['attempt_id'] == f'TEST_FC_{A[:6]}_0', md)


async def review(x):
    own = x['own']
    rv = await student('9811130502')
    R_ = await uid(rv)
    r = await own.post(f'/api/admin/students/{R_}/review-account')
    lst = {s['id']: s for s in (await own.get('/api/admin/students')).json()['items']}
    bad = [(await x['riya'].post(f'/api/admin/students/{R_}/review-account')).status_code, (await x['anon'].post(f'/api/admin/students/{R_}/review-account')).status_code,
           (await own.post('/api/admin/students/nobody/review-account')).status_code]
    check('H. only the owner marks a store review account (student 403, no sign-in 401, unknown 404); the list shows it', r.status_code == 200
          and lst[R_]['review_account'] is True and bad == [403, 401, 404], (r.text[:200], bad))
    d = await rv.post('/api/me/account/delete', json={'pin': '8261'})
    p = await T.tejas_phone_profiles.find_one({'id': R_}, {'_id': 0})
    after = (await rv.get('/api/choice/home')).status_code
    check('H. the reviewer presses delete: the same answer as any delete and signed out, but the account is not deleted (no deleted_at, nothing to purge)',
          d.status_code == 200 and d.json().get('deleted') is True and not p.get('deleted_at') and not p.get('purge_after') and p.get('pin_hash')
          and after == 401 and not await T.tejas_account_deletions.find_one({'_id': R_}), (d.text[:200], {k: p.get(k) for k in ('deleted_at', 'purge_after')}, after))
    again = H_client()
    login = await again.post('/api/auth/phone', json={'phone': '9811130502', 'pin': '8261'})
    check('H. the next review signs in again with the same number and PIN', login.status_code == 200, login.text[:200])
    plain = await student('9811130503')
    P_ = await uid(plain)
    d2 = await plain.post('/api/me/account/delete', json={'pin': '8261'})
    p2 = await T.tejas_phone_profiles.find_one({'id': P_}, {'_id': 0, 'deleted_at': 1})
    check('H. any other student\'s delete is as before (deleted_at written)', d2.status_code == 200 and p2.get('deleted_at'), d2.text[:200])
    off = await own.delete(f'/api/admin/students/{R_}/review-account')
    check('H. the owner can take the mark off', off.status_code == 200 and not (await T.tejas_phone_profiles.find_one({'id': R_}, {'_id': 0, 'review_account': 1})).get('review_account'))


def H_client():
    from choice_iso229 import client
    return client()


async def main():
    os.makedirs(OUT, exist_ok=True)
    assert not H.leftover_real_handles()
    x = await build()
    x['anon'] = H_client()
    await time_cap(x)
    await no_limit(x)
    await medium(x)
    await dream(x)
    await friend(x)
    await review(x)
    check('no real DB handle touched', not H.leftover_real_handles())
    Path(OUT + '/results.json').write_text(json.dumps(RESULTS, default=str)[:200000])


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} pockets_iso305 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
