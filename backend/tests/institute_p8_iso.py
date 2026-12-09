"""TEST-ONLY: Run Your Institute pocket 8a (papers, giving work, the player, results, ranks, export) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_p8_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end)."""
import asyncio, io, os, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p7_iso import upload  # noqa: E402
from tejas import institute  # noqa: E402
from tejas.db import attempts  # noqa: E402
from tejas.institute import inst_store as S, inst_work as WK  # noqa: E402

MCQ = {'subject': 'Physics', 'type': 'mcq', 'text': 'A ball is thrown up. Its speed at the top is', 'answer': 'B',
       'options': [{'text': 'maximum'}, {'text': 'zero'}, {'text': 'g'}, {'text': 'infinite'}], 'solution': 'At the top v = 0.'}
INT = {'subject': 'Physics', 'type': 'integer', 'text': 'How many seconds in a minute?', 'answer': '60', 'options': []}
PASTE = """1. Unit of force is
(A) joule (B) newton (C) watt (D) pascal
2. 2 + 3 = ?
3. Speed of light is about
A) 3e8 m/s
B) 3e5 m/s
C) 30 m/s
D) 300 m/s
Answer Key
1. B 2. 5 3. A"""


async def take(c, rid, values):
    r = await c.post(f'/api/sets/{rid}/start', json={'start_key': uuid.uuid4().hex})
    if r.status_code != 200:
        return r, None
    a = body(r)
    for q, v in zip(a['questions'], values):
        if v:
            s = await c.put(f"/api/attempts/{a['id']}/answers/{q['id']}", json={'value': v, 'revision': 1, 'request_id': uuid.uuid4().hex})
            assert s.status_code == 200, s.text
    return r, await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, a_id, _ = await user()
    (t, t_id, t_ph), (t2, t2_id, t2_ph) = [await user() for _ in range(2)]
    (s1, s1_id, _), (s2, s2_id, _), (s3, s3_id, _) = [await user() for _ in range(3)]
    x, _, _ = await user()
    iid = body(await a.post('/api/institutes', json={'name': 'Paper Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, pa, base = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'papers', 'releases'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    for ph, c in ((t_ph, t), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    for c, b in ((s1, mb), (s2, mb), (s3, eb)):
        await c.post('/api/institutes/join', json={'code': b['code']})
    # ---- a paper by hand
    r = await t.post(pa, json={'title': 'Kinematics DPP 1', 'subject': 'Physics'})
    p = body(r)['item']; pid = p['id']
    check('teacher makes a paper', r.status_code == 200 and p['questions'] == 0, r.text[:200])
    check('student cannot see papers (403)', (await s1.get(pa)).status_code == 403)
    r = await t.post(f'{pa}/{pid}/questions', json={**MCQ, 'revision': 1})
    check('MCQ added', r.status_code == 200 and body(r)['revision'] == 2, r.text[:200])
    r = await t.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 2})
    check('whole-number question added', r.status_code == 200, r.text[:200])
    check('same revision again: 409 (another screen changed it)', (await t.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 2})).status_code == 409)
    check('answer E with four options 422', (await t.post(f'{pa}/{pid}/questions', json={**MCQ, 'answer': 'E', 'revision': 3})).status_code == 422)
    check('decimal numerical answer 422', (await t.post(f'{pa}/{pid}/questions', json={**INT, 'answer': '2.5', 'revision': 3})).status_code == 422)
    check('five options 422', (await t.post(f'{pa}/{pid}/questions', json={**MCQ, 'options': MCQ['options'] + [{'text': 'x'}], 'revision': 3})).status_code == 422)
    r = await t.post(f'{pa}/{pid}/paste', json={'text': PASTE, 'revision': 3})
    check('pasted paper: 3 questions read with their key', r.status_code == 200 and body(r)['added'] == 3 and body(r)['flags'] == 0, r.text[:300])
    rp = body(await t.get(f'{pa}/{pid}'))
    check('paper has 5, subjects Physics, no problems', rp['questions'] and len(rp['questions']) == 5 and rp['problems'] == [] and rp['revision'] == 4, rp.get('problems'))
    check('pasted keys: B, 5, A', [q['answer'] for q in rp['questions'][2:]] == ['B', '5', 'A'], [q['answer'] for q in rp['questions']])
    q5 = rp['questions'][4]['id']
    r = await t.post(f'{pa}/{pid}/questions/{q5}/move', json={'to': 1, 'revision': 4})
    check('move question 5 to number 1', r.status_code == 200 and body(await t.get(f'{pa}/{pid}'))['questions'][0]['id'] == q5, r.text[:300])
    check('another teacher cannot change it (403)', (await t2.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 5})).status_code == 403)
    check('...but can read it', (await t2.get(f'{pa}/{pid}')).status_code == 200)
    from PIL import Image
    buf = io.BytesIO(); Image.new('RGB', (40, 30), (200, 10, 10)).save(buf, 'PNG')
    r = await t.post(f'{pa}/{pid}/photos', files={'file': ('fig.png', buf.getvalue(), 'image/png')})
    fig = body(r)['id']
    rd = await t.get(f'{pa}/{pid}/photos/{fig}')
    check('a picture is stored for the paper', r.status_code == 200 and rd.status_code == 200, rd.text[:300])
    r = await t.post(f'{pa}/{pid}/questions', json={**MCQ, 'image': fig, 'revision': 5})
    check('question with a picture', r.status_code == 200, r.text[:200])
    other = body(await a.post(pa, json={'title': 'Other'}))['item']['id']
    check('a picture of another paper is refused (422)', (await a.post(f'{pa}/{other}/questions', json={**MCQ, 'image': fig, 'revision': 1})).status_code == 422)
    bad = body(await a.post(pa, json={'title': 'Broken'}))['item']['id']
    await a.post(f'{pa}/{bad}/paste', json={'text': '1. What is $\\frac{1}{ ?\n(A) a (B) b (C) c (D) d\nAnswer: A', 'revision': 1})
    # ---- giving work
    import time
    now = int(time.time())
    r = await a.post(base, json={'kind': 'dpp', 'title': 'Broken DPP', 'batch_ids': [mb['id']], 'paper_id': bad, 'due_at': now + 3600})
    check('a paper with a question to fix cannot be given (409)', r.status_code == 409, r.text[:300])
    r = await t.post(base, json={'kind': 'dpp', 'title': 'Evening DPP', 'batch_ids': [eb['id']], 'paper_id': pid, 'due_at': now + 3600})
    check('teacher cannot give to a batch he does not teach (403)', r.status_code == 403, r.text[:300])
    check('due time in the past 422', (await t.post(base, json={'kind': 'dpp', 'title': 'Old DPP', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now - 10})).status_code == 422)
    r = await t.post(base, json={'kind': 'dpp', 'title': 'DPP 1', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now + 3600})
    dpp = body(r)['item']
    check('teacher gives a DPP to Morning (solutions after submit)', r.status_code == 200 and dpp['count'] == 6 and dpp['solutions'] == 'after_submit', r.text[:300])
    await t.post(f'{pa}/{pid}/questions', json={**INT, 'revision': 6})
    check('editing the paper later does not change what was given', (await WK.releases.find_one({'id': dpp['id']}))['count'] == 6)
    # ---- students take it in JeeLive's player
    st = body(await s1.post(f"/api/sets/{dpp['id']}/start", json={'start_key': uuid.uuid4().hex}))
    check('student starts: the player gets 6 questions, institute kind', st.get('test_kind') == 'institute' and st.get('count') == 6 and st.get('institute_id') == iid, {k: st.get(k) for k in ('test_kind', 'count', 'institute_id')})
    check('no in-paper Solution button', not (st.get('solution') or {}).get('offered'), st.get('solution'))
    check('picture question delivered with its picture', any(q.get('asset_count') == 1 for q in st['questions']))
    ad = await attempts.find_one({'id': st['id']})
    check('attempt marked institute with batch Morning, no embargo', ad['institute_id'] == iid and ad['institute_batch_id'] == mb['id'] and not ad.get('competition_end'))
    real = await WK.releases.find_one({'id': dpp['id']})
    right = {q['id']: q['answer'] for q in real['questions']}
    for q in st['questions']:
        await s1.put(f"/api/attempts/{st['id']}/answers/{q['id']}", json={'value': right[q['id']], 'revision': 1, 'request_id': uuid.uuid4().hex})
    r = await s1.post(f"/api/attempts/{st['id']}/submit", json={'manual': True})
    check('s1 submits all correct', r.status_code in (200, 202), r.text[:200])
    res = body(await s1.get(f"/api/attempts/{st['id']}/results"))
    check('results: 24 of 24, full results (not sealed)', res.get('summary', {}).get('score') == 24 and res.get('status') == 'completed', {k: res.get(k) for k in ('status', 'summary')})
    check('starting again: done already (409)', (await s1.post(f"/api/sets/{dpp['id']}/start", json={'start_key': uuid.uuid4().hex})).status_code == 409)
    check('no retry of mistakes on an institute paper (409)', (await s1.post(f"/api/attempts/{st['id']}/retry", json={'start_key': uuid.uuid4().hex})).status_code == 409)
    wrong = {k: ('A' if v == 'B' else 'B') if not v.lstrip('-').isdigit() else str(int(v) + 1) for k, v in right.items()}
    r2, sub2 = await take(s2, dpp['id'], [wrong[q['id']] if i < 2 else right[q['id']] for i, q in enumerate(st['questions'])])
    check('s2 takes it: 2 wrong', sub2 is not None and sub2.status_code in (200, 202), r2.text[:200])
    check('Evening student cannot start (404)', (await s3.post(f"/api/sets/{dpp['id']}/start", json={'start_key': uuid.uuid4().hex})).status_code == 404)
    check('outsider cannot start (404)', (await x.post(f"/api/sets/{dpp['id']}/start", json={'start_key': uuid.uuid4().hex})).status_code == 404)
    check('teacher cannot start: staff check the editor (403)', (await t.post(f"/api/sets/{dpp['id']}/start", json={'start_key': uuid.uuid4().hex})).status_code == 403)
    one = body(await s1.get(f"/api/institutes/{iid}/work/{dpp['id']}"))
    check('s1: done, 24, institute rank 1 of 2, batch rank 1 of 2', one['state'] == 'done' and one['score']['score'] == 24
          and one['ranks'] == {'institute': {'rank': 1, 'of': 2}, 'batch': {'rank': 1, 'of': 2}}, one)
    check('s2: rank 2', body(await s2.get(f"/api/institutes/{iid}/work/{dpp['id']}"))['ranks']['institute']['rank'] == 2)
    # ---- kept out of JeeLive's own lists
    hist = body(await s1.get('/api/attempts'))
    check('not in JeeLive history', all(i['id'] != st['id'] for i in hist['items']))
    mt = await s1.get('/api/my/tests')
    check('not in My Tests', mt.status_code == 200 and st['id'] not in mt.text, mt.status_code)
    r = await s1.post(f"/api/attempts/{st['id']}/questions/{st['questions'][0]['id']}/report-wrong", json={'category': 'question', 'context': 'results', 'note': 'x'})
    check('report-wrong to JeeLive refused on an institute paper (403)', r.status_code == 403 and 'teacher' in r.text, r.text[:200])
    r = await s1.get(f"/api/attempts/{st['id']}/results")
    check('results carry the institute and its release (for links and ranks)', body(r).get('institute_id') == iid and body(r).get('institute_release_id') == dpp['id'])
    # ---- notes and worksheets
    f_id = await upload(t, f'/api/institutes/{iid}/drive', 'Notes 1.pdf', b'%PDF-1.4\n' + os.urandom(500))
    jpg = await upload(t, f'/api/institutes/{iid}/drive', 'Board.png', b'\x89PNG\r\n\x1a\n' + os.urandom(200))
    r = await t.post(base, json={'kind': 'notes', 'title': 'Kinematics notes', 'batch_ids': [mb['id']], 'file_id': f_id})
    notes = body(r)['item']
    check('teacher gives notes: the file is shared with Morning', r.status_code == 200 and (await s1.get(f'/api/institutes/{iid}/drive/files/{f_id}/download')).status_code == 200, r.text[:200])
    check('a worksheet must be a PDF (422)', (await t.post(base, json={'kind': 'worksheet', 'title': 'Picture sheet', 'batch_ids': [mb['id']], 'file_id': jpg})).status_code == 422)
    ws = body(await t.post(base, json={'kind': 'worksheet', 'title': 'Worksheet 1', 'batch_ids': [mb['id']], 'file_id': f_id}))['item']
    check('student marks the worksheet done', body(await s1.post(f"/api/institutes/{iid}/work/{ws['id']}/done", json={'done': True}))['done'] is True)
    work = body(await s1.get(f'/api/institutes/{iid}/work'))
    kinds = {i['kind']: i for i in work['items']}
    check('student work: DPP done with score, notes, worksheet done', kinds['dpp']['state'] == 'done' and kinds['dpp']['score']['score'] == 24
          and 'notes' in kinds and kinds['worksheet']['done'] is True, list(kinds))
    check('Evening student sees none of it', body(await s3.get(f'/api/institutes/{iid}/work'))['items'] == [])
    # ---- a timed test with sealed answers
    r = await t.post(base, json={'kind': 'test', 'title': 'Unit test', 'batch_ids': [mb['id']], 'paper_id': pid, 'start_at': now - 60, 'start_window': 15,
                                 'minutes': 30, 'correct': 4, 'wrong': -1})
    tst = body(r)['item']
    check('timed test given: closes after start window + duration', r.status_code == 200 and tst['end_at'] == now - 60 + 15 * 60 + 30 * 60 and tst['solutions'] == 'after_close', r.text[:300])
    rr, sub = await take(s1, tst['id'], [])
    ta = await attempts.find_one({'id': body(rr)['id']})
    check('test attempt: answers sealed until the test closes, deadline within the window', ta['competition_end'] == tst['end_at'] and ta['deadline'] <= tst['end_at'])
    res = body(await s1.get(f"/api/attempts/{ta['id']}/results"))
    check('results: score now, answers sealed (embargoed)', res.get('status') == 'embargoed' and res.get('score_released') and res.get('institute_id') == iid, {k: res.get(k) for k in ('status', 'release_at', 'institute_id')})
    check('ranks wait too', 'ranks' not in body(await s1.get(f"/api/institutes/{iid}/work/{tst['id']}")))
    check('solutions now before the test closes: 409', (await t.post(f"{base}/{tst['id']}/solutions-now")).status_code == 409)
    later = body(await t.post(base, json={'kind': 'test', 'title': 'Next week', 'batch_ids': [mb['id']], 'paper_id': pid, 'start_at': now + 7200, 'minutes': 60}))['item']
    r = await s1.post(f"/api/sets/{later['id']}/start", json={'start_key': uuid.uuid4().hex})
    check('a test before its start time: 409 with the time', r.status_code == 409 and 'opens at' in r.text, r.text[:200])
    await WK.releases.update_one({'id': later['id']}, {'$set': {'start_at': now - 7200, 'last_start_at': now - 3600, 'end_at': now + 60}})
    r = await s2.post(f"/api/sets/{later['id']}/start", json={'start_key': uuid.uuid4().hex})
    check('after the start window: 409, starting closed', r.status_code == 409 and 'Starting closed' in r.text, r.text[:200])
    check('solutions at a time before the close: 422', (await t.post(base, json={'kind': 'test', 'title': 'Early answers', 'batch_ids': [mb['id']], 'paper_id': pid, 'start_at': now,
                                                                                  'minutes': 30, 'solutions': 'at_time', 'release_at': now + 60})).status_code == 422)
    # ---- a DPP whose solutions the teacher shows by hand
    hand = body(await t.post(base, json={'kind': 'dpp', 'title': 'DPP 2', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now + 3600, 'minutes': 20, 'solutions': 'by_hand'}))['item']
    rr, _ = await take(s1, hand['id'], [])
    hid = body(rr)['id']
    check('by hand: sealed after submit', body(await s1.get(f'/api/attempts/{hid}/results')).get('status') == 'embargoed')
    check('Evening teacher-less t2 cannot see it (404)', (await t2.get(f"{base}/{hand['id']}")).status_code == 404)
    check('t2 cannot show its solutions (404)', (await t2.post(f"{base}/{hand['id']}/solutions-now")).status_code == 404)
    r = await t.post(f"{base}/{hand['id']}/solutions-now")
    check('teacher shows solutions now', r.status_code == 200, r.text[:200])
    check('...the student now gets full results', body(await s1.get(f'/api/attempts/{hid}/results')).get('status') == 'completed')
    check('...and his ranks', 'ranks' in body(await s1.get(f"/api/institutes/{iid}/work/{hand['id']}")))
    await WK.releases.update_one({'id': hand['id']}, {'$set': {'due_at': now - 5}})
    check('DPP past its due time: 409', (await s2.post(f"/api/sets/{hand['id']}/start", json={'start_key': uuid.uuid4().hex})).status_code == 409)
    # ---- staff results and export
    g = body(await t.get(f"{base}/{dpp['id']}"))
    rows = {x['id']: x for x in g['students']}
    check('staff table: s1 rank 1 (24), s2 rank 2, all Morning', rows[s1_id]['rank'] == 1 and rows[s1_id]['score'] == 24 and rows[s2_id]['rank'] == 2
          and all(x['batch'] == 'Morning' for x in g['students']), g['students'])
    q1 = g['questions'][0]
    check('question by question: Q1 1 correct 1 wrong of 2', (q1['correct'], q1['incorrect'], q1['correct_pct']) == (1, 1, 50), q1)
    check('stats: 2 submitted, top 24', g['stats']['submitted'] == 2 and g['stats']['top'] == 24, g['stats'])
    ws_rows = body(await t.get(f"{base}/{ws['id']}"))['students']
    check('worksheet table: s1 done, s2 not', {x['id']: x['status'] for x in ws_rows} == {s1_id: 'done', s2_id: 'not_done'}, ws_rows)
    r = await t.get(f"{base}/{dpp['id']}/export")
    from openpyxl import load_workbook
    wb = load_workbook(io.BytesIO(r.content))
    check('export: Excel with Results and Questions sheets, 2 students', r.status_code == 200 and wb.sheetnames == ['Results', 'Questions'] and wb['Results'].max_row == 3, wb.sheetnames)
    check('manager sees the teacher\'s work', (await a.get(f"{base}/{dpp['id']}")).status_code == 200)
    check('student cannot read staff results (403)', (await s1.get(f"{base}/{dpp['id']}")).status_code == 403)
    check('teacher list shows his 6', len(body(await t.get(base))['items']) == 6)
    # ---- taking back
    check('a DPP with attempts cannot be taken back (409)', (await t.post(f"{base}/{dpp['id']}/take-back")).status_code == 409)
    r = await t.post(f"{base}/{notes['id']}/take-back")
    check('notes taken back; students no longer see them', r.status_code == 200 and all(i['id'] != notes['id'] for i in body(await s1.get(f'/api/institutes/{iid}/work'))['items']))
    # ---- another institute and a paused one
    b, _, _ = await user()
    iid2 = body(await b.post('/api/institutes', json={'name': 'Other Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    check('another institute cannot read this work (404)', (await b.get(f"/api/institutes/{iid2}/releases/{dpp['id']}")).status_code == 404)
    check('...nor its paper (404)', (await b.get(f'/api/institutes/{iid2}/papers/{pid}')).status_code == 404)
    nxt = body(await t.post(base, json={'kind': 'dpp', 'title': 'DPP 3', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': now + 3600}))['item']
    await S.institutes.update_one({'id': iid}, {'$set': {'status': 'suspended'}})
    check('paused institute: starting refused (423)', (await s2.post(f"/api/sets/{nxt['id']}/start", json={'start_key': uuid.uuid4().hex})).status_code == 423)
    await S.institutes.update_one({'id': iid}, {'$set': {'status': 'active'}})
    check('no institute attempt lacks its institute', await attempts.count_documents({'test_kind': 'institute', 'institute_id': {'$exists': False}}) == 0)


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
