"""TEST-ONLY 9 Dec: the All India start flow. Home card Start -> series hub (never straight into the paper) -> the start pop-up;
'Abhi nahi' starts nothing; 'Haan, shuru karo' runs the paper's own checked start. Hub Start buttons and a missed day open the same
pop-up. Paper-ready line, AITS Leaderboard link, Score / Rank switch. /api routed to tests/series_hub_bridge227.py (clock at day 6).
Run: BRIDGE_OUT=/tmp/uibridge227 BRIDGE_PORT=8775 python tests/ui_series_start1209.py
"""
import asyncio, json, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge227'); os.environ.setdefault('BRIDGE_PORT', '8775')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import ui_cut210  # noqa: E402
from ui_cut210 import open_as, BASE, say, RESULT, OVERFLOW  # noqa: E402

ui_cut210.SIZES['tiny'] = (340, 760)
INFO = json.load(open('/tmp/uibridge227/bridge.json'))
SS = '/root/p2/ui_start1209'; os.makedirs(SS, exist_ok=True)
HUB = '/series/all-india-jee'


async def sheet(page):
    await page.wait_for_selector('[data-testid=series-start-confirm]', timeout=15000)
    await page.wait_for_timeout(450)


async def walk(pw, size, final):
    br, page, bad, logs = await open_as(pw, 'hero', size)
    starts = []
    page.on('request', lambda r: starts.append(r.url) if r.method == 'POST' and r.url.endswith('/start') else None)
    try:
        await page.goto(BASE + '/home'); await page.wait_for_selector('[data-testid=series-feature-cta]', timeout=30000)
        for _ in range(40):
            if 'Start' in await page.locator('[data-testid=series-feature-cta]').inner_text(): break
            await page.wait_for_timeout(250)
        cta = page.locator('[data-testid=series-feature-cta]')
        say(f'{size}: home card says Start today', 'Start today' in await cta.inner_text(), await cta.inner_text())
        say(f'{size}: home card links to the hub, not the paper', (await cta.get_attribute('href')) == HUB, await cta.get_attribute('href'))
        await cta.click()
        await page.wait_for_url('**' + HUB, timeout=15000)
        await sheet(page)
        say(f'{size}: hub opens with the start pop-up', await page.locator('[data-testid=series-start-confirm-day]').inner_text() == 'DAY 6 · LIVE TODAY · 14 DEC', await page.locator('[data-testid=series-start-confirm-day]').inner_text())
        say(f'{size}: pop-up names the window', 'IST' in await page.locator('[data-testid=series-start-confirm-window]').inner_text(), '')
        await page.screenshot(path=f'{SS}/{size}_sheet_today.png')
        say(f'{size}: pop-up fits the screen', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.click('[data-testid=series-start-confirm-no]'); await page.wait_for_timeout(500)
        say(f'{size}: Abhi nahi closes and stays on the hub', await page.locator('[data-testid=series-start-confirm]').count() == 0 and page.url.endswith(HUB), page.url)
        say(f'{size}: nothing started yet', not starts, starts)
        await page.reload(); await page.wait_for_selector('[data-testid=streak-journey]', timeout=30000); await page.wait_for_timeout(1200)
        say(f'{size}: reload does not reopen the pop-up', await page.locator('[data-testid=series-start-confirm]').count() == 0, '')
        say(f'{size}: paper-ready line', await page.locator('[data-testid=series-paper-ready]').count() == 1, '')
        await page.evaluate("window.open = u => { window.__opened = u; return null; }")
        await page.click('[data-testid=streak-share]')
        opened = await page.evaluate('window.__opened || ""')
        say(f'{size}: streak share sends the streak words to WhatsApp', opened.startswith('https://api.whatsapp.com/send?text=') and 'din%20poore' in opened, opened[:160])
        await page.screenshot(path=f'{SS}/{size}_hub_top.png')
        fake = {'series_id': 'x', 'days': [{'day': d, 'date': INFO['days'][str(d)], 'attempt_id': INFO['attempts'][str(d)], 'rank': r, 'n': 5120, 'score': s, 'maximum': 300}
                                           for d, r, s in ((1, 412, 188), (2, 288, 205), (3, 301, 61))], 'updated_at': 0}
        await page.route('**/api/series/all-india-jee/my-days', lambda route: route.fulfill(status=200, content_type='application/json', body=json.dumps(fake)))
        await page.click('[data-testid=series-trend-mode-rank]')
        await page.wait_for_selector('[data-testid=series-rank-point-3]', timeout=15000)
        say(f'{size}: Rank journey draws every released day', await page.locator('[data-testid^=series-rank-point-]').count() == 3, '')
        st = await page.locator('[data-testid=series-rank-status]').inner_text()
        say(f'{size}: Rank journey names best and latest', 'Best #288 (Day 2)' in st and '#301 of 5,120 (Day 3)' in st, st)
        await page.locator('[data-testid=series-trend-mode-rank]').scroll_into_view_if_needed(); await page.wait_for_timeout(400)
        await page.screenshot(path=f'{SS}/{size}_rank.png')
        await page.locator('[data-testid=series-rank-point-2]').dispatch_event('click')
        await page.wait_for_url('**/analysis/' + INFO['attempts']['2'], timeout=15000)
        say(f'{size}: a Rank point opens that day analysis', True)
        await page.go_back(); await page.go_back(); await page.wait_for_selector('[data-testid=streak-journey]', timeout=20000); await page.wait_for_timeout(800)
        await page.unroute('**/api/series/all-india-jee/my-days')
        say(f'{size}: back from it lands on the hub', page.url.endswith(HUB), page.url)
        await page.click('[data-testid=series-trend-mode-rank]')
        await page.wait_for_selector('[data-testid=series-rank-journey],[data-testid=series-rank-empty]', timeout=15000)
        say(f'{size}: real /my-days answers without error', await page.locator('[data-testid=series-rank-error]').count() == 0, '')
        await page.click('[data-testid=series-trend-mode-score]'); await page.wait_for_selector('[data-testid=series-trend]', timeout=10000)
        await page.click('[data-testid=series-chip-4]'); await sheet(page)
        say(f'{size}: missed day opens the pop-up as practice', await page.locator('[data-testid=series-start-confirm-practice]').count() == 1, '')
        await page.screenshot(path=f'{SS}/{size}_sheet_archive.png')
        await page.keyboard.press('Escape'); await page.wait_for_timeout(500)
        say(f'{size}: Escape closes, still nothing started', not starts and page.url.endswith(HUB), (starts, page.url))
        row = lambda rank, name, handle, you: {'rank': rank, 'name': name, 'named': True, 'handle': handle, 'score': 454 - rank, 'days': 3, 'attempted': 200, 'accuracy': 80.5, 'time': 30000, 'is_you': you}
        board = {'state': 'ready', 'n': 5120, 'title': 'x', 'days_counted': 3, 'maximum': 900, 'min_finishers': 10, 'query': '',
                 'rows': [row(1, 'TEST Topper', 'a' * 16, False), row(9, 'TEST Hero', 'b' * 16, True)], 'around': [], 'found': [], 'you': row(9, 'TEST Hero', 'b' * 16, True)}
        await page.route('**/api/series/all-india-jee/leaderboard', lambda route: route.fulfill(status=200, content_type='application/json', body=json.dumps(board)))
        await page.click('[data-testid=series-open-leaderboard]')
        await page.wait_for_url('**/analysis?tab=series', timeout=15000)
        say(f'{size}: AITS Leaderboard link opens the whole-series board', True)
        await page.wait_for_selector('[data-testid=series-board],[data-testid=series-board-none],[data-testid=series-board-error]', timeout=15000)
        if await page.locator('[data-testid=series-board-you]').count():
            say(f'{size}: board has name + share on your row', await page.locator('[data-testid=series-board-name-ask]').count() == 1 and await page.locator('[data-testid=series-board-share]').count() == 1, '')
            await page.evaluate("window.open = u => { window.__opened = u; return null; }")
            await page.click('[data-testid=series-board-share]')
            opened = await page.evaluate('window.__opened || ""')
            say(f'{size}: rank share sends the series Rank', '%239%20(5%2C120%20students%20mein)' in opened, opened[:200])
        else:
            say(f'{size}: board shows your row', False, 'no series-board-you')
        await page.unroute('**/api/series/all-india-jee/leaderboard')
        await page.screenshot(path=f'{SS}/{size}_board.png')
        if not final:
            return
        await page.go_back(); await page.wait_for_selector('[data-testid=today-marks-button]', timeout=20000); await page.wait_for_timeout(800)
        await page.click('[data-testid=today-marks-button]'); await sheet(page)
        await page.click('[data-testid=series-start-confirm-yes]')
        await page.wait_for_url('**/sets/' + INFO['sets']['6'], timeout=20000)
        for _ in range(40):
            if starts: break
            await page.wait_for_timeout(250)
        say(f'{size}: Haan runs the checked start of today', any(INFO['sets']['6'] in u for u in starts), (page.url, starts))
        await page.wait_for_timeout(1200)
        await page.screenshot(path=f'{SS}/{size}_started.png')
    finally:
        # /dream and /mission need the app server (not in the bridge) and /collect is site analytics: all outside this walk.
        bad = [b for b in bad if not b[1].endswith('/start') and not b[1].startswith(('/dream', '/collect', '/mission'))]
        say(f'{size}: no page errors', not [x for x in logs if 'PAGEERROR' in x], logs[:3])
        say(f'{size}: no 5xx', not [b for b in bad if b[0] >= 500], bad[:5])
        await br.close()


async def main():
    async with async_playwright() as pw:
        sizes = sys.argv[1:] or ['desk', 'mob', 'tiny']
        for i, size in enumerate(sizes):
            await walk(pw, size, i == len(sizes) - 1)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
