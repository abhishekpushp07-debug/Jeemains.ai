"""TEST-ONLY (testing agent): student Work + PDF-paper player + result at 340 px (chromium) on the bridge."""
import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways  # noqa: E402
from ui_institute_p4 import sign_in_as  # noqa: E402
from ui_institute_p7 import STATE, item_id, open_dev, student_joins  # noqa: E402
import ta_inst_walk1 as W1  # noqa: E402  (registers the PDF parts)
import ta_inst_walk3 as W3  # noqa: E402


async def owner_pdf(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][1])
        await page.goto(f"{BASE}/institute/{STATE['iid']}/drive", wait_until='domcontentloaded'); await page.get_by_test_id('drive-page').wait_for(timeout=20000)
        await page.get_by_test_id('dv-file-input').set_input_files([str(W1.PDIR / 'TA Full.pdf')])
        await page.get_by_test_id('dv-up-TA Full.pdf').get_by_text('In the Drive').wait_for(timeout=60000)
        fid = await item_id(page, 'TA Full.pdf')
        await W1.new_paper(page, 'TA Phone DPP'); await W1.read_into(page, fid)
        await page.get_by_test_id('pp-question-4').wait_for(timeout=60000)
        await page.get_by_test_id('pp-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('wk-batch-' + STATE['bid']).click(); await page.get_by_test_id('wk-give-save').click()
        t = await W1.toasts(page); say('w5 DPP given', 'DPP given' in t, t)
    finally:
        await br.close()


async def student_phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][2])
        await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded')
        await page.get_by_test_id('wk-list').wait_for(timeout=20000); await page.wait_for_timeout(800)
        await no_sideways(page, f'{dev} student work'); await W1.shot(page, f'w5_{dev}_work')
        el = page.locator('[data-testid^="wk-item-"]', has_text='TA Phone DPP').first; await el.wait_for(timeout=20000)
        rid = (await el.get_attribute('data-testid'))[len('wk-item-'):]
        await page.get_by_test_id('wk-start-' + rid).click(); await page.get_by_test_id('confirm-accept').click()
        await page.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
        await page.get_by_test_id('get-ready-begin').wait_for(timeout=45000)
        await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
        await page.get_by_test_id('get-ready-begin').click(); await page.get_by_test_id('player-piece-stem').wait_for(timeout=30000)
        await page.wait_for_timeout(1000); await no_sideways(page, f'{dev} player'); await W1.shot(page, f'w5_{dev}_player')
        box = await page.get_by_test_id('player-piece-stem').bounding_box()
        say(f'{dev} player stem fits the screen', box and box['x'] >= 0 and box['x'] + box['width'] <= (await page.evaluate('innerWidth')) + 1, box)
        for i, v in enumerate(['B', 'B', 'C', '60']):
            if await page.get_by_test_id('player-numerical-input').count():
                await page.get_by_test_id('player-numerical-input').fill(v)
            else:
                await page.get_by_test_id('player-option-' + v).click()
            await page.wait_for_timeout(400)
            if i < 3:
                await page.get_by_test_id('player-next').click(); await page.wait_for_timeout(400)
        await page.wait_for_timeout(1200)
        if not await page.get_by_test_id('player-submit-button').is_visible():
            await page.get_by_test_id('player-navigator-toggle').click(); await page.wait_for_timeout(600)
        await page.get_by_test_id('player-submit-button').click(); await page.wait_for_timeout(600)
        await page.get_by_role('button', name=re.compile('Submit & see results')).click()
        await page.wait_for_url(re.compile(r'/results/'), timeout=30000); await page.wait_for_timeout(2500)
        body = ' '.join((await page.locator('body').inner_text()).split())
        say(f'{dev} score 16 / 16', 'Your score 16 / 16' in body, body[:200])
        await no_sideways(page, f'{dev} result'); await W1.shot(page, f'w5_{dev}_result')
        K.no_errors(page, f'w5 {dev}')
    finally:
        await br.close()


async def main():
    B['phones'][1], B['phones'][2] = B['phones'][2], B['phones'][1]  # every earlier account already runs its 3 institutes
    async with async_playwright() as pw:
        await W3.owner_setup(pw)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_pdf(pw)
        await student_phone(pw, 'chromium_340')
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)[:600]); K.total()
