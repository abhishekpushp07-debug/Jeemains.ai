"""TEST-ONLY walk (11 Dec 2026, India): Run Your Institute for chosen numbers only, against tests/institute_bridge.py (disposable DB).
Super Admin picks "Chosen numbers" with one student's phone; that student sees the top bar item and opens it; another student (340px
phone) sees no top bar item, no Home section, and /institute shows nothing of it; "Everyone" brings it back for him.
Run: BRIDGE_PHONES=2 bash tests/runners/institute_ui.sh ui_institute_chosen1211"""
import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402

SHOTS = Path('/tmp/inst_p1_shots'); SHOTS.mkdir(exist_ok=True)
K.DEVICES['chromium_340'] = ('chromium', 340, 740, K.PHONE, True)
ME, OTHER = B['phones'][0], B['phones'][1]


async def shot(page, name):
    await page.wait_for_timeout(400); await page.screenshot(path=str(SHOTS / f'{name}.jpg'), quality=35, type='jpeg')


async def no_sideways(page, tag):
    w = await page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
    say(f'{tag}: no sideways scroll {w}', w[0] <= w[1] + 1, w)


async def admin(pw, dev, mode, phones=None):
    br, ctx, page = await K.open_dev(pw, dev)
    try:
        await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
        await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
        await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
        await page.get_by_test_id('login-submit-button').click()
        await page.wait_for_url(re.compile(r'.*/super-admin.*'), timeout=45000)
        await page.goto(BASE + '/super-admin/institutes', wait_until='domcontentloaded')
        await page.get_by_test_id('institutes-settings').wait_for(timeout=30000)
        await page.get_by_test_id('institutes-mode-' + mode).click()
        if phones is not None:
            await page.get_by_test_id('institutes-phones').fill(phones)
            await shot(page, f'ch_{dev}_admin_chosen'); await no_sideways(page, f'{dev} Super Admin chosen numbers')
        await page.get_by_test_id('institutes-settings-save').click()
        await page.get_by_text('open only for the chosen phone numbers' if mode == 'chosen' else 'open for everyone').first.wait_for(timeout=15000)
        say(f'{dev}: Super Admin saved "{mode}"', await page.get_by_test_id('institutes-mode-' + mode).get_attribute('aria-checked') == 'true')
        K.no_errors(page, f'{dev} super admin')
    finally:
        await br.close()


async def student(pw, dev, phone, should):
    br, ctx, page = await K.open_dev(pw, dev)
    try:
        await K.sign_in(page, phone)
        await page.wait_for_timeout(2500)
        top = await page.get_by_test_id('header-nav-institute').count()
        home = await page.get_by_test_id('home-institute-section').count()
        say(f'{dev} {"chosen" if should else "other"} student: top bar item {"shown" if should else "hidden"}, Home section {"shown" if should else "hidden"}',
            (top > 0) == should and (home > 0) == should, (top, home))
        await shot(page, f'ch_{dev}_{"me" if should else "other"}_home'); await no_sideways(page, f'{dev} home')
        await page.goto(BASE + '/institute', wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
        land = await page.get_by_test_id('institute-landing').count()
        say(f'{dev}: /institute {"opens" if should else "shows nothing of it"}', (land > 0) == should, land)
        await shot(page, f'ch_{dev}_{"me" if should else "other"}_institute')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await admin(pw, 'chromium_340', 'chosen', ME)
        await student(pw, 'laptop', ME, True)
        await student(pw, 'chromium_340', OTHER, False)
        await student(pw, 'android_phone', OTHER, False)
        await admin(pw, 'laptop', 'all')
        await student(pw, 'chromium_340', OTHER, True)
    K.total()


asyncio.run(main())
