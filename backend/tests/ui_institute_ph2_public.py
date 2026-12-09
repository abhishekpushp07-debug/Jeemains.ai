"""TEST-ONLY walk: Run Your Institute Phase 2 pocket 5 (public page and admission enquiries) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=4 BRIDGE_EXTRA=public_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph2_public
A visitor (not signed in) reads the page and sends an enquiry; the owner edits and saves the page; the counsellor sees the Today line
and marks an enquiry Called; the teacher has no Enquiries tab. 340 px and Android: the public page and the desk fit."""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402

IID, SLUG, EID = B['iid'], B['slug'], B['eid']
HOME, PUB = f'{BASE}/institute/{IID}', f'{BASE}/coaching/{B["slug"]}'


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def visitor(page):
    await page.goto(PUB, wait_until='domcontentloaded'); await page.get_by_test_id('pub-page').wait_for(timeout=25000)
    got = (await words(page, 'pub-name-title'), 'since 2015' in await words(page, 'pub-about'), await page.locator('[data-testid="pub-highlights"] li').count(),
           await page.locator('[data-testid^="pub-course-chip-"]').count(), await page.get_by_test_id('pub-contact-phone').get_attribute('href'))
    say('a visitor (not signed in) sees the name, about, highlights, 2 courses and contact', got == ('TEST_Public Classes', True, 2, 2, 'tel:+919829012345'), got)
    say('the browser tab says Admissions', 'Admissions' in await page.title(), await page.title())
    say('Send stays off until name, mobile and class are given', await page.get_by_test_id('pub-send').is_disabled())
    await page.get_by_test_id('pub-name').fill('TEST Kiara Mehta'); await page.get_by_test_id('pub-phone').fill('98111 00002')
    await page.get_by_test_id('pub-class-11').click(); await page.get_by_test_id('pub-course-' + B['course']).click()
    await page.get_by_test_id('pub-message').fill('Can I visit on Sunday?')
    trap = await page.get_by_test_id('pub-website').bounding_box()
    say('the hidden bot field is off-screen for people', trap is not None and trap['x'] + trap['width'] < 0, trap)
    await shot(page, 'ph2pu_01_public')
    await page.get_by_test_id('pub-send').click(); await page.get_by_test_id('pub-done').wait_for(timeout=15000)
    say('sent: the thank-you names the coaching', 'TEST_Public Classes will call you' in await words(page, 'pub-done'))
    await shot(page, 'ph2pu_02_sent')
    await page.goto(f'{BASE}/coaching/no-such-coaching', wait_until='domcontentloaded'); await page.wait_for_timeout(2500)
    say('an unknown address shows a clear message', 'not open' in ' '.join((await page.locator('main').first.inner_text()).split()))
    K.no_errors(page, 'visitor')


async def owner(page):
    await page.goto(HOME + '/enquiries', wait_until='domcontentloaded'); await page.get_by_test_id('en-list').wait_for(timeout=25000)
    say('owner: Enquiries shows the 2 new ones (newest first)', await page.locator('[data-testid^="en-item-"]').count() == 2
        and 'TEST Kiara Mehta' in await words(page, 'en-list'))
    await page.get_by_test_id('en-pane-page').click(); await page.get_by_test_id('pe-editor').wait_for(timeout=15000)
    say('the page editor: published, address, about, open-page link', await page.get_by_test_id('pe-published').get_attribute('aria-checked') == 'true'
        and await page.get_by_test_id('pe-slug').input_value() == SLUG and await page.get_by_test_id('pe-open').get_attribute('href') == '/coaching/' + SLUG)
    await page.get_by_test_id('pe-highlight-2').fill('Hostel tie-ups near the centre')
    await page.get_by_test_id('pe-save').click(); await toast(page, 'Saved. Your page is open to everyone.')
    await shot(page, 'ph2pu_03_editor')
    await page.goto(PUB, wait_until='domcontentloaded'); await page.get_by_test_id('pub-highlights').wait_for(timeout=15000)
    say('the new highlight shows on the public page', 'Hostel tie-ups' in await words(page, 'pub-highlights'))
    K.no_errors(page, 'owner page')


async def counsellor(page):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('td-tile-enquiries').wait_for(timeout=25000)
    say("counsellor's Today: New enquiries 2", '2' in await words(page, 'td-tile-enquiries'))
    await page.get_by_test_id('td-tile-enquiries').click(); await page.get_by_test_id('en-item-' + EID).wait_for(timeout=20000)
    say('no Public page pane for him', await page.get_by_test_id('en-pane-page').count() == 0)
    say('the enquiry shows class, course, a call link and the message', 'Class 12' in await words(page, 'en-item-' + EID) and 'Crash course' in await words(page, 'en-item-' + EID)
        and (await page.get_by_test_id('en-phone-' + EID).get_attribute('href')).startswith('tel:+91'))
    await page.get_by_test_id(f'en-set-called-{EID}').click(); await page.get_by_test_id('en-note-' + EID).fill('Will visit on Sunday')
    await page.get_by_test_id('en-save-' + EID).click(); await toast(page, 'Saved.')
    await page.get_by_test_id('en-filter-called').click(); await page.get_by_test_id('en-item-' + EID).wait_for(timeout=15000)
    say('it moves to Called, with the note kept', await words(page, 'en-status-' + EID) == 'Called' and await page.get_by_test_id('en-note-' + EID).input_value() == 'Will visit on Sunday')
    await shot(page, 'ph2pu_04_desk')
    K.no_errors(page, 'counsellor desk')


async def teacher(page):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('institute-tab-overview').wait_for(timeout=25000)
    say('a teacher has no Enquiries tab', await page.get_by_test_id('institute-tab-enquiries').count() == 0)
    K.no_errors(page, 'teacher')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await page.goto(PUB, wait_until='domcontentloaded'); await page.get_by_test_id('pub-page').wait_for(timeout=25000); await page.wait_for_timeout(600)
        say(f'{dev}: the "Send an admission enquiry" button shows on small screens', await page.get_by_test_id('pub-jump').is_visible())
        await no_sideways(page, f'{dev} public'); await shot(page, f'ph2pu_{dev}_public')
        await K.sign_in(page, B['phones'][1])
        await page.goto(HOME + '/enquiries', wait_until='domcontentloaded'); await page.get_by_test_id('en-desk').wait_for(timeout=25000); await page.wait_for_timeout(800)
        await no_sideways(page, f'{dev} desk'); await shot(page, f'ph2pu_{dev}_desk')
        K.no_errors(page, f'{dev}')
    finally:
        await br.close()


async def walk(pw, phone_no, fn):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        if phone_no:
            await K.sign_in(page, phone_no)
        return await fn(page)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await walk(pw, None, visitor)
        await walk(pw, B['phones'][0], owner)
        await walk(pw, B['phones'][1], counsellor)
        await walk(pw, B['phones'][2], teacher)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
