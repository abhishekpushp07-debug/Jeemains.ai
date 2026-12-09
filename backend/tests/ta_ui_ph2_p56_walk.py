"""TEST-ONLY walk (testing agent iteration 350): extra pocket 5 UI checks through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=4 BRIDGE_EXTRA=public_bridge_seed bash tests/runners/institute_ui.sh ta_ui_ph2_p56_walk"""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402

IID, EID = B['iid'], B['eid']
HOME, PUB = f'{BASE}/institute/{IID}', f'{BASE}/coaching/{B["slug"]}'


async def visitor_bad_phone(pw):
    br, ctx, page = await open_dev(pw, 'chromium_340')
    try:
        await page.goto(PUB, wait_until='domcontentloaded'); await page.get_by_test_id('pub-page').wait_for(timeout=25000)
        await page.get_by_test_id('pub-name').fill('TEST Bad Phone'); await page.get_by_test_id('pub-phone').fill('11111 11111')
        await page.get_by_test_id('pub-class-12').click()
        await page.get_by_test_id('pub-send').click(); await page.wait_for_timeout(2500)
        txt = ' '.join((await page.get_by_test_id('pub-form').inner_text()).split())
        say('340: invalid mobile shows a clear error and keeps the form', 'valid mobile' in txt and await page.get_by_test_id('pub-done').count() == 0, txt[-160:])
        h2 = await page.evaluate("""() => [...document.querySelectorAll('.pc-sec h2, .pc-form h2')].map(h => { const s = getComputedStyle(h); return [h.textContent, s.letterSpacing, s.wordSpacing]; })""")
        print('INFO h2 spacing', h2)
        await shot(page, 'ta350_340_badphone')
        await no_sideways(page, '340 public with error')
    finally:
        await br.close()


async def desk_340(pw):
    br, ctx, page = await open_dev(pw, 'chromium_340')
    try:
        await K.sign_in(page, B['phones'][1])
        await page.goto(HOME + '/enquiries', wait_until='domcontentloaded'); await page.get_by_test_id('en-item-' + EID).wait_for(timeout=25000)
        save = page.get_by_test_id('en-save-' + EID)
        await page.get_by_test_id(f'en-set-visited-{EID}').click()
        await save.evaluate("e => e.scrollIntoView({block: 'center'})"); await page.wait_for_timeout(400)
        box = await save.bounding_box()
        top = await page.evaluate("""([x, y]) => { const e = document.elementFromPoint(x, y); return e ? (e.closest('[data-testid]')?.dataset.testid || e.tagName) : null; }""",
                                  [box['x'] + box['width'] / 2, box['y'] + box['height'] / 2])
        say('340: the Save button, scrolled to the middle, is reachable (not under the bottom bar)', top == 'en-save-' + EID, top)
        await save.click(); await page.wait_for_timeout(1500)
        await page.get_by_test_id('en-filter-visited').click(); await page.get_by_test_id('en-item-' + EID).wait_for(timeout=15000)
        say('340: status saved as Visited', 'Visited' in ' '.join((await page.get_by_test_id('en-status-' + EID).inner_text()).split()))
        await shot(page, 'ta350_340_desk')
        K.no_errors(page, '340 desk')
    finally:
        await br.close()


async def owner_hides(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][0])
        await page.goto(HOME + '/enquiries', wait_until='domcontentloaded'); await page.get_by_test_id('en-pane-page').wait_for(timeout=25000)
        await page.get_by_test_id('en-pane-page').click(); await page.get_by_test_id('pe-editor').wait_for(timeout=15000)
        await page.get_by_test_id('pe-published').click(); await page.get_by_test_id('pe-save').click(); await page.wait_for_timeout(2500)
        await page.goto(PUB, wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
        say('owner turns the page Off: the public address says not open', 'not open' in ' '.join((await page.locator('main').first.inner_text()).split())
            and await page.get_by_test_id('pub-page').count() == 0)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await visitor_bad_phone(pw)
        await desk_340(pw)
        await owner_hides(pw)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
