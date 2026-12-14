"""TEST-ONLY iteration 332 (T1): static HTML SEO guard. Serves /app/frontend/build on a local port with python http.server and
loads pages in a browser with /static/js/** BLOCKED (only static HTML + inline scripts run). Then the normal preview with JS (no login).
Run: python tests/seo_static_t1_332.py
"""
import asyncio, os, subprocess, sys, time
from playwright.async_api import async_playwright

PORT = 8931
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
R = []
HEAD = """() => ({canon: [...document.querySelectorAll('link[rel=canonical]')].map(e => e.href),
  og: [...document.querySelectorAll('meta[property="og:url"]')].map(e => e.content),
  robots: [...document.querySelectorAll('meta[name=robots]')].map(e => e.content), title: document.title})"""


def say(n, ok, d=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:400]), flush=True)


async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', '/app/frontend/build'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    try:
        async with async_playwright() as pw:
            br = await pw.chromium.launch()
            ctx = await br.new_context(); page = await ctx.new_page()
            await page.route('**/static/js/**', lambda r: r.abort())
            L = f'http://127.0.0.1:{PORT}'
            for path in ['/', '/?utm=x']:
                await page.goto(L + path); await page.wait_for_timeout(500); h = await page.evaluate(HEAD)
                say(f'static {path}: canonical + og:url home, no robots', h['canon'] == ['https://jeelive.ai/'] and h['og'] == ['https://jeelive.ai/'] and not h['robots'], h)
            await page.goto(L + '/index.html'); await page.wait_for_timeout(500); h = await page.evaluate(HEAD)
            say('static /index.html: no canonical/og:url, noindex nofollow', not h['canon'] and not h['og'] and h['robots'] == ['noindex, nofollow'], h)
            await page.goto(L + '/jee-main/pyq.html'); await page.wait_for_timeout(500); h = await page.evaluate(HEAD)
            say('static jee-main/pyq.html keeps own canonical', len(h['canon']) == 1 and h['canon'][0].endswith('/jee-main/pyq') and not h['robots'], h)
            await page.goto(L + '/about.html'); await page.wait_for_timeout(500); h = await page.evaluate(HEAD)
            say('static about.html keeps own canonical', len(h['canon']) == 1 and h['canon'][0].endswith('/about') and not h['robots'], h)
            # normal preview with JS, no login
            ctx2 = await br.new_context(); p2 = await ctx2.new_page()
            for path, end in [('/jee-main/pyq', '/jee-main/pyq'), ('/about', '/about')]:
                await p2.goto(BASE + path); await p2.wait_for_timeout(4000); h = await p2.evaluate(HEAD)
                say(f'preview {path} own canonical, no robots', len(h['canon']) == 1 and h['canon'][0].endswith(end) and not h['robots'], h)
            await p2.goto(BASE + '/zz-unknown-123'); await p2.wait_for_timeout(4000); h = await p2.evaluate(HEAD)
            body = (await p2.inner_text('body'))[:300]
            say('preview /zz-unknown-123 noindex, no canonical', not h['canon'] and not h['og'] and any('noindex' in x for x in h['robots']), h)
            print('unknown body:', body.replace('\n', ' | ')[:200])
            await p2.screenshot(path='/app/.screenshots/t1_332_unknown.jpg', quality=40, type='jpeg')
            await br.close()
    finally:
        srv.terminate()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')


asyncio.run(main())
