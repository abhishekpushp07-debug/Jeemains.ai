"""TEST-ONLY Phase 25 scoring proof (REQ-229..236, JRN-207..214) on a disposable DB (storage + AI mocked, no network).
A 180-question NEET UG paper (45 Physics, Chemistry, Botany, Zoology), TEST students only. An independent oracle (NTA 2026 rules)
is compared with the engine (tejas.scoring) and the API: extremes, mixed, bonus_all, multiple_accepted (two / all four keys),
unknown policy (fails closed), frozen ledger, key correction -> new version beside the old, re-grade, class stats / analysis /
PDF / series rank with a bonus question, NEET `dropped` warning, double submit, submit + save race.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/scoring_iso25.py   (drops only its own disposable database)
"""
import asyncio, copy, json, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from analysis_fixture195 import student, analysis  # noqa: E402
from neet180_iso23 import paper, RULES, SUBJ, J  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
OUT = {}
RIGHTS = dict(rights_upload=True, rights_publish=True, rights_report=True, source='TEST source', attribution='TEST attribution')


def studio(qs):
    """The fields a reviewed, published question carries (so the owner's studio edit / approve path accepts it)."""
    for q in qs:
        q.update(render_mode='typed', solution_number=q['number'], approved=True, accessible_text=q['text'], solution_accessible_text=q['solution'], review_note='')
    return qs


def wrong_of(q):
    return 'ABCD'[('ABCD'.index(q['answer']) + 1) % 4]


def plan(qs, kind):
    """{qid: value} for a student kind: all correct / all wrong / blank / mixed (correct, wrong, blank in turn)."""
    if kind == 'blank':
        return {}
    if kind == 'right':
        return {q['id']: q['answer'] for q in qs}
    if kind == 'wrong':
        return {q['id']: wrong_of(q) for q in qs}
    return {q['id']: (q['answer'] if q['number'] % 3 == 1 else wrong_of(q)) for q in qs if q['number'] % 3 != 0}


def oracle(qs, answers):
    """NTA 2026 (independent of the engine): total, maximum, per subject."""
    total = maximum = 0
    per = {}
    for q in qs:
        d = q.get('disposition', 'standard'); v = answers.get(q['id'])
        if d == 'bonus_all':
            m = 4
        elif d == 'dropped':
            m = 0
        else:
            keys = q['accepted_answers'] if d == 'multiple_accepted' else [q['answer']]
            m = 0 if not v else 4 if v in keys else -1
        total += m; maximum += 0 if d == 'dropped' else 4
        per[q['subject']] = per.get(q['subject'], 0) + m
    return total, maximum, per


def doc_of(qs, answers):
    t = time.time() - 600
    return {'rules': dict(RULES), 'questions': copy.deepcopy(qs), 'answers': {k: {'value': v} for k, v in answers.items()}, 'started_at': t, 'submitted_at': t + 500}


def unit():
    from tejas.scoring import score
    qs = paper()
    for kind, want in (('right', 720), ('wrong', -180), ('blank', 0), ('mixed', 4 * 60 - 60)):
        a = plan(qs, kind); s = score(doc_of(qs, a))['summary']
        tot, mx, per = oracle(qs, a)
        check(f'REQ-229 engine {kind}: {want} / 720 (oracle {tot})', (s['score'], s['maximum'], tot) == (want, 720, want), (s['score'], s['maximum'], tot))
        check(f'REQ-229 engine {kind}: subjects sum to the total and match the oracle', sum(s['subjects'][x]['score'] for x in SUBJ) == s['score'] and {x: s['subjects'][x]['score'] for x in SUBJ} == per,
              ({x: s['subjects'][x]['score'] for x in SUBJ}, per))
    b = copy.deepcopy(qs); b[1]['disposition'] = 'bonus_all'
    for kind in ('right', 'wrong', 'blank', 'mixed'):
        a = plan(qs, kind); s = score(doc_of(b, a))['summary']; tot, mx, _ = oracle(b, a)
        check(f'REQ-230 engine bonus_all ({kind}): +4 on it, blank included; maximum 720', (s['score'], s['maximum']) == (tot, 720), (s['score'], s['maximum'], tot))
    m = copy.deepcopy(qs); m[2]['disposition'] = 'multiple_accepted'; m[2]['accepted_answers'] = [m[2]['answer'], wrong_of(m[2])]
    m[3]['disposition'] = 'multiple_accepted'; m[3]['accepted_answers'] = list('ABCD')
    for v2, v3, w2, w3 in ((m[2]['answer'], 'A', 4, 4), (wrong_of(m[2]), 'D', 4, 4), (None, None, 0, 0)):
        a = {k: v for k, v in ((m[2]['id'], v2), (m[3]['id'], v3)) if v}
        rows = {r['id']: r for r in score(doc_of(m, a))['questions']}
        check(f'REQ-231 engine multiple_accepted: two keys answer {v2} → {w2}; all four answer {v3} → {w3}', (rows[m[2]['id']]['marks'], rows[m[3]['id']]['marks']) == (w2, w3),
              (rows[m[2]['id']]['marks'], rows[m[3]['id']]['marks']))
    other = next(x for x in 'ABCD' if x not in m[2]['accepted_answers'])
    rows = {r['id']: r for r in score(doc_of(m, {m[2]['id']: other}))['questions']}
    check('REQ-231 engine multiple_accepted: an option outside the accepted keys → −1', rows[m[2]['id']]['marks'] == -1, rows[m[2]['id']]['marks'])
    u = copy.deepcopy(qs); u[4]['disposition'] = 'nta_magic'
    try:
        score(doc_of(u, plan(qs, 'right'))); err = None
    except ValueError as e:
        err = str(e)
    check('REQ-232 engine: an unknown policy raises PolicyError naming the question (no score)', err and 'unknown scoring policy' in err and 'Q5' in err, err)
    d = copy.deepcopy(qs); d[5]['disposition'] = 'dropped'
    s = score(doc_of(d, plan(qs, 'right')))['summary']
    e = copy.deepcopy(qs); e[6]['disposition'] = 'multiple_accepted'; e[6]['accepted_answers'] = []
    try:
        score(doc_of(e, {})); err = None
    except Exception as x:   # noqa: BLE001
        err = (type(x).__name__, str(x))
    check('REQ-232 engine: multiple_accepted with no keys is a PolicyError naming Q7', err and err[0] == 'PolicyError' and 'Q7' in err[1], err)
    check('REQ-235 engine: `dropped` shrinks the maximum to 716 (why NEET must use bonus_all)', (s['score'], s['maximum']) == (716, 716), (s['score'], s['maximum']))


async def sit(c, sid, qs, answers):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'k25-' + uuid.uuid4().hex[:12], 'device_checked': True})
    assert r.status_code == 200, r.text[:300]
    aid = r.json()['id']
    doc = await DB.tejas_attempts.find_one({'id': aid})
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {k: doc[k] - 4000 for k in ('started_at', 'deadline', 'ready_until') if doc.get(k)}})
    bad = 0
    for q in qs:
        if q['id'] in answers:
            r = await c.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': answers[q['id']], 'revision': 1, 'request_id': str(uuid.uuid4())})
            bad += r.status_code != 200
    return aid, bad


async def result(c, aid, version=None):
    for _ in range(80):
        r = await c.get(f'/api/attempts/{aid}/results' + (f'?score_version={version}' if version else ''))
        d = r.json() if r.status_code == 200 else {}
        if d.get('summary'):
            return d
        await asyncio.sleep(0.25)
    return d


def per_subject(s):
    return {x: (s.get('subjects') or {}).get(x, {}).get('score') for x in SUBJ}


async def job_done(kind, set_id):
    for _ in range(120):
        j = await DB.tejas_jobs.find_one({'kind': kind, 'set_id': set_id}, sort=[('created_at', -1)])
        if j and j.get('status') in ('done', 'failed', 'completed', 'succeeded'):
            return j
        await asyncio.sleep(0.25)
    return j


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    from tejas.exam_site import SITE as _S; _S['released_holds'] = []   # Phase 35 K4: these checks prove the hold while it is ON (the switch puts it back)
    await H.tdbmod.indexes(); await structure.seed()
    unit()
    own, _ = await mkstaff('owner', 'own25')
    qs = studio(paper())
    sid = await mkset('N25', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST NEET Scoring 25',
                      questions=copy.deepcopy(qs), rules=dict(RULES), live_enabled=True, **RIGHTS)
    await structure.visibility(force=True)
    # ---- JRN-207 extremes + mixed through the API
    kids = {}
    for kind in ('right', 'wrong', 'blank', 'mixed'):
        c = await student(); a = plan(qs, kind)
        aid, bad = await sit(c, sid, qs, a)
        r = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
        d = await result(c, aid); s = d.get('summary') or {}
        tot, mx, per = oracle(qs, a)
        kids[kind] = (c, aid, a)
        OUT[kind] = (s.get('score'), s.get('maximum'), per_subject(s))
        check(f'JRN-207 API {kind}: saves ok, submit ok, {tot} / 720', bad == 0 and r.status_code in (200, 202) and (s.get('score'), s.get('maximum')) == (tot, 720), (bad, r.status_code, OUT[kind]))
        check(f'JRN-207 API {kind}: subject totals match the oracle and add up', per_subject(s) == per and sum(per_subject(s).values()) == s.get('score'), (per_subject(s), per))
    led = {k: await DB.tejas_ledgers.find_one({'id': v[1]}, {'_id': 0}) for k, v in kids.items()}
    nled = [await DB.tejas_ledgers.count_documents({'id': v[1]}) for v in kids.values()]
    check('K ledger frozen at submit: one ledger per attempt, summary = result', all(led[k] and led[k]['summary']['score'] == OUT[k][0] for k in kids)
          and nled == [1] * len(kids), {k: (led[k] or {}).get('summary', {}).get('score') for k in kids})
    # ---- JRN-214 double submit and submit + save race
    c = await student(); a = plan(qs, 'mixed'); aid, _ = await sit(c, sid, qs, a)
    r1 = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    r2 = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    r3, r4 = await asyncio.gather(c.post(f'/api/attempts/{aid}/submit', json={'manual': True}), c.post(f'/api/attempts/{aid}/submit', json={'manual': True}))
    d = await result(c, aid)
    rec = [(x.json() or {}).get('receipt') if x.status_code in (200, 202) else x.status_code for x in (r1, r2, r3, r4)]
    OUT['double'] = ([x.status_code for x in (r1, r2, r3, r4)], rec)
    check('JRN-214 double + concurrent double submit: every reply ok, one receipt', all(x.status_code in (200, 202) for x in (r1, r2, r3, r4)) and len(set(map(str, rec))) == 1, OUT['double'])
    check('JRN-214 double submit: exactly one ledger, score as the oracle', await DB.tejas_ledgers.count_documents({'id': aid}) == 1 and (d.get('summary') or {}).get('score') == oracle(qs, a)[0],
          (await DB.tejas_ledgers.count_documents({'id': aid}), (d.get('summary') or {}).get('score')))
    race = []
    for n in range(6):
        c = await student(); a = plan(qs, 'mixed'); aid, _ = await sit(c, sid, qs, a)
        q = qs[2 + 3 * n]   # a blank one (number % 3 == 0)
        mk_sub = lambda: c.post(f'/api/attempts/{aid}/submit', json={'manual': True})   # noqa: E731
        mk_sav = lambda: c.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': q['answer'], 'revision': 1, 'request_id': str(uuid.uuid4())})   # noqa: E731
        if n % 2:   # the save leaves first
            sav, sub = await asyncio.gather(mk_sav(), mk_sub())
        else:
            sub, sav = await asyncio.gather(mk_sub(), mk_sav())
        d = await result(c, aid); lg = await DB.tejas_ledgers.find_one({'id': aid}, {'_id': 0})
        row = next(x for x in lg['rows'] if x['id'] == q['id']) if lg else {}
        saved_in = row.get('response') == q['answer']
        a2 = {**a, q['id']: q['answer']} if saved_in else a
        race.append({'submit': sub.status_code, 'save': sav.status_code, 'in_ledger': saved_in, 'score': (d.get('summary') or {}).get('score'), 'oracle': oracle(qs, a2)[0],
                     'ledgers': await DB.tejas_ledgers.count_documents({'id': aid})})
    OUT['race'] = race
    check('JRN-214 submit + save race (6 runs): a save is either in the one ledger (200 before seal) or refused; the score matches that ledger',
          all(x['submit'] in (200, 202) and x['ledgers'] == 1 and x['score'] == x['oracle'] and (x['save'] == 200 or not x['in_ledger']) and (x['save'] != 200 or x['in_ledger']) for x in race), race)
    # ---- JRN-208..211 owner correction: key change, bonus_all, two keys, all four -> publish -> re-grade
    base = await DB.tejas_ledgers.find({'id': {'$in': [v[1] for v in kids.values()]}}, {'_id': 0}).to_list(None)
    edits = {qs[0]['id']: {'answer': wrong_of(qs[0])}, qs[1]['id']: {'disposition': 'bonus_all'},
             qs[2]['id']: {'disposition': 'multiple_accepted', 'accepted_answers': [qs[2]['answer'], wrong_of(qs[2])]},
             qs[3]['id']: {'disposition': 'multiple_accepted', 'accepted_answers': list('ABCD')}}
    codes = []
    for qid, e in edits.items():
        r = await own.put(f'/api/studio/sets/{sid}/questions/{qid}', json={**e, 'review_note': 'TEST NTA final key correction'})
        codes.append(r.status_code)
        r2 = await own.post(f'/api/studio/sets/{sid}/questions/{qid}/approve')
        codes.append(r2.status_code)
        if r2.status_code != 200:
            OUT.setdefault('approve_errors', []).append(r2.text[:200])
    from tejas import safety
    held = [(await own.post(f'/api/studio/sets/{sid}/publish', json={'confirm': True})).status_code,
            (await own.post(f'/api/studio/sets/{sid}/regrade', json={'note': 'TEST NTA final answer key applied'})).status_code]
    OUT['held'] = held
    check('Packet-1 safety hold stays: studio publish and re-grade answer 503 (owner decision, not lifted here)', held == [503, 503], held)
    safety.HELD_CAPABILITIES = frozenset()   # TEST-ONLY, this process: prove the engine behind the hold
    r = await own.post(f'/api/studio/sets/{sid}/publish', json={'confirm': True})
    codes.append(r.status_code); OUT['publish'] = r.text[:200]
    r = await own.post(f'/api/studio/sets/{sid}/regrade', json={'note': 'TEST NTA final answer key applied'})
    codes.append(r.status_code); OUT['regrade'] = r.text[:200]
    check('JRN-208..211 owner edits (key, bonus_all, two keys, all four), approvals, publish and re-grade are accepted', all(x == 200 for x in codes), (codes, OUT.get('approve_errors'), OUT['publish'], OUT['regrade']))
    j = await job_done('regrade', sid)
    OUT['regrade_job'] = {k: (j or {}).get(k) for k in ('status', 'result', 'error')}
    new = copy.deepcopy(qs)
    for q in new:
        q.update(edits.get(q['id'], {}))
    after = await DB.tejas_ledgers.find({'id': {'$in': [v[1] for v in kids.values()]}}, {'_id': 0}).to_list(None)
    check('L the original ledgers are unchanged after the correction', sorted(json.dumps(x, sort_keys=True, default=str) for x in base) == sorted(json.dumps(x, sort_keys=True, default=str) for x in after), OUT['regrade_job'])
    for kind, (c, aid, a) in kids.items():
        v = await DB.tejas_score_versions.find_one({'attempt_id': aid}, {'_id': 0})
        tot, mx, per = oracle(new, a)
        got = (v or {}).get('ledger', {}).get('summary', {})
        d = await result(c, aid, v['id']) if v else {}
        s = d.get('summary') or {}
        orig = await result(c, aid, 'original')   # Phase 46 T1: no version = the latest key; the original is asked by name
        OUT['v_' + kind] = (got.get('score'), s.get('score'), tot, (orig.get('summary') or {}).get('score'))
        check(f'L/M {kind}: a new version beside the old (key v{(v or {}).get("key_version")}); the re-grade follows the new key = {tot}, maximum 720',
              v and got.get('score') == tot and got.get('maximum') == 720 and s.get('score') == tot and per_subject(s) == per, OUT['v_' + kind])
        check(f'L {kind}: the original result still reads the old score', (orig.get('summary') or {}).get('score') == OUT[kind][0], OUT['v_' + kind])
    b = kids['blank']; v = await DB.tejas_score_versions.find_one({'attempt_id': b[1]}, {'_id': 0})
    rows = {r['id']: r['marks'] for r in v['ledger']['rows']} if v else {}
    check('JRN-208/209 blank student: +4 on bonus_all, 0 on the all-four question (attempted only)', (rows.get(qs[1]['id']), rows.get(qs[3]['id'])) == (4, 0), (rows.get(qs[1]['id']), rows.get(qs[3]['id'])))
    w = kids['wrong']; v = await DB.tejas_score_versions.find_one({'attempt_id': w[1]}, {'_id': 0})
    rows = {r['id']: r['marks'] for r in v['ledger']['rows']} if v else {}
    check('JRN-209/211 all-wrong student: the corrected key now matches (+4), the second accepted key (+4), all four (+4)', [rows.get(qs[i]['id']) for i in (0, 1, 2, 3)] == [4, 4, 4, 4], [rows.get(qs[i]['id']) for i in (0, 1, 2, 3)])
    # ---- JRN-210 unknown policy fails closed
    uq = studio(paper()); uq[4]['disposition'] = 'nta_magic'
    usid = await mkset('U25', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST NEET Unknown 25',
                       questions=uq, rules=dict(RULES), live_enabled=True, **RIGHTS)
    await structure.visibility(force=True)
    c = await student(); a = plan(uq, 'right'); aid, _ = await sit(c, usid, uq, a)
    r = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    await asyncio.sleep(1.5)
    res = (await c.get(f'/api/attempts/{aid}/results')).json() or {}
    j = await DB.tejas_jobs.find_one({'kind': 'grade', 'payload.attempt_id': aid}, {'_id': 0})
    att = await DB.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'summary': 1, 'ledger': 1, 'grading_status': 1})
    OUT['unknown'] = {'submit': r.status_code, 'result': {k: res.get(k) for k in ('status', 'grading_status', 'summary')}, 'job': {k: (j or {}).get(k) for k in ('status', 'error', 'last_error')},
                      'attempt': att}
    check('JRN-210 unknown policy: no score, no ledger, nothing partly written', not res.get('summary') and not await DB.tejas_ledgers.count_documents({'id': aid}) and not (att or {}).get('summary'), OUT['unknown'])
    jt = json.dumps({k: (j or {}).get(k) for k in ('error', 'last_error', 'message', 'result')}, default=str)
    check('JRN-210 the grade job stops at once (failed, no retry) with a clear reason naming Q5 and the policy', (j or {}).get('status') == 'failed' and 'Q5' in jt and 'nta_magic' in jt and (j or {}).get('attempts') == 1, OUT['unknown'])
    check('JRN-210 the attempt says grading failed (no score shown)', (att or {}).get('grading_status') == 'failed', att)
    check('JRN-210 the student is told the answer key is being fixed (grading_reason answer_key)', res.get('grading_reason') == 'answer_key', {k: res.get(k) for k in ('status', 'grading_status', 'grading_reason')})
    from tejas.corrections import run_regrade
    try:
        await run_regrade({'payload': {'set_snapshot': await DB.tejas_sets.find_one({'id': usid}, {'_id': 0}), 'note': 'TEST'}, 'id': 'x', 'lease': 'x'}); rerr = None
    except Exception as e:   # noqa: BLE001
        rerr = (type(e).__name__, str(e)[:160])
    vers = await DB.tejas_score_versions.count_documents({'set_id': usid})
    check('JRN-210 a re-grade with an unknown policy writes no version (refused before the loop)', rerr and rerr[0] == 'PolicyError' and vers == 0, (rerr, vers))
    r = await own.put(f'/api/studio/sets/{usid}/questions/{uq[5]["id"]}', json={'disposition': 'nta_magic', 'review_note': 'TEST'})
    check('JRN-210 the owner API refuses an unknown policy (422)', r.status_code == 422, (r.status_code, r.text[:200]))
    # ---- JRN-212 class stats, analysis, PDF, series rank with a bonus question
    bq = studio(paper()); bq[1]['disposition'] = 'bonus_all'
    bsid = await mkset('B25', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST NEET Bonus 25',
                       questions=bq, rules=dict(RULES), live_enabled=True, **RIGHTS)
    await structure.visibility(force=True)
    crew = []
    for kind in ('right', 'wrong', 'blank', 'mixed', 'mixed'):
        c = await student(); a = plan(bq, kind); aid, _ = await sit(c, bsid, bq, a)
        await c.post(f'/api/attempts/{aid}/submit', json={'manual': True}); d = await result(c, aid)
        crew.append((c, aid, a, (d.get('summary') or {}).get('score')))
    want = [oracle(bq, a)[0] for _, _, a, _ in crew]
    ledg = [(await DB.tejas_ledgers.find_one({'id': aid}, {'_id': 0}))['summary']['score'] for _, aid, _, _ in crew]
    check('JRN-212 bonus paper: every result = its ledger = the oracle (blank gets +4)', [x[3] for x in crew] == ledg == want, ([x[3] for x in crew], ledg, want))
    hero = crew[3]
    r, d = await analysis(hero[0], hero[1])
    text = json.dumps(d or {})
    OUT['analysis_keys'] = sorted((d or {}).keys())[:30]
    sc = (d or {}).get('score') or (d or {}).get('summary', {}).get('score') or ((d or {}).get('overview') or {}).get('score')
    cls = (d or {}).get('class') or {}
    OUT['class'] = {k: cls.get(k) for k in list(cls)[:12]}
    check('JRN-212 analysis answers; its score = the ledger', r.status_code == 200 and (sc == ledg[3] or f'"score": {ledg[3]}' in text), (r.status_code, sc, ledg[3], OUT['analysis_keys']))
    for _ in range(30):
        r = await hero[0].get(f'/api/attempts/{hero[1]}/cohort')
        co = J(r) if r.status_code == 200 else {}
        if co.get('state') not in ('preparing',) and (co.get('sections') or co.get('summary') or co.get('stats')):
            break
        await asyncio.sleep(0.5)
    OUT['cohort'] = json.dumps(co, default=str)[:700]
    scores = sorted(ledg)
    mean = sum(scores) / len(scores)
    cj = json.dumps(co)
    check('JRN-212 class stats agree with the ledgers (top / average present as the ledgers give)', r.status_code == 200 and (str(max(scores)) in cj) and (str(round(mean, 1)) in cj or str(int(mean)) in cj or str(round(mean)) in cj), (OUT['cohort'], scores, mean))
    r = await hero[0].get(f'/api/attempts/{hero[1]}/analysis/report.pdf')
    words = []
    if r.status_code == 200:
        import fitz
        doc = fitz.open(stream=r.content, filetype='pdf')
        words = [w[4] for p in doc for w in p.get_text('words')]
        ptxt = ' '.join(words)
        open('/root/p2/p25_report.pdf', 'wb').write(r.content)
    OUT['pdf'] = (r.status_code, len(words))
    check('JRN-212 PDF report total = the ledger score out of 720', r.status_code == 200 and str(ledg[3]) in words and '720' in ' '.join(words), (OUT['pdf'], ledg[3]))
    end = time.time() - 60
    for _, aid, _, _ in crew:
        await DB.tejas_attempts.update_one({'id': aid}, {'$set': {'mode': 'series_live', 'competition_end': end}})
    ranks = []
    for c, aid, _, _ in crew:
        rr = J(await c.get(f'/api/attempts/{aid}/series-rank')) or {}
        ranks.append((rr.get('state'), rr.get('rank'), rr.get('total'), rr.get('score')))
    expect = [(1 + sum(1 for y in ledg if y > x)) for x in ledg]
    OUT['ranks'] = (ranks, expect)
    check('JRN-212 series rank with a bonus question = rank of the ledger scores (ties share)', [x[1] for x in ranks] == expect and [x[3] for x in ranks] == ledg and all(x[2] == len(ledg) for x in ranks), OUT['ranks'])
    # ---- JRN-213 `dropped` on NEET warns (saving still allowed)
    r = await own.put(f'/api/studio/sets/{bsid}/questions/{bq[7]["id"]}', json={'disposition': 'dropped', 'review_note': 'TEST owner choice'})
    body = r.json() if r.status_code == 200 else {}
    OUT['dropped'] = (r.status_code, body.get('warning'))
    check('JRN-213 NEET `dropped`: saved (200) with a warning that the maximum shrinks and NTA gives +4 (bonus_all)', r.status_code == 200 and 'maximum' in (body.get('warning') or '').lower() and '716' in (body.get('warning') or ''), OUT['dropped'])
    r = await own.put(f'/api/studio/sets/{bsid}/questions/{bq[8]["id"]}', json={'disposition': 'bonus_all', 'review_note': 'TEST owner choice'})
    check('JRN-213 NEET bonus_all: saved without a warning', r.status_code == 200 and not (r.json() or {}).get('warning'), r.text[:200])


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:5000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
