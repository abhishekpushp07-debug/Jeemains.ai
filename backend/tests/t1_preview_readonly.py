"""TEST-ONLY (T1): read-only preview check (switches Off there): PYQ question address shows 'not here' + noindex; the hub still draws."""
import asyncio
from playwright.async_api import async_playwright

U = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        page = await br.new_page(viewport={'width': 1920, 'height': 1080})
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        await page.goto(U + '/jee-main/pyq/2025-jan-22-shift-1/q1', wait_until='domcontentloaded')
        await page.get_by_test_id('pyq-missing').wait_for(timeout=40000)
        print('PASS preview q1: not here;', 'robots =', await page.locator('meta[name=robots]').get_attribute('content'))
        await page.goto(U + '/jee-main/pyq', wait_until='domcontentloaded')
        await page.get_by_test_id('seo-page').wait_for(timeout=40000)
        await page.wait_for_timeout(2500)
        n = await page.locator('[data-testid=seo-page] a[href^="/jee-main/pyq/20"]').count()
        print('PASS' if n == 0 else 'FAIL', 'preview hub draws, paper links (switches Off) =', n)
        await page.screenshot(path='/root/p2/t1_preview_hub.png', quality=40, type='jpeg')
        print('page errors:', errs[:3])
        await br.close()

asyncio.run(main())
