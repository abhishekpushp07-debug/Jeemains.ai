import asyncio, sys
sys.path.insert(0, '/app/backend/tests')
from playwright.async_api import async_playwright
import signin_walk_kit as K
from signin_walk_kit import BASE, open_dev, say, sign_in, total
from ui_no_ai_words1208 import SEEN, found
K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.PHONE, True)
async def main():
    async with async_playwright() as pw:
        for name in ('chrome_340', 'android_phone', 'laptop'):
            br, ctx, page = await open_dev(pw, name)
            await sign_in(page)
            await page.goto(BASE + '/mission', wait_until='domcontentloaded')
            card = page.get_by_test_id('mission-card'); await card.wait_for(timeout=30000); await page.wait_for_timeout(1500)
            t = await card.inner_text(); body = await page.inner_text('body')
            say(f'{name} mission ribbon 100% MADE BY ASTRA', '100% MADE BY ASTRA' in t.upper(), t[:200])
            say(f'{name} mission letter text', 'Maine ise apne kharche par, bahut mehnat se banaya hai.' in t, t[:200])
            say(f'{name} mission disclaimer says 100% made by Astra', '“100% made by Astra”' in body)
            hit = found(await page.evaluate(SEEN)); say(f'{name} mission signed in no AI', not hit, hit[:3])
            r = await page.evaluate("() => { const c = document.querySelector('[data-testid=mission-card]').getBoundingClientRect(); const rb = document.querySelector('.ms-ribbon span').getBoundingClientRect(); const l = document.querySelector('.ms-letter p'); return {sw: document.documentElement.scrollWidth - innerWidth, letterClip: l.scrollWidth > l.clientWidth + 1, ribbonW: rb.width, ribbonText: document.querySelector('.ms-ribbon span').scrollWidth}; }")
            print(name, r)
            await card.scroll_into_view_if_needed(); await page.screenshot(path=f'/app/.screenshots/t1_noai/{name}_mission_card.png', quality=40, type='jpeg')
            await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.wait_for_timeout(2500)
            rib = page.locator('.pc-ribbon').first
            if await rib.count():
                await rib.scroll_into_view_if_needed(); await page.screenshot(path=f'/app/.screenshots/t1_noai/{name}_coming_soon.png', quality=40, type='jpeg')
            await br.close()
    total()
asyncio.run(main())
