"""TEST-ONLY iteration 266 UI walk (Pocket 4): Super Admin › Matched on the preview frontend with /api routed to
tests/matched_intake_bridge266.py. Desk: the AITS line; Real papers: the 2027 Jan Attempt papers that came in by themselves, their
line, what stopped and "Dobara", "Count se hatao", the questions, the by-hand list. Mob: the same pages fit a phone.
Run via tests/runners/intake_ui.sh
"""
import asyncio
import os
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge266'); os.environ.setdefault('BRIDGE_PORT', '8788')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright
from ui_cut210 import BASE, OVERFLOW, RESULT, open_as, say

SS = '/app/.screenshots/ui266'; os.makedirs(SS, exist_ok=True)
ROWS = 'li[data-testid^="matched-auto-TEST_"]'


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
    br, page, bad, logs = await start(pw, 'desk', '/super-admin/matched')
    try:
        await page.get_by_test_id('matched-aits-line').wait_for(timeout=20000)
        say('desk: AITS line on the first page: 1 / 50 mocks on the website, Jod taaza', await text(page, 'matched-aits-mocks') == '1 / 50' and await text(page, 'matched-aits-jod') == 'taaza',
            await text(page, 'matched-aits-line'))
        say('desk: the cards joined the Jod by themselves (4)', await becomes(page, 'matched-aits-attached', '4', secs=20), await text(page, 'matched-aits-line'))
        await page.screenshot(path=f'{SS}/desk_home.jpeg', quality=30)
        await page.get_by_test_id('matched-tab-papers').click()
        await page.get_by_test_id('matched-auto-list').wait_for(timeout=30000)
        ids = [await a.get_attribute('data-testid') for a in await page.locator(ROWS).all()]
        say('desk: the three attempt papers came in by themselves, newest date first, NTA before memory-based', ids == ['matched-auto-TEST_M2', 'matched-auto-TEST_N1', 'matched-auto-TEST_M1'], ids)
        say('desk: the NTA paper is read by itself: Padhe 4 / 4, jaanch 4, 1 jodi', await becomes(page, 'matched-auto-line-TEST_N1', 'Padhe 4 / 4', 'jaanch 4', 'jodiyan 1'), await text(page, 'matched-auto-line-TEST_N1'))
        say('desk: "Ginti isi se" on the NTA paper only', await page.get_by_test_id('matched-auto-counted-TEST_N1').count() == 1 and not await page.get_by_test_id('matched-auto-counted-TEST_M1').count())
        say('desk: the memory-based paper of that shift says who stands for it and waits', 'Is shift ki ginti "22 Jan 2027 · Shift 1 · NTA" se ho rahi hai' in await text(page, 'matched-auto-note-TEST_M1')
            and 'Padhe 0 / 4' in await text(page, 'matched-auto-line-TEST_M1'), (await text(page, 'matched-auto-note-TEST_M1'), await text(page, 'matched-auto-line-TEST_M1')))
        say('desk: an Off paper is read too and shows Off', await becomes(page, 'matched-auto-line-TEST_M2', 'ruke 1') and await text(page, 'matched-auto-state-TEST_M2') == 'Off',
            (await text(page, 'matched-auto-line-TEST_M2'), await text(page, 'matched-auto-state-TEST_M2')))
        say('desk: the stopped question is named with its step', 'Q2: shortlist par ruka' in await text(page, 'matched-auto-stops-TEST_M2'), await text(page, 'matched-auto-stops-TEST_M2'))
        await page.screenshot(path=f'{SS}/desk_papers.jpeg', quality=30)
        await page.get_by_test_id('matched-auto-retry-TEST_M2').click()
        say('desk: "Dobara" sends it on: ruke 0, jaanch 3', await becomes(page, 'matched-auto-line-TEST_M2', 'Padhe 3 / 3', 'jaanch 3', 'ruke 0'), await text(page, 'matched-auto-line-TEST_M2'))
        say('desk: nothing stopped is left on that paper', not await page.get_by_test_id('matched-auto-stops-TEST_M2').count())
        await page.get_by_test_id('matched-auto-toggle-TEST_N1').click()
        await page.get_by_test_id('matched-auto-counted-TEST_M1').wait_for(timeout=20000)
        say('desk: "Count se hatao" on the NTA paper: the memory-based one stands and is read', await becomes(page, 'matched-auto-line-TEST_M1', 'Padhe 4 / 4', 'jaanch 4')
            and not await page.get_by_test_id('matched-auto-counted-TEST_N1').count(), await text(page, 'matched-auto-line-TEST_M1'))
        await page.get_by_test_id('matched-auto-toggle-TEST_N1').click()
        await page.get_by_test_id('matched-auto-counted-TEST_N1').wait_for(timeout=20000)
        say('desk: "Count mein lao": the NTA paper stands again', not await page.get_by_test_id('matched-auto-counted-TEST_M1').count())
        await page.get_by_test_id('matched-auto-open-TEST_N1').click()
        await page.get_by_test_id('matched-paper-detail').wait_for(timeout=20000)
        say('desk: "Sawaal dekho": 4 questions, one pair to pass or remove', await page.locator('[data-testid="matched-paper-detail"] tbody tr').count() == 4
            and await page.locator('[data-testid^="matched-pair-pass-"]').count() == 1)
        await page.screenshot(path=f'{SS}/desk_detail.jpeg', quality=30)
        say('desk: the 2026 PYQ paper is shown as our database, with no add buttons (5 Dec)', '(2026: 1, 2025: 0)' in await text(page, 'matched-pyq-database')
            and not await page.get_by_test_id('matched-paper-add-memory-TEST_OLD').count() and not await page.get_by_test_id('matched-paper-TEST_N1').count())
        await page.get_by_test_id('matched-aits-join').click()
        await page.wait_for_timeout(2500)
        say('desk: "Dobara jodo" answers and the line stays', await text(page, 'matched-aits-attached') == '4' and await text(page, 'matched-aits-jod') == 'taaza', await text(page, 'matched-aits-line'))
        say('desk: no console errors / failed API calls', not logs and not bad, (logs[:3], bad[:5]))
    finally:
        print('desk bad', bad[:8], 'logs', logs[:4], flush=True)
        await br.close()


async def mob(pw):
    br, page, bad, logs = await start(pw, 'mob', '/super-admin/matched?tab=papers')
    try:
        await page.get_by_test_id('matched-auto-list').wait_for(timeout=30000)
        say('mob: the attempt papers and their lines', await page.locator(ROWS).count() == 3 and 'Padhe' in await text(page, 'matched-auto-line-TEST_N1'))
        say('mob: no horizontal overflow (Real papers)', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_papers.jpeg', quality=30)
        await page.get_by_test_id('matched-auto-open-TEST_N1').click()
        await page.get_by_test_id('matched-paper-detail').wait_for(timeout=20000)
        sw, vw = await page.evaluate('document.documentElement.scrollWidth'), await page.evaluate('document.documentElement.clientWidth')
        say('mob: the questions table does not widen the page', sw <= vw + 1, (sw, vw))
        await page.get_by_test_id('matched-tab-upload').click()
        await page.get_by_test_id('matched-aits-line').wait_for(timeout=20000)
        say('mob: no horizontal overflow (first page with the AITS line)', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_home.jpeg', quality=30)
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
