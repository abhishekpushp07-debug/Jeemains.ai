"""TEST-ONLY iteration 274 browser walk (charan 4): marks open at once after a submission; the Mission popup comes only when Analysis
is opened, once per attempt, with "Abhi nahi, Analysis dikhao"; the old share-before-result lock no longer hides anything.
/api is routed to tests/series_bridge272.py (127.0.0.1:8792). Run: cd /app/backend && python tests/ui_mission274.py [desk] [mob]
"""
import asyncio, json, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge272'); os.environ.setdefault('BRIDGE_PORT', '8792')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402

INFO = json.load(open('/root/p2/uibridge272/bridge.json'))
SS = '/app/.screenshots/ui274'; os.makedirs(SS, exist_ok=True)
AID, SAID = INFO['attempt'], INFO['series_attempt']


async def walk(pw, size):
    br, p, bad, _ = await open_as(pw, 'student', size)
    S = lambda t: p.locator(f'[data-testid="{t}"]')  # noqa: E731

    async def shot(name):
        await p.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')

    async def due(key, id):
        await p.evaluate("([k]) => localStorage.setItem(k, '1')", [f'{key}.{id}'])

    async def keys(id):
        return await p.evaluate("([id]) => [localStorage.getItem('mission_popup.' + id), localStorage.getItem('share_gate.' + id)]", [id])
    try:
        await p.goto(BASE + '/home'); await p.wait_for_timeout(1500)
        await due('mission_popup', AID)
        await p.goto(BASE + '/results/' + AID); await p.wait_for_selector('[data-testid=results-score-total]', timeout=30000); await p.wait_for_timeout(1500)
        say(f'{size}: fresh submission: the marks are on screen at once, with "Analysis dekho"; no popup and no share screen yet',
            await S('results-score-total').is_visible() and await S('result-analysis-door').count() == 1 and await S('mission-popup').count() == 0
            and await S('share-gate').count() == 0, await S('results-score-total').inner_text())
        await shot('marks')
        await S('result-view-solutions').first.click() if await S('result-view-solutions').count() else None
        await p.wait_for_timeout(800)
        say(f'{size}: Solutions open without any popup', await S('mission-popup').count() == 0, p.url)
        await S('result-view-analysis').click()   # the Analysis tab, after Solutions
        await p.wait_for_selector('[data-testid=mission-popup]', timeout=10000)
        say(f'{size}: opening Analysis shows the Mission popup with "Share karo" and "Abhi nahi, Analysis dikhao"',
            await S('mission-popup-share').count() == 1 and 'Abhi nahi' in await S('mission-popup-skip').inner_text(), '')
        await p.wait_for_timeout(1200); await shot('popup')
        if size == 'mob':
            await overflow(p, size + ' Mission popup')
        await S('mission-popup-skip').click(); await p.wait_for_timeout(1200)
        say(f'{size}: "Abhi nahi" closes it and the Analysis opens', await S('mission-popup').count() == 0 and await S('result-analysis-door').count() == 0
            and await S('analysis2').count() >= 1 and await keys(AID) == [None, None], await keys(AID))
        await p.reload(); await p.wait_for_selector('[data-testid=results-score-total], [data-testid=analysis2]', timeout=30000); await p.wait_for_timeout(1500)
        say(f'{size}: once per attempt: opening it again shows no popup', await S('mission-popup').count() == 0 and await S('result-analysis-door').count() == 0, '')

        await due('share_gate', AID)
        await p.reload(); await p.wait_for_selector('[data-testid=results-score-total]', timeout=30000); await p.wait_for_timeout(1200)
        say(f'{size}: an attempt locked by the old share screen now opens its marks (the popup waits for Analysis)', await S('result-analysis-door').count() == 1
            and await S('share-gate').count() == 0 and await S('mission-popup').count() == 0, '')
        await S('result-open-analysis').click(); await p.wait_for_selector('[data-testid=mission-popup]', timeout=10000)
        await p.keyboard.press('Escape'); await p.wait_for_timeout(1000)
        say(f'{size}: closing the popup also opens the Analysis and ends it for this attempt', await S('mission-popup').count() == 0 and await keys(AID) == [None, None], await keys(AID))

        await due('mission_popup', SAID)
        await p.goto(BASE + '/series/all-india-jee/analysis/' + SAID); await p.wait_for_selector('[data-testid=series-analysis-detail]', timeout=30000)
        await p.wait_for_selector('[data-testid=mission-popup]', timeout=10000)
        say(f'{size}: All India day Analysis: the popup comes on opening it, the page is behind it (not a gate)', await S('series-analysis-detail-title').count() == 1, '')
        await S('mission-popup-skip').click(); await p.wait_for_timeout(800)
        await p.reload(); await p.wait_for_selector('[data-testid=series-analysis-detail]', timeout=30000); await p.wait_for_timeout(1500)
        say(f'{size}: and only once', await S('mission-popup').count() == 0 and await keys(SAID) == [None, None], await keys(SAID))
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500]); await shot('err')
    finally:
        both = [b for b in bad if '/dream' not in b[1] and '/collect/' not in b[1] and '/mission/me' not in b[1]   # the app server, not reachable from a test bridge
                and not ('/attempts/TEST-sa-' in b[1] and b[0] == 409)]   # hand-written series attempts have no questions to analyse
        say(f'{size}: no server error', not [b for b in both if b[0] >= 500], both[:6])
        await br.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
