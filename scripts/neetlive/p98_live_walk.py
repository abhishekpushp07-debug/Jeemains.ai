"""TEST-ONLY Phase 98 U / R / F / G / H (JRN-489, 491–493): the live-day screens in a real browser, own disposable DB + own worker + own bundle
(p95_calm.ensure_build: built from the current sources). Owner: Super Admin › Live day at 390 / 1440 × light / dark and the runbook; a student
sees no control room. With switches On (set by the owner, read by the worker within 5 s): the student's banner, "PDF / Share thodi der baad",
the board note, then the analysis note with the score still on screen, and the calm words on a new Start. No console errors anywhere.
Run: cd /app/backend && python ../scripts/neetlive/p98_live_walk.py       Screens: /root/p2/p98_live_out/"""
import asyncio, json, os, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p95_calm as C  # noqa: E402

W = C.W
OUT = '/root/p2/p98_live_out'
BANNER = 'Server par kaam chal raha hai, aapke answers safe hain'
OWNER_IDS = ['live-day-page', 'live-alerts', 'live-in-test', 'live-minutes', 'live-switches', 'live-banner-card', 'live-checklists', 'live-extend', 'live-integrity',
             'live-incidents', 'live-backup', 'live-late-start', 'live-cache-pack', 'live-queue-grade', 'live-runbook-link']


def data(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def main():
    from playwright.async_api import async_playwright
    C.ensure_build(); os.makedirs(OUT, exist_ok=True)
    H, proc = await W.own_backend()
    import bcrypt
    import book_publishing_iso170 as T
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, rows, bad = f'http://127.0.0.1:{W.PORT}', [], []
    email, pw = f'qa98-{uuid.uuid4().hex[:6]}@example.com', 'Qa98!' + uuid.uuid4().hex[:10]
    await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'QA98 owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                       'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
    own = T.client(); assert (await own.post('/api/auth/login', json={'email': email, 'password': pw})).status_code == 200

    async def switch(**kw):
        for k, v in kw.items():
            if k == 'banner':
                assert (await own.put('/api/admin/live-day/banner', json={'text': v})).status_code == 200
            else:
                assert (await own.put('/api/admin/live-day/switch', json={'name': k, 'on': v})).status_code == 200
        await asyncio.sleep(6)   # the worker's switch cache is at most 5 s old

    try:
        sid = W.MOCK
        qs = (await H.TDB.tejas_sets.find_one({'id': sid}, {'questions': 1}))['questions']
        phone = '93' + str(uuid.uuid4().int)[:8]; c = T.client()
        assert (await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
        await c.post(f'/api/sets/{sid}/preflight', json={})
        a = data(await c.post(f'/api/sets/{sid}/start', json={'start_key': 'p98w-' + uuid.uuid4().hex[:8], 'device_checked': True}))
        await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': [
            {'question_id': q['id'], 'value': q['answer'], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())} for q in qs[:20]]}, headers={'X-NL-Batch': '1'})
        await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
        phone2 = '93' + str(uuid.uuid4().int)[:8]
        assert (await T.client().post('/api/auth/phone/signup', json={'phone': phone2, 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
        async with async_playwright() as p:
            br = await p.chromium.launch()

            async def page(wd, scheme, who):
                ctx = await br.new_context(viewport={'width': wd, 'height': 900}, color_scheme=scheme, base_url=base)
                await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{scheme}')}}catch(e){{}}")
                if who == 'owner':
                    await ctx.request.post('/api/auth/login', data={'email': email, 'password': pw})
                else:
                    await ctx.request.post('/api/auth/phone', data={'phone': who, 'pin': '8261'})
                pg = await ctx.new_page(); errs = []
                pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
                pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)[:160]))
                return ctx, pg, errs

            async def seen(pg, tid, timeout=30000):
                try:
                    await pg.get_by_test_id(tid).first.wait_for(timeout=timeout); return True
                except Exception:  # noqa: BLE001
                    return False

            for wd, scheme in ((390, 'light'), (390, 'dark'), (1440, 'light'), (1440, 'dark')):
                ctx, pg, errs = await page(wd, scheme, 'owner')
                await pg.goto('/super-admin/live-day', wait_until='domcontentloaded')
                ok = await seen(pg, 'live-day-page')
                missing = [t for t in OWNER_IDS if not await pg.get_by_test_id(t).count()]
                wide = await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
                await pg.screenshot(path=f'{OUT}/owner_{wd}_{scheme}.png', full_page=True)
                row = {'screen': f'owner {wd} {scheme}', 'ok': ok and not missing and not errs and not wide, 'missing': missing, 'sideways_scroll': wide, 'console': errs}
                if wd == 390 and scheme == 'light':
                    await pg.get_by_test_id('live-runbook-link').click()
                    row['runbook'] = await seen(pg, 'live-runbook') and await pg.get_by_test_id('live-runbook-step-6').count() == 1
                    await pg.screenshot(path=f'{OUT}/runbook_{wd}_{scheme}.png', full_page=True)
                    row['ok'] = row['ok'] and row['runbook']
                rows.append(row); await ctx.close()

            ctx, pg, errs = await page(390, 'light', phone2)
            await pg.goto('/super-admin/live-day', wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
            r = await ctx.request.get('/api/admin/live-day')
            rows.append({'screen': 'student at the control room', 'ok': not await pg.get_by_test_id('live-day-page').count() and r.status == 403, 'api': r.status})
            await ctx.close()

            await switch(pdf=True, share=True, board=True, banner=BANNER)
            for wd, scheme in ((390, 'light'), (1440, 'dark')):
                ctx, pg, errs = await page(wd, scheme, phone)
                await pg.goto(f"/results/{a['id']}", wait_until='domcontentloaded')
                got = {t: await seen(pg, t, 40000) for t in ('live-banner', 'live-paused-pdf', 'live-paused-share', 'live-later-board')}
                text = await pg.get_by_test_id('live-banner-text').inner_text() if got['live-banner'] else ''
                dis = await pg.get_by_test_id('a2-download-report').is_disabled() and await pg.get_by_test_id('a2-share-scorecard').is_disabled()
                await pg.get_by_test_id('live-later-board').first.scroll_into_view_if_needed() if got['live-later-board'] else None
                await pg.screenshot(path=f'{OUT}/student_paused_{wd}_{scheme}.png')
                rows.append({'screen': f'student pdf/share/board paused {wd} {scheme}', 'ok': all(got.values()) and text == BANNER and dis and not errs, 'seen': got, 'disabled': dis, 'console': errs})
                await ctx.close()

            await switch(pdf=False, share=False, board=False, analysis=True, starts=True)
            ctx, pg, errs = await page(390, 'dark', phone)
            await pg.goto(f"/results/{a['id']}", wait_until='domcontentloaded')
            note = await seen(pg, 'live-later-analysis', 40000)
            score = await pg.get_by_test_id('results-summary-tiles').count() > 0
            await pg.screenshot(path=f'{OUT}/student_analysis_later_390_dark.png')
            rows.append({'screen': 'student analysis later 390 dark', 'ok': note and score and not errs, 'note': note, 'score_tiles': score, 'console': errs})
            await ctx.close()
            COMBOS = ((340, 'light'), (340, 'dark'), (390, 'light'), (390, 'dark'), (1440, 'light'), (1440, 'dark'))

            async def fresh():
                ph = '93' + str(uuid.uuid4().int)[:8]
                assert (await T.client().post('/api/auth/phone/signup', json={'phone': ph, 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
                return ph

            async def calm_start(wd, scheme, words, label, burst=0):
                ctx, pg, errs = await page(wd, scheme, await fresh())
                for _ in range(burst):   # Phase 93 N: more than 10 start asks in a minute from this student
                    await ctx.request.post(f'/api/sets/{sid}/start', data={'start_key': 'p98burst-' + uuid.uuid4().hex[:8], 'device_checked': True})
                await pg.goto(f'/sets/{sid}', wait_until='domcontentloaded')
                await pg.get_by_test_id('set-preflight-start-button').click(timeout=30000)
                note = await seen(pg, 'live-later-start', 20000)
                text = await pg.get_by_test_id('live-later-start').inner_text() if note else ''
                red = await pg.locator('.error-box').count()
                wide = await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
                await pg.screenshot(path=f'{OUT}/start_{label}_{wd}_{scheme}.png')
                cons = [e for e in errs if '429' not in e]
                rows.append({'screen': f'calm start note ({label}) {wd} {scheme}', 'ok': note and text.strip() == words and not red and not wide and '/attempts/' not in pg.url and not cons,
                             'text': text.strip()[:80], 'red_box': red, 'sideways': wide, 'console': cons})
                await ctx.close()

            for wd, scheme in COMBOS:
                await calm_start(wd, scheme, 'Naye test thodi der ke liye ruke hain. Jo test chal rahe hain, woh bilkul safe hain. Thodi der baad Start dabao.', 'paused')

            # "Sab theek": the owner's one button (asks first) turns every switch Off and clears the banner, audited
            ctx, pg, errs = await page(1440, 'light', 'owner')
            await pg.goto('/super-admin/live-day', wait_until='domcontentloaded')
            await seen(pg, 'live-all-clear')
            await pg.get_by_test_id('live-all-clear').click()
            ask = await seen(pg, 'live-all-clear-confirm', 10000)
            ask_text = await pg.get_by_test_id('live-all-clear-confirm').inner_text() if ask else ''
            await pg.screenshot(path=f'{OUT}/owner_all_clear_confirm_1440_light.png')
            await pg.get_by_test_id('live-all-clear-yes').click()
            await pg.wait_for_timeout(2500)
            st = data(await own.get('/api/admin/live-day'))
            from tejas.db import audits
            aud = await audits.count_documents({'action': 'Live day all clear'})
            states = [await pg.get_by_test_id(f'live-switch-{k}-state').inner_text() for k in ('starts', 'pdf', 'share', 'analysis', 'board')]
            rows.append({'screen': 'owner "Sab theek" 1440 light', 'ok': ask and 'Sab switch band aur banner hatayein?' in ask_text and not any(st['switches'].values())
                         and st['banner'] == '' and aud == 1 and all('Off' in x for x in states) and not errs, 'switches': st['switches'], 'banner': st['banner'], 'audit_rows': aud, 'console': errs})
            await ctx.close()
            await asyncio.sleep(6)

            for wd, scheme in COMBOS:
                await calm_start(wd, scheme, 'Thoda ruko, paper khul raha hai. Ek minute baad phir se Start dabao.', 'thoda_ruko', burst=10)

            await switch(analysis=False, starts=False, banner='')
            ctx, pg, errs = await page(390, 'light', phone)
            await pg.goto(f"/results/{a['id']}", wait_until='domcontentloaded')
            back = await seen(pg, 'a2-download-report', 40000)
            gone = not await pg.get_by_test_id('live-banner').count() and not await pg.get_by_test_id('live-paused-pdf').count()
            rows.append({'screen': 'student all Off again 390 light', 'ok': back and gone and not errs, 'analysis_back': back, 'banner_gone': gone, 'console': errs})
            await ctx.close()
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('disposable DB dropped', H.TEST_DB)
    for r in rows:
        print(json.dumps(r)[:400], flush=True)
        if not r['ok']:
            bad.append(r['screen'])
    print(f'LIVE WALK P98 screens {len(rows)} problems {len(bad)} · {"PASS" if not bad and len(rows) == 22 else "FAIL"}', bad)


if __name__ == '__main__':
    asyncio.run(main())
