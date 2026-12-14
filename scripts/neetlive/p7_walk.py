"""TEST-ONLY (NeetLive Phase 7, JRN-72/73/75): preview walk. Rank / Dream / Mission try-again at 340/390/1440; no QUIZ / Rapid
Fire entry on landing, Home, series hub, Mission (390, 1440); Android visitor gets the website. Prints counts only."""
import asyncio, json
from urllib.parse import urlparse
from dotenv import dotenv_values
from playwright.async_api import async_playwright

B = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
RF = ('[data-testid="bottom-tab-rapid-fire"], [data-testid="home-for-you-rapid-fire"], [data-testid="home-rapid-fire-card"], '
      '[data-testid="results-rapid-fire"], .quiz-orb, .rapid-fire-mark, a[href*="arena"]')
TRY = ('Retry dabao', 'dobara try karo', 'Thodi der', 'load nahi hua', 'Retry', 'Dobara')
ANDROID = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36'
OUT = {'screens': [], 'quiz': [], 'unexpected_console': []}


async def ctx(b, w, ua=None):
    c = await b.new_context(viewport={'width': w, 'height': 900}, **({'user_agent': ua} if ua else {}))
    pg = await c.new_page()
    errs = []
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:120]))
    return c, pg, errs


async def signin(pg):
    await pg.goto(B + '/', wait_until='networkidle')
    await pg.evaluate("p=>fetch('/api/auth/phone',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:p,pin:'4821'})}).then(r=>r.status)", '6000000921')


async def look(pg, name, w, errs, want_try):
    await pg.wait_for_timeout(2500)
    body = await pg.inner_text('body')
    item = {'screen': name, 'w': w, 'chars': len(body), 'try_again': any(t in body for t in TRY) or await pg.locator('[data-testid$="-error"]:visible').count() > 0, 'rapid_marks': await pg.locator(RF).count()}
    if want_try:
        OUT['screens'].append(item)
    else:
        OUT['quiz'].append(item)
    await pg.screenshot(path=f'/root/p2/p7_walk/{name}_{w}.jpg', type='jpeg', quality=45)
    OUT['unexpected_console'] += [f'{name}@{w}: {e}' for e in errs if '503' not in e]
    errs.clear()


async def main():
    import os
    os.makedirs('/root/p2/p7_walk', exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for w in (340, 390, 1440):
            c, pg, errs = await ctx(b, w)
            await signin(pg); errs.clear()
            for tool in ('college', 'dream'):
                await pg.goto(B + '/rank', wait_until='networkidle')
                await pg.locator(f'[data-testid="rank-tool-{tool}"]').click(timeout=8000)
                await look(pg, 'rank_' + tool, w, errs, True)
            await pg.goto(B + '/mission', wait_until='networkidle'); await look(pg, 'mission', w, errs, True)
            if w in (390, 1440):
                for path, name in (('/home', 'home'), ('/series/all-india-jee', 'series'), ('/my-tests', 'my_tests')):
                    await pg.goto(B + path, wait_until='networkidle'); await look(pg, name, w, errs, False)
            await c.close()
            if w in (390, 1440):
                c, pg, errs = await ctx(b, w)
                await pg.goto(B + '/', wait_until='networkidle'); await look(pg, 'landing', w, errs, False); await c.close()
        c, pg, errs = await ctx(b, 390, ANDROID)
        await pg.goto(B + '/', wait_until='networkidle'); await pg.wait_for_timeout(2500)
        OUT['android'] = {'path': urlparse(pg.url).path, 'glimpse': await pg.locator('[data-testid="glimpse-to-play"]').count(),
                          'landing_testids': await pg.locator('[data-testid]').count()}
        await c.close(); await b.close()
    print(json.dumps(OUT))


asyncio.run(main())
