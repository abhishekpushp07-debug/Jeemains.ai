"""TEST-ONLY iteration 302 (T1) UI walk: Super Admin > Matched with two held cards (bridge tests/matched_held_bridge302.py).
Home tile "Sawaal badla, card ruka", Cards filter held / waiting, the card panel's reason and line; 50 Mocks tile 1 has no held pair. Desk + 390 px.
Run via: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/held_ui302.sh
"""
import asyncio
import os
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge302'); os.environ.setdefault('BRIDGE_PORT', '8800')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright
import httpx
from ui_cut210 import API, B, BASE, RESULT, open_as, say


async def j(path, **params):
    async with httpx.AsyncClient(base_url=API, cookies=B['owner'], headers={'origin': BASE}, timeout=30) as c:
        d = (await c.get('/api/admin/matched' + path, params=params)).json()
        return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def text(page, tid):
    loc = page.get_by_test_id(tid)
    return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''


async def becomes(page, tid, *want, secs=30):
    for _ in range(secs * 2):
        got = await text(page, tid)
        if got and all(w in got for w in want):
            return True
        await asyncio.sleep(.5)
    return False


async def start(pw, size, path):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    await page.goto(BASE + path)
    await page.get_by_test_id('matched-page').wait_for(timeout=40000)
    return br, page, bad, logs

SS = '/app/.screenshots/ui302'; os.makedirs(SS, exist_ok=True)


async def walk(pw, size):
    br, page, bad, logs = await start(pw, size, '/super-admin/matched?tab=upload')
    try:
        s = (await j('/summary'))['cards']
        await page.get_by_test_id('matched-stat-held').wait_for(timeout=20000)
        tile = await page.get_by_test_id('matched-stat-held').evaluate("e => e.parentElement.innerText")
        say(f'{size} home: held tile shows {s.get("held")} and its label', await text(page, 'matched-stat-held') == str(s.get('held')) == '2' and 'Sawaal badla, card ruka' in tile, (tile, s))
        say(f'{size} home: waiting tile excludes held', await text(page, 'matched-stat-waiting') == str(s['waiting']), (await text(page, 'matched-stat-waiting'), s))
        await page.screenshot(path=f'{SS}/{size}_home.jpeg', quality=40)
        await page.get_by_test_id('matched-tab-cards').click()
        await page.get_by_test_id('matched-filter-state').wait_for(timeout=20000)
        opts = await page.get_by_test_id('matched-filter-state').locator('option').evaluate_all("o => o.map(x => [x.value, x.textContent])")
        say(f'{size} cards: state filter offers held "Sawaal badla, card ruka"', ['held', 'Sawaal badla, card ruka'] in opts, opts)
        await page.get_by_test_id('matched-filter-state').select_option('held')
        ok = await becomes(page, 'matched-cards-total', '2')
        shown = await page.locator('[data-testid^="matched-card-row-"]').evaluate_all("els => els.map(e => e.dataset.testid)")
        say(f'{size} cards: held filter lists M01-Q02 and M01-Q05 only', ok and sorted(shown) == ['matched-card-row-M01-Q02', 'matched-card-row-M01-Q05'], (await text(page, 'matched-cards-total'), shown))
        await page.get_by_test_id('matched-card-row-M01-Q02').click()
        await page.get_by_test_id('matched-card-panel').wait_for(timeout=15000)
        await asyncio.sleep(1)
        panel = await text(page, 'matched-card-panel')
        say(f'{size} panel: reason (badal gaya) and "Card ruka hai (neeche wajah): AI ise nahi padhega." shown', 'badal gaya' in panel and 'Card ruka hai (neeche wajah): AI ise nahi padhega.' in panel, panel[:400])
        say(f'{size} panel: "AI dobara padhe" disabled for a held card', await page.get_by_test_id('matched-card-reread').is_disabled())
        await page.screenshot(path=f'{SS}/{size}_panel_q2.jpeg', quality=40)
        await page.get_by_test_id('matched-card-close').click()
        await page.get_by_test_id('matched-card-row-M01-Q05').click()
        await asyncio.sleep(1.5)
        panel = await text(page, 'matched-card-panel')
        say(f'{size} panel Q5: "differs" reason shown', 'Aap dekhiye' in panel and 'Card ruka hai' in panel, panel[:300])
        await page.get_by_test_id('matched-card-close').click()
        await page.get_by_test_id('matched-filter-state').select_option('waiting')
        await asyncio.sleep(1.5)
        shown = await page.locator('[data-testid^="matched-card-row-"]').evaluate_all("els => els.map(e => e.dataset.testid)")
        say(f'{size} cards: waiting filter excludes held cards', not ({'matched-card-row-M01-Q02', 'matched-card-row-M01-Q05'} & set(shown)), shown)
        if size == 'mob':
            ov = await page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
            say('mob: no sideways overflow on Cards', not ov)
        await page.get_by_test_id('matched-tab-mocks').click()
        await page.get_by_test_id('matched-mock-1').click()
        await page.get_by_test_id('matched-pairs-list').wait_for(timeout=20000)
        rows = await page.locator('[data-testid^="matched-pair-row-"]').evaluate_all("els => els.map(e => e.dataset.testid)")
        say(f'{size} mocks: mock 1 has no row for a held card', not ({'matched-pair-row-M01-Q02', 'matched-pair-row-M01-Q05'} & set(rows)), rows)
        say(f'{size} no 4xx/5xx or console errors', not bad and not logs, (bad, logs[:3]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size in (sys.argv[1:] or ['desk', 'mob']):
            try:
                await walk(pw, size)
            except Exception as e:
                say(f'{size} walk completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
