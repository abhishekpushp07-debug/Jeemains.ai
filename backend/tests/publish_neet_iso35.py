"""TEST-ONLY Phase 35 (REQ-309..316, JRN-284..291): Draft → preview → publish with picture proof → Live for NEET students, the status menu,
then K1–K4: the key-correction picker, a versioned re-grade that moves rank and class stats, the student note, and the switchable hold.
Disposable DB; storage mocked in memory; no AI. Publish time and picture first-byte (cold / warm) are measured on this bridge-style app.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/publish_neet_iso35.py   (drops only its own disposable database)
"""
import asyncio, json, os, re, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402
from book_publishing_iso170 import H, mkstaff, check, RESULTS, drain, client  # noqa: E402
from reader_neet_iso33 import read  # noqa: E402
from tejas import structure, book_publish, exam_site, safety  # noqa: E402

OUT = {}


async def types(own):
    r = await own.get('/api/admin/master/types/neet-ug:mocks/mocks')
    return {i['id']: i for i in r.json().get('items', [])}


async def status(own, kind, id, to, **kw):
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': kind, 'id': id}], 'to': to, **kw}); await drain(400); return r


async def sit(c, sid, qs, pick):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'k35-' + uuid.uuid4().hex[:12], 'device_checked': True}); a = r.json(); aid = a.get('id')
    doc = await H.TDB.tejas_attempts.find_one({'id': aid})
    await H.TDB.tejas_attempts.update_one({'id': aid}, {'$set': {k: doc[k] - 4000 for k in ('started_at', 'deadline', 'ready_until') if doc.get(k)}})
    for q in qs:
        v = pick(q)
        if v:
            await c.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': v, 'revision': 1, 'request_id': str(uuid.uuid4())})
    s = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True}); await drain(100)
    return a, aid, s


async def student(tag):
    c = client(); ph = '9' + str(uuid.uuid4().int)[:9]
    await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '4826', 'confirm_pin': '4826'})
    await H.TDB.tejas_phone_profiles.update_one({'phone': {'$regex': ph[-8:] + '$'}}, {'$set': {'name': 'TEST ' + tag}})
    return c


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own35')
    base = await read(own, 'base', 'TEST NEET publish base'); mid = base['mocks'][0]['_id']
    ty = await types(own)
    check('JRN-284 the read book is a Draft under NEET UG › Mock Tests', ty.get(mid, {}).get('status') == 'draft' and ty[mid]['kind'] == 'book_mock', ty.get(mid))
    # ---- JRN-285 preview: the owner takes it as a student; nothing counts
    r = await own.post(f'/api/admin/master/preview/{mid}'); await drain(200)
    pv = (await own.get(f'/api/admin/master/preview/{mid}')).json(); psid = pv.get('set_id')
    check('JRN-285 a private preview copy is built like publishing builds it', r.status_code == 200 and psid, (r.status_code, pv))
    pset = await H.TDB.tejas_sets.find_one({'id': psid}) or {}
    await own.post(f'/api/sets/{psid}/preflight', json={'preview': True})
    st = await own.post(f'/api/sets/{psid}/start', json={'start_key': 'k35p-' + uuid.uuid4().hex[:10], 'device_checked': True, 'preview': True})
    pa = st.json(); paid = pa.get('id')
    await own.post(f'/api/attempts/{paid}/submit', json={'manual': True}); await drain(50)
    pdoc = await H.TDB.tejas_attempts.find_one({'id': paid}) or {}
    check('JRN-285 the preview paper has 180 questions with their pictures', len(pset.get('questions', [])) == 180 and all(len(q.get('c_refs', [])) == 5 for q in pset['questions']), len(pset.get('questions', [])))
    check('JRN-285 the preview attempt is marked preview and is never a student attempt (no class stats, no rank, no score version)',
          pdoc.get('mode') == 'preview' and not await H.TDB.tejas_class_entries.find_one({'attempt_id': paid}) and not await H.TDB.tejas_score_versions.find_one({'attempt_id': paid}),
          (pdoc.get('mode'), st.status_code))
    OUT['preview_attempt_stored'] = bool(pdoc)
    # ---- JRN-286 publish with picture proof; time measured
    t0 = time.perf_counter(); r = await status(own, 'book_mock', mid, 'live'); pub_secs = time.perf_counter() - t0
    m = await H.TDB.tejas_book_mocks.find_one({'_id': mid}); sid = m.get('set_id')
    s = await H.TDB.tejas_sets.find_one({'id': sid}) or {}
    files = {f['id'] async for f in H.TDB.tejas_files.find({}, {'id': 1})}
    check('JRN-286 Live: the set is published with 180 questions', r.status_code == 200 and s.get('status') == 'published' and len(s.get('questions', [])) == 180, (r.status_code, r.text[:160], s.get('status')))
    check('JRN-286 picture proof: all 5 pictures of every question are stored', all(len(q['c_refs']) == 5 and all(c['file_id'] in files for c in q['c_refs']) for q in s['questions']))
    check('JRN-286 the paper is NEET UG with 720 maximum and +4 / −1', s.get('exam') == 'NEET UG' and s['rules'].get('correct') == 4 and s['rules'].get('wrong') == -1, (s.get('exam'), s.get('rules')))
    OUT['publish_secs'] = round(pub_secs, 2)
    # ---- JRN-287 a missing picture holds publishing with its reason; retry clears it
    copy = await read(own, 'base', 'TEST NEET publish copy'); cmid = copy['mocks'][0]['_id']
    real = book_publish.put_object; dropped = []
    def drop_one(path, data, content_type='application/octet-stream', *a, **k):
        if (not dropped or path == dropped[0]) and copy['b']['id'] in path and path.endswith('.png'):
            dropped.append(path); return path   # "saved", but never stored — every time: the proof saves it once more, then must hold
        return real(path, data, content_type, *a, **k)
    book_publish.put_object = drop_one
    try:
        r = await status(own, 'book_mock', cmid, 'live')
    finally:
        book_publish.put_object = real
    cm = await H.TDB.tejas_book_mocks.find_one({'_id': cmid}); cs = await H.TDB.tejas_sets.find_one({'id': cm.get('set_id')}) if cm.get('set_id') else None
    OUT['missing'] = {'dropped': dropped[:1], 'state': cm.get('state'), 'issues': cm.get('issues', [])[:2], 'set_status': (cs or {}).get('status')}
    check('JRN-287 a picture that stays missing (saved again once, still missing) keeps the paper off Live', len(dropped) >= 2 and (cs or {}).get('status') != 'published' and cm.get('state') != 'published', OUT['missing'])
    bk = await H.TDB.tejas_books.find_one({'_id': copy['b']['id']}) or {}
    why = 'saabit nahi hui' in json.dumps(bk, default=str) or 'saabit nahi hui' in json.dumps(cm, default=str) or 'saabit nahi hui' in json.dumps((await types(own)).get(cmid, {}))
    check('JRN-287 …with its reason ("…pictures storage mein saabit nahi hui…")', why, {k: bk.get('payload', {}).get(k) for k in ('storage_wait', 'message')})
    rv = (await own.get(f"/api/admin/books/{copy['b']['id']}")).json().get('revision', 0)
    await own.post(f"/api/admin/books/{copy['b']['id']}/control", json={'action': 'retry', 'revision': rv}); await drain(400)
    cm = await H.TDB.tejas_book_mocks.find_one({'_id': cmid})
    check('JRN-287 once storage holds it again, publishing the same mock goes Live', cm.get('state') == 'published', cm.get('state'))
    # ---- JRN-288 status menu: Scheduled → Live at its time, Off, Library; Sab chuno (bulk)
    r = await status(own, 'set', sid, 'off'); ty = await types(own)
    check('JRN-288 Off: the paper leaves students', ty[sid]['status'] == 'off', ty.get(sid, {}).get('status'))
    r = await status(own, 'set', sid, 'scheduled', at=time.time() + 45); ty = await types(own)
    check('JRN-288 Scheduled: shown as scheduled before its time', r.status_code == 200 and ty[sid]['status'] == 'scheduled', (r.text[:200], ty[sid]['status']))
    await H.TDB.tejas_sets.update_one({'id': sid}, {'$set': {'start_at': time.time() - 1}}); ty = await types(own)   # its time has come
    check('JRN-288 …and Live once its time comes', ty[sid]['status'] == 'live', ty[sid]['status'])
    # ---- JRN-289 students see it Live; first-byte time of a picture, cold and warm
    stu = await student('A'); cat = (await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'kind': 'mocks'})).json(); cat = cat.get('data', cat)
    check('JRN-289 a NEET student sees the paper in Mock Tests', sid in json.dumps(cat), list((cat or {}).keys())[:5])
    qs = s['questions']
    a, aid, sub = await sit(stu, sid, qs, lambda q: q['answer'] if q['number'] % 2 else None)
    times = []
    for _ in range(2):   # the student's picture pack (every picture of the paper, one stream): cold, then warm
        t = time.perf_counter(); rr = await stu.get(f'/api/attempts/{aid}/assets/pack'); times.append((rr.status_code, round((time.perf_counter() - t) * 1000, 1), len(rr.content)))
    urls = [1]
    OUT['first_byte_ms'] = {'cold': times[0] if times else None, 'warm': times[1] if len(times) > 1 else None, 'urls': len(urls)}
    check('JRN-289 the student picture pack (180 questions) loads, cold then warm', times[0][0] == 200 and times[1][0] == 200 and times[0][2] > 100000, OUT['first_byte_ms'])
    b = await student('B'); _, bid, _ = await sit(b, sid, qs, lambda q: q['answer'] if q['number'] <= 100 else None)
    ra = (await H.TDB.tejas_attempts.find_one({'id': aid}))['summary']['score']; rb = (await H.TDB.tejas_attempts.find_one({'id': bid}))['summary']['score']
    check('JRN-289 two students scored by +4 / −1 (A answers 90 right = 360, B 100 right = 400)', (ra, rb) == (360, 400), (ra, rb))
    # ---- K1–K4: the hold, the picker, the versioned re-grade, the note
    q2 = next(q for q in qs if q['number'] == 2); q3 = next(q for q in qs if q['number'] == 3)
    body = {'changes': [{'question_id': q2['id'], 'disposition': 'bonus_all'}, {'question_id': q3['id'], 'disposition': 'standard', 'answer': 'ABCD'[('ABCD'.index(q3['answer']) + 1) % 4]}],
            'note': 'TEST: NTA final key.'}
    site_holds = list(exam_site.SITE.get('released_holds') or []); OUT['site_released_holds'] = site_holds
    exam_site.SITE['released_holds'] = []   # the hold ON, as MACHINE has it and LOCAL had it before K4
    r = await own.post(f'/api/admin/key-corrections/{sid}', json=body)
    check('K4 with the hold ON (MACHINE default and LOCAL until lifted) a key correction is refused (503 capability_held)', r.status_code == 503 and 'capability_held' in r.text, (r.status_code, r.text[:120]))
    exam_site.SITE['released_holds'] = ['publication', 'regrade']
    try:
        pk = (await own.get(f'/api/admin/key-corrections/{sid}')).json()
        check('K1 the picker lists every question with its subject label and current key', len(pk.get('questions', [])) == 180 and pk['questions'][1]['label'].startswith('Physics Q'), str(pk)[:160])
        bad = await own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': q3['id'], 'disposition': 'standard', 'answer': 'E'}]})
        check('K1 a key outside A–D is refused with a NEET-worded reason', bad.status_code == 422, (bad.status_code, bad.text[:160]))
        await H.TDB.tejas_sets.update_one({'id': sid}, {'$unset': {'questions.$[].disposition': '', 'questions.$[].accepted_answers': ''}})   # an older paper's questions
        q4 = next(q for q in qs if q['number'] == 4)
        same = await own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': q4['id'], 'disposition': 'standard', 'answer': q4['answer']}]})
        check('K1 picking the same key (even on a question stored without disposition) is no change: 422, no version', same.status_code == 422 and 'Koi key nahi badli' in same.text
              and (await H.TDB.tejas_sets.find_one({'id': sid}))['version'] == 1, (same.status_code, same.text[:120]))
        drop = await own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': q3['id'], 'disposition': 'dropped'}], 'note': ''})
        check("K1 'dropped' on NEET warns that the maximum falls (NTA gives +4 instead)", drop.status_code == 200 and any('maximum 720 → 716' in w and 'Sabko +4' in w for w in drop.json().get('warnings', [])), drop.text[:200])
        await drain(200)
        r = await own.post(f'/api/admin/key-corrections/{sid}', json={**body, 'changes': body['changes'] + [{'question_id': q3['id'], 'disposition': 'standard', 'answer': body['changes'][1]['answer']}]} if False else body)
        k = r.json(); await drain(300)
        check('K2 the correction is saved as a new key version beside the old one', r.status_code == 200 and k['version'] == 3 and await H.TDB.tejas_set_versions.count_documents({'set_id': sid}) == 2, (r.status_code, r.text[:200]))
        check('K3 the note names the questions that changed, in NEET wording', 'Physics Q2: sabko +4 (bonus)' in k.get('note', '') and 'Physics Q3: naya sahi option' in k['note'], k.get('note'))
        A = await H.TDB.tejas_attempts.find_one({'id': aid}); B = await H.TDB.tejas_attempts.find_one({'id': bid})
        # A: Q2 blank → +4 (bonus); Q3 was right → now wrong (−1 instead of +4). B: Q2 right → +4 stays; Q3 right → now wrong.
        check('K2 re-grade: the corrected score moves (A 360 → 359, B 400 → 395); the original ledger stays', (A['summary']['score'], B['summary']['score']) == (359, 395) and A['original_summary']['score'] == 360,
              (A['summary']['score'], B['summary']['score'], A.get('original_summary', {}).get('score')))
        vs = sorted(await H.TDB.tejas_score_versions.find({'attempt_id': aid}).to_list(10), key=lambda v: v['key_version'])
        check('K2 a score version per attempt is kept with what changed', vs and vs[-1].get('score_changed') and vs[-1].get('changed_questions'), [(v.get('score_changed'), v.get('changed_questions')) for v in vs])
        ce = await H.TDB.tejas_class_entries.find_one({'attempt_id': aid}) or await H.TDB.tejas_class_entries.find_one({'user_id': A['user_id']}) or {}
        check('K2 class stats follow the corrected score', ce.get('score') == 359, {k2: ce.get(k2) for k2 in ('score', 'attempt_id')})
        for _ in range(4):   # the class list is prepared in the background after a change
            lb = (await b.get(f'/api/attempts/{bid}/leaderboard')).json(); lb = lb.get('data', lb)
            if lb.get('state') != 'preparing':
                break
            await drain(50); await asyncio.sleep(1)
        rows = [(x.get('rank'), x.get('score')) for x in (lb.get('rows') or lb.get('items') or [])]
        check('K2 the rank list follows the corrected scores (B 395 first, A 359 second)', rows[:2] == [(1, 395), (2, 359)], str(lb)[:240])
        res = (await stu.get(f'/api/attempts/{aid}/results')).json()
        res = res.get('data', res)
        check('K3 the student result names the changed questions', any(g.get('score_changed') and 'Physics Q2' in g.get('note', '') for g in res.get('grade_versions', [])), str(res.get('grade_versions'))[:200])
        cel = (await stu.get(f'/api/dream/celebration/{aid}')).json(); cel = cel.get('data', cel)
        check('K3 the Original-view celebration stays as submitted (360 / 720 · 50.0 %)', (cel.get('score'), cel.get('maximum'), cel.get('pct')) == (360, 720, 50.0), {k: cel.get(k) for k in ('score', 'maximum', 'pct')})
        cv = (await stu.get(f'/api/attempts/{aid}/results', params={'score_version': vs[-1]['id']})).json(); cv = cv.get('data', cv)
        org = (await stu.get(f'/api/attempts/{aid}/results', params={'score_version': 'original'})).json(); org = org.get('data', org)
        # Phase 46 T1: the default is the latest key (359); "Original score" (asked by name) keeps 360
        check('K3 default = latest key 359; "Original score" shows 360; the key version shows 359', (res.get('summary') or {}).get('score') == 359
              and (org.get('summary') or {}).get('score') == 360 and (cv.get('summary') or {}).get('score') == 359,
              ((res.get('summary') or {}).get('score'), (org.get('summary') or {}).get('score'), (cv.get('summary') or {}).get('score')))
        exam_site.SITE['released_holds'] = []
        r = await own.post(f'/api/admin/key-corrections/{sid}', json=body)
        check('K4 switched back ON (site file), the hold is back at once', r.status_code == 503 and safety.held('regrade') and safety.held('publication'), r.status_code)
    finally:
        exam_site.SITE['released_holds'] = site_holds
    check('no AI call in publishing or re-grading', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:2500], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
