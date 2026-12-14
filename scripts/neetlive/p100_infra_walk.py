"""TEST-ONLY Phase 100 N / O / W (REQ-580/581): Super Admin › Infra in a real browser, own disposable DB + own worker + own bundle
(p95_calm.ensure_build). 340 / 390 / 1440 × light / dark with no infra env ("not set" everywhere); a student sees no Infra page (API 403);
then the worker restarted with a local redis-server stand-in for REDIS_URL + QUEUE_URL ("connected"), the stand-in killed ("fallback" on the
card and the alert on Live day). No secret value on any screen; no console errors; no sideways scroll.
Run: cd /app/backend && python ../scripts/neetlive/p100_infra_walk.py       Screens: /root/p2/p100_infra_out/"""
import asyncio, json, os, random, subprocess, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p95_calm as C  # noqa: E402

W = C.W
OUT = '/root/p2/p100_infra_out'
IDS = ['infra-page', 'infra-piece-shared_cache', 'infra-piece-cdn', 'infra-piece-queue', 'infra-piece-mongo', 'infra-piece-object_storage']
PASS = 'TESTSECRET' + str(random.randint(10 ** 8, 10 ** 9))


def worker(script, env):
    p = subprocess.Popen([sys.executable, '-u', script, '--worker', str(W.APORT)], env=env, cwd='/app/backend', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import urllib.request
    for _ in range(200):
        try:
            if urllib.request.urlopen(f'{W.API}/api/health', timeout=2).status == 200:
                return p
        except Exception:  # noqa: BLE001
            time.sleep(0.25)
    return p


async def main():
    from playwright.async_api import async_playwright
    C.ensure_build(); os.makedirs(OUT, exist_ok=True)
    H, proc = await W.own_backend()
    import bcrypt
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, rows, bad, redis = f'http://127.0.0.1:{W.PORT}', [], [], None
    email, pw = f'qa100-{uuid.uuid4().hex[:6]}@example.com', 'Qa100!' + uuid.uuid4().hex[:10]
    await H.TDB.tejas_users.insert_one({'id': str(uuid.uuid4()), 'name': 'QA100 owner', 'email': email, 'role': 'owner', 'credential_generation': 0,
                                       'password_hash': bcrypt.hashpw(pw.encode(), bcrypt.gensalt(4)).decode(), 'created_at': time.time()})
    import book_publishing_iso170 as T
    phone = '93' + str(uuid.uuid4().int)[:8]
    assert (await T.client().post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
    try:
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

            async def infra(wd, scheme, tag, want):
                ctx, pg, errs = await page(wd, scheme, 'owner')
                await pg.goto('/super-admin/infra', wait_until='domcontentloaded')
                try:
                    await pg.get_by_test_id('infra-page').wait_for(timeout=30000); ok = True
                except Exception:  # noqa: BLE001
                    ok = False
                missing = [t for t in IDS if not await pg.get_by_test_id(t).count()]
                states = {k: (await pg.get_by_test_id(f'infra-state-{k}').inner_text()) if ok else '' for k in ('shared_cache', 'queue', 'cdn')}
                html = await pg.content()
                wide = await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
                await pg.screenshot(path=f'{OUT}/infra_{tag}_{wd}_{scheme}.png', full_page=True)
                good = ok and not missing and not errs and not wide and PASS not in html and all(want[k] in states[k] for k in want)
                rows.append({'screen': f'owner infra {tag} {wd} {scheme}', 'ok': good, 'missing': missing, 'states': states, 'sideways_scroll': wide, 'console': errs})
                await ctx.close()

            for wd, scheme in ((340, 'light'), (340, 'dark'), (390, 'light'), (390, 'dark'), (1440, 'light'), (1440, 'dark')):
                await infra(wd, scheme, 'notset', {'shared_cache': 'Not set', 'queue': 'Not set', 'cdn': 'Not set'})
            ctx, pg, errs = await page(390, 'light', phone)
            await pg.goto('/super-admin/infra', wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
            r = await ctx.request.get('/api/admin/infra')
            rows.append({'screen': 'student at the Infra page', 'ok': not await pg.get_by_test_id('infra-page').count() and r.status == 403, 'api': r.status})
            await ctx.close()

            port = random.randint(20000, 40000)
            redis = subprocess.Popen(['redis-server', '--port', str(port), '--requirepass', PASS, '--save', '', '--appendonly', 'no'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(0.6)
            proc.terminate(); proc.wait(10)
            proc = worker('tests/infra_rehearsal100.py', {**os.environ, 'REDIS_URL': f'redis://:{PASS}@127.0.0.1:{port}/0', 'QUEUE_URL': f'redis://:{PASS}@127.0.0.1:{port}/1'})
            for wd, scheme in ((390, 'light'), (1440, 'dark')):
                await infra(wd, scheme, 'connected', {'shared_cache': 'Connected', 'queue': 'Connected'})
            redis.terminate(); redis.wait(5); redis = None
            for wd, scheme in ((390, 'dark'), (1440, 'light')):
                await infra(wd, scheme, 'fallback', {'shared_cache': 'Fallback', 'queue': 'Fallback'})
            ctx, pg, errs = await page(1440, 'light', 'owner')
            await pg.goto('/super-admin/live-day', wait_until='domcontentloaded')
            try:
                await pg.get_by_test_id('live-alerts').wait_for(timeout=30000)
                txt = await pg.get_by_test_id('live-alerts').inner_text()
            except Exception:  # noqa: BLE001
                txt = ''
            await pg.screenshot(path=f'{OUT}/liveday_alert_1440_light.png', full_page=True)
            rows.append({'screen': 'owner Live day alert (fallback) 1440 light', 'ok': 'fallback chal raha hai' in txt and 'shared_cache' in txt and not errs, 'console': errs})
            await ctx.close()
            await br.close()
    finally:
        if redis:
            redis.terminate()
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('disposable DB dropped', H.TEST_DB)
    for r in rows:
        print(json.dumps(r)[:400], flush=True)
        if not r['ok']:
            bad.append(r['screen'])
    print(f'INFRA WALK P100 screens {len(rows)} problems {len(bad)} · {"PASS" if not bad and len(rows) == 12 else "FAIL"}', bad)


if __name__ == '__main__':
    asyncio.run(main())
