"""TEST-ONLY check (7 Dec 2026), SEO Phase 1 pocket 8: the page /how-we-check and, under every PYQ solution, "Report a mistake" (an email
to the Contact page's address with the page filled in) and "How we check solutions". Same bridge, test server and build as the other walks.
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/seo_trust_check.py http://127.0.0.1:8792 /root/p2/rffe/build"""
import asyncio
import re
import sys
import urllib.parse
from pathlib import Path

from playwright.async_api import async_playwright

BASE, BUILD = sys.argv[1].rstrip('/'), Path(sys.argv[2])
Q2 = '/jee-main/pyq/2025-jan-22-shift-1/q2'
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


t = (BUILD / 'how-we-check.html').read_text()
check('built /how-we-check: title, H1, canonical', '<title>How We Check JEE Main PYQ Solutions | NeetLive.ai</title>' in t
      and 'How we check every PYQ solution' in t and '<link rel="canonical" href="https://jeelive.ai/how-we-check"' in t)
for words in ("The answer shown is the paper&#x27;s answer key", 'prepared automatically from the printed paper', 'at least 30 students',
              'papers whose every question is read and tagged', 'mailto:witcircle07@gmail.com', 'not affiliated with NTA'):
    check(f'built /how-we-check says: {words[:50]}', words in t or words.replace('&#x27;', "'") in t or words.replace('&#x27;', '&#39;') in t)
check('built /how-we-check: no "official key" claim', 'official answer key' not in t.lower() and 'official key' not in t.lower())
check('/how-we-check is indexable (no noindex)', 'noindex' not in t.split('</head>')[0])
check('sitemap lists /how-we-check', '<loc>https://jeelive.ai/how-we-check</loc>' in (BUILD / 'sitemap.xml').read_text())

q = (BUILD / (Q2.strip('/') + '.html')).read_text()
m = re.search(r'<a href="(mailto:[^"]+)" data-testid="pyq-report-mistake">Report a mistake</a>', q)
href = m.group(1).replace('&amp;', '&') if m else ''
u = urllib.parse.urlparse(href)
qs = urllib.parse.parse_qs(u.query)
check('built q2: Report a mistake is an email to the Contact address', u.scheme == 'mailto' and u.path == 'witcircle07@gmail.com', href)
check('built q2: subject names the question', qs.get('subject') == ['Mistake: JEE Main 22 Jan 2025 Shift 1, Question 2'], qs.get('subject'))
check('built q2: body carries the page address', (qs.get('body') or [''])[0].startswith(f'Page: https://jeelive.ai{Q2}\n'), qs.get('body'))
check('built q2: the report line sits outside the folded solution (always visible)', q.index('</details>') < q.index('pyq-report-mistake') < q.index('</section>', q.index('</details>')))
check('built q2: How we check solutions link + in Keep practising', 'href="/how-we-check" data-testid="pyq-how-we-check"' in q and '>How we check every PYQ solution</a>' in q)
for p in ('/jee-main/pyq/2025-jan-22-shift-1', '/jee-main/pyq/mathematics', '/jee-main/pyq/mathematics/test-chapter-a', '/jee-main/pyq/2025'):
    check(f'built {p}: links How we check', 'href="/how-we-check"' in (BUILD / (p.strip('/') + '.html')).read_text())
check('built /how-we-check carries its own look class (seo-trust)', '<div class="container page seo-page seo-trust">' in t)
other = (BUILD / 'jee-main/free-mock-tests.html').read_text()
check('built /jee-main/free-mock-tests is unchanged (no extra class)', '<div class="container page seo-page">' in other and 'seo-trust' not in other)


async def browser():
    async with async_playwright() as pw:
        for kind, launch, kw in [('chrome1440', pw.chromium, {'viewport': {'width': 1440, 'height': 900}}),
                                 ('iphone390', pw.webkit, {'viewport': {'width': 390, 'height': 844}, 'is_mobile': True, 'has_touch': True,
                                  'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'})]:
            br = await launch.launch()
            pg = await (await br.new_context(**kw)).new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(BASE + Q2, wait_until='domcontentloaded')
            await pg.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
            rep = pg.locator('[data-testid=pyq-question-page] [data-testid=pyq-report-mistake]')
            check(f'{kind}: Report a mistake visible before opening the solution', await rep.is_visible()
                  and not await pg.locator('.pyq-solution').is_visible())
            await pg.locator('[data-testid=pyq-question-page] [data-testid=pyq-how-we-check]').click()
            await pg.get_by_test_id('seo-h1').wait_for(timeout=30000)
            check(f'{kind}: How we check opens in the app with its own title', pg.url.endswith('/how-we-check')
                  and await pg.get_by_test_id('seo-h1').inner_text() == 'How we check every PYQ solution' and 'How We Check' in await pg.title(), pg.url)
            canon = await pg.evaluate("() => (document.querySelector('link[rel=canonical]') || {}).href")
            check(f'{kind}: canonical follows', (canon or '').endswith('/how-we-check'), canon)
            spacing = "() => [...document.querySelectorAll('[data-testid=seo-page] .seo-section h2')].map(h => getComputedStyle(h).letterSpacing)"
            ls = await pg.evaluate(spacing)
            check(f'{kind}: /how-we-check card headings are not squeezed (-0.2px, was -1.8px)', ls and all(x == '-0.2px' for x in ls), ls)
            await pg.goto(BASE + '/jee-main/free-mock-tests', wait_until='domcontentloaded')
            await pg.get_by_test_id('seo-h1').wait_for(timeout=30000)
            ls = await pg.evaluate(spacing)
            check(f'{kind}: other Google pages keep their headings exactly as before (-1.8px)', ls and all(x == '-1.8px' for x in ls), ls)
            await pg.go_back()
            await pg.get_by_test_id('seo-h1').wait_for(timeout=30000)
            if kind == 'iphone390':
                sw = await pg.evaluate('() => document.documentElement.scrollWidth - window.innerWidth')
                check(f'{kind}: no sideways scroll on /how-we-check', sw <= 1, sw)
                await pg.screenshot(path='/root/p2/trust_iphone390.png')
            check(f'{kind}: no page errors', not errs, errs)
            await br.close()

asyncio.run(browser())
print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)
