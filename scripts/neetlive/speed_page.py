"""TEST-ONLY (NeetLive Phase 4): first load of the signed-out landing at 390 px on the preview (3 trials, fresh context each),
plus the JS files the page loads (dev server, uncompressed bytes). Writes /root/p2/speed_page.json."""
import asyncio, json, time
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')


async def main():
    res = {'trials_ms': [], 'js': {}}
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for i in range(3):
            ctx = await br.new_context(viewport={'width': 390, 'height': 800})
            page = await ctx.new_page(); js = {}

            async def on_resp(r):
                if r.url.split('?')[0].endswith('.js') and r.url.startswith(BASE):
                    try:
                        js[r.url.replace(BASE, '')] = len(await r.body())
                    except Exception:  # noqa: BLE001
                        pass
            page.on('response', lambda r: asyncio.ensure_future(on_resp(r)))
            t = time.perf_counter()
            await page.goto(f'{BASE}/?speed={i}', wait_until='commit')
            await page.wait_for_selector('[data-testid="landing-hero-heading"]', state='visible', timeout=30000)
            res['trials_ms'].append(round((time.perf_counter() - t) * 1000))
            await page.wait_for_load_state('networkidle')
            res['js'] = js or res['js']
            await ctx.close()
        await br.close()
    res['median_ms'] = sorted(res['trials_ms'])[1]
    json.dump(res, open('/root/p2/speed_page.json', 'w'), indent=1); print(json.dumps(res)[:1500])


asyncio.run(main())
