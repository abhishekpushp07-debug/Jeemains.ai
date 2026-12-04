"""TEST-ONLY iteration 246 UI walk: Super Admin › Matched on the preview frontend with /api routed to tests/matched_bridge246.py.
Desk: upload the owner's Engine Pack, Source B and Source A through the page, apply each, register a real paper, see the 50-mock count,
edit a card, close an issue, change the aim. Mob: the same page fits a phone. Run via tests/runners/matched_ui.sh
"""
import asyncio
import os
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge246'); os.environ.setdefault('BRIDGE_PORT', '8786')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright
from ui_cut210 import BASE, OVERFLOW, RESULT, open_as, say

SS = '/app/.screenshots/ui246'; os.makedirs(SS, exist_ok=True)
FILES = {'pack': '/root/matched/pack.zip', 'B': '/root/matched/tag_cards.xlsx', 'A': '/root/matched/admin_bank.xlsx'}


async def tab(page, name):
    await page.get_by_test_id('matched-tab-' + name).click()


async def upload_apply(page, role):
    await page.get_by_test_id('matched-input-' + role).set_input_files(FILES[role])
    btn = page.locator('[data-testid^="matched-import-apply-"]').first
    await btn.wait_for(timeout=90000)
    await btn.click()
    await page.locator(f'[data-testid="matched-file-{role}"]').wait_for(timeout=30000)
    for _ in range(60):
        if not await page.locator('[data-testid^="matched-import-apply-"]').count():
            return True
        await asyncio.sleep(1)
    return False


async def desk(pw):
    br, page, bad, logs = await open_as(pw, 'owner', 'desk')
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    try:
        await page.goto(BASE + '/super-admin/matched')
        await page.get_by_test_id('matched-page').wait_for(timeout=40000)
        say('desk: Matched opens from Super Admin with its nav link', await page.get_by_test_id('admin-nav-matched').count() == 1)
        await page.screenshot(path=f'{SS}/desk_empty.jpeg', quality=30)
        for role in ('pack', 'B', 'A'):
            say(f'desk: {role} uploaded in parts, dry run, applied from the page', await upload_apply(page, role))
        await page.reload(); await page.get_by_test_id('matched-stats').wait_for(timeout=30000)
        total = await page.get_by_test_id('matched-stat-total').inner_text()
        att = await page.get_by_test_id('matched-stat-attached').inner_text()
        say('desk: 3,750 cards; mock 01 joined to the website (75)', total.strip() == '3750' and att.strip() == '75', (total, att))
        say('desk: three files shown as kept', all([await page.get_by_test_id('matched-file-' + r).count() for r in ('A', 'B', 'pack')]))
        await page.screenshot(path=f'{SS}/desk_upload.jpeg', quality=30)
        await page.locator('[data-testid^="matched-import-view-"]').first.click()
        await page.get_by_test_id('matched-import-items').wait_for(timeout=20000)
        say('desk: dry-run rows open and page by 100', await page.locator('[data-testid="matched-import-items"] tbody tr').count() == 100)
        await tab(page, 'papers')
        await page.get_by_test_id('matched-paper-add-memory-TEST_PYQ_UI').click()
        await page.get_by_test_id('matched-paper-open-TEST_PYQ_UI').wait_for(timeout=20000)
        await asyncio.sleep(4)
        await page.get_by_test_id('matched-paper-open-TEST_PYQ_UI').click()
        await page.get_by_test_id('matched-paper-detail').wait_for(timeout=20000)
        pairs = page.locator('[data-testid^="matched-pair-pass-"]')
        for _ in range(20):
            if await pairs.count() >= 2:
                break
            await asyncio.sleep(1); await page.get_by_test_id('matched-paper-open-TEST_PYQ_UI').click(); await page.get_by_test_id('matched-paper-open-TEST_PYQ_UI').click()
        say('desk: real paper registered, AI read it once, 2 pairs suggested', await pairs.count() >= 2, await pairs.count())
        await pairs.first.click()
        await page.screenshot(path=f'{SS}/desk_papers.jpeg', quality=30)
        await tab(page, 'mocks')
        tile = page.get_by_test_id('matched-mock-count-1')
        await tile.wait_for(timeout=30000)
        n = int((await tile.inner_text()).split('/')[0])
        say('desk: mock 01 has matched questions (gate loosens to reach the aim)', n >= 2, n)
        await page.get_by_test_id('matched-mock-1').click()
        await page.get_by_test_id('matched-pairs-list').wait_for(timeout=30000)
        say('desk: a mock opens its named pairs (50 Mocks screen of 30 Nov)', await page.get_by_test_id('matched-pairs-list').count() == 1)
        await page.screenshot(path=f'{SS}/desk_mocks.jpeg', quality=30)
        await tab(page, 'cards')
        await page.get_by_test_id('matched-filter-mock').select_option('1')
        await page.get_by_test_id('matched-card-row-M01-Q01').click()
        await page.get_by_test_id('matched-card-panel').wait_for(timeout=20000)
        await page.get_by_test_id('matched-card-summary').wait_for(timeout=20000)
        before = ' '.join((await page.get_by_test_id('matched-card-summary').inner_text()).split())
        await page.get_by_test_id('matched-edit-concept_depth').click()
        await page.get_by_test_id('matched-edit-input-concept_depth').fill('90')
        await page.get_by_test_id('matched-edit-save-concept_depth').click()
        await page.get_by_test_id('matched-unedit-concept_depth').wait_for(timeout=20000)
        after = ' '.join((await page.get_by_test_id('matched-card-summary').inner_text()).split())
        say('desk: owner edit saved, Difficulty recomputed (41 -> 53)', 'Difficulty 41' in before and 'Difficulty 53' in after, (before, after))
        say('desk: AI fingerprint shown on the card', await page.get_by_test_id('matched-fingerprint').count() == 1)
        await page.screenshot(path=f'{SS}/desk_card.jpeg', quality=30)
        await page.get_by_test_id('matched-unedit-concept_depth').click()
        await page.wait_for_timeout(1500)
        say('desk: removing the edit returns Difficulty 41', 'Difficulty 41' in ' '.join((await page.get_by_test_id('matched-card-summary').inner_text()).split()))
        await page.get_by_test_id('matched-card-close').click()
        await tab(page, 'issues')
        await page.get_by_test_id('matched-issues-total').wait_for(timeout=20000)
        t0 = await page.get_by_test_id('matched-issues-total').inner_text()
        await page.locator('[data-testid^="matched-issue-resolved-"]').first.click()
        await page.wait_for_timeout(1500)
        t1 = await page.get_by_test_id('matched-issues-total').inner_text()
        say('desk: an issue resolved leaves the open list', int(t1.split()[0]) == int(t0.split()[0]) - 1, (t0, t1))
        await tab(page, 'settings')
        await page.get_by_test_id('matched-set-aim').fill('2')
        await page.get_by_test_id('matched-set-floor').fill('1')
        await page.get_by_test_id('matched-settings-save').click()
        await page.wait_for_timeout(1500)
        await tab(page, 'mocks')
        await page.get_by_test_id('matched-count-rule').wait_for(timeout=20000)
        t = await page.get_by_test_id('matched-count-rule').inner_text()
        say('desk: aim 2, floor 1 saved -> the count rule says so (50 Mocks screen of 30 Nov)', 'har mock mein 2 jodiyan chahiye (kam se kam 1)' in t, t)
        say('desk: no console errors / failed API calls', not logs and not bad, (logs[:3], bad[:5]))
    finally:
        print('desk bad', bad[:8], 'logs', logs[:4], flush=True)
        await br.close()


async def mob(pw):
    br, page, bad, logs = await open_as(pw, 'owner', 'mob')
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    try:
        await page.goto(BASE + '/super-admin/matched?tab=mocks')
        await page.get_by_test_id('matched-mocks').wait_for(timeout=40000)
        say('mob: 50 mock tiles', await page.locator('[data-testid^="matched-mock-count-"]').count() == 50)
        wide = "() => [...document.querySelectorAll('[data-testid=matched-page] *')].filter(e => e.getBoundingClientRect().width > innerWidth + 1).slice(-6).map(e => e.tagName + '.' + (e.className && e.className.toString()) + ' ' + Math.round(e.getBoundingClientRect().width))"
        say('mob: no horizontal overflow (mocks)', not await page.evaluate(OVERFLOW), (await page.evaluate(OVERFLOW), await page.evaluate(wide)))
        await page.screenshot(path=f'{SS}/mob_mocks.jpeg', quality=30)
        await tab(page, 'upload')
        await page.get_by_test_id('matched-slot-A').wait_for(timeout=20000)
        say('mob: no horizontal overflow (upload)', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_upload.jpeg', quality=30)
        await page.locator('[data-testid^="matched-import-view-"]').first.click()
        await page.get_by_test_id('matched-import-items').wait_for(timeout=20000)
        say('mob: dry-run table scrolls inside, page does not widen', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await tab(page, 'cards')
        await page.get_by_test_id('matched-cards-total').wait_for(timeout=20000)
        await page.screenshot(path=f'{SS}/mob_cards.jpeg', quality=30)
        say('mob: no console errors', not logs, logs[:3])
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
