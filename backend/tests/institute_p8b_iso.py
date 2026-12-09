"""TEST-ONLY: Run Your Institute pocket 8b (questions from a PDF with JeeLive's own reader and cutter) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_p8b_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, json, sys, time, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p7_iso import upload  # noqa: E402
from institute_p8_iso import MCQ  # noqa: E402
import institute_p8b_kit as K  # noqa: E402
from tejas import astra, institute  # noqa: E402
from tejas.db import db as TD, files  # noqa: E402
from tejas.institute import inst_pdf as PD, inst_store as S  # noqa: E402
from tejas.institute.inst_admin import _month  # noqa: E402


async def read(c, pa, pid, **files_):
    r = await c.post(f'{pa}/{pid}/pdf', json=files_)
    return r, body(await c.get(f'{pa}/{pid}/pdf'))


async def paper(c, pa, title):
    return body(await c.post(pa, json={'title': title, 'subject': 'Physics'}))['item']['id']


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (t, t_id, t_ph), (t2, _, t2_ph), (s1, _, _), (x, _, _) = [await user() for _ in range(4)]
    iid = body(await a.post('/api/institutes', json={'name': 'PDF Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, pa, rel, dv = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'papers', 'releases', 'drive'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, c in ((t_ph, t), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    await s1.post('/api/institutes/join', json={'code': mb['code']})
    f_full = await upload(t, dv, 'DPP 2.pdf', K.paper())
    f_bare = await upload(t, dv, 'DPP 3 questions.pdf', K.paper(key=None))
    f_key = await upload(t, dv, 'DPP 3 key.pdf', K.key_only())
    f_gap = await upload(t, dv, 'DPP 4.pdf', K.paper(key=[k for k in K.KEY if k[0] != 2]))
    f_scan = await upload(t, dv, 'Scanned.pdf', K.scanned())
    f_png = await upload(t, dv, 'board.png', K.png())
    pid = await paper(t, pa, 'Kinematics DPP 2')
    r = body(await t.get(f'{pa}/{pid}/pdf'))
    check('before any read: nothing read, AI pages 0 a month', r['item'] is None and r['ai_pages_month'] == 0, r)
    check('student cannot read PDFs into papers (403)', (await s1.get(f'{pa}/{pid}/pdf')).status_code == 403)
    check('outsider sees nothing (404)', (await x.post(f'{pa}/{pid}/pdf', json={'question_file': f_full})).status_code == 404)
    check("another teacher cannot fill this teacher's paper (403)", (await t2.post(f'{pa}/{pid}/pdf', json={'question_file': f_full})).status_code == 403)
    check('a picture is not a PDF (422)', (await t.post(f'{pa}/{pid}/pdf', json={'question_file': f_png})).status_code == 422)
    check('same file for questions and key (422)', (await t.post(f'{pa}/{pid}/pdf', json={'question_file': f_full, 'key_file': f_full})).status_code == 422)
    check('unknown file (404)', (await t.post(f'{pa}/{pid}/pdf', json={'question_file': str(uuid.uuid4())})).status_code == 404)
    await TD.tejas_inst_pdf_reads.insert_one({'id': str(uuid.uuid4()), 'institute_id': iid, 'paper_id': pid, 'state': 'reading', 'files': [], 'active': True,
                                              'created_at': time.time(), 'updated_at': time.time()})
    reqs = [t.post(f'{pa}/{pid}/pdf', json={'question_file': f_full}) for _ in range(3)]
    check('one PDF at a time per institute: three clicks at once all refused (409)', [x.status_code for x in await asyncio.gather(*reqs)] == [409, 409, 409])
    await TD.tejas_inst_pdf_reads.update_many({'paper_id': pid}, {'$set': {'updated_at': time.time() - PD.STALE - 5, 'created_at': time.time() - PD.STALE - 5}})
    check('a read that stopped shows as stopped', body(await t.get(f'{pa}/{pid}/pdf'))['item']['state'] == 'stopped')
    # ---- key inside the PDF
    r, last = await read(t, pa, pid, question_file=f_full, subject='Physics')
    it = last['item']
    check('PDF read: 4 questions, none to fix, 2 pages', r.status_code == 200 and it['state'] == 'done' and it['added'] == 4 and it['flagged'] == 0 and it['pages'] == 2, (r.text[:200], it))
    check('the stopped read was freed, the finished read is no longer active', await TD.tejas_inst_pdf_reads.count_documents({'institute_id': iid, 'active': True}) == 0)
    qs = body(await t.get(f'{pa}/{pid}'))
    q = qs['questions']
    check('types MCQ x3 then number', [v['type'] for v in q] == ['mcq', 'mcq', 'mcq', 'integer'], [v['type'] for v in q])
    check('keys B, B, C, 60', [v['answer'] for v in q] == ['B', 'B', 'C', '60'], [v['answer'] for v in q])
    check('MCQs cut into question + 4 options; number question trimmed', [v['cut'] for v in q] == [5, 5, 5, 1], [v['cut'] for v in q])
    check('every question is a PDF question with its picture', all(v['pdf'] and v['images'] for v in q) and qs['problems'] == [], qs['problems'])
    ph = await t.get(f"{pa}/{pid}/photos/{q[0]['images'][0]}")
    check('teacher sees the cut picture (PNG)', ph.status_code == 200 and ph.content[:4] == b'\x89PNG', ph.status_code)
    check('student cannot open paper pictures (403)', (await s1.get(f"{pa}/{pid}/photos/{q[0]['images'][0]}")).status_code == 403)
    mine = await files.count_documents({'set_id': pid, 'institute_id': iid, 'pdf_read_id': it['id']})
    check('pictures kept for this paper only (4 crops + 16 pieces)', mine == 20, mine)
    names = [n for n in await TD.list_collection_names() if n.startswith('tejas_book') or n.startswith('tejas_import')]
    stray = {n: await TD[n].count_documents({}) for n in names}
    check('no JeeLive book, page or import records made', not any(stray.values()), stray)
    # ---- the teacher checks a PDF question
    rev = qs['revision']
    check('fix: decimal for a number question (422)', (await t.post(f"{pa}/{pid}/questions/{q[3]['id']}/fix", json={'answer': '2.5', 'revision': rev})).status_code == 422)
    check('fix: options for a question with none printed (422)', (await t.post(f"{pa}/{pid}/questions/{q[3]['id']}/fix", json={'type': 'mcq', 'answer': 'A', 'revision': rev})).status_code == 422)
    r = await t.post(f"{pa}/{pid}/questions/{q[3]['id']}/fix", json={'answer': '61', 'revision': rev})
    check('fix: number answer changed', r.status_code == 200 and body(r)['revision'] == rev + 1, r.text[:200])
    check('fix with an old revision (409)', (await t.post(f"{pa}/{pid}/questions/{q[3]['id']}/fix", json={'answer': '60', 'revision': rev})).status_code == 409)
    # ---- key in a separate PDF
    p3 = await paper(t, pa, 'DPP 3')
    r, last = await read(t, pa, p3, question_file=f_bare, key_file=f_key)
    q3 = body(await t.get(f'{pa}/{p3}'))['questions']
    check('separate key PDF binds every answer', last['item']['state'] == 'done' and [v['answer'] for v in q3] == ['B', 'B', 'C', '60'] and last['item']['flagged'] == 0, last['item'])
    # ---- a missing key is marked, blocks giving, and is fixed
    p4 = await paper(t, pa, 'DPP 4')
    r, last = await read(t, pa, p4, question_file=f_gap)
    d4 = body(await t.get(f'{pa}/{p4}'))
    q2 = d4['questions'][1]
    check('missing key: 1 marked to fix', last['item']['flagged'] == 1 and 'No answer key' in (q2.get('flag') or ''), (last['item'], q2.get('flag')))
    due = int(time.time()) + 7200
    check('marked paper cannot be given (409)', (await t.post(rel, json={'kind': 'dpp', 'title': 'DPP 4', 'batch_ids': [mb['id']], 'paper_id': p4, 'due_at': due})).status_code == 409)
    check('fix: option not printed (422)', (await t.post(f"{pa}/{p4}/questions/{q2['id']}/fix", json={'answer': 'E', 'revision': d4['revision']})).status_code == 422)
    r = await t.post(f"{pa}/{p4}/questions/{q2['id']}/fix", json={'answer': 'b', 'revision': d4['revision']})
    d4 = body(await t.get(f'{pa}/{p4}'))
    check('fixed: answer B, nothing marked, paper ready', r.status_code == 200 and d4['questions'][1]['answer'] == 'B' and not d4['questions'][1].get('flag') and d4['problems'] == [], d4['problems'])
    w = await t.post(f'{pa}/{p4}/questions', json={**MCQ, 'revision': d4['revision']})
    wq = body(await t.get(f'{pa}/{p4}'))['questions'][-1]
    check('a written question is changed in its form, not here (422)', w.status_code == 200 and (await t.post(f"{pa}/{p4}/questions/{wq['id']}/fix", json={'answer': 'A', 'revision': body(w)['revision']})).status_code == 422)
    # ---- scanned PDF
    p5 = await paper(t, pa, 'Scanned')
    r, last = await read(t, pa, p5, question_file=f_scan)
    check('scanned PDF: honest failure, nothing added', last['item']['state'] == 'failed' and 'scanned' in last['item']['message'] and body(await t.get(f'{pa}/{p5}'))['questions'] == [], last['item'])
    check('scanned, no AI pages: says the institute has none', 'no AI pages this month' in last['item']['message'], last['item']['message'])
    check('AI asked with limit 0: refused before reading (409)', (await t.post(f'{pa}/{p5}/pdf', json={'question_file': f_scan, 'use_ai': True})).status_code == 409)
    # ---- AI reading of scanned pages (a fake AI here: tests never make a paid call)
    calls, mood = [], {}
    async def fake_ask(system, text, images=(), schema=None, max_tokens=6000):
        page = json.loads(text)['page']; calls.append(page)
        if mood.get('fail'):
            err = astra.AstraUnavailable('down')
            if mood['fail'] == 'provider':
                err.category = 'provider'
            raise err
        n = 2 * page - 1
        def q(num, y):
            return {'role': 'question', 'number': num, 'rect': [0.05, y, 0.95, y + 0.3], 'text': f'Q{num}. A scanned question', 'option_labels': ['A', 'B', 'C', 'D'], 'response_type': 'mcq'}
        def k(num, a, y):
            return {'role': 'key', 'number': num, 'rect': [0.05, y, 0.4, y + 0.04], 'answer': a}
        return {'classification': 'mixed', 'regions': [q(n, 0.05), q(n + 1, 0.4), k(n, 'A', 0.8), k(n + 1, 'C', 0.86)], 'issues': []}, {'usage': {}}
    real_ask, astra.ask = astra.ask, fake_ask
    async def used():
        return ((await S.institutes.find_one({'id': iid})).get('usage') or {}).get('ai_pages', {}).get(_month(), 0)
    r = await own.put(f'/api/admin/institutes/{iid}/limits', json={'ai_pages_month': 3})
    g = body(await t.get(f'{pa}/{p5}/pdf'))
    check('Super Admin gives 3 AI pages a month: 3 left', r.status_code == 200 and g['ai_pages_month'] == 3 and g['ai_pages_left'] == 3, (r.text[:200], g))
    r, last = await read(t, pa, p5, question_file=f_scan)
    check('AI off by choice: says turn it on, no AI used', 'Turn on' in last['item']['message'] and calls == [] and await used() == 0, last['item']['message'])
    p6 = await paper(t, pa, 'Scanned by AI')
    r, last = await read(t, pa, p6, question_file=f_scan, use_ai=True)
    d6 = body(await t.get(f'{pa}/{p6}'))
    q6 = d6['questions']
    check('AI read 2 scanned pages: 4 questions, all marked to check', last['item']['state'] == 'done' and last['item']['added'] == 4 and last['item']['flagged'] == 4
          and last['item']['ai_pages'] == 2 and calls == [1, 2], (last['item'], calls))
    check('AI questions: keys A, C, A, C, whole pictures (no cut)', [v['answer'] for v in q6] == ['A', 'C', 'A', 'C'] and [v['cut'] for v in q6] == [0, 0, 0, 0]
          and all(len(v['pictures']) == 1 for v in q6), [(v['answer'], v['cut']) for v in q6])
    check('AI question flag says it was read by AI', all(v['flag'] == PD.AI_CHECK for v in q6), q6[0].get('flag'))
    check('2 of 3 AI pages used this month; 1 left', await used() == 2 and body(await t.get(f'{pa}/{p6}/pdf'))['ai_pages_left'] == 1)
    adm = body(await own.get('/api/admin/institutes'))
    mine_row = next(x for x in adm['items'] if x['id'] == iid)
    check('Super Admin sees 2 AI pages used', mine_row['usage']['ai_pages_month'] == 2, mine_row['usage'])
    p7 = await paper(t, pa, 'Scanned, one page left')
    r, last = await read(t, pa, p7, question_file=f_scan, use_ai=True)
    check('last AI page: page 1 read, page 2 not, said plainly', last['item']['added'] == 2 and '1 scanned pages were not read' in last['item']['message']
          and any('no AI pages left' in n for n in last['item']['notes']) and await used() == 3 and calls == [1, 2, 1], (last['item'], calls))
    check('no AI pages left: AI read refused (409)', (await t.post(f'{pa}/{p7}/pdf', json={'question_file': f_scan, 'use_ai': True})).status_code == 409)
    await own.put(f'/api/admin/institutes/{iid}/limits', json={'ai_pages_month': 5})
    mood['fail'] = 'refused'
    r, last = await read(t, pa, p7, question_file=f_scan, use_ai=True)
    check('AI refused before any paid call: page given back, AI stops for the rest', last['item']['state'] == 'failed' and await used() == 3
          and calls == [1, 2, 1, 1], (last['item']['message'], await used(), calls))
    mood['fail'] = 'provider'
    r, last = await read(t, pa, p7, question_file=f_scan, use_ai=True)
    check('AI provider failed after the call: that page stays counted, no second try', last['item']['state'] == 'failed' and await used() == 4
          and calls == [1, 2, 1, 1, 1], (last['item']['message'], await used(), calls))
    astra.ask = real_ask
    r = await t.post(f"{pa}/{p6}/questions/{q6[0]['id']}/fix", json={'answer': 'A', 'revision': d6['revision']})
    check('teacher checks an AI question: mark cleared', r.status_code == 200 and not body(await t.get(f'{pa}/{p6}'))['questions'][0].get('flag'), r.text[:200])
    # ---- the sample PDF the guide offers teachers reads perfectly
    f_sample = await upload(t, dv, 'sample-dpp.pdf', (Path('/app/frontend/public/downloads/institute-sample-dpp.pdf')).read_bytes())
    p9 = await paper(t, pa, 'Sample DPP')
    r, last = await read(t, pa, p9, question_file=f_sample)
    q9 = body(await t.get(f'{pa}/{p9}'))['questions']
    check('guide sample PDF: 5 questions, nothing to fix', last['item']['state'] == 'done' and last['item']['added'] == 5 and last['item']['flagged'] == 0, last['item'])
    check('guide sample: subjects and keys right', [(v['subject'], v['type'], v['answer']) for v in q9] == [
        ('Physics', 'mcq', 'B'), ('Physics', 'mcq', 'B'), ('Physics', 'integer', '10'), ('Chemistry', 'mcq', 'B'), ('Chemistry', 'integer', '6')],
        [(v['subject'], v['type'], v['answer']) for v in q9])
    # ---- given and played
    r = await t.post(rel, json={'kind': 'dpp', 'title': 'DPP 2', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': due})
    check('PDF paper given as a DPP', r.status_code == 200, r.text[:200])
    rid = body(r)['item']['id']
    doc = await TD.tejas_inst_releases.find_one({'id': rid})
    check('given copy keeps no teacher marks', not any(k in v for v in doc['questions'] for k in ('flag', 'pdf', 'pdf_labels')))
    st = await s1.post(f'/api/sets/{rid}/start', json={'start_key': uuid.uuid4().hex})
    at = body(st)
    check('student starts it: pictures and option pieces', st.status_code == 200 and [v.get('asset_count') for v in at['questions']] == [1, 1, 1, 1]
          and len(at['questions'][0].get('pieces') or []) == 5, st.text[:300])
    base = f"/api/attempts/{at['id']}/questions/{at['questions'][0]['id']}/asset"
    a1, a2 = await s1.get(base + '/question/0'), await s1.get(base + '/piece/2')
    check('question picture and option B piece load', a1.status_code == 200 and a2.status_code == 200 and a2.content[:4] == b'\x89PNG', (a1.status_code, a2.status_code))
    right = {v['id']: ('61' if v['type'] == 'integer' else v['answer']) for v in doc['questions']}
    for v in at['questions']:
        await s1.put(f"/api/attempts/{at['id']}/answers/{v['id']}", json={'value': right[v['id']], 'revision': 1, 'request_id': uuid.uuid4().hex})
    sub = await s1.post(f"/api/attempts/{at['id']}/submit", json={'manual': True})
    res = body(await s1.get(f"/api/attempts/{at['id']}/results"))
    check('all four right: full marks 16', sub.status_code in (200, 202) and res.get('summary', {}).get('score') == 16, {k: res.get(k) for k in ('status', 'summary')})


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
