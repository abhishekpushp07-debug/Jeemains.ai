"""TEST-ONLY Phase 98 fix 1 (REQ-556 / JRN-495): an open test picks up an extended day without a reload. Own disposable DB + own worker +
own bundle (p95_calm.ensure_build, from the current sources), a real browser.
A · extension: a series-day test with about 2 minutes left; the owner extends the day +15; the student never reloads → the timer jumps by about
    15 minutes within ≤ 30 s (the live-day status poll), nothing is submitted when the old time passes, answers keep saving, a later submit works
    and grading is normal.
B · no extension (another day): the timer runs out exactly as before: the server closes the attempt (time_limit) and the result opens.
Run: cd /app/backend && python ../scripts/neetlive/p98_extend_walk.py        Screens: /root/p2/p98_live_out/extend_*.png"""
import asyncio, json, os, re, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p95_calm as C  # noqa: E402

W = C.W
OUT = '/root/p2/p98_live_out'


def secs(text):
    parts = [int(x) for x in re.findall(r'\d+', text or '')]
    return sum(v * 60 ** i for i, v in enumerate(reversed(parts))) if parts else None


def data(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def main():
    from playwright.async_api import async_playwright
    C.ensure_build(); os.makedirs(OUT, exist_ok=True)
    H, proc = await W.own_backend()
    import bcrypt
    import book_publishing_iso170 as T
    from tejas.series_const import ID as SERIES
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, rows = f'http://127.0.0.1:{W.PORT}', []
    email, pw = f'qa98x-{uuid.uuid4().hex[:6]}@example.com', 'Qa98!' + uuid.uuid4().hex[:10]
    await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'QA98 owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                       'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
    own = T.client(); assert (await own.post('/api/auth/login', json={'email': email, 'password': pw})).status_code == 200
    mock = await H.TDB.tejas_sets.find_one({'id': W.MOCK}, {'_id': 0})

    async def day_set(day, left):
        t = time.time()
        w = {'opens_at': t - 3600, 'last_start_at': t + left - 30, 'closes_at': t + left, 'archive_at': t + 7200}
        s = {**mock, 'id': 'TEST_P98X_' + uuid.uuid4().hex[:8], 'title': 'TEST P98 extend ' + day, 'series_id': SERIES, 'series_date': day,
             'series_window': w, 'start_at': w['opens_at'], 'end_at': w['closes_at'], 'live_enabled': True}
        await H.TDB.tejas_sets.insert_one(s)
        return s['id'], [q for q in s['questions'] if q.get('type', 'mcq') == 'mcq']

    async def sitter(sid):
        phone = '93' + str(uuid.uuid4().int)[:8]; c = T.client()
        assert (await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
        await c.post(f'/api/sets/{sid}/preflight', json={})
        r = await c.post(f'/api/sets/{sid}/start', json={'start_key': 'p98x-' + uuid.uuid4().hex[:8], 'device_checked': True})
        assert r.status_code == 200, r.text[:300]
        return phone, data(r)

    t0 = time.time()
    day_a, day_b = time.strftime('%Y-%m-%d', time.gmtime(t0 + 19800)), time.strftime('%Y-%m-%d', time.gmtime(t0 + 19800 + 3 * 86400))
    sid_a, qa = await day_set(day_a, 120)
    sid_b, _ = await day_set(day_b, 75)
    phone_a, att_a = await sitter(sid_a)
    phone_b, att_b = await sitter(sid_b)
    phone_c, att_c = await sitter(sid_a)   # C: the same extended day, but its live-day poll is blocked → the zero-time re-check must save it
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()

            async def page(phone, wd):
                ctx = await br.new_context(viewport={'width': wd, 'height': 860}, base_url=base)
                await ctx.request.post('/api/auth/phone', data={'phone': phone, 'pin': '8261'})
                pg = await ctx.new_page(); errs = []
                pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
                pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)[:160]))
                return ctx, pg, errs
            ca, pa, ea = await page(phone_a, 1280)
            cb, pb, eb = await page(phone_b, 390)
            cc, pc, ec = await page(phone_c, 390)
            await pc.route('**/api/live/status*', lambda route: route.abort())
            await pc.goto(f"/attempts/{att_c['id']}", wait_until='domcontentloaded')
            await pa.goto(f"/attempts/{att_a['id']}", wait_until='domcontentloaded')
            await pb.goto(f"/attempts/{att_b['id']}", wait_until='domcontentloaded')
            await pa.get_by_test_id('player-timer').wait_for(timeout=40000)
            await pb.get_by_test_id('player-timer').wait_for(timeout=40000)
            await pa.get_by_test_id('player-option-' + 'A').first.click()
            left0 = secs(await pa.get_by_test_id('player-timer').inner_text())
            await pa.screenshot(path=f'{OUT}/extend_before_1280.png')
            r = await own.post('/api/admin/live-day/extend', json={'day': day_a, 'minutes': 15, 'reason': 'TEST P98: the old timer must not end the test'})
            assert r.status_code == 200, r.text[:300]
            t_ext, jumped, left1 = time.time(), None, None
            while time.time() - t_ext < 40:
                left1 = secs(await pa.get_by_test_id('player-timer').inner_text())
                if left1 and left1 > 15 * 60:
                    jumped = round(time.time() - t_ext, 1); break
                await asyncio.sleep(1)
            await pa.screenshot(path=f'{OUT}/extend_jumped_1280.png')
            rows.append({'row': 'A1 the timer jumps by ~15 min without a reload within ≤ 30 s', 'ok': jumped is not None and jumped <= 30, 'before_s': left0, 'after_s': left1, 'seconds_to_jump': jumped})
            # B: no extension → the timer ends exactly as before
            t_b, opened = time.time(), False
            while time.time() - t_b < 120:
                if '/results/' in pb.url:
                    opened = True; break
                await asyncio.sleep(1)
            ab = await H.TDB.tejas_attempts.find_one({'id': att_b['id']}, {'status': 1, 'submit_reason': 1, 'end_reason': 1, 'grading_status': 1})
            await pb.screenshot(path=f'{OUT}/extend_none_result_390.png')
            rows.append({'row': 'B no extension: the timer runs out, the server closes it (time_limit) and the result opens, as before',
                         'ok': opened and ab['status'] == 'completed', 'url': pb.url[-40:], 'attempt': {k: v for k, v in ab.items() if k != '_id'}})
            # C: no poll reached it; at the old zero the one server re-check moves the timer on, nothing is submitted
            while time.time() < att_c['deadline'] + 12:
                await asyncio.sleep(1)
            left_c = secs(await pc.get_by_test_id('player-timer').inner_text())
            sc = await H.TDB.tejas_attempts.find_one({'id': att_c['id']}, {'status': 1})
            await pc.screenshot(path=f'{OUT}/extend_zero_recheck_390.png')
            rows.append({'row': 'C poll blocked: at the old zero the server re-check moves the timer on (> 13 min), the test stays open, nothing submitted',
                         'ok': left_c is not None and left_c > 13 * 60 and sc['status'] == 'active' and '/attempts/' in pc.url, 'left_s': left_c, 'status': sc['status']})
            await cc.close()
            # A: past the old deadline the test is still open and saving
            while time.time() < att_a['deadline'] + 15:
                await asyncio.sleep(2)
            still = await H.TDB.tejas_attempts.find_one({'id': att_a['id']}, {'status': 1, 'deadline': 1})
            await pa.evaluate('document.activeElement && document.activeElement.blur()')
            await pa.keyboard.press('ArrowRight'); await pa.wait_for_timeout(600)
            await pa.get_by_test_id('player-option-B').first.click()
            await pa.wait_for_timeout(4000)
            a2 = await H.TDB.tejas_attempts.find_one({'id': att_a['id']}, {'answers': 1})
            saved = sum(1 for v in (a2.get('answers') or {}).values() if v.get('normalized_value'))
            rows.append({'row': 'A2 15 s past the old deadline: still open on the page and in the DB, and a new answer saves (2 kept)',
                         'ok': still['status'] == 'active' and '/attempts/' in pa.url and saved == 2 and still['deadline'] > att_a['deadline'] + 800,
                         'status': still['status'], 'saved': saved, 'deadline_moved_s': round(still['deadline'] - att_a['deadline'])})
            await pa.get_by_test_id('player-submit-button').click()
            await pa.get_by_test_id('confirm-accept').click()
            await pa.wait_for_url('**/results/**', timeout=40000)
            for _ in range(60):
                a3 = await H.TDB.tejas_attempts.find_one({'id': att_a['id']}, {'status': 1, 'grading_status': 1, 'summary.attempted': 1, 'submit_reason': 1})
                if a3.get('grading_status') == 'ready':
                    break
                await asyncio.sleep(1)
            await pa.screenshot(path=f'{OUT}/extend_submitted_1280.png')
            rows.append({'row': 'A3 a later submit works and grading is normal (ready, 2 attempted)', 'ok': a3['status'] == 'completed' and a3.get('grading_status') == 'ready'
                         and (a3.get('summary') or {}).get('attempted') == 2, 'attempt': {k: v for k, v in a3.items() if k != '_id'}})
            rows.append({'row': 'no console errors on the pages (C: only its blocked poll)', 'ok': not ea and not eb and not [e for e in ec if 'ERR_FAILED' not in e and 'live/status' not in e],
                         'a': ea[:3], 'b': eb[:3], 'c': ec[:3]})
            await ca.close(); await cb.close(); await br.close()
    except Exception as e:  # noqa: BLE001
        rows.append({'row': 'no crash', 'ok': False, 'error': repr(e)[:300]})
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('disposable DB dropped', H.TEST_DB)
    bad = [r['row'] for r in rows if not r['ok']]
    for r in rows:
        print(('PASS ' if r['ok'] else 'FAIL ') + json.dumps(r, default=str)[:420], flush=True)
    print(f'EXTEND WALK P98 rows {len(rows)} PASS {len(rows) - len(bad)} FAIL {len(bad)} · {"PASS" if not bad and len(rows) == 6 else "FAIL"}')


if __name__ == '__main__':
    asyncio.run(main())
