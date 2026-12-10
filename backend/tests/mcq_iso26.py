"""TEST-ONLY Phase 26 (REQ-237..244, JRN-215..220): NEET UG is single-correct MCQ only, on a disposable DB (storage + AI mocked, no network).
Write a mock (type, paste with an answer key A / D / E / 5, Excel rows), a NEET book upload with one numerical row and one out-of-range key,
the held-row fixer, High chance fix, Choice / Misfire kinds, the result report text, and the Score 650 engine (a NEET 180 / 45 MCQ mock
accepted and shown to a student; a JEE-shaped 75 / 25 mock with numericals rejected with a reason).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/mcq_iso26.py   (drops only its own disposable database)
"""
import asyncio, json, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, build_pdf, upload, complete, q3  # noqa: E402
from analysis_fixture195 import student  # noqa: E402
from neet180_iso23 import SUBJ, J  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
OUT = {}


def items_for(series, mock, subjects, per, numq=0, sha='sha-test'):
    rows = []
    for k, s in enumerate(subjects):
        for i in range(per):
            pos = k * per + i + 1
            num = i >= per - numq
            rows.append({'_id': f'{series}:{mock}:{pos}', 'qid': f'BL-{mock:02d}-{pos:02d}' if pos < 100 else f'BL-{mock:02d}-{pos}', 'series': series, 'mock': mock,
                         'pos': pos, 'subject': s, 'format': 'integer' if num else 'mcq', 'key': str(pos % 9) if num else 'ABCD'[pos % 4],
                         'credited': i % 7 == 0, 'alloc': f'{s} ch{i % 3}', 'bin': ['[60, 65)', '[65, 70)', '[70, 75)'][i % 3], 'band': 'B', 'route': f'r{pos}',
                         'stem': f'TEST {s} q{i + 1}', 'options': [] if num else ['a', 'b', 'c', 'd'], 'status': 'matched', 'rev': 0, 'seconds': 60,
                         'crop': {'pdf_sha': sha, 'q_refs': [], 's_refs': [], 'c_refs': []}, 'solution_text': 'TEST sol', 'level': 'L2'})
    return rows


async def score650(own):
    from tejas.t200_store import col
    from tejas.t200_check import recipe_from
    from tejas import t200_engine as E
    neet = items_for('bloodline', 1, SUBJ, 45)
    jee = items_for('bloodline', 2, ['Physics', 'Chemistry', 'Mathematics'], 25, numq=5)
    await col('banks').replace_one({'_id': 'bloodline'}, {'_id': 'bloodline', 'pdf_sha': 'sha-test', 'live': True, 'weightage_on': False}, upsert=True)
    await col('items').insert_many(neet + jee)
    for m, rows in ((1, neet), (2, jee)):
        await col('mocks').insert_one({'_id': f'bloodline:{m}', 'series': 'bloodline', 'mock': m, 'ids': [x['qid'] for x in rows], 'recipe': recipe_from(rows), 'status': 'draft', 'issues': []})
    check('K engine rules from the profile: 180 questions, 45 a subject, no numericals, no figure-count rule', (E.PAPER, E.PER, E.NUM, E.FIG_RULE) == (180, 45, 0, False), (E.PAPER, E.PER, E.NUM, E.FIG_RULE))
    bad = E.check_paper(recipe_from(neet), neet)
    check('K check_paper: the NEET 180 MCQ paper complies ([])', bad == [], bad)
    jbad = E.check_paper(recipe_from(jee), jee)
    check('K check_paper: a JEE-shaped paper is rejected for NEET with reasons', jbad and any('180' in x for x in jbad), jbad[:4])
    codes = {}
    for m in (1, 2):
        codes[m] = [(await own.post(f'/api/admin/score200/bloodline/mocks/{m}/crop-check', json={'ok': True, 'note': 'TEST crop pass'})).status_code]
        r = await own.post(f'/api/admin/score200/bloodline/mocks/{m}/live', json={'on': True})
        codes[m].append(r.status_code); OUT[f's650_live_{m}'] = r.text[:300]
    check('JRN-219 owner: the NEET Score 650 mock goes Live (200)', codes[1][-1] == 200, (codes[1], OUT['s650_live_1']))
    check('JRN-219 owner: the JEE-shaped mock is refused with a reason (75 of 180 / order)', codes[2][-1] in (409, 422) and ('180' in OUT['s650_live_2'] or 'order' in OUT['s650_live_2']), (codes[2], OUT['s650_live_2']))
    c = await student()
    h = J(await c.get('/api/score200/home'))
    bl = next((x for x in h.get('series', []) if x['series'] == 'bloodline'), {})
    OUT['s650_home'] = (h.get('name'), h.get('maximum'), bl)
    check('JRN-219 student home: Score 650 / 720, Bloodline live with 1 mock', (h.get('name'), h.get('maximum'), bl.get('live'), bl.get('mocks')) == ('Score 650', 720, True, 1), OUT['s650_home'])
    p = J(await c.get('/api/score200/bloodline'))
    m1 = next((m for g in p.get('phases', []) for m in g['mocks'] if m['mock'] == 1), {})
    check('JRN-219 student series page: Mock 1 open with its paper, 180 questions rule', m1.get('open') and m1.get('paper_id') and p['rules']['questions'] == 180, (m1, p.get('rules')))
    pid = m1.get('paper_id')
    await c.post(f'/api/sets/{pid}/preflight', json={})
    r = await c.post(f'/api/sets/{pid}/start', json={'start_key': 'k26-' + uuid.uuid4().hex[:10], 'device_checked': True})
    qs = (r.json() or {}).get('questions', []) if r.status_code == 200 else []
    OUT['s650_start'] = (r.status_code, len(qs), sorted({q.get('type') for q in qs}), r.text[:200] if r.status_code != 200 else '')
    check('JRN-219 a TEST student starts the Score 650 mock: 180 MCQ in P C B Z order', r.status_code == 200 and len(qs) == 180 and {q.get('type') for q in qs} == {'mcq'}
          and [q['subject'] for q in qs] == [s for s in SUBJ for _ in range(45)], OUT['s650_start'])
    doc = await DB.tejas_choice_papers.find_one({'id': pid}, {'_id': 0, 'exam': 1, 'exam_slug': 1}) if pid else None
    check('JRN-219 the Score 650 paper is a NEET UG paper (not JEE Main)', doc and (doc.get('exam'), doc.get('exam_slug')) == ('NEET UG', 'neet-ug'), doc)
    await col('banks').update_one({'_id': 'wingfire'}, {'$set': {'live': False}}, upsert=True)
    w = J(await c.get('/api/score200/wingfire'))
    check('JRN-219 a series with no content answers calmly (200, not open, no mocks)', w.get('live') is False and not w.get('live_mocks'), {k: w.get(k) for k in ('live', 'live_mocks')})


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    from tejas import exam_profile as EP
    check('B profile: NEET UG is MCQ only (numerical False); JEE default keeps numericals', EP.mcq_only() and EP.mcq_only('NEET UG') and not EP.mcq_only('JEE Main') and EP.JEE['numerical'], EP.profile()['numerical'])
    own, _ = await mkstaff('owner', 'own26')
    # ---- JRN-218 write a mock: MCQ only
    r = await own.post('/api/admin/master/types/neet-ug:mocks/written', json={'title': 'TEST NEET Written 26'})
    wid = (J(r) or {}).get('id')
    check('JRN-218 a NEET written mock is created', r.status_code == 200 and wid, r.text[:200])
    base = {'id': '', 'subject': 'Physics', 'chapter': '', 'text': 'TEST value of 3 + 9', 'image': '', 'solution': 'TEST', 'solution_image': ''}
    r = await own.put(f'/api/admin/master/written/{wid}/questions', json={**base, 'type': 'integer', 'options': [], 'answer': '12'})
    OUT['written_integer'] = (r.status_code, r.text[:200])
    check('JRN-218 write a mock: a numerical question is refused for NEET (422, MCQ only)', r.status_code == 422 and 'MCQ only' in r.text, OUT['written_integer'])
    r = await own.put(f'/api/admin/master/written/{wid}/questions', json={**base, 'type': 'mcq', 'options': [{'text': x, 'image': ''} for x in 'abcd'], 'answer': 'B'})
    check('JRN-218 write a mock: an MCQ question saves', r.status_code == 200, r.text[:200])
    # ---- JRN-217 answer key A, D, E, 5
    paste = ('Physics\n1. TEST one\n(A) a (B) b (C) c (D) d\n2. TEST two\n(A) a (B) b (C) c (D) d\n3. TEST three\n(A) a (B) b (C) c (D) d\n'
             '4. TEST four\n(A) a (B) b (C) c (D) d\n5. TEST five: the value of 7 + 5\n\nAnswer Key\n1. A\n2. D\n3. E\n4. 5\n5. 12\n')
    r = await own.post(f'/api/admin/master/written/{wid}/paste', json={'text': paste})
    d = J(await own.get(f'/api/admin/master/written/{wid}')) or {}
    rows = [(q.get('number'), q.get('answer'), q.get('type'), q.get('flag')) for q in (d.get('questions') or [])][-5:]
    OUT['key_import'] = (r.status_code, rows)
    ok = len(rows) == 5 and not rows[0][3] and not rows[1][3] and "'E' is not A–D" in (rows[2][3] or '') and "'5' is not A–D" in (rows[3][3] or '') and 'MCQ only' in (rows[4][3] or '')
    check('JRN-217 answer key A, D, E, 5 (+ a numerical row): A and D accepted; E, 5 and the numerical row each held with a reason', r.status_code == 200 and ok, OUT['key_import'])
    # ---- JRN-216 a NEET book upload with one numerical row and one out-of-range key
    qs = q3('N26') + [(4, 'N26: the value of 3 + 9 (integer answer).', [])]
    raw = build_pdf([{'n': 1, 'qs': qs, 'keys': [(1, 'B'), (2, 'B'), (3, 'C'), (4, '12')], 'subject': 'Botany',
                      'instr': ['NEET UG Instructions', 'Total Questions: {n}', 'All questions are compulsory', 'No worked solutions; answer key only.']}], contents=False)
    b = await upload(own, raw, 'TEST NEET Upload 26', section_id='neet-ug:mocks')
    r, view = await complete(own, b['id'])
    mk = (view or {}).get('mocks') or []
    issues = (mk[0].get('issues') if mk else None) or []
    OUT['upload'] = {'state': mk[0].get('state') if mk else None, 'issues': issues[:6], 'count': mk[0].get('count') if mk else None}
    check('JRN-216 NEET upload: the numerical row is held with a clear reason (MCQ only)', mk and any('Q4' in x and 'MCQ only' in x for x in issues), OUT['upload'])
    check('JRN-216 the other rows proceed (no issue names Q1–Q3)', mk and not any(x.startswith(('Botany Q1:', 'Botany Q2:', 'Botany Q3:')) for x in issues), OUT['upload'])
    if mk:
        md = J(await own.get(f"/api/admin/books/{b['id']}/mocks/{mk[0]['id']}")) or {}
        q4 = next((q for q in md.get('questions') or [] if q.get('original_number') == 4), None)
        if q4:
            r = await own.post(f"/api/admin/books/{b['id']}/mocks/{mk[0]['id']}/fix", json={'revision': md.get('revision'), 'question_id': q4['id'], 'response_type': 'integer',
                               'option_labels': [], 'option_texts': {}, 'answer': '12', 'complete': True, 'key_only': True, 'confirmed': False})
            OUT['fix_integer'] = (r.status_code, r.text[:200])
            check('JRN-216 the held-row fixer refuses "numerical" for NEET (422, MCQ only)', r.status_code == 422 and 'MCQ only' in r.text, OUT['fix_integer'])
    # ---- High chance fix, Choice / Misfire kinds
    from tejas import hc_fix, choice, misfire_mock
    try:
        hc_fix.answer_of('integer', '12'); hc = None
    except Exception as e:   # noqa: BLE001
        hc = (getattr(e, 'status_code', None), getattr(e, 'detail', ''))
    check('JRN-220 High chance fix: a numerical answer is refused for NEET (422)', hc and hc[0] == 422 and 'MCQ only' in hc[1], hc)
    try:
        hc_fix.answer_of('mcq', 'E'); hc2 = None
    except Exception as e:   # noqa: BLE001
        hc2 = (getattr(e, 'status_code', None), getattr(e, 'detail', ''))
    check("JRN-220 High chance fix: key 'E' refused with its reason", hc2 and hc2[0] == 422 and "'E' is not A–D" in hc2[1], hc2)
    check('JRN-220 Choice: a numerical question is not choosable for NEET', choice.choosable({'type': 'integer'}) is False and choice.choosable({'type': 'mcq'}) is True)
    check('JRN-220 Misfire Mock kinds: MCQ only', misfire_mock.TYPES == ('mcq',), misfire_mock.TYPES)
    # ---- result report text
    import inspect
    from tejas import reports
    check('JRN-215 result report: the Numerical rule line is left out for NEET', "mcq_only(a.get('exam'))" in inspect.getsource(reports), '')
    await score650(own)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str, ensure_ascii=False)[:5000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
