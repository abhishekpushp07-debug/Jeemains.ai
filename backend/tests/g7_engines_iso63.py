"""TEST-ONLY Phase 63 (REQ-377..382, JRN-352..357): G7 practice engines quick-check on ONE fresh isolated NEET database.
Chapter-wise switch Off / On / Off (results kept), Student Choice (180 / 45, rates, refusals, short bank, score, owner sums), Misfire Mock
(own mistakes, MCQ only, rates, score), the Solution button during a paper (owner switch off / test / all, "Generated solution", no "AI",
automatic AI solving 410; AI MOCKED: EMERGENT_LLM_KEY is the TEST stub, nothing is generated), Level aur Tags student reads, and the
Competitions / Book series / Guides student reads (NEET words, calm empty). TEST data only, dropped with the database.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/g7_engines_iso63.py
"""
import asyncio, json, os, re, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ['EMERGENT_LLM_KEY'] = 'TEST_STUB_NO_SPEND'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, client, mkstaff, drain  # noqa: E402
from neet180_iso23 import J  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
SEC = 'neet-ug:chapters'
SUBJ = ('Physics', 'Chemistry', 'Botany', 'Zoology')
RATES = {'Physics': 1.4, 'Chemistry': 1.0, 'Botany': 0.8, 'Zoology': 0.8}
PER = 25
JEE = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA|Jan Attempt|Mathematics)\b')
AIW = re.compile(r'\bAI\b')
OUT = {}
KEY = {}   # question id -> printed key (every TEST chapter question)


def k(n):
    return 'ABCD'[n % 4]


async def chapter_sets():
    from tejas import chapter_time as CT
    ids = {}
    for s in SUBJ:
        for c in (1, 2):
            sid = f'TEST_G7_{s}_{c}_' + uuid.uuid4().hex[:6]
            qs = []
            for n in range(1, PER + 1):
                qid = str(uuid.uuid4()); KEY[qid] = k(n)
                qs.append({'id': qid, 'number': n, 'type': 'mcq', 'subject': s, 'section': 'A', 'options': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                           'answer': k(n), 'text': f'TEST {s} ch{c} q{n}', 'solution': f'TEST written solution {s} {c}.{n}', 'chapter': f'TEST {s} chapter {c}',
                           'topic': f'TEST {s} chapter {c}', 'difficulty': ['Easy', 'Moderate', 'Hard'][n % 3]})
            await DB.tejas_sets.insert_one({'id': sid, 'status': 'published', 'audience': 'all', 'exam': 'NEET UG', 'catalog_section_id': SEC,
                                            'test_kind': 'chapter', 'chapter_subject': s, 'chapter_number': c, 'title': f'TEST {s} chapter {c}',
                                            'chapter_title': f'TEST {s} chapter {c}', 'live_enabled': True, 'version': 1, 'revision': 1,
                                            'created_at': 1.0 + c, 'rules': {'minutes': CT.chapter_minutes(s, PER), 'correct': 4, 'wrong': -1, 'skipped': 0,
                                                                             'solution_release': 'after_submit', 'navigation': 'free', 'numeric_policy': 'integer_exact'}, 'questions': qs})
            ids[(s, c)] = sid
    return ids


async def student(tag, test=False):
    c = client(); ph = '9' + str(uuid.uuid4().int)[:9]
    r = await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '4826', 'confirm_pin': '4826'})
    uid = (J(r).get('user') or J(r))['id']
    await DB.tejas_phone_profiles.update_one({'id': uid}, {'$set': {'name': 'TEST ' + tag, **({'test_account': True} if test else {})}})
    from tejas import test_accounts
    test_accounts.forget()
    return c, uid


async def sees(stu, sid):
    hub = J(await stu.get('/api/catalog/exams/neet-ug')) or {}
    cat = await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'kind': 'chapters'})
    mine = (await stu.get('/api/my/sets', params={'exam': 'NEET UG'})).json()
    one = await stu.get(f'/api/my/sets/{sid}')
    return {'hub': any(s.get('id') == SEC for s in hub.get('sections', [])), 'catalogue': cat.status_code, 'my_sets': sid in json.dumps(mine), 'open': one.status_code}


async def start(c, sid):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'g7-' + uuid.uuid4().hex[:12], 'device_checked': True})
    return r, J(r) or {}


async def answer_all(c, a, pick):
    for q in a.get('questions') or []:
        v = pick(q)
        if v:
            await c.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': v, 'revision': 1, 'request_id': str(uuid.uuid4())})


async def submit(c, aid):
    r = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True}); await drain(100)
    doc = await DB.tejas_attempts.find_one({'id': aid}) or {}
    return r, doc.get('summary') or {}, doc


def minutes(doc):
    return round((doc.get('deadline', 0) - doc.get('started_at', 0)) / 60, 2)


async def switch(own, hidden):
    r = await own.patch(f'/api/admin/catalog/sections/{SEC}', json={'hidden': hidden})
    from tejas import choice
    choice._pool.update(at=-1e9)
    return r


async def chapter_wise(own, ids):
    stu, _ = await student('G7 Chapter')
    bot = ids[('Botany', 1)]
    off = await sees(stu, bot)
    check('JRN-352 Chapter-wise starts Off on NeetLive: no hub card, list 404, nothing in My sets, the test 404', off == {'hub': False, 'catalogue': 404, 'my_sets': False, 'open': 404}, off)
    r = await switch(own, False); on = await sees(stu, bot)
    cat = J(await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'kind': 'chapters'})) or {}
    check('JRN-352 switch On (TEST DB): hub card, list, My sets and the test open', r.status_code == 200 and on == {'hub': True, 'catalogue': 200, 'my_sets': True, 'open': 200}, (r.status_code, on))
    check('JRN-352 the list is grouped P / C / B / Z (2 chapters each), no JEE word', cat.get('subject_counts') == {s: 2 for s in SUBJ} and not JEE.search(json.dumps(cat)),
          (cat.get('subject_counts'), JEE.findall(json.dumps(cat))[:3]))
    mins = {s: (await DB.tejas_sets.find_one({'id': ids[(s, 1)]}))['rules']['minutes'] for s in SUBJ}
    check('JRN-352 chapter minutes 1.4 / 1.0 / 0.8 / 0.8 a question (25 questions: 35 / 25 / 20 / 20)', mins == {'Physics': 35, 'Chemistry': 25, 'Botany': 20, 'Zoology': 20}, mins)
    st, a = await start(stu, bot); doc = await DB.tejas_attempts.find_one({'id': a.get('id')}) or {}
    check('JRN-352 a Botany chapter test starts with 20 minutes (0.8 a question)', st.status_code == 200 and minutes(doc) == 20, (st.status_code, st.text[:160], minutes(doc)))
    await answer_all(stu, a, lambda q: KEY[q['id']] if q.get('number') != 1 else 'ABCD'[('ABCD'.index(KEY[q['id']]) + 1) % 4])
    sub, sm, _ = await submit(stu, a['id'])
    check('JRN-352 submitted: 24 right, 1 wrong → 24×4 − 1 = 95 of 100', sub.status_code in (200, 202) and (sm.get('score'), sm.get('maximum')) == (95, 100), (sub.status_code, sm.get('score'), sm.get('maximum')))
    r = await switch(own, True); again = await sees(stu, bot)
    mine = await stu.get('/api/attempts'); res = await stu.get(f"/api/attempts/{a['id']}")
    check('JRN-352 switched Off again: hidden everywhere again', r.status_code == 200 and again == off, again)
    check('REQ-377 the old result is kept: My Tests lists it and the result opens (95)', a['id'] in mine.text and res.status_code == 200 and '95' in res.text,
          (mine.status_code, a['id'] in mine.text, res.status_code))
    await switch(own, False)   # On again for Choice / Misfire / Solution on this TEST DB (the preview switch is never touched)
    return stu, a['id']


async def student_choice(own, ids):
    from tejas import choice
    g = J(await own.get('/api/admin/choice/neet-ug')) or {}; st = g.get('settings') or {}
    body = {'expected_revision': st.get('revision', 0), 'pick': True, 'random': True, 'max_questions': 180, 'max_per_subject': 45, 'minutes_per_question': dict(RATES)}
    r = await own.put('/api/admin/choice/neet-ug', json=body); choice._settings.clear()
    check('JRN-353 owner saves Student Choice On (pick + random, 180, 45 a subject, the rates)', r.status_code == 200, r.text[:200])
    view = J(await own.get('/api/admin/choice/neet-ug')) or {}
    sums = {p['name']: sum(c['count'] for c in p['chapters']) for p in view.get('pool', [])}
    check('JRN-353 the owner sum line: 50 questions a subject in 2 chapters (P / C / B / Z)', sums == {s: 50 for s in SUBJ} and all(len(p['chapters']) == 2 for p in view['pool']), sums)
    stu, uid = await student('G7 Choice')
    bank = J(await stu.get('/api/choice/bank', params={'exam': 'neet-ug'})) or {}
    check('JRN-353 the student sees Choice open: 180 at most, 45 a subject, the rates', (bank.get('pick'), bank.get('random'), bank.get('max_questions'), bank.get('max_per_subject'), bank.get('minutes_per_question')) ==
          (True, True, 180, 45, RATES), bank)
    pool = await choice.pool()
    phys = pool['bank']['Physics']['mcq'][:50]
    r50 = await stu.post('/api/choice/papers', json={'exam': 'neet-ug', 'request_key': 'g7p50' + uuid.uuid4().hex[:8], 'mode': 'pick', 'question_ids': phys})
    check('JRN-353 50 Physics is refused with a clear message (45 a subject)', r50.status_code == 422 and '45' in r50.text, r50.text[:200])
    OUT['refuse_50'] = r50.text[:200]
    r200 = await stu.post('/api/choice/papers', json={'exam': 'neet-ug', 'request_key': 'g7r200' + uuid.uuid4().hex[:6], 'mode': 'random', 'count': 200})
    check('JRN-353 a 200-question paper is refused (180 at most) with a clear message', r200.status_code == 422 and '180' in r200.text, r200.text[:200])
    mk = await stu.post('/api/choice/papers', json={'exam': 'neet-ug', 'request_key': 'g7r180' + uuid.uuid4().hex[:6], 'mode': 'random', 'count': 180})
    pid = (J(mk) or {}).get('set_id')
    p = await DB.tejas_choice_papers.find_one({'id': pid}) or {}
    check('JRN-353 a 180 paper: 45 a subject, MCQ, 180 minutes (63 + 45 + 36 + 36), +4 / −1', mk.status_code == 200 and p.get('counts') == {s: 45 for s in SUBJ}
          and p['rules']['minutes'] == 180 and (p['rules']['correct'], p['rules']['wrong']) == (4, -1), (mk.status_code, mk.text[:160], p.get('counts'), (p.get('rules') or {}).get('minutes')))
    st, a = await start(stu, pid); doc = await DB.tejas_attempts.find_one({'id': a.get('id')}) or {}
    check('JRN-353 the paper starts with 180 minutes and 180 questions', st.status_code == 200 and minutes(doc) == 180 and len(a.get('questions') or []) == 180, (st.status_code, st.text[:160], minutes(doc)))
    src = {i['token']: KEY[i['question_id']] for i in p['items']}
    plan = {}
    for n, q in enumerate(a.get('questions') or []):
        plan[q['id']] = ('right', 'wrong', 'blank')[n % 3]
    def pick(q):
        key = src.get(q['id']) or KEY.get(q.get('question_id', ''))
        w = plan[q['id']]
        return key if w == 'right' else ('ABCD'[('ABCD'.index(key) + 1) % 4] if w == 'wrong' else None)
    await answer_all(stu, a, pick)
    sub, sm, _ = await submit(stu, a['id'])
    exp = 60 * 4 - 60
    check('JRN-353 the score: 60 right, 60 wrong, 60 blank → 240 − 60 = 180 of 720', (sm.get('score'), sm.get('maximum')) == (exp, 720), (sub.status_code, sm.get('score'), sm.get('maximum')))
    # short bank: one Zoology chapter goes to the Library, so only 25 Zoology are left
    await DB.tejas_sets.update_one({'id': ids[('Zoology', 2)]}, {'$set': {'archived': True, 'status': 'archived'}}); choice._pool.update(at=-1e9)
    short = await stu.post('/api/choice/papers', json={'exam': 'neet-ug', 'request_key': 'g7short' + uuid.uuid4().hex[:6], 'mode': 'random', 'count': 180})
    sp = await DB.tejas_choice_papers.find_one({'id': (J(short) or {}).get('set_id')}) or {}
    OUT['short_bank'] = (short.status_code, short.text[:240], sp.get('counts'), sp.get('count'))
    check('JRN-353 a short bank (25 Zoology left) never makes a wrong paper: a clear refusal, or a paper with the counts it has and its minutes from the rates',
          (short.status_code == 422 and len(short.text) > 20) or (short.status_code == 200 and (sp.get('counts') or {}).get('Zoology', 0) <= 25
                                                                   and sp['rules']['minutes'] == choice.paper_minutes(sp['counts'], RATES)), OUT['short_bank'])
    await DB.tejas_sets.update_one({'id': ids[('Zoology', 2)]}, {'$set': {'archived': False, 'status': 'published'}}); choice._pool.update(at=-1e9)
    stats = (J(await own.get('/api/admin/choice/neet-ug')) or {}).get('stats') or {}
    check('JRN-353 owner counts: the papers made are counted (random)', stats.get('random', 0) >= 1 and stats.get('creators', 0) >= 1, stats)
    return stu, uid, a['id']


async def misfire(own, stu, uid):
    from tejas import choice
    g = J(await own.get('/api/admin/choice/neet-ug')) or {}; st = g.get('settings') or {}
    body = {'expected_revision': st['revision'], 'pick': True, 'random': True, 'max_questions': 180, 'max_per_subject': 45, 'minutes_per_question': dict(RATES),
            'misfire': True, 'misfire_daily_limit': 5}
    r = await own.put('/api/admin/choice/neet-ug', json=body); choice._settings.clear()
    check('JRN-354 owner turns Misfire Mock On (5 a day)', r.status_code == 200 and (J(r) or {}).get('settings', {}).get('misfire') is True, r.text[:200])
    summ = await stu.get('/api/my/misfire/summary')   # the notebook fills on the student's visit
    OUT['misfire_summary'] = summ.text[:200]
    rows = await DB.tejas_misfires.find({'user_id': uid, 'status': 'open'}).to_list(1000)
    by = {s: sum(x['subject'] == s for x in rows) for s in SUBJ}
    OUT['misfire_rows'] = by
    check('JRN-354 his wrong answers became open Misfire questions in all 4 subjects', all(by[s] > 0 for s in SUBJ), by)
    home = await stu.get('/api/my/misfire/mock-home', params={'exam': 'neet-ug'})
    check('JRN-354 the Misfire home opens with NEET words (no JEE / Mathematics)', home.status_code == 200 and not JEE.search(home.text), (home.status_code, home.text[:200]))
    ask = {s: 5 for s in SUBJ}
    mk = await stu.post('/api/choice/papers', json={'exam': 'neet-ug', 'request_key': 'g7mis' + uuid.uuid4().hex[:6], 'mode': 'misfire', 'counts': ask})
    m = J(mk) or {}
    p = await DB.tejas_misfire_mocks.find_one({'id': m.get('set_id')}) if 'tejas_misfire_mocks' in await DB.list_collection_names() else None
    p = p or await DB.tejas_choice_papers.find_one({'id': m.get('set_id')}) or {}
    mine = {(x['attempt_id'], x['question_id']) for x in rows}
    own_q = all((i['attempt_id'], i['question_id']) in mine for i in p.get('items', []))
    check('JRN-354 the Misfire paper: 5 a subject from HIS OWN mistakes, MCQ only', mk.status_code == 200 and p.get('counts') == ask and own_q and set(p.get('types', {}).get(t, 0) and t for t in p.get('types', {})) <= {'mcq', 0},
          (mk.status_code, mk.text[:200], p.get('counts'), p.get('types'), own_q))
    exp_min = choice.paper_minutes(ask, RATES)
    check(f'JRN-354 its minutes from the rates (5 × (1.4 + 1.0 + 0.8 + 0.8) = 20 → {exp_min})', m.get('minutes') == exp_min == 20, (m.get('minutes'), exp_min))
    st, a = await start(stu, m.get('set_id')); doc = await DB.tejas_attempts.find_one({'id': a.get('id')}) or {}
    check('JRN-354 the Misfire paper starts with its minutes and 20 questions', st.status_code == 200 and minutes(doc) == 20 and len(a.get('questions') or []) == 20, (st.status_code, st.text[:160], minutes(doc)))
    keys = {q['id']: q.get('answer') for q in p.get('questions', [])}
    await answer_all(stu, a, lambda q: keys.get(q['id']) if q.get('number', 0) % 2 else None)
    sub, sm, _ = await submit(stu, a['id'])
    right = sum(1 for q in a.get('questions') or [] if q.get('number', 0) % 2)
    check(f'JRN-354 the Misfire score: {right} right, rest blank → {right * 4} of 80', (sm.get('score'), sm.get('maximum')) == (right * 4, 80), (sub.status_code, sm.get('score'), sm.get('maximum')))


async def solution_button(own, ids):
    from tejas import solution_rules as S
    stu, _ = await student('G7 Solution')
    tst, _ = await student('G7 Solution Test', test=True)
    view = J(await own.get('/api/admin/solution')) or {}
    labels = [x['label'] for x in view.get('kinds', [])]
    check('JRN-355 the owner Solution page has NEET words (no JEE / Jan Attempt)', view and not JEE.search(json.dumps(labels)), labels)

    async def put(state):
        rev = (J(await own.get('/api/admin/solution')) or {}).get('revision', 0)
        r = await own.put('/api/admin/solution/switches', json={'switches': {'chapter': state}, 'expected_revision': rev}); S.forget()
        return r

    async def during(c, sid):
        st, a = await start(c, sid)
        b = J(await c.get(f"/api/attempts/{a['id']}/solution")) or {}
        return a, b.get('solution') or {}

    sid = ids[('Zoology', 1)]
    out = {}
    for state in ('off', 'test', 'all'):
        r = await put(state)
        _, b1 = await during(stu, sid); a2, b2 = await during(tst, sid)
        out[state] = (r.status_code, b1.get('offered'), b1.get('reason'), b2.get('offered'))
        await submit(stu, _['id']) if _ else None
    OUT['solution_states'] = out
    check('JRN-355 the button follows the owner switch: off → none; test → only the TEST account; all → everyone',
          out['off'][1:] == (False, 'switch_off', False) and out['test'][1] is False and out['test'][3] is True and out['all'][1] is True and out['all'][3] is True, out)
    a, b = await during(stu, ids[('Physics', 2)])
    q = a['questions'][0]
    op = await stu.post(f"/api/attempts/{a['id']}/solution/open", json={'question_id': q['id'], 'request_key': 'g7open' + uuid.uuid4().hex[:6]})
    sol = await stu.get(f"/api/attempts/{a['id']}/solution/{q['id']}")
    text = sol.text
    check('JRN-355 a student opens a solution during the paper (the written solution shows)', op.status_code == 200 and sol.status_code == 200 and 'TEST written solution' in text, (op.status_code, op.text[:160], sol.status_code, text[:200]))
    check('JRN-355 the student never reads the word "AI" (solution block and sheet)', not AIW.search(json.dumps(b)) and not AIW.search(text), (AIW.findall(json.dumps(b)), AIW.findall(text)))
    await stu.post(f"/api/attempts/{a['id']}/solution/close", json={})
    sub, sm, _ = await submit(stu, a['id'])
    res = await stu.get(f"/api/attempts/{a['id']}/results")
    check('JRN-355 after submit the result carries the solutions (TEST written solution)', res.status_code == 200 and 'TEST written solution' in res.text and not AIW.search(res.text),
          (res.status_code, AIW.findall(res.text)[:3]))
    ai = await stu.post(f"/api/attempts/{a['id']}/solutions/{q['id']}")
    check('REQ-380 the paid-AI guard: automatic student AI solving stays 410', ai.status_code == 410, (ai.status_code, ai.text[:160]))
    gen = await stu.get(f"/api/attempts/{a['id']}/ai-solutions")
    check('REQ-380 the result\'s saved solutions read nothing new (no AI is run; label "Generated solution" when one is saved)', gen.status_code in (200, 404) and not AIW.search(
        json.dumps([x.get('label') for x in (J(gen) or {}).get('items', [])] if gen.status_code == 200 else [])), (gen.status_code, gen.text[:200]))
    sv = __import__('inspect').getsource(__import__('tejas.mock_solutions', fromlist=['x']))
    check('REQ-380 the saved-solution label students read is "Generated solution"', "'label': 'Generated solution'" in sv)
    r = await put('off')
    _, b = await during(stu, ids[('Chemistry', 1)])
    check('JRN-355 after submit only (switch off): no button during the paper; the solution is in the result after submit', b.get('offered') is False, b)


async def levels_tags(stu, aid, sid):
    an = await stu.get(f'/api/attempts/{aid}/analysis')
    d = J(an) or {}
    names = [x.get('name') for x in ((d.get('difficulty') or {}).get('by_subject') or [])]
    check('JRN-356 Level (student analysis): levels by NEET subject only, no JEE word', an.status_code == 200 and set(names) <= set(SUBJ) and not JEE.search(an.text), (an.status_code, names, JEE.findall(an.text)[:3]))
    tg = await stu.get(f'/api/question-tags/{sid}', params={'soft': 1})
    check('JRN-356 Tags (student): a paper with no tags answers calmly (soft, no error), no JEE word', tg.status_code == 200 and not JEE.search(tg.text), (tg.status_code, tg.text[:160]))


async def pages(stu):
    for name, path in (('Competitions', '/api/competitions'), ('Book series', '/api/book-series'), ('Guides', '/api/guides')):
        r = await stu.get(path); body = J(r)
        items = body.get('items', body) if isinstance(body, dict) else body
        check(f'JRN-356 {name} student read opens calmly when empty (200, no items, no JEE word)', r.status_code == 200 and not JEE.search(r.text) and (items == [] or items == {} or isinstance(items, list)),
              (r.status_code, r.text[:200]))


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own63')
    ids = await chapter_sets()
    stu, aid = await chapter_wise(own, ids)
    cs, uid, caid = await student_choice(own, ids)
    await misfire(own, cs, uid)
    await solution_button(own, ids)
    await levels_tags(stu, aid, ids[('Botany', 1)])
    await pages(stu)
    await switch(own, True)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:3000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
