"""TEST-ONLY (testing agent iter 347): follow-ups page in the browser via the disposable bridge (followup_bridge_seed): owner/teacher at laptop + 340 px, student has no tab."""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import open_dev  # noqa: E402
K.DEVICES['c340'] = ('chromium', 340, 740, K.PHONE, True)
IID = B['iid']


async def walk(pw, dev, ph, tag, staff):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, ph)
        await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('institute-tabs').wait_for(timeout=20000)
        say(f'{tag}: Follow-ups tab {"shown" if staff else "hidden"}', (await page.get_by_test_id('institute-tab-followups').count() == 1) == staff)
        for t in ('today', 'timetable', 'work', 'people', 'setup'):
            el = page.get_by_test_id('institute-tab-' + t)
            if await el.count():
                await el.click(); await page.wait_for_timeout(1200)
                w = await page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]'); say(f'{tag} {t}: no sideways {w}', w[0] <= w[1] + 1, w)
        if staff:
            await page.goto(f'{BASE}/institute/{IID}/followups', wait_until='domcontentloaded'); await page.get_by_test_id('fu-page').wait_for(timeout=20000)
            await page.wait_for_timeout(1500)
            n = await page.locator('[data-testid^="fu-item-"]:not([data-testid^="fu-item-due-"])').count()
            say(f'{tag}: follow-up items listed ({n})', n >= 1, n)
            w = await page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]'); say(f'{tag} follow-ups: no sideways {w}', w[0] <= w[1] + 1, w)
            await page.screenshot(path=f'/root/ta_shots/fu_{tag}.jpg', quality=40, type='jpeg')
        K.no_errors(page, tag)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for args in (('laptop', B['phones'][0], 'owner', True), ('c340', B['phones'][1], 'teacher340', True), ('android_phone', B['phones'][2], 'student', False)):
            try:
                await walk(pw, *args)
            except Exception as e:  # noqa: BLE001
                say('walk crashed ' + args[2], False, repr(e)[:300])
    K.total()

asyncio.run(main())
