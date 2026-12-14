# TEST-ONLY: one staff sign-in, saves storage state to /tmp/p18_owner_state.json (password from backend/.env, never printed)
import asyncio
from playwright.async_api import async_playwright
BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
ENV = dict(l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 1440, 'height': 900}); pg = await ctx.new_page()
        await pg.goto(BASE + '/owner-login'); await pg.wait_for_timeout(2500)
        await pg.fill('#login-email-input', ENV['ADMIN_EMAIL'].strip('"')); await pg.fill('#login-password-input', ENV['ADMIN_PASSWORD'].strip('"'))
        await pg.locator('form button[type=submit]').first.click()
        await pg.wait_for_url('**/super-admin**', timeout=20000); print('owner ok', pg.url.replace(BASE, ''))
        await ctx.storage_state(path='/tmp/p18_owner_state.json'); await b.close()
asyncio.run(main())
