"""TEST-ONLY Phase 10 (T1): own quick preview browser check with request log. 390 px signed-out landing + /login;
1440 px staff sign-in via /owner-login form → /super-admin. Records every request host; JeeLive hosts aborted and counted. Prints counts only."""
import asyncio, collections, re
from dotenv import dotenv_values
from playwright.async_api import async_playwright

E = dotenv_values('/app/backend/.env')
BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
JL = re.compile(r'jeelive\.ai|jeelive-mobile\.emergent\.host|tribeapp\.pro|jeelive-jeelive|a32d1aaef965f4a45233cd0c11928cf1', re.I)
hosts, bad, errs = collections.Counter(), [], []


async def ctx_for(br, w, h):
    c = await br.new_context(viewport={'width': w, 'height': h})
    c.on('request', lambda r: (hosts.update([r.url.split('/')[2] if '://' in r.url else r.url[:5]]), JL.search(r.url) and bad.append(r.url[:100])))
    await c.route(JL, lambda r: r.abort())
    p = await c.new_page()
    p.on('console', lambda m: errs.append(m.text[:120]) if m.type == 'error' else None)
    return c, p


async def settle(p):
    try:
        await p.wait_for_load_state('networkidle', timeout=12000)
    except Exception:  # noqa: BLE001
        pass
    await p.wait_for_timeout(800)


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        c, p = await ctx_for(br, 390, 844)
        for path in ('/', '/login'):
            r = await p.goto(BASE + path, wait_until='domcontentloaded'); await settle(p)
            print('390', path, r.status, 'title', (await p.title())[:60])
        await p.screenshot(path='/root/p2/t1_p10_login390.jpg', quality=40, type='jpeg')
        await c.close()
        c, p = await ctx_for(br, 1440, 900)
        await p.goto(BASE + '/owner-login', wait_until='domcontentloaded'); await settle(p)
        await p.locator('input[type="email"]').first.fill(E['ADMIN_EMAIL'])
        await p.locator('input[type="password"]').first.fill(E['ADMIN_PASSWORD'])
        await p.locator('button[type="submit"]').first.click()
        try:
            await p.wait_for_url('**/super-admin**', timeout=15000)
        except Exception:  # noqa: BLE001
            await p.goto(BASE + '/super-admin', wait_until='domcontentloaded')
        await settle(p)
        print('1440 url path', p.url.replace(BASE, ''), '| topbar visible', await p.locator('[data-testid="super-admin-topbar"]').count())
        await p.screenshot(path='/root/p2/t1_p10_sa1440.jpg', quality=40, type='jpeg')
        await p.evaluate("fetch('/api/auth/logout',{method:'POST',credentials:'include'})")
        await p.wait_for_timeout(800)
        await c.close(); await br.close()
    print('requests', sum(hosts.values()), 'hosts', dict(hosts), 'jeelive', len(bad), bad[:5])
    print('console errors', len(errs), errs[:5])


asyncio.run(main())
