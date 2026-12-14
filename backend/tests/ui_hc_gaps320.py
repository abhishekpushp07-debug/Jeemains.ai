"""TEST-ONLY iteration 320 browser walk (High Chance 900, Chapter gaps): Super Admin › High chance › Physics. The gaps card (summary,
syllabus units needing questions, chapters matching no unit listed apart, the whole syllabus), and the too-few number saved (12, then
back to 10). Desk, then 390 px. /api routed to tests/hc_bridge277.py (isolated DB). Run via tests/runners/hc_ui_gaps320.sh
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

SS = '/app/.screenshots/ui320'; os.makedirs(SS, exist_ok=True)
PANEL = '[data-testid="hc-admin-subject-physics"] '


async def gaps(page, size):
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    await P('hc-gaps').wait_for(timeout=20000)
    s = await P('hc-gaps-summary').inner_text()
    say(f'{size}: gaps card summary (units with 0, units and chapters under 10, no numerical)', 'units mein 0 sawaal' in s and '10 se kam' in s, s)
    units = await page.locator(PANEL + '[data-testid="hc-gaps"] > table [data-testid^="hc-gaps-unit-"]').count()
    say(f'{size}: the syllabus units needing questions are listed', units >= 1, units)
    say(f'{size}: chapters matching no syllabus unit listed apart', await P('hc-gaps-unmatched').count() == 1)
    await P('hc-gaps-all-toggle').click(); await page.wait_for_timeout(300)
    all_units = await page.locator(PANEL + '[data-testid="hc-gaps-all"] [data-testid^="hc-gaps-unit-"]').count()
    say(f'{size}: "Poora syllabus" shows all 20 Physics units', all_units == 20, all_units)
    await page.screenshot(path=f'{SS}/{size}_gaps.jpg', quality=40, type='jpeg')
    for n in ('12', '10'):
        await P('hc-gaps-few-input').fill(n)
        await P('hc-gaps-few-save').click()
        await page.wait_for_timeout(1800)
        s = await P('hc-gaps-summary').inner_text()
        say(f'{size}: too-few number {n} saved, the card follows', f'{n} se kam' in s and await P('hc-gaps-few-input').input_value() == n, s)
    say(f'{size}: Save stays off while the number is unchanged', await P('hc-gaps-few-save').is_disabled())


async def walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-admin-subject-physics').wait_for(timeout=30000)
        await gaps(page, size)
        await overflow(page, f'{size} hc page')
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        print('BAD CALLS', b, 'LOGS', logs[:5], flush=True)
        say(f'{size}: no failed API calls', not b, b)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size in ('desk', 'mob'):
            try:
                await walk(pw, size)
            except Exception as e:  # noqa: BLE001
                say(f'walk {size}: completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
