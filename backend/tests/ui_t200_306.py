"""TEST-ONLY iteration 306 UI walk (Score 200) on the preview frontend with /api routed to tests/t200_bridge306.py.
Student: Home card -> hub -> Bloodline (result / resume / start / locked rows, stats, fresh paper) -> WingFire (forge note, all locked).
Owner: Super Admin › Score 200 (status, switches, dry run report, mocks, gallery pictures, recipes). Desk + 390 px.
Run via tests/runners/t200_ui.sh
"""
import asyncio
import os
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge306'); os.environ.setdefault('BRIDGE_PORT', '8806')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import BASE, RESULT, open_as, overflow, quiet, say  # noqa: E402

SS = '/app/.screenshots/ui306'; os.makedirs(SS, exist_ok=True)


async def has(page, tid, secs=20):
    try:
        await page.get_by_test_id(tid).first.wait_for(timeout=secs * 1000)
        return True
    except Exception:  # noqa: BLE001
        return False


async def student(pw, size):
    tag = 'student ' + size
    br, page, bad, logs = await open_as(pw, 'student', size)
    try:
        await page.goto(BASE + '/home')
        say(f'{tag}: Home shows the SCORE 200 card in place of BITSAT', await has(page, 'exam-home-exam-card-score-200')
            and await page.get_by_test_id('exam-home-exam-card-bitsat').count() == 0)
        await page.get_by_test_id('exam-home-exam-card-score-200').click()
        say(f'{tag}: hub with both tracks', await has(page, 's2-hub-card-wingfire') and await has(page, 's2-hub-card-bloodline'))
        say(f'{tag}: BITSAT sits below Score 200 (its sections, Results & history, All)', await has(page, 's2-hub-bitsat')
            and await has(page, 's2-hub-bitsat-results') and await has(page, 's2-hub-bitsat-all'))
        await page.wait_for_timeout(700); await page.screenshot(path=f'{SS}/{size}_hub.png')
        await page.get_by_test_id('s2-hub-bitsat').scroll_into_view_if_needed(); await page.wait_for_timeout(500)
        await page.screenshot(path=f'{SS}/{size}_hub_bitsat.png')
        await overflow(page, tag + ' hub')
        await page.get_by_test_id('s2-hub-card-bloodline').click()
        say(f'{tag}: Bloodline page', await has(page, 's2-page-bloodline') and await has(page, 's2-mock-1'))
        t = ' '.join((await page.get_by_test_id('s2-stats').inner_text()).split())
        say(f'{tag}: stats 1/24 done, best 160/300, Target', '1/24' in t and '160/300' in t and 'target' in t.lower(), t)
        say(f'{tag}: mock 1 result, mock 2 resume, mock 3 start, mock 4 locked',
            await has(page, 's2-mock-1-result') and await has(page, 's2-mock-2-resume') and await has(page, 's2-mock-3-start')
            and 'Coming soon' in await page.get_by_test_id('s2-mock-4').inner_text())
        ph = ' '.join((await page.get_by_test_id('s2-phase-2').inner_text()).split()).lower()
        say(f'{tag}: phase 2 heading "Phase 2 · Fluency" with 05–08', 'phase 2' in ph and 'fluency' in ph and '05–08' in ph, ph)
        cta = await page.get_by_test_id('s2-fresh-make').inner_text()
        say(f'{tag}: Weightage Precised Mocks box, next mock (02) chosen', 'weightage precised mocks' in (await page.get_by_test_id('s2-fresh').inner_text()).lower()
            and await page.get_by_test_id('s2-fresh-recipe-2').get_attribute('aria-checked') == 'true' and 'Mock 02 recipe' in cta, cta)
        await page.wait_for_timeout(500); await page.screenshot(path=f'{SS}/{size}_bloodline_top.png')
        await page.get_by_test_id('s2-fresh').scroll_into_view_if_needed(); await page.wait_for_timeout(500)
        await page.screenshot(path=f'{SS}/{size}_fresh_box.png')
        await page.get_by_test_id('s2-mocks').scroll_into_view_if_needed(); await page.wait_for_timeout(400)
        await page.screenshot(path=f'{SS}/{size}_bloodline_list.png')
        await overflow(page, tag + ' bloodline')
        if size == 'desk':
            await page.get_by_test_id('s2-fresh-recipe-1').click()
            say(f'{tag}: picking recipe 01 changes the button', 'Mock 01 recipe' in await page.get_by_test_id('s2-fresh-make').inner_text())
            await page.get_by_test_id('s2-fresh-make').click()
            await page.wait_for_url('**/sets/s200w-bl-*', timeout=30000)
            say(f'{tag}: Make my paper opens the new paper', '/sets/s200w-bl-' in page.url, page.url)
            await page.wait_for_timeout(1200); await page.screenshot(path=f'{SS}/{size}_fresh_set.png')
            await page.goto(BASE + '/score-200/bloodline')
            say(f'{tag}: the paper is listed as Weightage Precised Mock #1 (Mock 01 recipe)', await has(page, 's2-paper-1')
                and 'Weightage Precised Mock #1' in (t1 := await page.get_by_test_id('s2-paper-1').inner_text()) and 'Mock 01 recipe' in t1)
        await page.goto(BASE + '/score-200/wingfire')
        say(f'{tag}: WingFire forge note, mocks locked', await has(page, 's2-forge') and 'Coming soon' in await page.get_by_test_id('s2-mock-1').inner_text())
        await page.wait_for_timeout(500); await page.screenshot(path=f'{SS}/{size}_wingfire.png')
        await overflow(page, tag + ' wingfire')
        b, l = quiet(bad, logs)
        # the third-party tribeapp SDK's /api/sdk + /collect calls are caught by the harness router, they are not this app's calls
        b = [x for x in b if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        l = [x for x in l if '403' not in x]
        say(f'{tag}: no failed calls or page errors', not b and not l, (b, l))
    finally:
        await br.close()


async def owner(pw, size):
    tag = 'owner ' + size
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/score-200')
        say(f'{tag}: Score 200 admin', await has(page, 's2a-page') and await has(page, 's2a-report', 30))
        v = await page.get_by_test_id('s2a-version').inner_text()
        say(f'{tag}: bank v1, report 1800 matched', v.strip() == 'v1' and (await page.get_by_test_id('s2a-report-matched').inner_text()).strip() == '1800', v)
        await page.screenshot(path=f'{SS}/{size}_admin_import.png')
        await page.get_by_test_id('s2a-pane-mocks').click()
        say(f'{tag}: 24 mocks, 1-3 Live', await has(page, 's2a-mock-24') and (await page.get_by_test_id('s2a-mock-status-1').inner_text()).strip() == 'Live')
        await page.screenshot(path=f'{SS}/{size}_admin_mocks.png')
        await page.get_by_test_id('s2a-mock-gallery-1').click()
        ok = await has(page, 's2a-gallery', 30)
        await page.wait_for_function("() => [...document.querySelectorAll('.s2a-pic img')].filter(i => i.complete && i.naturalWidth > 0).length >= 5", timeout=30000)
        say(f'{tag}: gallery pictures load', ok)
        await page.screenshot(path=f'{SS}/{size}_admin_gallery.png')
        await overflow(page, tag + ' gallery')
        await page.get_by_test_id('s2a-gallery-back').click()
        await page.get_by_test_id('s2a-pane-recipes').click()
        say(f'{tag}: recipes listed', await has(page, 's2a-recipe-1', 30))
        await page.screenshot(path=f'{SS}/{size}_admin_recipes.png')
        b, l = quiet(bad, logs)
        say(f'{tag}: no failed calls or page errors', not b and not l, (b, l))
    finally:
        await br.close()


async def main():
    args = sys.argv[1:] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in args:
            for fn in (student, owner):
                try:
                    await fn(pw, size)
                except Exception as e:  # noqa: BLE001
                    say(f'{fn.__name__} {size}: walk completed', False, repr(e))
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
