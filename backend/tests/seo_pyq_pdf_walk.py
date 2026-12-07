"""TEST-ONLY walk (7 Dec 2026), SEO Phase 1 pocket 11: "Save as PDF" on a PYQ paper page. Signed out it is a link to the free sign-in
(next = the paper page); signed in it prints only the paper's public questions (question, options, answer, solution, maths drawn) through
the browser's own print-to-PDF. Chrome writes the real PDF with page.pdf() in print media to /tmp/pyq_paper.pdf. Same bridge/server/build.
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/seo_pyq_pdf_walk.py http://127.0.0.1:8792"""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
PAPER = '/jee-main/pyq/2025-jan-22-shift-1'
NEXT = '/login?next=%2Fjee-main%2Fpyq%2F2025-jan-22-shift-1'
STUB = "window.__prints = 0; window.print = () => { window.__prints += 1; };"
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


async def walk(br, label, kw, real_pdf=False):
    ctx = await br.new_context(**kw)
    await ctx.add_init_script(STUB)
    page = await ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    raw = await (await page.request.get(BASE + PAPER)).text()
    check(f'{label}: built paper page has "Save as PDF (free sign-in)" -> sign-in, back to the paper', f'href="{NEXT}" data-pyq-pdf="1" data-testid="pyq-pdf">Save as PDF (free sign-in)</a>' in raw)
    await page.goto(BASE + PAPER, wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-paper-page').wait_for(timeout=30000)
    await page.wait_for_timeout(500)
    btn = page.locator('[data-testid=pyq-paper-page] [data-testid=pyq-pdf]')
    check(f'{label}: signed out the label says free sign-in', (await btn.inner_text()).strip() == 'Save as PDF (free sign-in)')
    await btn.click()
    await page.get_by_test_id('auth-title').wait_for(timeout=15000)
    check(f'{label}: signed out it opens sign-in in the app, nothing printed', page.url.endswith(NEXT) and await page.evaluate('window.__prints') == 0, page.url)

    r = await page.request.post(BASE + '/api/auth/login', data=json.load(open('/tmp/seo_bridge.json')))
    check(f'{label}: (setup) signed in as the TEST owner', r.ok, r.status)
    await page.goto(BASE + PAPER, wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-paper-page').wait_for(timeout=30000)
    await page.wait_for_function("() => (document.querySelector('[data-testid=pyq-paper-page] [data-testid=pyq-pdf]') || {}).textContent === 'Save as PDF'", timeout=15000)
    check(f'{label}: signed in the label is "Save as PDF"', True)
    await btn.click()
    await page.wait_for_function('() => window.__prints === 1', timeout=10000)
    info = await page.evaluate("""() => { const b = document.getElementById('pyq-print'); return b && {qs: b.querySelectorAll('.pp-q').length,
      answers: (b.textContent.match(/Answer: /g) || []).length, katex: b.querySelectorAll('.katex').length, printing: document.body.classList.contains('pyq-printing'),
      parent: b.parentElement === document.body, head: b.querySelector('h1').textContent, url: location.pathname,
      hostile: b.innerHTML.includes('<script>alert'), escaped: b.textContent.includes('<script>alert(1)</script>')}; }""")
    check(f'{label}: one print, the paper\'s 7 public questions each with its answer', info and info['qs'] == 7 and info['answers'] == 7 and info['printing'], info)
    check(f'{label}: maths drawn (KaTeX), hostile text stays text', info['katex'] > 5 and not info['hostile'] and info['escaped'], info)
    check(f'{label}: the page stays where it was (no navigation)', info['url'] == PAPER, info['url'])
    await page.emulate_media(media='print')
    vis = await page.evaluate("""() => ({root: getComputedStyle(document.getElementById('root')).display,
      print: getComputedStyle(document.getElementById('pyq-print')).display})""")
    check(f'{label}: in print only the paper shows (the site is hidden)', vis == {'root': 'none', 'print': 'block'}, vis)
    brk = await page.evaluate("""() => { const q = document.querySelector('#pyq-print .pp-q'), s = getComputedStyle;
      return {q: s(q).breakInside, h2: s(q.querySelector('h2')).breakAfter, stem: s(q.querySelector(':scope > div')).breakInside,
              step: s(q.querySelector('.pp-steps li')).breakInside}; }""")
    check(f'{label}: a long question may go on to the next page, each part stays whole', brk['q'] == 'auto' and brk['h2'] in ('avoid', 'avoid-page')
          and brk['stem'] == 'avoid' and brk['step'] == 'avoid', brk)
    ls = await page.evaluate("() => [...document.querySelectorAll('#pyq-print h1, #pyq-print h2')].slice(0, 3).map(h => getComputedStyle(h).letterSpacing)")
    check(f'{label}: PDF headings are not squeezed', ls and all(x == 'normal' for x in ls), ls)
    await page.emulate_media(media='screen')
    hidden = await page.evaluate("() => getComputedStyle(document.getElementById('pyq-print')).display")
    check(f'{label}: on screen the print copy is never seen', hidden == 'none', hidden)
    letters = await page.evaluate("() => [...document.querySelectorAll('#pyq-print .pp-q:first-child .pp-opts li b, #pyq-print .pp-q .pp-opts li b')].slice(0, 4).map(b => b.textContent)")
    check(f'{label}: options carry their letters (A)-(D)', letters == ['(A)', '(B)', '(C)', '(D)'], letters)
    if real_pdf:
        await page.emulate_media(media='print')
        await page.pdf(path='/tmp/pyq_paper.pdf', format='A4', print_background=True)   # Chrome fires beforeprint/afterprint
        await page.emulate_media(media='screen')
    else:
        await page.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
    gone = await page.evaluate("() => !document.getElementById('pyq-print') && !document.body.classList.contains('pyq-printing')")
    check(f'{label}: after printing the copy is removed', gone)
    check(f'{label}: no page errors', not errs, errs)
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        ch = await pw.chromium.launch()
        await walk(ch, 'chrome1440', {'viewport': {'width': 1440, 'height': 900}}, real_pdf=True)
        await ch.close()
        wk = await pw.webkit.launch()
        await walk(wk, 'iphone390', {'viewport': {'width': 390, 'height': 844}, 'is_mobile': True, 'has_touch': True,
                                     'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'})
        await wk.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)


asyncio.run(main())
