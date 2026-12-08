"""TEST-ONLY (8 Dec 2026): the "before" pictures for the no-"AI"-word change, taken from the LIVE site (public pages only, signed out,
read-only: three page views per device, nothing pressed except the series "about" button). Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/no_ai_before_live.py"""
import asyncio

from playwright.async_api import async_playwright

LIVE = 'https://jeelive.ai'
OUT = '/app/.screenshots/no_ai/before_'


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for name, w, h, mobile in (('android_phone', 390, 844, True), ('laptop', 1280, 800, False)):
            ctx = await br.new_context(viewport={'width': w, 'height': h}, is_mobile=mobile, has_touch=mobile)
            await ctx.route('https://us.i.posthog.com/**', lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
            page = await ctx.new_page()
            for path in ('/', '/mission', '/series/all-india-jee'):
                await page.goto(LIVE + path, wait_until='domcontentloaded')
                await page.wait_for_timeout(3000)
                await page.screenshot(path=f'{OUT}{name}_public{path.replace("/", "_") or "_home"}.png')
            card = page.locator('.sf-foot .sf-ai')
            await page.goto(LIVE + '/', wait_until='domcontentloaded')
            if await card.count():
                await card.first.scroll_into_view_if_needed()
                await page.screenshot(path=f'{OUT}{name}_home_card.png')
            await page.goto(LIVE + '/series/all-india-jee', wait_until='domcontentloaded')
            await page.get_by_test_id('series-about').click(timeout=30000)
            await page.wait_for_timeout(1200)
            await page.screenshot(path=f'{OUT}{name}_series_about.png')
            print('before', name, 'done', flush=True)
            await ctx.close()
        await br.close()


if __name__ == '__main__':
    asyncio.run(main())
