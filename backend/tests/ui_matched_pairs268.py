"""TEST-ONLY iteration 268 UI walk (Matched count v2, pocket 1): Super Admin › Matched › 50 Mocks on the preview frontend with /api routed
to tests/matched_intake_bridge266.py. A mock opened shows its named pairs, each with its match % and whether the AI checked it.
Run via tests/runners/pairs_ui.sh
"""
import asyncio
import os
import re
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge266'); os.environ.setdefault('BRIDGE_PORT', '8788')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright
from ui_cut210 import BASE, OVERFLOW, RESULT, open_as, say

SS = '/app/.screenshots/ui268'; os.makedirs(SS, exist_ok=True)
RUNGS = ('Same question', 'Twin', 'Mirror', 'Close variant', 'Same concept', 'Same subtopic', 'Same topic', 'Same chapter')


async def text(page, tid):
    loc = page.get_by_test_id(tid)
    return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''


async def becomes(page, tid, *want, secs=40):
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


async def desk(pw):
    br, page, bad, logs = await start(pw, 'desk', '/super-admin/matched?tab=papers')
    try:
        await page.get_by_test_id('matched-auto-list').wait_for(timeout=30000)
        say('desk (set-up): the two papers that count are read', await becomes(page, 'matched-auto-line-TEST_N1', 'Padhe 4 / 4', 'jaanch 4') and await becomes(page, 'matched-auto-line-TEST_M2', 'ruke 1'),
            (await text(page, 'matched-auto-line-TEST_N1'), await text(page, 'matched-auto-line-TEST_M2')))
        await page.get_by_test_id('matched-tab-mocks').click()
        await page.get_by_test_id('matched-mock-1').click()
        await page.get_by_test_id('matched-pairs-list').wait_for(timeout=20000)
        say('desk: a mock opened shows its named pairs: 4 of its 4 cards', '(4 / 4)' in await text(page, 'matched-pairs-title') and await page.locator('[data-testid^="matched-pair-row-"]').count() == 4,
            await text(page, 'matched-pairs-title'))
        a, b = await text(page, 'matched-pair-row-M01-Q26'), await text(page, 'matched-pair-row-M01-Q01')
        say('desk: a pair the AI checked: name, 100%, "AI ki jaanch"', 'Mock 01 · Q26 ↔ 22 Jan 2027 · Shift 1 · Q1 · 100%' in a and 'AI ki jaanch' in a
            and 'Mock 01 · Q1 ↔ 24 Jan 2027 · Shift 2 · Q3 · 100%' in b, (a, b))
        t = [await text(page, 'matched-pair-row-' + k) for k in ('M01-Q02', 'M01-Q51')]
        say('desk: a pair by tags: 40 to 50%, "tags se"', all(re.search(r'· (4\d|50)% tags se$', x) for x in t), t)
        say('desk: how many pairs stand at 60% and at 40%', await text(page, 'matched-pairs-bar-60') == '2' and await text(page, 'matched-pairs-bar-40') == '4' and await text(page, 'matched-pairs-bar-20') == '4',
            await text(page, 'matched-pairs-bars'))
        say('desk: only % in a pair, no rung name', not any(n in await text(page, 'matched-pairs-list') for n in RUNGS))
        say('desk: the old count stays on the page (tile and its breakdown), and the note says so', await page.get_by_test_id('matched-mock-breakdown').count() == 1
            and await page.get_by_test_id('matched-mock-count-1').count() == 1 and 'purane tareeke' in await text(page, 'matched-pairs-note'))
        await page.screenshot(path=f'{SS}/desk_pairs.jpeg', quality=30)
        await page.get_by_test_id('matched-mock-2').click()
        await page.get_by_test_id('matched-pairs-none').wait_for(timeout=20000)
        say('desk: a mock with no card yet says so', 'koi jodi nahi' in await text(page, 'matched-pairs-none') and '(0 / 0)' in await text(page, 'matched-pairs-title'), await text(page, 'matched-pairs'))
        say('desk: no console errors / failed API calls', not logs and not bad, (logs[:3], bad[:5]))
    finally:
        print('desk bad', bad[:8], 'logs', logs[:4], flush=True)
        await br.close()


async def mob(pw):
    br, page, bad, logs = await start(pw, 'mob', '/super-admin/matched?tab=mocks')
    try:
        await page.get_by_test_id('matched-mock-1').click()
        await page.get_by_test_id('matched-pairs-list').wait_for(timeout=30000)
        say('mob: the named pairs of the mock', await page.locator('[data-testid^="matched-pair-row-"]').count() == 4)
        say('mob: no horizontal overflow (a mock with its pairs)', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.get_by_test_id('matched-pairs').scroll_into_view_if_needed()
        await page.screenshot(path=f'{SS}/mob_pairs.jpeg', quality=30)
        say('mob: no console errors / failed API calls', not logs and not bad, (logs[:3], bad[:5]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for name, fn in (('desk', desk), ('mob', mob)):
            if name in (sys.argv[1:] or ['desk', 'mob']):
                try:
                    await fn(pw)
                except Exception as e:  # noqa: BLE001
                    say(f'{name}: walk finished without exception', False, repr(e)[:400])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
