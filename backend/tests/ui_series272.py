"""TEST-ONLY iteration 272 browser walk (charan 2): the "Poori series" tab on the All India series Analysis page, and the owner's
"Test account" button in Super Admin › Students. /api is routed to tests/series_bridge272.py (127.0.0.1:8792).
Run: cd /app/backend && python tests/ui_series272.py [desk] [mob]
"""
import asyncio, json, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge272'); os.environ.setdefault('BRIDGE_PORT', '8792')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402

INFO = json.load(open('/root/p2/uibridge272/bridge.json'))
SS = '/app/.screenshots/ui272'; os.makedirs(SS, exist_ok=True)


async def walk(pw, size):
    sbr, sp, sbad, slogs = await open_as(pw, 'student', size)
    obr, op, obad, ologs = await open_as(pw, 'owner', size)
    S = lambda t: sp.locator(f'[data-testid="{t}"]')  # noqa: E731
    O = lambda t: op.locator(f'[data-testid="{t}"]')  # noqa: E731

    async def shot(page, name):
        await page.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')

    async def text(loc):
        return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''
    try:
        await sp.goto(BASE + '/series/all-india-jee/analysis'); await sp.wait_for_selector('[data-testid=series-analysis-tab-series]', timeout=30000)
        await S('series-analysis-tab-series').click(); await sp.wait_for_selector('[data-testid=series-board]', timeout=20000); await sp.wait_for_timeout(600)
        head = await text(S('series-board-head'))
        rows = await S('series-board-top').locator('tbody tr').count()
        you = await text(S('series-board-you'))
        say(f'{size}: "Poori series" tab: 2 days, 600 marks, 3 students; my pinned row says rank #1 / 3 with 150 marks (equal with arjun; C 140 is #3)', '2' == await text(S('series-board-days')) and '600' == await text(S('series-board-maximum'))
            and '3' == await text(S('series-board-n')) and rows == 3 and '#1 / 3' in you and '150' in you, (head, rows, you))
        body = await sp.locator('[data-testid=series-board]').inner_text()
        say(f'{size}: the board shows names and totals only, no phone number', '98111' not in body and 'Riya Sharma' in body, body[:200])
        await shot(sp, 'board')
        if size == 'mob':
            await overflow(sp, size + ' Poori series')
        await S('series-board-search').fill('1'); await sp.wait_for_timeout(1500)
        found = await S('series-board-top').locator('tbody tr').count()
        say(f'{size}: search by Rank 1 finds one row', found == 1, found)
        await S('series-analysis-tab-days').click(); await sp.wait_for_timeout(800)
        say(f'{size}: "Har din" tab is the old list', await S('series-board').count() == 0 and 'tab=series' not in sp.url, sp.url)
        await op.goto(BASE + '/super-admin/students'); await op.wait_for_selector('[data-testid=student-directory]', timeout=30000)
        b = INFO['arjun']
        await O('student-test-on-' + b).click(); await op.wait_for_selector(f'[data-testid=student-test-{b}]', timeout=15000)
        say(f'{size}: owner marks a test account in Students; the row says "Test account"', await O('student-test-' + b).count() == 1 and await O('student-test-off-' + b).count() == 1, '')
        await shot(op, 'students')
        if size == 'mob':
            await overflow(op, size + ' Students')
        await O('student-test-off-' + b).click(); await op.wait_for_selector(f'[data-testid=student-test-on-{b}]', timeout=15000)
        say(f'{size}: and takes it off again', await O('student-test-' + b).count() == 0, '')
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500]); await shot(sp, 'err_student'); await shot(op, 'err_owner')
    finally:
        both = [b for b in sbad + obad if '/dream' not in b[1] and '/collect/' not in b[1]]
        say(f'{size}: no failed call and no server error', not [b for b in both if b[0] >= 500 or 'leaderboard' in b[1] or 'test-account' in b[1]], both[:6])
        await sbr.close(); await obr.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
