"""TEST-ONLY T1 (iteration 340): the real Chrome print-to-PDF of a PYQ paper after the free sign-in, read back with PyMuPDF.
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/t1_seo_p11_pdf.py http://127.0.0.1:8792"""
import asyncio, json, re, sys
import fitz
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
PAPER = '/jee-main/pyq/2025-jan-22-shift-1'
OUT = '/tmp/t1_340_paper.pdf'
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:400]), flush=True)


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 900})
        await ctx.add_init_script("window.print = () => { window.__p = 1; };")
        page = await ctx.new_page()
        await ctx.request.post(BASE + '/api/auth/login', data=json.load(open('/tmp/seo_bridge.json')))
        await page.goto(BASE + PAPER, wait_until='domcontentloaded')
        await page.wait_for_function("() => (document.querySelector('[data-testid=pyq-paper-page] [data-testid=pyq-pdf]')||{}).textContent === 'Save as PDF'", timeout=30000)
        n_public = await page.evaluate("(P) => new Set([...document.querySelectorAll('[data-testid=pyq-paper-page] a[href]')].map(a => a.getAttribute('href')).filter(h => h.startsWith(P + '/q') && /\\/q\\d+$/.test(h))).size", PAPER)
        await page.locator('[data-testid=pyq-paper-page] [data-testid=pyq-pdf]').click()
        await page.wait_for_function('() => window.__p === 1', timeout=10000)
        await page.emulate_media(media='print')
        await page.pdf(path=OUT, format='A4', print_background=True)
        await br.close()
    doc = fitz.open(OUT)
    text = '\n'.join(p.get_text() for p in doc)
    print('INFO pages', doc.page_count, 'public questions', n_public)
    check('PDF has pages and the paper title first', doc.page_count >= 1 and 'questions, answers and solutions' in doc[0].get_text(), doc[0].get_text()[:200])
    qs = re.findall(r'Question (\d+) ·', text)
    check('PDF has one "Question N ·" per public question', len(qs) == n_public, (qs, n_public))
    check('PDF has one "Answer:" per question', text.count('Answer: ') == n_public, text.count('Answer: '))
    check('PDF shows (A)..(D) letters', all(f'({c})' in text for c in 'ABCD'))
    check('PDF has none of the site chrome (nav/footer/sign-in words)', not re.search(r'Keep practising|Save as PDF|Sign in|Log in', text), re.findall(r'Keep practising|Save as PDF|Sign in|Log in', text))
    check('PDF has numbered steps ("1." present)', re.search(r'(^|\n)\s*1\.\s', text) is not None)
    check('PDF maths not left as raw TeX ($ or \\frac)', '\\frac' not in text and not re.search(r'\$[^$\n]{1,40}\$', text), re.findall(r'\\frac|\$[^$\n]{1,40}\$', text)[:5])
    png = '/app/.screenshots/t1_340_pdf_p1.png'
    doc[0].get_pixmap(dpi=60).save(png)
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')


asyncio.run(main())
