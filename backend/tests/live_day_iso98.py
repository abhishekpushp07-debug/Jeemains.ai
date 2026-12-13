"""TEST-ONLY Phase 98 (REQ-548–561, JRN-489, 491–497): the live-day control room on a disposable NEET DB, in-process.
- students and visitors get 403 / 401 on every control-room door; flag Off (JeeLive) the doors are 404 and every switch reads Off
- with every switch Off the student answers are the same as with the flag Off (volatile clock / request ids aside)
- "Naye start roko": a new start gets calm 429 words; an open attempt resumes, saves (single + batch) and submits; Off restores starts
- PDF / share / analysis / board switches: calm 429 words, the score still reads; Off restores; every flip audited
- the banner shows on /api/live/status and clears; pre-open checklist healthy = all pass, broken (missing picture + key open elsewhere)
  fails on exactly those; post-close counts; extend +15 applies to that day only and never shortens; integrity 0 then exactly 1
- email alerts cannot be turned on (pending) and in-app alerts show; dashboard counts = this script's own counts
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/live_day_iso98.py"""
import asyncio, hashlib, json, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import book_publishing_iso170 as T  # noqa: E402
from book_publishing_iso170 import H, check, RESULTS, mkstaff  # noqa: E402
from answer_batch_iso94 import student, start, BH, body  # noqa: E402
from tejas import exam_site, structure, live_day as LD, live_counters as LC  # noqa: E402
from tejas.series_const import ID as SERIES  # noqa: E402
from tejas.live_series import window  # noqa: E402
from tejas import series_days as SD  # noqa: E402

REPORT = {}
DOORS = [('get', '/api/admin/live-day', None), ('put', '/api/admin/live-day/switch', {'name': 'starts', 'on': True}),
         ('put', '/api/admin/live-day/banner', {'text': 'x'}), ('post', '/api/admin/live-day/incident', {'note': 'x'}),
         ('post', '/api/admin/live-day/checklist', {'kind': 'pre', 'day': '2026-12-14'}),
         ('post', '/api/admin/live-day/extend', {'day': '2026-12-14', 'minutes': 5, 'reason': 'TEST reason'}),
         ('post', '/api/admin/live-day/integrity', {'day': '2026-12-14'}), ('post', '/api/admin/live-day/all-clear', {})]
VOLATILE = {'server_now', 'request_id', 'at', 'generated_at', 'now', '_database_now', 'checked_at', 'computed_at'}   # clock stamps only


def ist_day(t):
    return time.strftime('%Y-%m-%d', time.gmtime(t + 19800))


def qs(tag, n=180):
    subj = ['Physics', 'Chemistry', 'Botany', 'Zoology']
    return [{'id': str(uuid.uuid5(uuid.NAMESPACE_URL, f'ld98-{tag}-{i}')), 'number': i, 'type': 'mcq', 'subject': subj[(i - 1) // 45], 'section': subj[(i - 1) // 45],
             'options': {k: f'{k} option' for k in 'ABCD'}, 'answer': 'ABCD'[i % 4], 'text': f'TEST NEET Q{i}', 'solution': 'TEST solution'} for i in range(1, n + 1)]


async def day_paper(day, w, tag, **kw):
    sid = 'TEST_LD98_' + tag + '_' + uuid.uuid4().hex[:6]
    rules = {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0, 'navigation': 'free', 'numeric_policy': 'integer_exact', 'solution_release': 'after_submit'}
    await H.TDB.tejas_sets.insert_one({'id': sid, 'status': 'published', 'audience': 'all', 'title': f'TEST LD98 {tag}', 'version': 1, 'revision': 1,
                                      'created_at': time.time(), 'exam': 'NEET UG', 'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock',
                                      'questions': qs(tag), 'rules': rules, 'source': 'TEST', 'attribution': 'TEST', 'rights_confirmed': True,
                                      'series_id': SERIES, 'series_date': day, 'series_window': w, 'start_at': w['opens_at'], 'end_at': w['closes_at'],
                                      'live_enabled': True, **kw})
    return sid


def item(qid, v):
    return {'question_id': qid, 'value': v, 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())}


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in VOLATILE}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def raw(r):
    return strip(json.loads(r.text))


def words(r):
    return ((json.loads(r.text).get('error') or {}).get('message')) or ''


async def flip(own, name, on):
    r = await own.put('/api/admin/live-day/switch', json={'name': name, 'on': on})
    LD._now['until'] = 0
    return r


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); await LC.ensure()
    exam_site.SITE['live_day'] = True
    own, _ = await mkstaff('owner', 'own98')
    t = time.time()
    today = ist_day(t)
    live_w = {'opens_at': t - 3600, 'last_start_at': t + 300, 'closes_at': t + 600, 'archive_at': t + 7200}
    sid = await day_paper(today, live_w, 'LIVE')
    stu = await student()

    # R / JRN-489: students 403, visitors 401, flag off 404
    codes = [(await getattr(stu, m)(p, **({'json': b} if b is not None else {}))).status_code for m, p, b in DOORS]
    anon = [(await getattr(T.client(), m)(p, **({'json': b} if b is not None else {}))).status_code for m, p, b in DOORS]
    check('R: a student gets 403 on every control-room door (8, with "Sab theek")', set(codes) == {403}, codes)
    check('R: a visitor without sign-in gets 401 on every door', set(anon) == {401}, anon)
    exam_site.SITE['live_day'] = False
    off_codes = [(await getattr(own, m)(p, **({'json': b} if b is not None else {}))).status_code for m, p, b in DOORS]
    st_off = body(await stu.get('/api/live/status'))
    exam_site.SITE['live_day'] = True
    check('flag Off (JeeLive): the owner doors answer 404 and the status reads all Off', set(off_codes) == {404} and not any(st_off.values()), (off_codes, st_off))

    # REQ-561: all Off → the same student answers as flag Off
    key = 'ld98-early-' + uuid.uuid4().hex[:8]
    await stu.post(f'/api/sets/{sid}/preflight', json={})
    early = body(await stu.post(f'/api/sets/{sid}/start', json={'start_key': key, 'device_checked': True}))
    aid = early['id']
    batch = [item(q['id'], q['answer']) for q in qs('LIVE')[:40]]
    r = await stu.post(f'/api/attempts/{aid}/answers/batch', json={'batch_id': str(uuid.uuid4()), 'answers': batch}, headers=BH)
    check('set-up: a TEST student opened today\'s TEST paper and saved 40 answers', r.status_code == 200, r.text[:200])
    done_c = await student(); done = await start(done_c, sid)
    await done_c.post(f"/api/attempts/{done['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': [item(q['id'], q['answer']) for q in qs('LIVE')[:90]]}, headers=BH)
    r = await done_c.post(f"/api/attempts/{done['id']}/submit", json={'manual': True})
    for _ in range(60):
        if (await H.TDB.tejas_attempts.find_one({'id': done['id']}, {'grading_status': 1})).get('grading_status') == 'ready':
            break
        await asyncio.sleep(0.5)
    paths = [f"/api/attempts/{done['id']}/results", f"/api/attempts/{done['id']}/analysis", f"/api/attempts/{done['id']}/leaderboard", '/api/my/tests', f'/api/attempts/{aid}']
    on1 = [raw(await done_c.get(p)) for p in paths]
    exam_site.SITE['live_day'] = False
    off = [raw(await done_c.get(p)) for p in paths]
    exam_site.SITE['live_day'] = True
    on2 = [raw(await done_c.get(p)) for p in paths]
    same = [a == b or a == c for a, b, c in zip(off, on1, on2)]
    def diff(a, b, path=''):
        if isinstance(a, dict) and isinstance(b, dict):
            return [x for k in set(a) | set(b) for x in diff(a.get(k), b.get(k), path + '.' + str(k))]
        if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
            return [x for i, (p, q) in enumerate(zip(a, b)) for x in diff(p, q, path + f'[{i}]')]
        return [] if a == b else [(path, str(a)[:60], str(b)[:60])]
    REPORT['differs'] = [diff(a, b)[:6] for a, b in zip(off, on2)]
    check('REQ-561: with every switch Off, results / analysis / board / my tests / the open attempt read the same as flag Off', all(same), list(zip(paths, same)))

    # JRN-491: naye start roko
    r = await flip(own, 'starts', True)
    check('JRN-491: the owner turns on "Naye start roko"', r.status_code == 200 and body(r)['on'] is True, r.text[:200])
    late = await student()
    await late.post(f'/api/sets/{sid}/preflight', json={})
    r = await late.post(f'/api/sets/{sid}/start', json={'start_key': 'ld98-' + uuid.uuid4().hex[:10], 'device_checked': True})
    check('JRN-491: a new start gets calm 429 words with Retry-After', r.status_code == 429 and words(r) == LD.WORDS['starts'] and r.headers.get('retry-after') == '300', (r.status_code, r.text[:200]))
    r = await stu.post(f'/api/sets/{sid}/start', json={'start_key': key, 'device_checked': True})
    r2 = await stu.get(f'/api/attempts/{aid}')
    check('JRN-491: the open attempt still opens while starts are paused (its own start key returns it; a read returns it)', r.status_code == 200 and body(r)['id'] == aid and r2.status_code == 200, (r.status_code, r2.status_code, r.text[:160]))
    more = [item(q['id'], q['answer']) for q in qs('LIVE')[40:60]]
    rb = await stu.post(f'/api/attempts/{aid}/answers/batch', json={'batch_id': str(uuid.uuid4()), 'answers': more}, headers=BH)
    q61 = qs('LIVE')[60]
    rs = await stu.put(f"/api/attempts/{aid}/answers/{q61['id']}", json={'value': q61['answer'], 'revision': 1, 'request_id': str(uuid.uuid4())})
    rsub = await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    a = await H.TDB.tejas_attempts.find_one({'id': aid}, {'answers': 1, 'status': 1})
    kept = sum(1 for v in (a.get('answers') or {}).values() if v.get('normalized_value'))
    check('JRN-491 / Q-54: while starts are paused the open attempt saves (batch + single) and submits: 61 answers kept, 0 lost',
          rb.status_code == 200 and rs.status_code == 200 and rsub.status_code in (200, 202) and kept == 61 and a['status'] == 'completed',
          (rb.status_code, rs.status_code, rsub.status_code, kept, a['status']))
    await flip(own, 'starts', False)
    r = await late.post(f'/api/sets/{sid}/start', json={'start_key': 'ld98-' + uuid.uuid4().hex[:10], 'device_checked': True})
    check('JRN-491: Off restores starts', r.status_code == 200, (r.status_code, r.text[:160]))
    late_aid = body(r)['id']

    # JRN-492: PDF, share, analysis later, board later
    did = done['id']
    for name, path in (('pdf', f'/api/attempts/{did}/analysis/report.pdf'), ('share', f'/api/attempts/{did}/analysis/share.png'),
                       ('analysis', f'/api/attempts/{did}/analysis'), ('board', f'/api/attempts/{did}/leaderboard')):
        await flip(own, name, True)
        r = await done_c.get(path)
        res = await done_c.get(f'/api/attempts/{did}/results')
        st = body(await done_c.get('/api/live/status'))
        await flip(own, name, False)
        back = await done_c.get(path)
        check(f'JRN-492: "{LD.NAMES[name]}" gives calm 429 words, the score still reads, the status says so, and Off restores it',
              r.status_code == 429 and words(r) == LD.WORDS[name] and res.status_code == 200 and (body(res).get('summary') or {}).get('score') is not None
              and st[name] is True and back.status_code == 200, (name, r.status_code, words(r)[:60], res.status_code, st.get(name), back.status_code))
    await flip(own, 'board', True)
    r = await done_c.get('/api/series/all-india-neet/leaderboard')
    await flip(own, 'board', False)
    check('JRN-492: "Board baad mein" also covers the whole-series board', r.status_code in (429, 404) and (r.status_code == 404 or words(r) == LD.WORDS['board']), (r.status_code, r.text[:120]))
    n_audit = await H.TDB.tejas_audit_logs.count_documents({'action': 'Live day switch'}) if 'tejas_audit_logs' in await H.TDB.list_collection_names() else None
    if n_audit is None:
        from tejas.db import audits
        n_audit = await audits.count_documents({'action': 'Live day switch'})
    check('REQ-554: every flip is audited (12 flips → 12 rows)', n_audit == 12, n_audit)

    # JRN-493: banner
    r = await own.put('/api/admin/live-day/banner', json={'text': 'Server par kaam chal raha hai, aapke answers safe hain'})
    LD._now['until'] = 0
    s1 = await stu.get('/api/live/status')
    await own.put('/api/admin/live-day/banner', json={'text': ''}); LD._now['until'] = 0
    s2 = body(await stu.get('/api/live/status'))
    check('JRN-493: the banner shows on the status (public, max-age 5) and clearing removes it',
          body(s1)['banner'] == 'Server par kaam chal raha hai, aapke answers safe hain' and s2['banner'] is None and s1.headers.get('cache-control') == 'public, max-age=5', (body(s1), s2, s1.headers.get('cache-control')))
    REPORT['banner_worst_seconds'] = LD.TTL + 5 + 15   # server cache + max-age + the client's poll

    # JRN-494: pre-open checklist, healthy then broken
    tomorrow = ist_day(t + 86400)
    healthy = await day_paper(tomorrow, window(tomorrow, SD.times()), 'PRE')
    r = await own.post('/api/admin/live-day/checklist', json={'kind': 'pre', 'day': tomorrow})
    rows = body(r)['rows']
    check('JRN-494: a healthy TEST day: times, pictures, key and packs all pass', r.status_code == 200 and body(r)['ok'] and {x['key'] for x in rows} == {'times', 'pictures', 'key', 'packs'}, rows)
    await H.TDB.tejas_sets.update_one({'id': healthy, 'questions.number': 3}, {'$set': {'questions.$.q_refs': [{'file_id': 'TEST_missing_picture_' + uuid.uuid4().hex[:6]}]}})
    await H.TDB.tejas_sets.insert_one({'id': 'TEST_LD98_LEAK_' + uuid.uuid4().hex[:6], 'status': 'published', 'audience': 'all', 'title': 'TEST LD98 practice copy',
                                      'version': 1, 'revision': 1, 'exam': 'NEET UG', 'questions': qs('PRE')[:5], 'rules': {'minutes': 10}, 'start_at': t - 60})
    r = await own.post('/api/admin/live-day/checklist', json={'kind': 'pre', 'day': tomorrow})
    bad = {x['key']: x for x in body(r)['rows']}
    check('JRN-494: the broken day fails on the picture and the key, each with a reason; times and packs still pass',
          not bad['pictures']['ok'] and not bad['key']['ok'] and bad['times']['ok'] and 'practice copy' in bad['key']['why'] and bad['pictures']['why'],
          {k: (v['ok'], v['why'][:90]) for k, v in bad.items()})

    # JRN-495: post-close on a closed day; extend today by 15
    yday = ist_day(t - 86400)
    closed_w = {'opens_at': t - 9 * 3600, 'last_start_at': t - 5 * 3600, 'closes_at': t - 3600, 'archive_at': t + 3600}
    closed = await day_paper(yday, closed_w, 'POST')
    for i in range(3):
        await H.TDB.tejas_attempts.insert_one({'id': f'TEST_LD98_post_{i}_{uuid.uuid4().hex[:4]}', 'set_id': closed, 'user_id': f'TEST_u{i}', 'mode': 'series_live',
                                              'status': 'completed', 'grading_status': 'ready', 'started_at': t - 6 * 3600, 'submitted_at': t - 5000, 'deadline': t - 4000})
    r = await own.post('/api/admin/live-day/checklist', json={'kind': 'post', 'day': yday})
    d = body(r)
    check('JRN-495: post-close shows 3 submit / 3 started, grading empty, release set, all pass', d['ok'] and d['counts']['started'] == 3 and d['counts']['submitted'] == 3, d['rows'])
    capped = await student(); ca = await start(capped, sid)
    before = await H.TDB.tejas_attempts.find_one({'id': ca['id']}, {'deadline': 1, 'competition_end': 1})
    other_before = await H.TDB.tejas_sets.find_one({'id': closed}, {'series_window': 1})
    r = await own.post('/api/admin/live-day/extend', json={'day': today, 'minutes': 15, 'reason': 'TEST: server 12 minute dheema tha'})
    after = await H.TDB.tejas_attempts.find_one({'id': ca['id']}, {'deadline': 1, 'competition_end': 1})
    w2 = (await H.TDB.tejas_sets.find_one({'id': sid}, {'series_window': 1}))['series_window']
    other_after = await H.TDB.tejas_sets.find_one({'id': closed}, {'series_window': 1})
    neg = await own.post('/api/admin/live-day/extend', json={'day': today, 'minutes': -5, 'reason': 'TEST shorten'})
    LD._now['until'] = 0
    st_anon = await T.client().get('/api/live/status')
    st_stu = await capped.get('/api/live/status')
    check('fix 1: the extension bumps deadline_v on the public status (0 → 1); the answer is the same signed in or not, public max-age 5, no cookie',
          body(st_anon)['deadline_v'] == 1 and json.loads(st_anon.text)['data'] == json.loads(st_stu.text)['data'] and st_anon.headers.get('cache-control') == 'public, max-age=5'
          and 'set-cookie' not in st_anon.headers, (body(st_anon), body(st_stu), st_anon.headers.get('cache-control')))
    stat = body(await capped.get(f"/api/attempts/{ca['id']}/status"))
    check('fix 1: the cheap status read an open player re-checks gives the student the moved deadline (no reload)', abs(stat['deadline'] - before['deadline'] - 900) < 1 and stat['status'] == 'active', stat)
    check('JRN-495: +15 moves today\'s last start and close by 900 s, the close-capped attempt gets 900 s more, another day is untouched, never shorter (−5 → 422)',
          r.status_code == 200 and abs(w2['last_start_at'] - live_w['last_start_at'] - 900) < 1 and abs(w2['closes_at'] - live_w['closes_at'] - 900) < 1
          and before['deadline'] <= live_w['closes_at'] + 1 and abs(after['deadline'] - before['deadline'] - 900) < 1 and abs(after['competition_end'] - before['competition_end'] - 900) < 1
          and other_before == other_after and neg.status_code == 422, (r.text[:160], before, after, neg.status_code))
    from tejas.db import audits
    check('JRN-495: the extension is audited with its reason', await audits.count_documents({'action': 'Live day window extended', 'detail': {'$regex': 'dheema'}}) == 1)

    # JRN-496: integrity, clean then one injected mismatch; read-only
    for x in (stu,):
        pass
    for _ in range(60):
        if not await H.TDB.tejas_attempts.count_documents({'set_id': sid, 'status': 'completed', 'grading_status': {'$ne': 'ready'}}):
            break
        await asyncio.sleep(0.5)

    async def fingerprint():
        h = hashlib.sha256()
        for coll in ('tejas_attempts', 'tejas_ledgers'):
            async for x in H.TDB[coll].find({}, {'_id': 0}).sort('id', 1):
                h.update(json.dumps(x, sort_keys=True, default=str).encode())
        return h.hexdigest()
    fp = await fingerprint()
    r = await own.post('/api/admin/live-day/integrity', json={'day': today})
    clean = body(r)
    fp2 = await fingerprint()
    victim = await H.TDB.tejas_attempts.find_one({'set_id': sid, 'status': 'completed', 'grading_status': 'ready'}, {'id': 1, 'answers': 1})
    qid = next(k for k, v in victim['answers'].items() if v.get('normalized_value'))
    await H.TDB.tejas_attempts.update_one({'id': victim['id']}, {'$set': {f'answers.{qid}.normalized_value': 'D' if victim['answers'][qid]['normalized_value'] != 'D' else 'A'}})
    dirty = body(await own.post('/api/admin/live-day/integrity', json={'day': today}))
    check('JRN-496: clean data → 0 mismatches; the check changed nothing (attempts + results hash the same)', clean['count'] == 0 and clean['checked'] >= 3 and fp == fp2, (clean, fp == fp2))
    check('JRN-496: one injected answer change → exactly that one listed', dirty['count'] == 1 and dirty['mismatches'][0]['attempt_id'] == victim['id'] and dirty['mismatches'][0]['kind'] == 'answers_differ', dirty)

    # JRN-497: email pending, in-app alerts
    r = await own.put('/api/admin/live-day/switch', json={'name': 'email', 'on': True})
    check('JRN-497 / REQ-559: email alerts cannot be turned on (pending, no email channel); nothing is sent', r.status_code == 409 and 'pending' in words(r), r.text[:200])
    fake = {'method': 'GET', 'route': type('R', (), {'path': '/api/TEST/boom'})()}
    for _ in range(12):
        LC.note(fake, 500, 1.5)
    LD._dash.clear()
    d = body(await own.get('/api/admin/live-day'))
    check('JRN-497: in-app alerts show the errors, and the path is named with its errors and slow count',
          any('Errors badh rahe hain' in a['text'] for a in d['alerts']) and any(p['path'] == '/api/TEST/boom' and p['errors'] == 12 and p['slow'] == 12 for p in d['numbers']['paths']),
          (d['alerts'], d['numbers']['paths'][:3]))

    # fix 3: "Sab theek": every switch Off and the banner cleared, audited; the extension stays
    for k in ('starts', 'pdf', 'board'):
        await flip(own, k, True)
    await own.put('/api/admin/live-day/banner', json={'text': 'TEST banner'})
    r = await own.post('/api/admin/live-day/all-clear', json={})
    LD._now['until'] = 0
    st = body(await stu.get('/api/live/status'))
    ext_left = await H.TDB.tejas_live_day.find_one({'_id': 'ext:' + today})
    from tejas.db import audits as _aud
    rows = await _aud.count_documents({'action': 'Live day all clear'})
    check('fix 3: "Sab theek" turns every switch Off and clears the banner in one audited step; the +15 extension stays',
          r.status_code == 200 and not any(st[k] for k in ('starts', 'pdf', 'share', 'analysis', 'board')) and st['banner'] is None and rows == 1
          and ext_left and ext_left['minutes'] == 15 and set(body(r)['was']) == {'Naye start roko', 'PDF roko', 'Board baad mein', 'Banner'}, (body(r), st, rows))

    # Q-53: the dashboard's own counts against this script's
    mine = {'starts': 5, 'saves': 4, 'submits': 2}   # starts: early, done, early again while paused (its own key), late (after Off), capped; saves: 2 batches early + 1 single + 1 batch done; submits: done, early
    got = {k: sum(m[k] for m in d['numbers']['minutes']) for k in mine}
    check('Q-53: the dashboard counts starts / saves / submits exactly as this script made them', got == mine, (got, mine))
    REPORT['dashboard'] = {'in_test': d['in_test'], 'queues': d['queues'], 'cache': d['numbers']['cache'], 'workers': d['numbers']['workers']}
    check('JRN-489: the dashboard shows students in a test now, queues, cache hits, backup words and the late-start rule',
          d['in_test'] >= 2 and 'grade' in d['queues'] and set(d['numbers']['cache']) == {'pack', 'board', 'public'} and d['backup']['words'] == 'Platform se nahi milta'
          and 'niyam nahi badla' in d['late_start']['words'], {k: d[k] for k in ('in_test', 'queues', 'backup')})
    t0 = time.process_time()
    for _ in range(20):
        LD._dash.clear()
        await own.get('/api/admin/live-day')
    REPORT['dashboard_cpu_ms'] = round((time.process_time() - t0) / 20 * 1000, 2)
    check('S: one dashboard read costs under 30 ms CPU (polled every 10 s: ≤ 0.3 % of one core)', REPORT['dashboard_cpu_ms'] < 30, REPORT['dashboard_cpu_ms'])
    REPORT['late_attempt'] = late_aid


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc()
        check('no crash', False, repr(e))
    finally:
        exam_site.SITE['live_day'] = True
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
    print('LIVE98', json.dumps(REPORT, default=str))
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
