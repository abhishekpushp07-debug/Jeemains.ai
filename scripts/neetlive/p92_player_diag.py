"""TEST-ONLY Phase 92 diagnostic: the player's network waterfall (390 px, slow 4G, CPU 4×), before vs after build, same disposable backend."""
import asyncio, json, os, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p92_weight as W  # noqa: E402


async def main():
    from playwright.async_api import async_playwright
    H, proc = await W.own_backend()
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            ctx = await br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, base_url=f'http://127.0.0.1:{W.PORT}')
            await ctx.request.post('/api/auth/phone/signup', data={**W.STUDENT, 'confirm_pin': W.STUDENT['pin']})
            await ctx.request.post(f'/api/sets/{W.MOCK}/preflight', data={})
            j = await (await ctx.request.post(f'/api/sets/{W.MOCK}/start', data={'start_key': 'diag-' + uuid.uuid4().hex[:6], 'device_checked': True})).json()
            aid = (j.get('data') or j).get('id')
            for side in sys.argv[1:]:
                W.BUILD = side
                pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
                await cdp.send('Network.enable'); await cdp.send('Network.clearBrowserCache')
                await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6e6 / 8, 'uploadThroughput': 750e3 / 8})
                await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
                t0 = time.perf_counter(); await pg.goto(f'http://127.0.0.1:{W.PORT}/attempts/{aid}', wait_until='domcontentloaded')
                await pg.wait_for_selector('[data-testid="player-question-stem"]', timeout=90000); shown = round((time.perf_counter() - t0) * 1000)
                rows = await pg.evaluate("performance.getEntriesByType('resource').map(e => [Math.round(e.startTime), Math.round(e.responseEnd), e.initiatorType, e.name.replace(location.origin, '').slice(0, 90)])")
                print('==', side, 'question shown', shown)
                for r in rows:
                    print('  ', r)
                await pg.close()
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)

asyncio.run(main())
