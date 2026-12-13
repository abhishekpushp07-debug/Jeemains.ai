"""TEST-ONLY Phase 95 JRN-465 + JRN-466, independently runnable. One disposable NEET DB + one real app worker (127.0.0.1:8912) behind
this script's own proxy (:8790) and its own bundle (built by p95_calm.ensure_build when missing / older than the sources). Nothing on preview.
JRN-465: 200 TEST students sit a TEST paper; the owner fixes Q1's key in the browser (Key sudhaaro) and watches the regrade progress line;
         while it runs every student read is either the old result or the finished new one (never a mix); after it the corrected key is the
         default and "Original score" is one tap away (checked for all 200 by API and for one student in the browser).
JRN-466: a window closes with the device gone -> the server's own cron run submits (time_limit) and grades it; a series day: the score shows on
         submission (the series rule), the day's rank + board are sealed before release and shown after; a live exam's answers stay sealed
         (also for the summary view) until the close.
Run: cd /app/backend && python ../scripts/neetlive/p95_jrn465_466.py      Screens: /root/p2/p95_jrn_out/"""
import asyncio, os, random, re, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p95_calm as C  # noqa: E402  (its bundle: /root/p2/p95_calm_build, REACT_APP_BACKEND_URL = this script's proxy)

W = C.W
OUT = '/root/p2/p95_jrn_out'
N = int(os.environ.get('P95_JRN_STUDENTS', '200'))
ROWS = []
os.environ['WEBHOOK_CRON_SECRET'] = 'TEST-p95-cron-' + uuid.uuid4().hex   # the worker's cron door, this run only (not the real secret)


def row(name, ok, info=''):
    ROWS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + (f' · {info}' if info != '' else ''), flush=True)


def data(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def new_student(T, sid):
    phone, pin = '93' + str(uuid.uuid4().int)[:8], '8261'
    c = T.client()
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': pin, 'confirm_pin': pin})
    assert r.status_code == 200, r.text
    await c.post(f'/api/sets/{sid}/preflight', json={})
    r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'p95j-' + uuid.uuid4().hex[:10], 'device_checked': True})
    assert r.status_code == 200, r.text
    return c, phone, pin, data(r)


async def answer(c, a, items):
    for i in range(0, len(items), 60):
        r = await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': items[i:i + 60]}, headers={'X-NL-Batch': '1'})
        assert r.status_code == 200, r.text


def item(qid, v):
    return {'question_id': qid, 'value': v, 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())}


async def graded(H, aid, limit=60):
    t0 = time.time()
    while time.time() - t0 < limit:
        d = await H.TDB.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'grading_status': 1, 'summary': 1, 'status': 1, 'reason': 1})
        if d and d.get('grading_status') == 'ready' and d.get('summary'):
            return d
        await asyncio.sleep(0.2)
    return await H.TDB.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'grading_status': 1, 'summary': 1, 'status': 1, 'reason': 1})


async def quick(c, aid, version=None):
    q = '?view=summary' + (f'&score_version={version}' if version else '')
    d = data(await c.get(f'/api/attempts/{aid}/results{q}', headers={'X-NL-Result': '1'}))
    return (d.get('summary') or {}).get('score'), d.get('score_version'), d.get('change_note', '')


async def jrn465(H, T, br, base):
    from structure_iso173 import mkset
    from neet180_iso23 import paper, RULES
    import bcrypt
    sid = await mkset('P95J', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                      rules=dict(RULES), live_enabled=True, catalog_order=2)
    s = await H.TDB.tejas_sets.find_one({'id': sid})
    q1 = s['questions'][0]; old_ans = q1['answer']; new_ans = next(x for x in 'ABCD' if x != old_ans)
    studs = []
    t0 = time.time()
    for i in range(N):
        c, phone, pin, a = await new_student(T, sid)
        rnd = random.Random(i)
        items = [item(q['id'], rnd.choice('ABCD')) for q in a['questions'] if rnd.random() < 0.6]
        items = [x for x in items if x['question_id'] != q1['id']] + [item(q1['id'], (old_ans, new_ans, 'X')[i % 3])] * (i % 3 != 2)
        await answer(c, a, items)
        r = await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
        assert r.status_code in (200, 202), r.text
        studs.append({'c': c, 'aid': a['id'], 'phone': phone, 'pin': pin, 'q1': (old_ans, new_ans, None)[i % 3]})
    for st in studs:
        st['old'] = ((await graded(H, st['aid'])) or {}).get('summary', {}).get('score')
        st['new'] = st['old'] + (-5 if st['q1'] == old_ans else 5 if st['q1'] == new_ans else 0)
    row(f'JRN-465 setup: {N} TEST students sat the TEST paper and were graded', all(st['old'] is not None for st in studs), f'{time.time() - t0:.0f} s')

    pw = 'P95!' + uuid.uuid4().hex[:12]; email = f'p95-owner-{uuid.uuid4().hex[:6]}@example.com'
    await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'P95 TEST owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                        'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
    ctx = await br.new_context(viewport={'width': 1440, 'height': 900}, base_url=base)
    r = await ctx.request.post('/api/auth/login', data={'email': email, 'password': pw})
    row('the TEST owner signs in on the disposable server', r.status == 200, r.status)
    pg = await ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    await pg.goto(f'/super-admin/key/{sid}', wait_until='domcontentloaded')
    await pg.get_by_test_id('key-picker-page').wait_for(timeout=60000)
    await pg.get_by_test_id(f'key-answer-1-{new_ans}').click()
    await pg.get_by_test_id('key-note').fill('P95 TEST: Q1 key fixed')

    trace, reads, last = [], {'old': 0, 'new': 0, 'bad': []}, {}
    done = asyncio.Event()

    async def watch_job():   # the job row, as the server writes it
        while not done.is_set():
            j = await H.TDB.tejas_jobs.find_one({'kind': 'regrade', 'set_id': sid}, {'_id': 0, 'status': 1, 'regrade': 1, 'progress': 1})
            if j:
                p = (j.get('regrade') or {}); key = (j['status'], p.get('done'), p.get('total'))
                last['progress'] = j.get('progress')
                if not trace or trace[-1] != key:
                    trace.append(key)
                if j['status'] in ('done', 'failed'):
                    done.set()
            await asyncio.sleep(0.05)

    async def students_read():   # while it runs: each read is the old result or the finished new one
        sample = studs[::5]
        while not done.is_set():
            for st in sample:
                score, ver, _ = await quick(st['c'], st['aid'])
                if score == st['old'] and ver == 'original' and (st['old'] != st['new'] or True):
                    reads['old'] += 1
                elif score == st['new'] and ver not in (None, 'original'):
                    reads['new'] += 1
                else:
                    reads['bad'].append((st['aid'][:8], score, ver, st['old'], st['new']))
                if done.is_set():
                    break

    tasks = [asyncio.create_task(watch_job()), asyncio.create_task(students_read())]
    await pg.get_by_test_id('key-save').click()
    line = pg.get_by_test_id('key-regrade-progress')
    await line.wait_for(timeout=30000)
    texts, shot = [], False
    t0 = time.time()
    while time.time() - t0 < 600:
        t = (await line.inner_text()).strip()
        if not texts or texts[-1] != t:
            texts.append(t)
        if re.search(r'chal rahi hai: [1-9][0-9]* / [0-9]+', t) and not shot:   # mid-way, once the first batch is counted
            await pg.screenshot(path=f'{OUT}/owner_progress_running.png'); shot = True
        if 'poori' in t or 'ruk gayi' in t:
            break
        await asyncio.sleep(0.25)
    await pg.screenshot(path=f'{OUT}/owner_progress_done.png')
    await asyncio.wait_for(done.wait(), 120); await asyncio.gather(*tasks)
    print('OWNER LINE', texts)
    print('JOB TRACE', trace[:6], '…', trace[-2:])
    mid = [x for x in trace if x[0] == 'running' and x[1] is not None and x[2] and x[1] < x[2]]
    row('JRN-465: the job writes its progress while it runs (done < total seen), then done = total', bool(mid) and trace[-1] == ('done', N, N), f'{len(trace)} steps, last {trace[-1]}')
    row('JRN-465: the shared job.progress number is untouched (100 when done)', last.get('progress') == 100, last.get('progress'))
    row('JRN-465: the owner sees the progress line in the browser and its end', any('chal rahi hai' in t for t in texts) and texts[-1] == f'Dobara jaanch poori: {N} / {N} attempts.',
        f'{texts[0]!r} … {texts[-1]!r}; screenshot running={shot}')
    row('JRN-465: during the regrade every student read was the old result or the finished new one (never a mix, never an error)',
        not reads['bad'] and reads['old'] > 0, f"old {reads['old']}, new {reads['new']}, bad {reads['bad'][:3]}")
    finals = [(await quick(st['c'], st['aid']), await quick(st['c'], st['aid'], 'original'), st) for st in studs]
    bad = [(st['aid'][:8], d[0], o[0], st['new'], st['old']) for d, o, st in finals if d[0] != st['new'] or o[0] != st['old'] or o[1] != 'original']
    changed = sum(st['new'] != st['old'] for st in studs)
    row(f'JRN-465: after it, all {N}: the corrected key is the default score; "original" gives the old score', not bad, f'{changed} scores changed; bad {bad[:3]}')
    note_ok = all('Answer key update' in d[2] for d, o, st in finals if d[1] not in (None, 'original'))
    row('JRN-465: the default result names the change ("Answer key update …")', note_ok)

    st = next(x for x in studs if x['new'] != x['old'])
    sctx = await br.new_context(viewport={'width': 390, 'height': 844}, base_url=base)
    r = await sctx.request.post('/api/auth/phone', data={'phone': st['phone'], 'pin': st['pin']})
    sp = await sctx.new_page()
    sp.on('console', lambda m: errs.append('student: ' + m.text[:160]) if m.type == 'error' else None)
    try:
        await student_view(sp, st, r)
    except Exception:
        await sp.screenshot(path=f'{OUT}/student_failure.png'); raise
    row('JRN-465 browser: no console errors (owner + student)', not errs, errs[:2])
    await ctx.close(); await sctx.close()


async def student_view(sp, st, r):
    await sp.goto(f"/results/{st['aid']}?view=solutions", wait_until='domcontentloaded')   # the score tile shows outside the analysis tab
    tot = sp.get_by_test_id('results-score-total'); await tot.wait_for(timeout=60000)
    num = lambda t: (re.match(r'\s*(-?\d+)', t) or [None, ''])[1]  # noqa: E731
    shown_new = num(await tot.inner_text())
    note = (await sp.get_by_test_id('key-change-note').inner_text()).strip()
    await sp.screenshot(path=f'{OUT}/student_corrected_default.png', full_page=False)
    await sp.get_by_test_id('score-version-original').click()
    await sp.wait_for_url('**score_version=original**', timeout=20000)
    await sp.get_by_test_id('results-score-total').wait_for(timeout=60000)
    t0 = time.time(); shown_old = ''
    while time.time() - t0 < 30:
        shown_old = num(await sp.get_by_test_id('results-score-total').inner_text())
        if shown_old == str(st['old']):
            break
        await asyncio.sleep(0.3)
    await sp.screenshot(path=f'{OUT}/student_original_one_tap.png', full_page=False)
    row('JRN-465 browser: the student sees the corrected score by default and the original one tap away',
        r.status == 200 and shown_new == str(st['new']) and 'Answer key update' in note and shown_old == str(st['old']),
        f'default {shown_new} (expected {st["new"]}), original {shown_old} (expected {st["old"]})')


async def jrn466(H, T):
    import httpx
    from structure_iso173 import mkset
    from neet180_iso23 import paper, RULES
    from tejas import live_series as LS
    sid = await mkset('P95W', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                      rules=dict(RULES), live_enabled=True, catalog_order=3)
    # (a) the window closes with the device gone: no student request after the deadline; the platform cron's run on the worker closes it
    c, _, _, a = await new_student(T, sid)
    await answer(c, a, [item(q['id'], q_ans) for q, q_ans in zip(a['questions'][:5], 'ABCDA')])
    await H.TDB.tejas_attempts.update_one({'id': a['id']}, {'$set': {'deadline': time.time() - 1}})
    before = await H.TDB.tejas_attempts.find_one({'id': a['id']}, {'_id': 0, 'status': 1})
    rid = 'p95-jrn466-' + uuid.uuid4().hex[:8]
    async with httpx.AsyncClient(base_url=W.API, timeout=30) as w:
        r = await w.post('/api/cron/maintenance', json={'event': 'schedule.triggered', 'run_id': rid},
                         headers={'Authorization': 'Bearer ' + os.environ['WEBHOOK_CRON_SECRET'], 'X-Webhook-Id': rid})
    d = await graded(H, a['id'], 120)
    row('JRN-466: window closed, device gone -> the server submits it on its own (time_limit), no student request',
        before['status'] == 'active' and r.status_code == 200 and d['status'] == 'completed' and d.get('reason') == 'time_limit', (before['status'], r.status_code, d.get('status'), d.get('reason')))
    row('JRN-466: ... and grades the 5 saved answers', d.get('grading_status') == 'ready' and d['summary'].get('attempted') == 5, (d.get('grading_status'), (d.get('summary') or {}).get('attempted')))

    # (b) a series day before and after release (history + the day's board), and a live exam's sealed answers
    c2, _, _, a2 = await new_student(T, sid)
    await answer(c2, a2, [item(q['id'], 'A') for q in a2['questions'][:20]])
    await c2.post(f"/api/attempts/{a2['id']}/submit", json={'manual': True})
    g2 = await graded(H, a2['id'])
    await H.TDB.tejas_attempts.update_one({'id': a2['id']}, {'$set': {'series_id': LS.SERIES_ID, 'series_date': '2027-01-10', 'mode': 'series_live',
                                                                       'competition_end': time.time() + 3600}})
    comp = 'TEST_C95_' + uuid.uuid4().hex[:8]
    await H.TDB.tejas_sets.insert_one({'id': comp, 'title': 'TEST P95 day', 'exam': 'NEET UG', 'competition': True, 'questions': [{'id': 'q1'}], 'rules': {'minutes': 180},
                                       'start_at': time.time() - 7000, 'end_at': time.time() + 3600, 'live_enabled': True, 'status': 'published'})

    async def day():
        h = await c2.get('/api/series/all-india-neet/history')
        it = next((i for i in (data(h).get('items') or []) if i['id'] == a2['id']), None)
        rank = data(await c2.get(f"/api/attempts/{a2['id']}/series-rank"))
        board = data(await c2.get(f'/api/competitions/{comp}'))
        return h.status_code, it, rank, board
    code, it, rank, board = await day()
    row('JRN-466: series day before release: the score shows on submission (the series rule), the day\'s rank is sealed and its board embargoed',
        code == 200 and it and (it.get('summary') or {}).get('score') == g2['summary']['score'] and rank.get('state') == 'sealed' and rank.get('rank') is None
        and board.get('status') == 'embargoed', (code, it and it.get('status'), rank.get('state'), rank.get('rank'), board.get('status')))
    await H.TDB.tejas_attempts.update_one({'id': a2['id']}, {'$set': {'competition_end': time.time() - 1}})
    await H.TDB.tejas_sets.update_one({'id': comp}, {'$set': {'end_at': time.time() - 1}})
    code, it, rank, board = await day()
    row('JRN-466: series day after release: the rank shows (1 of 1) and the board opens',
        rank.get('state') == 'ready' and rank.get('rank') == 1 and rank.get('total') == 1 and board.get('status') != 'embargoed',
        (rank.get('state'), rank.get('rank'), rank.get('total'), board.get('status')))

    c3, _, _, a3 = await new_student(T, sid)
    await answer(c3, a3, [item(q['id'], 'B') for q in a3['questions'][:10]])
    await c3.post(f"/api/attempts/{a3['id']}/submit", json={'manual': True})
    await graded(H, a3['id'])
    await H.TDB.tejas_attempts.update_one({'id': a3['id']}, {'$set': {'competition_end': time.time() + 3600}})
    full = data(await c3.get(f"/api/attempts/{a3['id']}/results"))
    summ = data(await c3.get(f"/api/attempts/{a3['id']}/results?view=summary", headers={'X-NL-Result': '1'}))
    row('JRN-466: a live exam before its close: answers sealed, for the full result and for the summary view alike',
        full.get('status') == 'embargoed' and 'questions' not in full and summ.get('status') == 'embargoed' and 'questions' not in summ and summ.get('view') is None,
        (full.get('status'), summ.get('status'), summ.get('view')))
    await H.TDB.tejas_attempts.update_one({'id': a3['id']}, {'$set': {'competition_end': time.time() - 1}})
    full = data(await c3.get(f"/api/attempts/{a3['id']}/results"))
    row('JRN-466: after the close the full result opens', full.get('status') == 'completed' and len(full.get('questions') or []) == 180, full.get('status'))


async def main():
    from playwright.async_api import async_playwright
    C.ensure_build()
    os.makedirs(OUT, exist_ok=True)
    H, proc = await W.own_backend()
    import book_publishing_iso170 as T
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{W.PORT}'
    print('disposable DB', H.TEST_DB, flush=True)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            try:
                await jrn465(H, T, br, base)
            except Exception as e:  # noqa: BLE001
                row('JRN-465 ran to the end', False, repr(e)[:300])
            await br.close()
        try:
            await jrn466(H, T)
        except Exception as e:  # noqa: BLE001
            row('JRN-466 ran to the end', False, repr(e)[:300])
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('disposable DB dropped', H.TEST_DB)
    bad = [n for n, ok in ROWS if not ok]
    print(f'JRN465/466 P95 rows {len(ROWS)} PASS {len(ROWS) - len(bad)} FAIL {len(bad)} · {"PASS" if not bad else "FAIL"}')


if __name__ == '__main__':
    asyncio.run(main())
