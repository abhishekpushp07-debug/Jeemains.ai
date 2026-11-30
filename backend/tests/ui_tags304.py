"""TEST-ONLY iteration 304 browser walk: the highlight cards under the Score (a Student Choice paper and a chapter test), their
"Sawaal dekho" list, and a Student Choice copy's tags in Solutions. /api is routed to tests/tags_bridge304.py (127.0.0.1:8804).
Run: cd /app/backend && python tests/ui_tags304.py [desk] [mob]
"""
import asyncio
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge304')
os.environ.setdefault('BRIDGE_PORT', '8804')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright
from ui_cut210 import BASE, RESULT, open_as, overflow, say

with open('/root/p2/uibridge304/bridge.json') as f:
    INFO = json.load(f)
SS = '/app/.screenshots/ui304'
os.makedirs(SS, exist_ok=True)
CSET, CHAPTER = f"{BASE}/results/{INFO['cset_attempt']}", f"{BASE}/results/{INFO['set_attempt']}"


async def walk(pw, size):
    br, sp, bad, logs = await open_as(pw, 'student', size)
    await sp.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))

    def S(t):
        return sp.locator(f'[data-testid="{t}"]')

    async def text(loc):
        return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''

    async def overview(url):
        await sp.goto(url + '?a=overview')
        await sp.wait_for_selector('[data-testid=a2-section-overview]', timeout=40000)
        await sp.wait_for_selector('[data-testid=a2-paper-cards]', timeout=30000)
        await sp.wait_for_timeout(700)

    async def shot(name):
        await sp.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')
    try:
        await overview(CSET)
        c0, c1 = await text(S('a2-paper-card-0')), await text(S('a2-paper-card-1'))
        say(f'{size}: Student Choice result: two cards under the Score, the website\'s words, one a shift',
            await S('a2-paper-card-title-0').inner_text() in ('JEE Main 2027 mein aaya', 'JEE MAIN 2027 MEIN AAYA') and 'Is test ka 1 sawaal 25 Jan · Shift 1 mein aaya' in c0
            and 'Is test ka 1 sawaal 22 Jan · Shift 2 mein aaya' in c1 and await S('a2-paper-card-2').count() == 0, (c0, c1))
        score = await sp.evaluate("() => { const s = document.querySelector('[data-testid=a2-block-score]'), c = document.querySelector('[data-testid=a2-paper-cards]');"
                                  " return s && c ? c.getBoundingClientRect().top - s.getBoundingClientRect().bottom : null; }")
        say(f'{size}: the cards sit right under the Score block', score is not None and 0 <= score < 60, score)
        await S('a2-paper-cards').scroll_into_view_if_needed()
        await sp.evaluate('window.scrollBy(0, -220)')
        await sp.wait_for_timeout(400)
        await shot('choice_cards')
        if size == 'mob':
            await overflow(sp, size + ' overview with cards')
        await S('a2-paper-card-open-0').click()
        await sp.wait_for_selector('[data-testid=a2-drill]', timeout=10000)
        rows = await sp.locator('[data-testid^=a2-drill-q-]').count()
        say(f'{size}: "Sawaal dekho" opens exactly the question that card names', rows == 1 and await S(f"a2-drill-q-{INFO['n1']}").count() == 1
            and 'JEE Main 2027 mein aaya' in await text(S('a2-drill-title')), (rows, await text(S('a2-drill-title'))))
        await shot('choice_drill')
        await S(f"a2-drill-q-{INFO['n1']}").click()
        await sp.wait_for_selector(f"[data-testid=solution-tag-chips-{INFO['n1']}]", timeout=30000)
        await sp.wait_for_timeout(600)
        chips = await text(S(f"solution-tag-chips-{INFO['n1']}"))
        say(f'{size}: tapping it opens its solution, with the tags of the question it was copied from', 'TEST Topic Alpha' in chips and 'AITS Mock 03' in chips, chips)
        await shot('choice_solution')

        await overview(CHAPTER)
        c0, c1 = await text(S('a2-paper-card-0')), await text(S('a2-paper-card-1'))
        say(f'{size}: chapter test result: card 1 the shift with the most, card 2 the rest together', 'Is test ke 2 sawaal 25 Jan · Shift 1 mein aaye' in c0
            and 'Is test ke 2 aur sawaal 2 aur shift mein aaye' in c1, (c0, c1))
        await S('a2-paper-card-open-1').click()
        await sp.wait_for_selector('[data-testid=a2-drill]', timeout=10000)
        got = sorted([await e.get_attribute('data-testid') for e in await sp.locator('[data-testid^=a2-drill-q-]').all()])
        want = sorted(f'a2-drill-q-{n}' for n in INFO['set_n'][2:])
        say(f'{size}: the second card opens its two questions (Q7 and Q3)', got == want, (got, want))
        await shot('chapter_cards')
    except Exception as e:  # noqa: BLE001
        say(f'{size}: walk', False, repr(e)[:500])
        await shot('err')
    finally:
        failed = [b for b in bad if (b[0] >= 500 or '/question-tags' in b[1] or '/analysis' in b[1]) and not any(k in b[1] for k in ('/dream', '/mission', '/collect/'))]
        nesting = [x for x in logs if 'cannot be a descendant' in x or 'cannot contain a nested' in x]
        print('   failed calls:', bad[:8], '| console:', logs[:4], flush=True)
        say(f'{size}: no failed call for the tags or the analysis, no page error, no wrong HTML nesting', not failed and not nesting
            and not [x for x in logs if 'PAGEERROR' in x], (failed[:4], logs[:3]))
        await br.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
