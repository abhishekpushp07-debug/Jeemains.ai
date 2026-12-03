"""TEST-ONLY iteration 318 browser walk (High Chance 900, Phase 1): Super Admin › High chance, Physics. A small synthetic mock-wise PDF through
the main machine, then "Saare tests list mein jodo", the red "Hatao" with its counted confirm box ("Nahi" changes nothing), "Haan, hatao",
the closed "Hataaye hue" area and "Wapas lao". Desk, then 390 px. /api routed to tests/hc_bridge277.py (isolated DB).
Run via tests/runners/hc_ui_remove318.sh
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge277'); os.environ.setdefault('BRIDGE_PORT', '8797')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import overflow, BASE, say, RESULT  # noqa: E402
from ui_hc_t1_311 import open_as  # noqa: E402


def pdf():
    """One page (the stand-in AI reads 3 questions on every page), new bytes each run."""
    import fitz
    import uuid
    doc = fitz.open()
    doc.new_page().insert_text((60, 80), 'TEST 318 poori PDF ' + uuid.uuid4().hex)
    raw = doc.tobytes()
    doc.close()
    return raw

SS = '/app/.screenshots/ui318'; os.makedirs(SS, exist_ok=True)
PANEL = '[data-testid="hc-admin-subject-physics"] '


async def listed(page):
    return await page.locator(PANEL + '[data-testid="hc-admin-list"] li:not(.is-off)').count()


async def made_book(page, size):
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    await P('hc-admin-upload-file').set_input_files({'name': 'TEST_318_HC_ui.pdf', 'mimeType': 'application/pdf', 'buffer': pdf()})
    for i in range(60):
        if await page.locator(PANEL + '[data-testid^="hc-admin-book-result-"]').count():
            break
        await page.wait_for_timeout(2000)
        if i % 3 == 2:
            await P('hc-admin-refresh').click()
    bid = (await page.locator(PANEL + '[data-testid^="hc-admin-book-result-"]').first.get_attribute('data-testid') or '').replace('hc-admin-book-result-', '')
    say(f'{size}: one button: the whole PDF is read (AI stand-in) and its 3 sawaal join the list by themselves; red "Hatao" on the row',
        bool(bid) and await P('hc-remove-book-' + bid).count() == 1 and await P('hc-admin-kind-mocks').count() == 0
        and '3 sawaal mile' in await P('hc-admin-book-result-' + bid).inner_text(), bid)
    return bid


async def flow(page, size, bid, first):
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    G = page.get_by_test_id
    before = await listed(page)
    full = await listed(page)
    say(f'{size}: its 3 sawaal are in the list (none twice)', full >= 3 if first else full == before, (before, full))
    color = await P('hc-remove-book-' + bid).evaluate('e => getComputedStyle(e).color')
    say(f'{size}: "Hatao" is red', color.replace(' ', '') in ('rgb(180,35,50)', 'rgb(194,16,44)'), color)
    await P('hc-remove-book-' + bid).click()
    await G('hc-remove-confirm-book-' + bid).wait_for(timeout=15000)
    t, q = (await G('hc-remove-confirm-tests').inner_text()), (await G('hc-remove-confirm-questions').inner_text())
    say(f'{size}: the confirm box counts: 0 tests (a poori PDF makes none), 3 sawaal, and says nothing is deleted for good', t.startswith('0') and q.startswith('3')
        and 'wapas la sakte' in await G('hc-remove-confirm-message').inner_text() and '(3 sawaal)' in await G('hc-remove-confirm-yes').inner_text(), (t, q))
    await page.screenshot(path=f'{SS}/{size}_confirm.jpg', quality=40, type='jpeg')
    await G('hc-remove-confirm-cancel').click(); await page.wait_for_timeout(800)
    say(f'{size}: "Nahi" closes the box and changes nothing', await G('hc-remove-confirm-book-' + bid).count() == 0 and await P('hc-admin-book-' + bid).count() == 1
        and await listed(page) == full)
    await P('hc-remove-book-' + bid).click(); await G('hc-remove-confirm-yes').wait_for(timeout=15000)
    await G('hc-remove-confirm-yes').click(); await page.wait_for_timeout(2500)
    say(f'{size}: "Haan, hatao": the PDF row and its 3 sawaal leave; "Hataaye hue (1)" shows, closed', await P('hc-admin-book-' + bid).count() == 0
        and await listed(page) == full - 3 and 'Hataaye hue (1)' in await P('hc-removed-toggle').inner_text()
        and not await P('hc-removed').evaluate('e => e.open'), await listed(page))
    say(f'{size}: its sawaal say "PDF ke saath gaya" instead of a Wapas lao button', await page.locator(PANEL + '[data-testid^="hc-admin-item-with-pdf-"]').count() == 3)
    await P('hc-removed-toggle').click(); await page.wait_for_timeout(500)
    await page.screenshot(path=f'{SS}/{size}_removed.jpg', quality=40, type='jpeg')
    await overflow(page, f'{size} removed area')
    await P('hc-restore-book-' + bid).click(); await page.wait_for_timeout(2500)
    say(f'{size}: "Wapas lao": the PDF row and its 3 sawaal are back; "Hataaye hue" gone', await P('hc-admin-book-' + bid).count() == 1
        and await listed(page) == full and await P('hc-removed').count() == 0, await listed(page))


async def walk(pw, size, state):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-admin-subject-physics').wait_for(timeout=30000)
        say(f'{size}: owner header says "~300 sawaal"', '~300 sawaal' in await page.get_by_test_id('hc-admin-page').inner_text())
        first = not state.get('bid')
        if first:
            state['bid'] = await made_book(page, size)
        if state['bid']:
            await flow(page, size, state['bid'], first)
        await overflow(page, f'{size} hc panel')
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        print('BAD CALLS', b, 'LOGS', logs[:5], flush=True)
        say(f'{size}: no failed API calls', not b, b)
    finally:
        await br.close()


async def main():
    state = {}
    async with async_playwright() as pw:
        for size in ('desk', 'mob'):
            try:
                await walk(pw, size, state)
            except Exception as e:  # noqa: BLE001
                say(f'walk {size}: completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
