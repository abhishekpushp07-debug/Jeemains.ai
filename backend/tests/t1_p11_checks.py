"""TEST-ONLY Phase 11 (T1): preview brand checks (logo src/alt per theme, sideways scroll, footer, title, service worker),
owner-login -> super-admin logo, owner openapi counts, header shots at DPR 1/2. Prints statuses / counts only (no secrets)."""
import asyncio, requests
from dotenv import dotenv_values
from playwright.async_api import async_playwright

E = dotenv_values('/app/backend/.env'); F = dotenv_values('/app/frontend/.env')
BASE = F['REACT_APP_BACKEND_URL'].rstrip('/')
SHOTS = '/root/p2/p11_t1_shots'

# owner openapi counts (no wrong attempt)
s = requests.Session()
r = s.post(BASE + '/api/auth/login', json={'email': E['ADMIN_EMAIL'], 'password': E['ADMIN_PASSWORD']}, headers={'Origin': BASE}, timeout=20)
print('staff login', r.status_code, '| httponly', 'httponly' in r.headers.get('set-cookie', '').lower())
o = s.get(BASE + '/api/openapi.json', timeout=30).json()
print('openapi paths', len(o['paths']), 'ops', sum(len([m for m in v if m in ('get', 'post', 'put', 'patch', 'delete')]) for v in o['paths'].values()))
s.post(BASE + '/api/auth/logout', headers={'Origin': BASE}, timeout=20)

LOGO = '[data-testid=public-header-logo-image], [data-testid=app-header-logo-image]'


async def probe(page, tag):
    await page.wait_for_selector(LOGO, timeout=20000)
    await page.wait_for_timeout(800)
    d = await page.evaluate("""(sel) => { const i = document.querySelector(sel); const b = i.getBoundingClientRect();
      const f = document.querySelector('[data-testid=footer-copyright]');
      return {src: i.getAttribute('src'), alt: i.alt, nat: [i.naturalWidth, i.naturalHeight], box: [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)],
        fit: getComputedStyle(i).objectFit, side: document.documentElement.scrollWidth > window.innerWidth, footer: f ? f.textContent.trim() : null,
        title: document.title, dark: document.documentElement.classList.contains('dark'), sw: !!(navigator.serviceWorker && navigator.serviceWorker.controller)} }""", LOGO)
    regs = await page.evaluate("navigator.serviceWorker ? navigator.serviceWorker.getRegistrations().then(r => r.length) : -1")
    print(tag, d, 'sw_regs', regs)
    return d


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for theme in ('light', 'dark'):
            for w in (340, 390, 1440):
                for dpr in ((1, 2) if w != 340 else (1,)):
                    ctx = await br.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=dpr)
                    await ctx.add_init_script(f"localStorage.setItem('jeelive-theme','{theme}')")
                    page = await ctx.new_page()
                    await page.goto(BASE + '/', wait_until='domcontentloaded')
                    d = await probe(page, f'landing {w} {theme} x{dpr}')
                    exp = f'/brand/neetlive-logo-wide-{theme}.webp'
                    print('  CHECK', 'PASS' if d['src'] == exp and d['alt'] == 'NeetLive.ai' and not d['side'] else 'FAIL')
                    await page.screenshot(path=f'{SHOTS}/landing_{w}_{theme}_x{dpr}.jpg', quality=40, clip={'x': 0, 'y': 0, 'width': min(w, 600), 'height': 90})
                    if w == 390 and dpr == 1:
                        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)"); await page.wait_for_timeout(800)
                        f = await page.locator('[data-testid=footer-copyright]').first.text_content()
                        print('  footer', repr(f))
                    await ctx.close()
        # theme toggle flips logo
        ctx = await br.new_context(viewport={'width': 1440, 'height': 900})
        page = await ctx.new_page()
        await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.wait_for_selector(LOGO)
        before = await page.get_attribute(LOGO, 'src')
        tg = page.locator('[data-testid=theme-toggle]').first
        print('toggle count', await page.locator('[data-testid=theme-toggle]').count())
        if await tg.count():
            await tg.click(force=True); await page.wait_for_timeout(600)
            print('toggle logo', before, '->', await page.get_attribute(LOGO, 'src'))
        # owner-login -> super-admin
        await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
        await probe(page, 'owner-login 1440')
        ids = await page.evaluate("Array.from(document.querySelectorAll('[data-testid]')).map(e=>e.dataset.testid).filter(t=>/email|password|submit/i.test(t))")
        print('login testids', ids)
        em = [i for i in ids if 'email' in i.lower()]; pw = [i for i in ids if 'password' in i.lower()]; sb = [i for i in ids if 'submit' in i.lower()]
        await page.fill(f'[data-testid="{em[0]}"]', E['ADMIN_EMAIL']); await page.fill(f'[data-testid="{pw[0]}"]', E['ADMIN_PASSWORD'])
        await page.click(f'[data-testid="{sb[0]}"]')
        try:
            await page.wait_for_url('**/super-admin**', timeout=20000)
        except Exception as e:
            print('no super-admin url', page.url)
        await probe(page, 'super-admin 1440')
        await page.screenshot(path=f'{SHOTS}/super_admin_1440.jpg', quality=40, clip={'x': 0, 'y': 0, 'width': 1440, 'height': 90})
        await page.evaluate("fetch('/api/auth/logout', {method: 'POST', credentials: 'include'})")
        await ctx.close(); await br.close()

asyncio.run(main())
