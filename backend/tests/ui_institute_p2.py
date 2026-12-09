"""TEST-ONLY walk: Run Your Institute pocket 2 (Setup tab) in real browsers against tests/institute_bridge.py (disposable DB).
Laptop: courses, batches with join codes (new code, rename, archive, restore), subjects + who teaches what, rooms + seats, year and
holidays. Phones 340 and 390: every Setup pane without sideways scroll."""
import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot, start  # noqa: E402

PANES = ('batches', 'subjects', 'rooms', 'calendar')


async def toast(page, text):
    await page.get_by_text(text).first.wait_for(timeout=15000)


async def add(page, tid, value):
    await page.get_by_test_id(tid + '-input').fill(value)
    await page.get_by_test_id(tid + '-submit').click()


async def laptop(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_Setup Classes', 'Kota', ['jee-main'])
        await page.get_by_test_id('institute-next-step-open-2').click()
        await page.get_by_test_id('institute-setup').wait_for(timeout=20000)
        say('overview step opens Setup', page.url.endswith('/setup'))
        say('setup: empty courses note', await page.get_by_test_id('setup-courses-empty').is_visible())
        await add(page, 'course-add', 'JEE 2027 Two-Year'); await toast(page, 'JEE 2027 Two-Year added.')
        await add(page, 'batch-add-jee-2027-two-year', 'Morning A'); await toast(page, 'Morning A added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').first
        await row.wait_for(timeout=10000)
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        code = await page.get_by_test_id('batch-code-value-' + bid).inner_text()
        say(f'batch shows a 7-letter join code ({code})', re.fullmatch(r'[A-Z2-9]{7}', code) is not None)
        await shot(page, 's01_batches')
        await page.get_by_test_id('batch-code-new-' + bid).click(); await toast(page, 'New join code for Morning A')
        await page.wait_for_function(f"() => document.querySelector('[data-testid=batch-code-value-{bid}]')?.textContent !== {code!r}", timeout=10000)
        say('new code replaces the old one on screen', True)
        await page.get_by_test_id(f'batch-row-{bid}-rename').click()
        await page.get_by_test_id(f'batch-row-{bid}-name-input').fill('Morning B')
        await page.get_by_test_id(f'batch-row-{bid}-name-save').click(); await toast(page, 'Saved.')
        await page.wait_for_function(f"() => document.querySelector('[data-testid=batch-row-{bid}-name]')?.textContent === 'Morning B'", timeout=10000)
        say('rename in place', True)
        await page.get_by_test_id(f'batch-row-{bid}-archive').click(); await toast(page, 'Morning B archived.')
        await page.get_by_test_id(f'batch-row-{bid}').wait_for(state='detached', timeout=10000)
        say('archived batch leaves the list', True)
        await page.get_by_test_id('setup-batches-archived-toggle').click()
        await page.get_by_test_id(f'batch-row-{bid}-restore').click(); await toast(page, 'Morning B restored.')
        say('restore brings it back with a code', await page.get_by_test_id('batch-code-' + bid).is_visible())
        await page.get_by_test_id('setup-pane-subjects').click()
        await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await add(page, 'subject-add', 'Chemistry'); await toast(page, 'Chemistry added.')
        await page.get_by_test_id('setup-teachers').wait_for(timeout=10000)
        chip = page.locator('[data-testid^="assign-"] button').first
        await chip.click(); await toast(page, 'Saved.')
        await page.wait_for_function("() => document.querySelector('[data-testid^=assign-] button')?.getAttribute('aria-pressed') === 'true'", timeout=10000)
        say('who teaches what: owner chosen for a subject', True)
        await shot(page, 's02_subjects')
        await page.get_by_test_id('setup-pane-rooms').click()
        await add(page, 'room-add', 'Room 101'); await toast(page, 'Room 101 added.')
        cap = page.locator('[data-testid^="room-capacity-"]').first
        await cap.fill('60'); await cap.blur(); await toast(page, 'Saved.')
        say('room seats saved', True)
        await shot(page, 's03_rooms')
        await page.get_by_test_id('setup-pane-calendar').click()
        await page.get_by_test_id('setup-year-start').fill('2026-04-01'); await page.get_by_test_id('setup-year-end').fill('2027-03-31')
        await page.get_by_test_id('setup-year-save').click(); await toast(page, 'Academic year saved.')
        await page.get_by_test_id('setup-year-now').wait_for(timeout=10000)
        say('year shown', '2026' in await page.get_by_test_id('setup-year-now').inner_text())
        await page.get_by_test_id('holiday-add-name').fill('Diwali'); await page.get_by_test_id('holiday-add-start').fill('2026-11-08')
        await page.get_by_test_id('holiday-add-end').fill('2026-11-10'); await page.get_by_test_id('holiday-add-submit').click(); await toast(page, 'Diwali added.')
        hol = page.locator('[data-testid^="holiday-remove-"]').first
        await hol.wait_for(timeout=10000)
        say('holiday listed with its days', 'Nov' in await page.get_by_test_id('setup-holidays').inner_text())
        await shot(page, 's04_calendar')
        await hol.click(); await toast(page, 'Diwali removed.')
        await page.get_by_test_id('setup-holidays-empty').wait_for(timeout=10000)
        say('holiday removed', True)
        K.no_errors(page, 'laptop setup')
        return iid
    finally:
        await br.close()


async def phone(pw, dev, iid):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await page.get_by_test_id('institute-setup').wait_for(timeout=20000)
        for p in PANES:
            await page.get_by_test_id('setup-pane-' + p).click()
            await page.get_by_test_id('setup-' + p).wait_for(timeout=10000)
            await no_sideways(page, f'{dev} setup {p}'); await shot(page, f'{dev}_setup_{p}')
        K.no_errors(page, dev)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        iid = await laptop(pw)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev, iid)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
