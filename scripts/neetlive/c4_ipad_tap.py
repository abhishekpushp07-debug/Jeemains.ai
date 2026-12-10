"""TEST-ONLY (NeetLive Phase 24, C4 root cause): iPad-sized touch tap on option A in the player (Chromium, 834×1194, has_touch, Mac UA as the
iOS walk uses) through the NEET bridge. Reports what element sits under the tile centre, whether the tap selects A, and whether it survives a reload."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, API, B  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'


async def main():
    out = {}
    async with async_playwright() as pw:
        br = await getattr(pw, os.environ.get('C4_ENGINE', 'chromium')).launch()   # C4_ENGINE=webkit: the Safari engine the iOS walk uses
        ctx = await br.new_context(viewport={'width': 834, 'height': 1194}, has_touch=True, is_mobile=False, user_agent=UA)
        await ctx.add_init_script("Object.defineProperty(navigator, 'maxTouchPoints', {get: () => 5})")

        async def to_bridge(route):
            req = route.request
            if not req.url.startswith(BASE):
                return await route.fallback()
            hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
            hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
            resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd)
            for h in resp.headers_array:
                if h['name'].lower() == 'set-cookie':
                    n, _, rest = h['value'].partition('='); v = rest.split(';', 1)[0]
                    if v and 'max-age=0' not in h['value'].lower():
                        await ctx.add_cookies([{'name': n.strip(), 'value': v, 'url': BASE}])
            await route.fulfill(response=resp)
        await ctx.route('**/api/**', to_bridge)
        pg = await ctx.new_page()
        await pg.goto(BASE + '/about', wait_until='domcontentloaded')
        await api(pg, '/api/auth/phone', {'phone': B['phones'][6], 'pin': B['pin']}, 'POST')
        sid = B['n180']
        await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
        aid = unwrap(await api(pg, f'/api/sets/{sid}/start', {'start_key': 'c4-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')).get('id')
        await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
        if await pg.locator('[data-testid=get-ready-begin]').count():
            await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
        await pg.wait_for_selector('[data-testid=player-option-A]', state='attached', timeout=30000)
        tile = pg.get_by_test_id('player-option-A').locator('xpath=..')
        await tile.evaluate("e => e.scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(400)
        b = await tile.bounding_box(); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
        out['under_centre'] = await pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e ? (e.dataset.testid || e.className || e.tagName) + ' in ' + (e.closest('label') ? 'label' : 'no-label') : null }", [x, y])
        await pg.touchscreen.tap(x, y); await pg.wait_for_timeout(1500)
        out['tap_selects_A'] = await pg.get_by_test_id('player-option-A').is_checked()
        await pg.reload(wait_until='networkidle'); await pg.wait_for_selector('[data-testid=player-option-A]', state='attached', timeout=30000); await pg.wait_for_timeout(800)
        out['after_reload_A'] = await pg.get_by_test_id('player-option-A').is_checked()
        out['errors'] = []
        await br.close()
    out['engine'] = os.environ.get('C4_ENGINE', 'chromium')
    print(json.dumps(out))


asyncio.run(main())
