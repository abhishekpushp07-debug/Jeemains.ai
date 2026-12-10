"""TEST-ONLY Phase 23 (REQ-213..220, JRN-191..197): a 180-question NEET UG paper (45 Physics, Chemistry, Botany, Zoology) end to end on a
disposable DB (storage + AI mocked, no network): start, saves at 1 / 90 / 180, a full submit with a full time batch, +4 / −1 / 0 scoring per
subject (max 720), analysis + PDF four columns, cohorts / my_tests / levels / misfire / series insights / question reports per subject,
choice minutes 1.4 / 1.0 / 0.8 / 0.8, High Chance cap 180 (45 a subject), Score 650 (out of 720), NEET upload rules.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/neet180_iso23.py   (drops only its own disposable database)
"""
import asyncio, json, os, re, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'   # this site's own catalogue + profile before the app is built
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from analysis_fixture195 import student, analysis  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
CH = {'Physics': ['Kinematics', 'Optics', 'Current Electricity'], 'Chemistry': ['Mole Concept', 'Chemical Bonding', 'Equilibrium'],
      'Botany': ['Cell Biology', 'Plant Physiology', 'Genetics'], 'Zoology': ['Human Physiology', 'Animal Kingdom', 'Evolution']}
RULES = {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0, 'navigation': 'free', 'numeric_policy': 'integer_exact', 'solution_release': 'after_submit'}
MATHS = re.compile(r'Mathematics|\bMaths\b')
OUT = {}


def paper():
    return [{'id': str(uuid.uuid4()), 'number': n + 1, 'type': 'mcq', 'subject': SUBJ[n // 45], 'section': 'A', 'options': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
             'answer': 'ABCD'[n % 4], 'text': f'TEST {SUBJ[n // 45]} q{n % 45 + 1}', 'solution': 'TEST sol', 'topic': CH[SUBJ[n // 45]][n % 3],
             'chapter': CH[SUBJ[n // 45]][n % 3], 'difficulty': ['Easy', 'Moderate', 'Hard'][n % 3]} for n in range(180)]


def J(r):
    d = r.json()
    return d['data'] if isinstance(d, dict) and set(d) >= {'data', 'error'} else d


def act(n):   # 1-based: correct, wrong, blank in turn
    return ('OK', 'NO', None)[n % 3]


def order_of(names):
    return [x for x in SUBJ if x in names] == [x for x in names if x in SUBJ]


async def sit(c, sid, qs, steps=180):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'k23-' + uuid.uuid4().hex[:12], 'device_checked': True})
    assert r.status_code == 200, r.text[:300]
    a = r.json(); aid = a['id']
    doc = await DB.tejas_attempts.find_one({'id': aid})
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {k: doc[k] - 4000 for k in ('started_at', 'deadline', 'ready_until') if doc.get(k)}})
    codes = {}
    for q in qs[:steps]:
        k = act(q['number'])
        if k is None:
            continue
        v = q['answer'] if k == 'OK' else 'ABCD'[('ABCD'.index(q['answer']) + 1) % 4]
        r = await c.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': v, 'revision': 1, 'request_id': str(uuid.uuid4())})
        codes[q['number']] = r.status_code
    return a, aid, codes


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    from tejas import exam_profile as EP
    check('REQ-213 profile: subjects P, C, B, Z from the site; JEE default kept in code', list(EP.SUBJECTS) == SUBJ and EP.JEE['subjects'] == ['Physics', 'Chemistry', 'Mathematics'], list(EP.SUBJECTS))
    e = await structure.exams.find_one({'_id': 'neet-ug'})
    check('REQ-213 the exam record lists Physics, Chemistry, Botany, Zoology', e['subjects'] == SUBJ, e['subjects'])
    check('REQ-219 upload rules list has NEET UG (180 / +4 / −1)', 'NEET UG' in structure.RULE_EXAMS and structure.rule_exam({'exam_key': 'NEET UG'}) == 'NEET UG' and structure.EXAM_RULES['NEET UG'] == (180, 4, -1), structure.RULE_EXAMS)
    qs = paper()
    sid = await mkset('N180', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST NEET Full Mock 1',
                      questions=qs, rules=dict(RULES), live_enabled=True)
    await structure.visibility(force=True)
    hero = await student()
    a, aid, codes = await sit(hero, sid, qs)
    got = [q.get('subject') for q in a.get('questions', [])]
    check('JRN-191 the attempt holds 180 questions', len(got) == 180, len(got))
    check('JRN-191 in subject order P → C → B → Z (45 each)', got == [s for s in SUBJ for _ in range(45)], got[:3] + got[-3:])
    check('JRN-192 saves at positions 1, 90 and 180 accepted', all(codes.get(n) == 200 for n in (1, 90, 180)), {n: codes.get(n) for n in (1, 90, 180)})
    check('JRN-192 every planned save 200 (120 of 180)', sum(1 for v in codes.values() if v == 200) == 120, {k: v for k, v in codes.items() if v != 200})
    from tejas.timeline_models import MAX_BATCH
    t0 = (await DB.tejas_attempts.find_one({'id': aid}))['started_at'] + 10
    events = [{'n': i + 1, 'k': 'v', 'q': qs[i % 180]['id'], 'a': round(t0 + i * 3.37, 1), 'b': round(t0 + i * 3.37 + 2.91, 1)} for i in range(MAX_BATCH - 60)]
    events += [{'n': len(events) + i + 1, 'k': 'a', 'q': qs[i]['id'], 'a': round(t0 + 900 + i, 1), 'v': 'ABCD'[i % 4] * 1} for i in range(60)]
    body = {'timeline': {'sid': 'dev-' + uuid.uuid4().hex[:12], 'events': events}, 'manual': True}
    size = len(json.dumps(body).encode())
    from tejas import route_contracts
    limit = next(x.body_limit for x in H.app.state.route_contracts if x.key == 'attempts.submit') if getattr(H.app.state, 'route_contracts', None) else 48 * 1024
    OUT['submit_body'] = {'bytes': size, 'limit': limit, 'events': len(events)}
    check(f'JRN-192 a full submit (180 answers saved + a full {len(events)}-event time batch) is {size} B, ≤ half the {limit} B limit', size * 2 <= limit, OUT['submit_body'])
    r = await hero.post(f'/api/attempts/{aid}/submit', json=body)
    check('JRN-192 the submit is accepted', r.status_code in (200, 202), r.text[:300])
    for _ in range(60):
        res = (await hero.get(f'/api/attempts/{aid}/results')).json() or {}
        if res.get('summary'):
            break
        await asyncio.sleep(0.25)
    s = res.get('summary') or {}
    right = sum(1 for q in qs if act(q['number']) == 'OK'); wrong = sum(1 for q in qs if act(q['number']) == 'NO')
    check('JRN-192 score = 4 × correct − wrong (out of 720)', (s.get('score'), s.get('maximum'), s.get('correct'), s.get('incorrect')) == (4 * right - wrong, 720, right, wrong), {k: s.get(k) for k in ('score', 'maximum', 'correct', 'incorrect')})
    per = s.get('subjects') or s.get('sections') or res.get('subjects') or []
    OUT['result_keys'] = sorted(s)[:40]
    want = {x: (4 * sum(1 for q in qs if q['subject'] == x and act(q['number']) == 'OK') - sum(1 for q in qs if q['subject'] == x and act(q['number']) == 'NO')) for x in SUBJ}
    names = [p.get('name') or p.get('subject') for p in per] if isinstance(per, list) else list(per)
    scores = {(p.get('name') or p.get('subject')): p.get('score') for p in per} if isinstance(per, list) else {k: v.get('score') for k, v in per.items()}
    check('JRN-192 each subject correct, in order P → C → B → Z', names == SUBJ and scores == want, (names, scores, want))
    # ---- analysis + PDF
    others = []
    for n in range(3):
        c = await student(); _, oa, _ = await sit(c, sid, qs, steps=60 + 40 * n)
        await c.post(f'/api/attempts/{oa}/submit', json={'manual': True}); others.append((c, oa))
    r, d = await analysis(hero, aid)
    text = json.dumps(d or {})
    check('JRN-193 analysis answers', r.status_code == 200 and d, r.status_code)
    subj_lists = []

    def walk(v, path):
        if isinstance(v, dict):
            if set(v) >= set(SUBJ) or (set(v) & {'Mathematics'}):
                subj_lists.append((path, [k for k in v if k in SUBJ + ['Mathematics']]))
            for k, x in v.items():
                walk(x, path + '.' + str(k))
        elif isinstance(v, list) and v and isinstance(v[0], dict) and any(isinstance(x, dict) and x.get('name') in SUBJ for x in v):
            subj_lists.append((path, [x.get('name') for x in v if isinstance(x, dict) and x.get('name') in SUBJ + ['Mathematics']]))
            for x in v:
                walk(x, path + '[]')
        elif isinstance(v, list):
            for x in v[:3]:
                walk(x, path + '[]')
    walk(d or {}, 'analysis')
    OUT['analysis_subject_blocks'] = [p for p, _ in subj_lists]
    check(f'JRN-193 every subject block ({len(subj_lists)}) has the four subjects in order', subj_lists and all(x == SUBJ for _, x in subj_lists), [(p, x) for p, x in subj_lists if x != SUBJ][:6] or subj_lists[:3])
    check('JRN-193/194 no Mathematics in the analysis', not MATHS.search(text), MATHS.findall(text)[:3])
    r = await hero.get(f'/api/attempts/{aid}/analysis/report.pdf')
    check('JRN-193 analysis PDF', r.status_code == 200 and r.content[:4] == b'%PDF', (r.status_code, r.text[:200] if r.status_code != 200 else ''))
    if r.status_code == 200:
        import fitz
        open('/root/p2/p23_report.pdf', 'wb').write(r.content)
        doc = fitz.open(stream=r.content, filetype='pdf')
        words = [(p.number, w) for p in doc for w in p.get_text('words')]
        clipped = [(n, w[4]) for n, w in words if w[2] > doc[n].rect.width - 18 or w[0] < 18]
        heads = {x: sum(1 for _, w in words if w[4] == x) for x in SUBJ}
        OUT['pdf'] = {'pages': len(doc), 'subject_words': heads, 'clipped': clipped[:6]}
        check('JRN-193 the PDF names all four subjects', all(heads[x] for x in SUBJ), heads)
        check('JRN-193 nothing past the page margins (18 pt)', not clipped, clipped[:6])
        check('JRN-193 no Mathematics in the PDF', not any(MATHS.search(w[4]) for _, w in words))
    # ---- JRN-194 per-subject reads
    for _ in range(30):
        r = await hero.get(f'/api/attempts/{aid}/cohort'); txt = r.text
        if r.status_code != 200 or (J(r).get('sections') or []):
            break
        await asyncio.sleep(0.5)
    sec = [x.get('name') for x in (J(r).get('sections') or [])] if r.status_code == 200 else []
    OUT['cohort'] = (r.status_code, sec)
    check('JRN-194 cohorts: four subjects in order, no Mathematics', r.status_code == 200 and sec == SUBJ and not MATHS.search(txt), OUT['cohort'])
    r = await hero.get('/api/my/tests?tab=completed&exam=NEET%20UG')
    mine = [(x.get('exam'), x.get('title')) for x in (J(r) or {}).get('items', [])]
    OUT['my_tests'] = (r.status_code, mine, (J(r) or {}).get('kind_counts'))
    check('JRN-194 my_tests: the NEET UG paper is listed as completed', r.status_code == 200 and len(mine) == 1 and not MATHS.search(r.text), OUT['my_tests'])
    from tejas import series_insights
    check('JRN-194 series insights order is the profile (P, C, B, Z); the NEET series itself is Phase 30', list(series_insights.ORDER) == SUBJ, list(series_insights.ORDER))
    for path in ('/api/my/tests', '/api/my/misfire/summary', '/api/my/misfire/mock-home', f'/api/attempts/{aid}/question-reports'):
        r = await hero.get(path)
        OUT[path] = (r.status_code, r.text[:160])
        check(f'JRN-194 {path}: answers, no Mathematics', r.status_code in (200, 404) and not MATHS.search(r.text), OUT[path])
    own, _ = await mkstaff('owner', 'own23')
    r = await own.get('/api/admin/levels/neet-ug')
    OUT['levels'] = (r.status_code, r.text[:200])
    check('JRN-194 levels for NEET UG: opens since Phase 27 (200, no Mathematics)', r.status_code == 200 and not MATHS.search(r.text), OUT['levels'])
    codes = {}
    for path in ('/api/admin/high-chance/neet-ug', '/api/admin/high-chance/neet-ug/gaps?subject=Botany', '/api/admin/high-chance/neet-ug/gaps?subject=Zoology'):
        codes[path] = (await own.get(path)).status_code
    check('JRN-195 owner High Chance page and Botany / Zoology gaps answer (no 500)', all(v == 200 for v in codes.values()), codes)
    # ---- JRN-195 chapter test minutes + High Chance cap
    from tejas import choice, high_chance
    mins = {x: round(choice.MINUTES[x] * 10) for x in SUBJ} if all(x in choice.MINUTES for x in SUBJ) else dict(choice.MINUTES)
    check('JRN-195 a chapter test of 10 a subject: 14 / 10 / 8 / 8 minutes', mins == {'Physics': 14, 'Chemistry': 10, 'Botany': 8, 'Zoology': 8}, mins)
    check('JRN-195 choice subjects P, C, B, Z', list(choice.SUBJECTS) == SUBJ, list(choice.SUBJECTS))
    cap = high_chance.cap_counts({x: 50 for x in SUBJ}) if hasattr(high_chance, 'cap_counts') else None
    check('JRN-195 High Chance: a 200-question ask is capped at 180, 45 a subject', cap == {x: 45 for x in SUBJ}, cap)
    from tejas import chapter_time
    got = [chapter_time.chapter_minutes(x, 10) for x in SUBJ]
    check('JRN-195 chapter-wise test time (chapter_time) for 10 a subject: 14 / 10 / 8 / 8', got == [14, 10, 8, 8], got)
    try:
        high_chance.asked_counts({x: 50 for x in SUBJ}); refused = None
    except Exception as e:   # noqa: BLE001
        refused = (getattr(e, 'status_code', None), getattr(e, 'detail', ''))
    check('JRN-195 a High Chance ask of 200 (50 a subject) is refused with the 180 / 45 rule', refused and refused[0] == 422, refused)
    # ---- JRN-197 an owner's NEET upload through the existing book path
    from book_publishing_iso170 import build_pdf, upload, complete, q3
    raw = build_pdf([{'n': 1, 'qs': q3('N23'), 'keys': [(1, 'B'), (2, 'B'), (3, 'C')], 'subject': 'Botany',
                      'instr': ['NEET UG Instructions', 'Total Questions: {n}', 'All questions are compulsory', 'No worked solutions; answer key only.']}], contents=False)
    b = await upload(own, raw, 'TEST NEET Upload 23', section_id='neet-ug:mocks')
    r, view = await complete(own, b['id'])
    mk = (view or {}).get('mocks') or []
    md = (await own.get(f"/api/admin/books/{b['id']}/mocks/{mk[0]['id']}")).json() if mk else {}
    rules = (md.get('rules') or {})
    OUT['upload'] = {'state': (view or {}).get('state'), 'mocks': [(m.get('label'), m.get('state'), m.get('issues')) for m in mk], 'rules': {k: rules.get(k) for k in ('exam', 'minutes', 'correct', 'wrong', 'expected_questions')}}
    check('JRN-197 a NEET upload reads its mock', r.status_code == 200 and len(mk) == 1, OUT['upload'])
    check('JRN-197 its questions keep their printed subject (Botany)', [q.get('subject') for q in md.get('questions') or []] == ['Botany'] * 3, [q.get('subject') for q in md.get('questions') or []])
    check('JRN-197 it gets the NEET rules: exam NEET UG, 180 min, +4 / −1', (rules.get('exam'), rules.get('minutes'), rules.get('correct'), rules.get('wrong')) == ('NEET UG', 180, 4, -1), OUT['upload'])
    from tejas import t200_read
    got = [t200_read.subject_of(n) for n in (1, 45, 46, 91, 136, 180, 181)]
    check('JRN-196 Score 650 paper map: 45 a subject in P, C, B, Z order, 180 in all', got == ['Physics', 'Physics', 'Chemistry', 'Botany', 'Zoology', 'Zoology', None], got)
    # ---- JRN-196 Score 650
    r = await hero.get('/api/score200/home')
    OUT['score'] = (r.status_code, r.text[:300])
    h = J(r) or {}
    check('JRN-196 Score 650 home: name Score 650, target 650, maximum 720, subjects P C B Z, paper 180, no 200-scale text', r.status_code == 200 and (h.get('name'), h.get('target'), h.get('maximum'), h.get('subjects'), h.get('paper')) == ('Score 650', 650, 720, SUBJ, 180)
          and not re.search(r'Score 200|\\b(160|200)\\b', r.text), OUT['score'])
    from tejas import t200_papers
    check('JRN-196 Score 650 series taglines on the 650 scale', t200_papers.TAG == {'bloodline': 'Push to 520', 'wingfire': 'Fly to 650'}, t200_papers.TAG)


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
