"""TEST-ONLY T1 independent Phase 25 NEET scoring proof (JRN-207..214) on a disposable DB (storage + AI mocked, no network).
Different angles from scoring_iso25.py: randomized engine-vs-oracle sweep, bonus/two-key/all-four AT SUBMIT through the API,
partial-PUT field preservation, 'under_review' gate, regrade job fail-closed via run_job, idempotent regrade, cross-user score_version,
5-way concurrent submit, dropped warning text.
Run: cd /app/backend && timeout 295 bash /root/p2/solo.sh python -u tests/t1_scoring_iso25.py
"""
import asyncio, copy, json, os, random, sys, time, uuid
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
    for q in qs:
        q.update(render_mode='typed', solution_number=q['number'], approved=True, accessible_text=q['text'], solution_accessible_text=q['solution'], review_note='')
    return qs


def wrong(q, k=1):
    return 'ABCD'[('ABCD'.index(q['answer']) + k) % 4]


def oracle(qs, ans):
    tot = mx = 0; per = {s: 0 for s in SUBJ}
    for q in qs:
        d = q.get('disposition', 'standard'); v = ans.get(q['id'])
        if d == 'dropped':
            m = 0
        elif d == 'bonus_all':
            m = 4; mx += 4
        else:
            keys = q['accepted_answers'] if d == 'multiple_accepted' else [q['answer']]
            m = 0 if not v else (4 if v in keys else -1); mx += 4
        tot += m; per[q['subject']] += m
    return tot, mx, per


def doc(qs, ans):
    t = time.time() - 900
    return {'rules': dict(RULES), 'questions': copy.deepcopy(qs), 'answers': {k: {'value': v} for k, v in ans.items()}, 'started_at': t, 'submitted_at': t + 800}


def engine():
    from tejas.scoring import score, PolicyError
    rnd = random.Random(2507); bad = []
    for i in range(150):
        qs = paper()
        for q in qs:
            r = rnd.random()
            if r < 0.04:
                q['disposition'] = 'bonus_all'
            elif r < 0.07:
                q['disposition'] = 'multiple_accepted'; q['accepted_answers'] = rnd.choice([[q['answer'], wrong(q)], list('ABCD')])
            elif r < 0.08:
                q['disposition'] = 'dropped'
        ans = {q['id']: rnd.choice(['A', 'B', 'C', 'D', q['answer']]) for q in qs if rnd.random() < 0.8}
        s = score(doc(qs, ans))['summary']; tot, mx, per = oracle(qs, ans)
        got_per = {x: s['subjects'][x]['score'] for x in SUBJ}
        if (s['score'], s['maximum']) != (tot, mx) or got_per != per or sum(got_per.values()) != s['score']:
            bad.append((i, s['score'], tot, s['maximum'], mx))
    check('T1 engine: 150 random NEET sheets with mixed policies = oracle (total, maximum, subjects sum)', not bad, bad[:5])
    qs = paper()
    for kind, a, want in (('right', {q['id']: q['answer'] for q in qs}, 720), ('wrong', {q['id']: wrong(q) for q in qs}, -180), ('blank', {}, 0)):
        s = score(doc(qs, a))['summary']
        check(f'T1 engine {kind} = {want}/720, 4x correct - wrong', (s['score'], s['maximum'], s['correct'] * 4 - s['incorrect']) == (want, 720, want), (s['score'], s['maximum']))
    # bonus_all: max stays 720 even if many bonus; blank gets +4
    b = paper(); [q.update(disposition='bonus_all') for q in b[:5]]
    s = score(doc(b, {}))['summary']
    check('T1 engine bonus_all x5 blank sheet: 20/720, all-right 720', (s['score'], s['maximum'], score(doc(b, {q['id']: q['answer'] for q in b}))['summary']['score']) == (20, 720, 720), s['score'])
    for bad_d in ('nta_magic', None, '', 'under_review', 'BONUS_ALL'):
        u = paper(); u[9]['disposition'] = bad_d
        try:
            score(doc(u, {})); e = None
        except PolicyError as x:
            e = str(x)
        except Exception as x:   # noqa: BLE001
            e = 'WRONG TYPE ' + type(x).__name__
        check(f'T1 engine fails closed on disposition {bad_d!r} with PolicyError naming Q10', bool(e) and 'Q10' in e and not e.startswith('WRONG'), e)
    m = paper(); m[0].update(disposition='multiple_accepted', accepted_answers=[])
    try:
        score(doc(m, {})); e = None
    except Exception as x:   # noqa: BLE001
        e = type(x).__name__
    OUT['empty_keys_exc'] = e
    check('T1 engine multiple_accepted with no keys refuses (no score)', e is not None, e)


async def sit(c, sid, qs, ans):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 't1-' + uuid.uuid4().hex[:12], 'device_checked': True})
    assert r.status_code == 200, r.text[:300]
    aid = r.json()['id']
    d = await DB.tejas_attempts.find_one({'id': aid})
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {k: d[k] - 4000 for k in ('started_at', 'deadline', 'ready_until') if d.get(k)}})
    bad = 0
    for qid, v in ans.items():
        r = await c.put(f'/api/attempts/{aid}/answers/{qid}', json={'value': v, 'revision': 1, 'request_id': str(uuid.uuid4())})
        bad += r.status_code != 200
    return aid, bad


async def result(c, aid, version=None):
    d = {}
    for _ in range(80):
        r = await c.get(f'/api/attempts/{aid}/results' + (f'?score_version={version}' if version else ''))
        d = r.json() if r.status_code == 200 else {'_code': r.status_code}
        if d.get('summary') or r.status_code == 404:
            return d
        await asyncio.sleep(0.25)
    return d


async def take(sid, qs, ans):
    c = await student(); aid, bad = await sit(c, sid, qs, ans)
    r = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    d = await result(c, aid)
    return c, aid, bad, r.status_code, (d.get('summary') or {})


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    from tejas.exam_site import SITE as _S; _S['released_holds'] = []   # Phase 35 K4: these checks prove the hold while it is ON (the switch puts it back)
    await H.tdbmod.indexes(); await structure.seed()
    engine()
    own, _ = await mkstaff('owner', 't1own25')
    # ---- Paper P: bonus_all, two keys, all four keys present AT SUBMIT
    P = studio(paper())
    P[0]['disposition'] = 'bonus_all'
    P[1].update(disposition='multiple_accepted', accepted_answers=[P[1]['answer'], wrong(P[1])])
    P[2].update(disposition='multiple_accepted', accepted_answers=list('ABCD'))
    sid = await mkset('T1P', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST T1 NEET Policies',
                      questions=copy.deepcopy(P), rules=dict(RULES), live_enabled=True, **RIGHTS)
    await structure.visibility(force=True)
    rest = {q['id']: q['answer'] for q in P[3:]}
    cases = {
        'blank': {},
        'right': {q['id']: q['answer'] for q in P},
        'alt_key': {**rest, P[0]['id']: wrong(P[0]), P[1]['id']: wrong(P[1]), P[2]['id']: 'C'},
        'outside': {P[1]['id']: wrong(P[1], 2), P[2]['id']: 'B'},
        'mixed': {q['id']: (q['answer'] if q['number'] % 3 == 1 else wrong(q)) for q in P if q['number'] % 3 != 0},
    }
    kids = {}
    for name, a in cases.items():
        c, aid, bad, code, s = await take(sid, P, a)
        tot, mx, per = oracle(P, a)
        lg = await DB.tejas_ledgers.find_one({'id': aid}, {'_id': 0})
        rows = {r['id']: r['marks'] for r in (lg or {}).get('rows', [])}
        kids[name] = (c, aid, a, s.get('score'))
        OUT['p_' + name] = (s.get('score'), s.get('maximum'), tot, [rows.get(P[i]['id']) for i in range(3)])
        check(f'T1 API at submit {name}: result = ledger = oracle {tot}/720, subjects sum', bad == 0 and code in (200, 202) and (s.get('score'), s.get('maximum')) == (tot, 720)
              and (lg or {}).get('summary', {}).get('score') == tot and {x: s['subjects'][x]['score'] for x in SUBJ} == per, OUT['p_' + name])
    rb = OUT['p_blank'][3]; ro = OUT['p_outside'][3]; ra = OUT['p_alt_key'][3]
    check('T1 JRN-208 blank gets +4 on bonus_all; 0 on two-key and all-four (attempted only)', rb == [4, 0, 0], rb)
    check('T1 JRN-209 second key +4, all-four any +4', ra == [4, 4, 4], ra)
    check('T1 JRN-209 option outside the two keys = -1; all-four never -1', ro[1:] == [-1, 4], ro)
    # ---- JRN-214 5-way concurrent submit
    c = await student(); a = cases['mixed']; aid, _ = await sit(c, sid, P, a)
    rs = await asyncio.gather(*[c.post(f'/api/attempts/{aid}/submit', json={'manual': True}) for _ in range(5)])
    r6 = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    d = await result(c, aid)
    recs = {str((x.json() or {}).get('receipt')) for x in (*rs, r6) if x.status_code in (200, 202)}
    njobs = await DB.tejas_jobs.count_documents({'kind': 'grade', 'payload.attempt_id': aid})
    OUT['conc'] = ([x.status_code for x in (*rs, r6)], len(recs), njobs)
    check('T1 JRN-214 5 concurrent + 1 late submit: all ok, one receipt, one ledger, one grade job, score = oracle',
          all(x.status_code in (200, 202) for x in (*rs, r6)) and len(recs) == 1 and 'None' not in recs and njobs == 1
          and await DB.tejas_ledgers.count_documents({'id': aid}) == 1 and (d.get('summary') or {}).get('score') == oracle(P, a)[0], OUT['conc'])
    # save after seal is refused and doesn't change the ledger
    r = await c.put(f'/api/attempts/{aid}/answers/{P[5]["id"]}', json={'value': P[5]['answer'], 'revision': 1, 'request_id': str(uuid.uuid4())})
    lg = await DB.tejas_ledgers.find_one({'id': aid}, {'_id': 0})
    check('T1 JRN-214 save after submit refused; ledger unchanged', r.status_code != 200 and lg['summary']['score'] == oracle(P, a)[0], (r.status_code, lg['summary']['score']))
    # ---- JRN-212 class stats / analysis / series rank with a bonus question at submit
    crew = [kids[k] for k in kids]
    ledg = [(await DB.tejas_ledgers.find_one({'id': x[1]}))['summary']['score'] for x in crew]
    hero = kids['mixed']
    r, an = await analysis(hero[0], hero[1])
    ov = json.dumps((an or {}).get('overview') or {})
    check('T1 JRN-212 analysis overview carries the ledger score', r.status_code == 200 and str(hero[3]) in ov, (r.status_code, ov[:300], hero[3]))
    co = {}
    for _ in range(30):
        rr = await hero[0].get(f'/api/attempts/{hero[1]}/cohort'); co = J(rr) if rr.status_code == 200 else {}
        if co.get('state') not in ('preparing', None):
            break
        await asyncio.sleep(0.5)
    sids = [x['id'] async for x in DB.tejas_attempts.find({'set_id': sid, 'status': 'completed'}, {'id': 1})]
    firsts = [(await DB.tejas_ledgers.find_one({'id': x}))['summary']['score'] for x in sids]  # one attempt per student (incl. the concurrent-submit one)
    want_rank = 1 + sum(1 for y in firsts if y > hero[3])
    OUT['cohort'] = {k: co.get(k) for k in ('state', 'sample_size', 'rank', 'percentile', 'compared_score')}
    check('T1 JRN-212 cohort rank/sample from ledgers', co.get('rank') == want_rank and co.get('sample_size') == len(firsts) and co.get('compared_score') == hero[3], (OUT['cohort'], firsts))
    r = await hero[0].get(f'/api/attempts/{hero[1]}/analysis/report.pdf')
    words = []
    if r.status_code == 200:
        import fitz
        words = [w[4] for p in fitz.open(stream=r.content, filetype='pdf') for w in p.get_text('words')]
    check('T1 JRN-212 PDF shows ledger score and 720', r.status_code == 200 and str(hero[3]) in words and '720' in ' '.join(words), (r.status_code, len(words)))
    end = time.time() - 60
    for x in crew:
        await DB.tejas_attempts.update_one({'id': x[1]}, {'$set': {'mode': 'series_live', 'competition_end': end}})
    ranks = [(J(await x[0].get(f'/api/attempts/{x[1]}/series-rank')) or {}) for x in crew]
    exp = [1 + sum(1 for y in ledg if y > v) for v in ledg]
    OUT['rank'] = ([(k.get('rank'), k.get('score')) for k in ranks], exp, ledg)
    check('T1 JRN-212 series rank = ledger ranks (ties share), scores equal', [k.get('rank') for k in ranks] == exp and [k.get('score') for k in ranks] == ledg, OUT['rank'])
    # ---- JRN-210 unknown policy at submit + regrade job fail closed + 422 + under_review gate
    U = studio(paper()); U[6]['disposition'] = 'nta_magic'
    usid = await mkset('T1U', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST T1 Unknown',
                       questions=copy.deepcopy(U), rules=dict(RULES), live_enabled=True, **RIGHTS)
    await structure.visibility(force=True)
    c = await student(); aid, _ = await sit(c, usid, U, {U[0]['id']: U[0]['answer']})
    r = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    j = None
    for _ in range(40):
        j = await DB.tejas_jobs.find_one({'kind': 'grade', 'payload.attempt_id': aid}, {'_id': 0})
        if j and j.get('status') == 'failed':
            break
        await asyncio.sleep(0.25)
    res = await c.get(f'/api/attempts/{aid}/results'); rj = res.json() or {}
    att = await DB.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'grading_status': 1, 'summary': 1, 'status': 1})
    OUT['unknown'] = {'submit': r.status_code, 'job': {k: (j or {}).get(k) for k in ('status', 'attempts', 'error')}, 'att': att, 'res': (res.status_code, {k: rj.get(k) for k in ('status', 'grading_status', 'summary')})}
    check('T1 JRN-210 grade job failed after 1 try, error names Q7 + nta_magic', (j or {}).get('status') == 'failed' and (j or {}).get('attempts') == 1 and 'Q7' in (j or {}).get('error', '') and 'nta_magic' in (j or {}).get('error', ''), OUT['unknown'])
    check('T1 JRN-210 attempt grading_status failed, no ledger, no summary, result has no score', (att or {}).get('grading_status') == 'failed' and not (att or {}).get('summary')
          and not await DB.tejas_ledgers.count_documents({'id': aid}) and not rj.get('summary'), OUT['unknown'])
    await asyncio.sleep(1.0)
    check('T1 JRN-210 results endpoint reports grading_status failed (UI stops polling, shows retry)', res.status_code == 202 and rj.get('grading_status') == 'failed' and not rj.get('summary'), OUT['unknown']['res'])
    j2 = await DB.tejas_jobs.find_one({'kind': 'grade', 'payload.attempt_id': aid}, {'_id': 0})
    check('T1 JRN-210 failed grade job is not retried later', (j2 or {}).get('status') == 'failed' and (j2 or {}).get('attempts') == 1, (j2 or {}).get('attempts'))
    r = await own.put(f'/api/studio/sets/{usid}/questions/{U[8]["id"]}', json={'disposition': 'nta_magic', 'review_note': 'TEST'})
    check('T1 JRN-210 owner PUT unknown disposition -> 422', r.status_code == 422, (r.status_code, r.text[:160]))
    r = await own.put(f'/api/studio/sets/{usid}/questions/{U[8]["id"]}', json={'disposition': 'under_review', 'review_note': 'TEST hold'})
    r2 = await own.post(f'/api/studio/sets/{usid}/questions/{U[8]["id"]}/approve')
    OUT['under_review'] = (r.status_code, r2.status_code, r2.text[:160])
    check("T1 'under_review' (contract allows, engine doesn't) can be saved but never approved", r.status_code == 200 and r2.status_code == 400, OUT['under_review'])
    # ---- partial PUT keeps the other fields (no default reset)
    r = await own.put(f'/api/studio/sets/{sid}/questions/{P[1]["id"]}', json={'review_note': 'TEST partial note only'})
    q1 = next(q for q in (await DB.tejas_sets.find_one({'id': sid}))['questions'] if q['id'] == P[1]['id'])
    OUT['partial'] = (r.status_code, q1.get('disposition'), q1.get('accepted_answers'), q1.get('number'), q1.get('render_mode'))
    check('T1 partial owner PUT keeps disposition/accepted_answers/number', r.status_code == 200 and OUT['partial'][1:] == ('multiple_accepted', P[1]['accepted_answers'], 2, 'typed'), OUT['partial'])
    r = await own.post(f'/api/studio/sets/{sid}/questions/{P[1]["id"]}/approve')
    check('T1 re-approve after partial edit', r.status_code == 200, r.text[:160])
    # ---- JRN-213 dropped warning / bonus_all no warning
    r = await own.put(f'/api/studio/sets/{sid}/questions/{P[10]["id"]}', json={'disposition': 'dropped', 'review_note': 'TEST owner dropped'})
    w = (J(r) or {}).get('warning') or ''
    OUT['dropped'] = (r.status_code, w)
    check('T1 JRN-213 NEET dropped -> 200 + warning 720 → 716 and bonus_all', r.status_code == 200 and '720 → 716' in w and 'bonus_all' in w, OUT['dropped'])
    r = await own.put(f'/api/studio/sets/{sid}/questions/{P[10]["id"]}', json={'disposition': 'bonus_all', 'review_note': 'TEST owner bonus'})
    check('T1 JRN-213 bonus_all -> 200, no warning', r.status_code == 200 and not (J(r) or {}).get('warning'), r.text[:160])
    # ---- JRN-211 hold 503, then key correction behind the hold (TEST process only)
    from tejas import safety
    hp = await own.post(f'/api/studio/sets/{sid}/publish', json={'confirm': True})
    hr = await own.post(f'/api/studio/sets/{sid}/regrade', json={'note': 'TEST NTA final answer key applied'})
    OUT['held'] = (hp.status_code, hr.status_code, hp.headers.get('x-tejas-safety-hold'), hr.headers.get('retry-after'))
    check('T1 Packet-1 hold: publish + regrade 503 with hold headers', OUT['held'] == (503, 503, 'packet-1', '3600'), OUT['held'])
    from tejas.corrections import run_regrade
    try:
        await run_regrade({'payload': {'set_snapshot': await DB.tejas_sets.find_one({'id': sid}, {'_id': 0}), 'note': 'TEST'}, 'id': 'x', 'lease': 'x'}); e = None
    except Exception as x:   # noqa: BLE001
        e = getattr(x, 'status_code', type(x).__name__)
    check('T1 run_regrade itself refuses while held (503) — defence in depth', e == 503, e)
    edits = {P[3]['id']: {'answer': wrong(P[3])}, P[4]['id']: {'disposition': 'bonus_all'}, P[5]['id']: {'disposition': 'multiple_accepted', 'accepted_answers': list('ABCD')}}
    codes = []
    for qid, e in edits.items():
        codes.append((await own.put(f'/api/studio/sets/{sid}/questions/{qid}', json={**e, 'review_note': 'TEST NTA final key'})).status_code)
        codes.append((await own.post(f'/api/studio/sets/{sid}/questions/{qid}/approve')).status_code)
    codes.append((await own.post(f'/api/studio/sets/{sid}/questions/{P[10]["id"]}/approve')).status_code)
    base = sorted(json.dumps(x, sort_keys=True, default=str) for x in await DB.tejas_ledgers.find({'id': {'$in': [k[1] for k in kids.values()]}}, {'_id': 0}).to_list(None))
    safety.HELD_CAPABILITIES = frozenset()   # TEST-ONLY, this process
    try:
        r = await own.post(f'/api/studio/sets/{sid}/publish', json={'confirm': True}); codes.append(r.status_code); OUT['pub'] = r.text[:160]
        r = await own.post(f'/api/studio/sets/{sid}/regrade', json={'note': 'TEST NTA final answer key applied'}); codes.append(r.status_code); OUT['rg'] = r.text[:160]
        jj = None
        for _ in range(120):
            jj = await DB.tejas_jobs.find_one({'kind': 'regrade', 'set_id': sid}, {'_id': 0}, sort=[('created_at', -1)])
            if jj and jj.get('status') in ('done', 'failed'):
                break
            await asyncio.sleep(0.25)
        OUT['rgjob'] = {k: (jj or {}).get(k) for k in ('status', 'result', 'message', 'error')}
        check('T1 JRN-211 edits/approvals/publish/regrade 200, job done', all(x == 200 for x in codes) and (jj or {}).get('status') == 'done', (codes, OUT.get('pub'), OUT.get('rg'), OUT['rgjob']))
        n1 = await DB.tejas_score_versions.count_documents({'set_id': sid})
        new = copy.deepcopy(P)
        for q in new:
            q.update(edits.get(q['id'], {}))
            if q['id'] == P[10]['id']:
                q['disposition'] = 'bonus_all'
        after = sorted(json.dumps(x, sort_keys=True, default=str) for x in await DB.tejas_ledgers.find({'id': {'$in': [k[1] for k in kids.values()]}}, {'_id': 0}).to_list(None))
        check('T1 JRN-211 original ledgers byte-identical after correction', base == after, len(after))
        allc = await DB.tejas_attempts.count_documents({'set_id': sid, 'status': 'completed'})
        check('T1 JRN-211 exactly one new version per completed attempt', n1 == allc and n1 > 0, (n1, allc))
        bad = []
        for name, (c, aid, a, old) in kids.items():
            v = await DB.tejas_score_versions.find_one({'attempt_id': aid}, {'_id': 0})
            tot = oracle(new, a)[0]
            dv = await result(c, aid, v['id']) if v else {}
            do = await result(c, aid, 'original')   # Phase 46 T1: no version = the latest key; the original is asked by name
            got = ((v or {}).get('ledger') or {}).get('summary', {}).get('score'), (dv.get('summary') or {}).get('score'), (do.get('summary') or {}).get('score')
            OUT['v_' + name] = (got, tot, old)
            if got != (tot, tot, old) or ((v or {}).get('ledger') or {}).get('summary', {}).get('maximum') != 720:
                bad.append((name, got, tot, old))
        check('T1 JRN-211 ?score_version shows new score (=oracle on new key), plain results old', not bad, bad)
        v = await DB.tejas_score_versions.find_one({'attempt_id': kids['blank'][1]}, {'_id': 0})
        other = kids['right'][0]
        r = await other.get(f'/api/attempts/{kids["blank"][1]}/results?score_version={v["id"]}')
        r2 = await kids['blank'][0].get(f'/api/attempts/{kids["blank"][1]}/results?score_version=nope-{uuid.uuid4().hex[:6]}')
        OUT['xuser'] = (r.status_code, r2.status_code)
        check("T1 another student cannot read someone's score version; unknown version 404", r.status_code in (403, 404) and r2.status_code == 404, OUT['xuser'])
        # second regrade of the same published version: no duplicates
        r = await own.post(f'/api/studio/sets/{sid}/regrade', json={'note': 'TEST NTA final answer key applied again'})
        await asyncio.sleep(2.0)
        n2 = await DB.tejas_score_versions.count_documents({'set_id': sid})
        OUT['rg2'] = (r.status_code, n1, n2)
        check('T1 JRN-211 repeat regrade does not duplicate versions', n2 == n1, OUT['rg2'])
        # regrade job with an unknown policy in its snapshot: fails after one try, writes nothing
        from tejas.jobs import enqueue, run_job
        snap = await DB.tejas_sets.find_one({'id': sid}, {'_id': 0}); snap = copy.deepcopy(snap); snap['version'] += 5
        snap['questions'][12]['disposition'] = 'nta_magic'
        jb = await enqueue('regrade', 'TEST', sid, {'set_snapshot': snap, 'note': 'TEST unknown regrade', 'key': f'{sid}-t1-unknown'})
        await run_job(jb['id'])
        jb = await DB.tejas_jobs.find_one({'id': jb['id']}, {'_id': 0})
        n3 = await DB.tejas_score_versions.count_documents({'set_id': sid})
        OUT['rgu'] = ({k: jb.get(k) for k in ('status', 'attempts', 'error')}, n3)
        check('T1 JRN-210 regrade job with unknown policy: failed after 1 try, names Q13, no version written', jb.get('status') == 'failed' and jb.get('attempts') == 1 and 'Q13' in (jb.get('error') or '') and n3 == n1, OUT['rgu'])
    finally:
        safety.HELD_CAPABILITIES = frozenset(safety.Capability)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:6000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
