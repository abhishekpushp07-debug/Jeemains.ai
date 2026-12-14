"""TEST-ONLY (T1, Dec 2026): adversarial browser checks of the built JEE Main PYQ pages on the same-origin test server.
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 /app/backend/tests/t1_pyq_walk_adv.py http://127.0.0.1:8792"""
import asyncio, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1]
P = '/jee-main/pyq/2025-jan-22-shift-1'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
R = []

WATCH = """() => { window.__gap = 0; window.__marks = [];
  const look = () => { const s = document.getElementById('seo-shell'), a = document.querySelector('[data-testid^=pyq-]');
    const rootShown = getComputedStyle(document.getElementById('root')).visibility !== 'hidden' && getComputedStyle(document.getElementById('root')).display !== 'none';
    if (!s && !a) window.__gap++; if (s && a && rootShown) window.__marks.push('both'); };
  new MutationObserver(look).observe(document.documentElement, {subtree: true, childList: true}); }"""


def check(name, ok, detail=''):
    R.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


async def walk(br, label, vw, vh, ua=None):
    kw = {'user_agent': ua, 'is_mobile': True, 'has_touch': True} if ua else {}
    # 1) no JavaScript (a crawler that does not run scripts): the built page is readable
    ctx = await br.new_context(viewport={'width': vw, 'height': vh}, java_script_enabled=False, **kw)
    page = await ctx.new_page()
    await page.goto(BASE + P + '/q1')
    check(f'{label} noJS: h1 + options + folded solution visible', await page.locator('#seo-shell h1').is_visible()
          and await page.locator('#seo-shell .pyq-options li').count() == 4 and not await page.locator('#seo-shell .pyq-solution').is_visible())
    sw = await page.evaluate('document.documentElement.scrollWidth')
    check(f'{label} noJS: no horizontal overflow', sw <= vw + 1, sw)
    await page.screenshot(path=f'/root/p2/t1_{label}_nojs_q1.png', quality=40, type='jpeg')
    await ctx.close()

    ctx = await br.new_context(viewport={'width': vw, 'height': vh}, **kw)
    await ctx.add_init_script(WATCH.replace('() => {', '(() => {', 1).rstrip() + ')();' if False else
                              "document.addEventListener('DOMContentLoaded', " + WATCH + ");")
    page = await ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    await page.goto(BASE + P + '/q1', wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    await page.wait_for_timeout(500)
    gap, marks = await page.evaluate('[window.__gap, window.__marks.length]')
    check(f'{label}: no blank frame between shell and app (gap mutations={gap}, both-shown={marks})', gap == 0 and marks == 0, (gap, marks))
    check(f'{label}: q1 has no prev link, has next', await page.locator('.pyq-prev').count() == 0 and await page.locator('.pyq-next').count() == 1)
    # 2) a real tap on "Question 2 ->": does the app move in place (SPA) or reload the whole page?
    await page.evaluate('window.__spa_marker = 42')
    await page.locator('[data-testid=pyq-question-page] .pyq-next').click()
    await page.wait_for_url('**/q2', timeout=20000)
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    await page.wait_for_function("document.querySelector('[data-testid=pyq-question-page] h1')?.textContent.includes('Question 2')", timeout=20000)
    spa = await page.evaluate('window.__spa_marker === 42')
    check(f'{label}: tapping next question moves in-app (no full page reload)', spa, 'full reload happened: links inside dangerouslySetInnerHTML are plain <a>')
    check(f'{label}: after next, title + canonical follow', 'Q2' in await page.title() and (await page.evaluate("document.querySelector('link[rel=canonical]')?.href || ''")).endswith(P + '/q2'))
    check(f'{label}: one canonical only', await page.locator('link[rel=canonical]').count() == 1, await page.locator('link[rel=canonical]').count())
    check(f'{label}: q2 solution folded again', not await page.locator('.pyq-solution').is_visible())
    await page.go_back()
    await page.wait_for_function("document.querySelector('[data-testid=pyq-question-page] h1')?.textContent.includes('Question 1')", timeout=20000)
    await page.wait_for_function("document.title.includes('Q1')", timeout=3000)
    check(f'{label}: back button returns to q1', 'Q1' in await page.title())
    # 3) last public question: q21 numerical, no next
    await page.goto(BASE + P + '/q21', wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    check(f'{label}: q21 numerical: no options, no next, prev q6', await page.locator('.pyq-options').count() == 0 and await page.locator('.pyq-next').count() == 0
          and 'Question 6' in await page.locator('.pyq-prev').inner_text())
    await page.locator('.pyq-reveal summary').click()
    check(f'{label}: q21 key shown', 'Answer:' in await page.locator('.pyq-key').inner_text())
    # 4) not-public addresses: held question, year with no paper, bad q
    for path in (P + '/q7', '/jee-main/pyq/2024', P + '/q99', '/jee-main/pyq/2025-apr-02-shift-1'):
        await page.goto(BASE + path, wait_until='domcontentloaded')
        await page.get_by_test_id('pyq-missing').wait_for(timeout=30000)
        robots = await page.locator('meta[name=robots]').get_attribute('content') if await page.locator('meta[name=robots]').count() else None
        canon = await page.evaluate("[...document.querySelectorAll('link[rel=canonical]')].map(l=>l.href)")
        check(f'{label}: {path} -> not here + noindex, no home canonical', robots and 'noindex' in robots and 'https://jeelive.ai/' not in canon, (robots, canon))
        check(f'{label}: {path} no leftover home text', await page.locator('.seo-static').count() == 0 or not await page.locator('.seo-static').first.is_visible())
    # 5) hub link click goes to paper page
    await page.goto(BASE + '/jee-main/pyq', wait_until='domcontentloaded')
    await page.locator(f'[data-testid=seo-page] a[href="{P}"]').first.click()
    await page.get_by_test_id('pyq-paper-page').wait_for(timeout=30000)
    check(f'{label}: hub -> paper page', await page.locator('.pyq-keys tbody tr').count() == 7)
    sw = await page.evaluate('document.documentElement.scrollWidth')
    check(f'{label}: paper page no horizontal overflow', sw <= vw + 1, sw)
    await page.screenshot(path=f'/root/p2/t1_{label}_paper.png', quality=40, type='jpeg')
    await page.goto(BASE + P + '/q3', wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    await page.locator('.pyq-reveal summary').click()
    await page.wait_for_timeout(600)
    sw = await page.evaluate('document.documentElement.scrollWidth')
    check(f'{label}: q3 open solution no overflow', sw <= vw + 1, sw)
    await page.screenshot(path=f'/root/p2/t1_{label}_q3.png', quality=40, type='jpeg')
    check(f'{label}: no page errors', not errs, errs[:3])
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        await walk(br, 'chrome1920', 1920, 1080)
        await br.close()
        br = await pw.webkit.launch()
        await walk(br, 'iphone390', 390, 844, IPHONE)
        await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')

asyncio.run(main())
