"""TEST-ONLY owner change 12 Dec ("icon to dikhna hi chahiye"): the Student Choice tile on Home, closed and open, at 340 / 390 / 1440 × light / dark.
Own disposable DB + own worker (p92_weight.own_backend), the production build in /tmp/p92_build (or --build-dir). Never the preview's data.
Closed: the tile shows, says "jaldi khulega", and a tap opens /choice with the closed card. Open (pick On): the tile shows without the hint,
and a tap opens the chooser. Neither state logs a console error (the Home no longer asks the bank).
Run: cd /app/backend && python ../scripts/neetlive/choice_tile_walk.py   → screenshots in /tmp/choice_tile/"""
import asyncio, json, os, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p92_weight as W  # noqa: E402

SHOTS = '/tmp/choice_tile'
MODES = [(340, 760, 'light'), (340, 760, 'dark'), (390, 844, 'light'), (390, 844, 'dark'), (1440, 900, 'light'), (1440, 900, 'dark')]


async def main():
    from playwright.async_api import async_playwright
    H, proc = await W.own_backend()
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.makedirs(SHOTS, exist_ok=True)
    bad, rows = [], []
    base = f'http://127.0.0.1:{W.PORT}'
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            api = await br.new_context(base_url=base)
            r = await api.request.post('/api/auth/phone/signup', data={**W.STUDENT, 'confirm_pin': W.STUDENT['pin']}); assert r.status == 200
            state = await api.storage_state(); await api.close()
            for phase in ('closed', 'open'):
                if phase == 'open':
                    await H.TDB.tejas_choice_settings.update_one({'_id': 'neet-ug'}, {'$set': {'pick': True}}, upsert=True)
                    await asyncio.sleep(16)   # the settings cache lives 15 s
                for w, h, theme in MODES:
                    ctx = await br.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 800, has_touch=w < 800, storage_state=state, color_scheme=theme, base_url=base)
                    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
                    pg = await ctx.new_page(); errs = []
                    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
                    await pg.goto('/home', wait_until='networkidle')
                    tile = pg.locator('[data-testid=exam-home-exam-card-student-choice]')
                    await tile.wait_for(timeout=20000); await pg.wait_for_timeout(800)
                    await tile.scroll_into_view_if_needed()
                    text = (await tile.inner_text()).lower()
                    name = f'{SHOTS}/{phase}_{w}_{theme}.png'
                    await tile.screenshot(path=name)
                    hint_ok = ('jaldi khulega' in text) == (phase == 'closed')
                    await tile.click()
                    await pg.wait_for_url('**/choice**', timeout=15000)
                    target = '[data-testid=choice-closed]' if phase == 'closed' else '[data-testid=choice-page]'
                    landed = await pg.locator(target).count() > 0 or (await pg.wait_for_selector(target, timeout=15000)) is not None
                    if phase == 'open':
                        landed = landed and not await pg.locator('[data-testid=choice-closed]').count()
                    await pg.screenshot(path=f'{SHOTS}/{phase}_{w}_{theme}_tap.png')
                    row = {'phase': phase, 'mode': f'{w} {theme}', 'tile': True, 'hint_ok': hint_ok, 'tap_ok': landed, 'console_errors': errs, 'text': text[:60]}
                    rows.append(row)
                    if not (hint_ok and landed) or errs:
                        bad.append(row)
                    print(json.dumps(row), flush=True)
                    await ctx.close()
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
    json.dump(rows, open('/app/memory/neetlive/CHOICE_TILE_WALK.json', 'w'), indent=1)
    print(f'CHOICE TILE WALK screens {len(rows)} problems {len(bad)} · {"PASS" if not bad else "FAIL"}')


if __name__ == '__main__':
    asyncio.run(main())
