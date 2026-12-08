"""TEST-ONLY (8 Dec 2026, testing agent): anonymous preview regression + staff-login box sizes (preview + production build). Never signs in.
Run: python tests/perf/preview_anon_1208.py <preview> <prod build base>"""
import asyncio, sys
from playwright.async_api import async_playwright
PREV, PROD = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
R = []


def say(n, ok, d=''):
    ok = bool(ok); R.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:400]), flush=True)


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for w, h in ((1920, 1080), (390, 844)):
            ctx = await br.new_context(viewport={'width': w, 'height': h}); page = await ctx.new_page(); errs = []
            page.on('pageerror', lambda e: errs.append(str(e)[:200]))
            for path, mark in (('/', '[data-testid="free-landing-page"]'), ('/login', '[data-testid="student-login-phone-input"]'),
                               ('/guides', '[data-testid="guides-index"], .guides-index'), ('/series/all-india-jee', 'h1')):
                try:
                    r = await page.goto(PREV + path, wait_until='domcontentloaded', timeout=90000)
                    await page.locator(mark).first.wait_for(timeout=45000)
                    early = await page.evaluate('() => !!window.__jlEarly')
                    say(f'preview {w}px {path}: renders (HTTP {r.status}), dev preview has no early script', r.status == 200 and not early, (r.status, early))
                except Exception as e:  # noqa: BLE001
                    await page.screenshot(path=f'/app/.screenshots/prev_fail_{w}_{path.strip("/").replace("/", "_") or "home"}.jpg', quality=40, type='jpeg')
                    say(f'preview {w}px {path}: renders', False, e)
            real = [e for e in errs if 'access control' not in e]
            say(f'preview {w}px: no app page errors', not real, errs)
            await ctx.close()
        for base, tag in ((PREV, 'preview'), (PROD, 'prod-build')):
            ctx = await br.new_context(viewport={'width': 390, 'height': 844}); page = await ctx.new_page()
            out = {}
            for path in ('/owner-login', '/login', '/signup'):
                await page.goto(base + path, wait_until='domcontentloaded', timeout=90000)
                await page.locator('input').first.wait_for(timeout=30000)
                out[path] = await page.evaluate("() => Object.fromEntries([...document.querySelectorAll('input:not([type=checkbox]):not([type=hidden])')].map(i => [i.id, getComputedStyle(i).fontSize]))")
            say(f'{tag} 390: /owner-login email+password 16px', out['/owner-login'] == {'login-email-input': '16px', 'login-password-input': '16px'}, out)
            say(f'{tag} 390: /login unchanged (phone 19px, PIN 16px)', out['/login'] == {'student-login-phone-input': '19px', 'student-pin-input': '16px'}, out)
            say(f'{tag} 390: /signup PIN boxes 16px', out['/signup'].get('student-pin-input') == '16px' and out['/signup'].get('student-confirm-pin-input') == '16px', out)
            await ctx.close()
        await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')

asyncio.run(main())
