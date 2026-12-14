"""TEST-ONLY walk (7 Dec 2026), SEO Phase 1 pockets 9 + 10 on Super Admin home: the IndexNow line ("Abhi bhejo") inside the Google-pages
card and the "Search se students" card. Runs against the fixture build (tests/runners/seo_pyq_build_walk.sh) with the bridge's TEST owner;
the bridge runs with the preview FRONTEND_URL, so IndexNow must say it does not send from the preview. Chrome 1440 + WebKit iPhone 390.
Run: bash tests/runners/seo_pyq_build_walk.sh "python3 tests/seo_admin_cards_walk.py \\$BASE" """
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
R = []


def check(name, cond, info=''):
    R.append(bool(cond))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else f'  -> {str(info)[:300]}'), flush=True)


async def walk(page, label, shot):
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    r = await page.request.post(BASE + '/api/auth/login', data=json.load(open('/tmp/seo_bridge.json')))
    check(f'{label}: TEST owner signs in', r.status == 200, r.status)
    await page.goto(BASE + '/super-admin', wait_until='domcontentloaded')
    card = page.get_by_test_id('seo-search-students')
    await card.wait_for(timeout=20000)
    await page.get_by_test_id('seo-students-summary').wait_for(timeout=15000)
    s = await page.get_by_test_id('seo-students-summary').inner_text()
    check(f'{label}: card shows the count line for 30 days', 'Google/Bing' in s and '30 din' in s, s)
    check(f'{label}: 30 days pressed by default', await page.get_by_test_id('seo-students-days-30').get_attribute('aria-pressed') == 'true')
    await page.get_by_test_id('seo-students-days-7').click()
    await page.wait_for_function("() => (document.querySelector('[data-testid=seo-students-summary]')||{}).innerText?.includes(' 7 din')", timeout=10000)
    check(f'{label}: 7 days picked', await page.get_by_test_id('seo-students-days-7').get_attribute('aria-pressed') == 'true')
    check(f'{label}: no names or numbers on the card', '+91' not in await card.inner_text())
    box = page.get_by_test_id('seo-indexnow')
    await box.wait_for(timeout=15000)
    t = await box.inner_text()
    check(f'{label}: IndexNow line says the preview does not send', 'preview se nahi bhejta' in t, t)
    await page.get_by_test_id('seo-indexnow-send').click()
    toast = page.locator('[data-sonner-toast]').filter(has_text='Preview')
    try:
        await toast.first.wait_for(timeout=10000)
        check(f'{label}: "Abhi bhejo" answers: preview, nothing sent', True)
    except Exception as e:
        check(f'{label}: "Abhi bhejo" answers: preview, nothing sent', False, e)
    wide = await page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    check(f'{label}: no sideways scroll', wide <= 1, wide)
    await card.scroll_into_view_if_needed()
    await page.screenshot(path=shot, quality=40, type='jpeg')
    check(f'{label}: no page errors', not errors, errors)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1440, 'height': 900})
        await walk(await ctx.new_page(), 'chrome 1440', '/root/p2/admin_cards_chrome1440.jpg')
        await br.close()
        br = await p.webkit.launch()
        ctx = await br.new_context(**p.devices['iPhone 13'])
        await walk(await ctx.new_page(), 'iphone 390', '/root/p2/admin_cards_iphone390.jpg')
        await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)


asyncio.run(main())
