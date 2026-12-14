"""TEST-ONLY iteration 319 browser walk (High Chance 900, Phase 2): Super Admin › High chance. The chapter-wise switch (three states, Off
first, back to Off), the Physics chapters card (summary, per-chapter counts), "Sheet download (id ke saath)" (a real .xlsx with id first)
and that same sheet sent back for a dry run (nothing written, "Chhodo"). Desk, then 390 px. /api routed to tests/hc_bridge277.py
(isolated DB). Run via tests/runners/hc_ui_chapters319.sh
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge277'); os.environ.setdefault('BRIDGE_PORT', '8797')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from openpyxl import load_workbook  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import overflow, BASE, say, RESULT  # noqa: E402
from ui_hc_t1_311 import open_as  # noqa: E402

SS = '/app/.screenshots/ui319'; os.makedirs(SS, exist_ok=True)
PANEL = '[data-testid="hc-admin-subject-physics"] '


async def switch(page, size):
    G = page.get_by_test_id
    on = lambda k: G('hc-switch-chapterwise-' + k).get_attribute('aria-checked')  # noqa: E731
    say(f'{size}: chapter-wise switch shows three states, Off chosen', await G('hc-switch-chapterwise').count() == 1 and await on('off') == 'true'
        and await on('test') == 'false' and await on('all') == 'false')
    await G('hc-switch-chapterwise-test').click(); await page.wait_for_timeout(1500)
    say(f'{size}: "Sirf test account" saved', await on('test') == 'true' and await on('off') == 'false')
    await G('hc-switch-chapterwise-off').click(); await page.wait_for_timeout(1500)
    say(f'{size}: back to Off', await on('off') == 'true')


async def chapters(page, size):
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    await P('hc-chapters').wait_for(timeout=20000)
    summary = await P('hc-chapters-summary').inner_text()
    say(f'{size}: chapters card summary', 'chapters' in summary and 'sawaal' in summary, summary)
    await P('hc-chapters-toggle').click(); await page.wait_for_timeout(400)
    rows = await page.locator(PANEL + '[data-testid^="hc-chapters-row-"]').count()
    say(f'{size}: each chapter has a row with MCQ / Numerical / Kul', rows >= 1, rows)
    await page.screenshot(path=f'{SS}/{size}_chapters.jpg', quality=40, type='jpeg')


async def sheet(page, size):
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    async with page.expect_download(timeout=20000) as dl:
        await P('hc-admin-tags-download').click()
    d = await dl.value
    path = f'{SS}/{size}_sheet.xlsx'
    await d.save_as(path)
    rows = list(load_workbook(path).worksheets[0].iter_rows(values_only=True))
    raw = Path(path).read_bytes()
    say(f'{size}: the downloaded sheet starts with id, number, chapter, tag, score', list(rows[0]) == ['id', 'number', 'chapter', 'tag', 'score']
        and len(rows) > 1 and str(rows[1][0]).startswith('hc-phy-') and d.suggested_filename == 'High_chance_Physics_tags.xlsx', (d.suggested_filename, rows[0]))
    # the very bytes downloaded go back (a file by path does not reach this browser, so it is handed over in memory)
    await P('hc-admin-tags-file').set_input_files({'name': d.suggested_filename, 'mimeType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'buffer': raw})
    try:
        await P('hc-admin-tags-dry').wait_for(timeout=20000)
    except Exception:  # noqa: BLE001
        say(f'{size}: the same sheet sent back opens a dry run', False, (await page.locator('[data-sonner-toast]').all_inner_texts())[-2:])
        return
    msg = await P('hc-admin-tags-dry-message').inner_text()
    say(f'{size}: the same sheet sent back: dry run, nothing written', 'Dry run theek' in msg and 'kuch nahi badla' in msg, msg[:160])
    await page.screenshot(path=f'{SS}/{size}_dry.jpg', quality=40, type='jpeg')
    await P('hc-admin-tags-cancel').click(); await page.wait_for_timeout(400)
    say(f'{size}: "Chhodo" closes the dry run', await P('hc-admin-tags-dry').count() == 0)


async def walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-admin-subject-physics').wait_for(timeout=30000)
        await switch(page, size)
        await chapters(page, size)
        await sheet(page, size)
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
