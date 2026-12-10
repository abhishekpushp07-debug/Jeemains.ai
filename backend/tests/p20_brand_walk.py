"""TEST-ONLY (NeetLive Phase 20, JRN-174/175): owner signs in on the preview, opens /super-admin/brand (light + dark, 390 + 1440), and a
TEST student is refused. Pictures -> /root/p2/p20_brand_*.jpg. Secrets are read from the backend process, never printed."""
import asyncio, json, os, subprocess
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
pid = subprocess.check_output(['pgrep', '-f', 'uvicorn server:app']).split()[0].decode()
ENV = {k: v.strip().strip('"') for k, v in (l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l)}
ENV.update(dict(x.split('=', 1) for x in open(f'/proc/{pid}/environ').read().split('\0') if '=' in x))


async def main():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for theme in ('light', 'dark'):
            ctx = await br.new_context(viewport={'width': 1440, 'height': 900})
            await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
            r = await ctx.request.post(BASE + '/api/auth/login', data={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']})
            out[f'login_{theme}'] = r.status
            pg = await ctx.new_page()
            for w in (1440, 390):
                await pg.set_viewport_size({'width': w, 'height': 900})
                await pg.goto(BASE + '/super-admin/brand', wait_until='networkidle')
                await pg.wait_for_selector('[data-testid=brand-sheet] img', timeout=20000)
                out[f'{theme}_{w}'] = await pg.evaluate("() => ({swatches: document.querySelectorAll('.bp-swatch').length, pairs: document.querySelectorAll('.bp-pair').length, logos: document.querySelectorAll('.bp-logos img').length, broken: [...document.querySelectorAll('.bp-logos img, .bp-pair img')].slice(0, 12).filter(i => i.complete && !i.naturalWidth).length, sideways: document.documentElement.scrollWidth > innerWidth + 1})")
                await pg.screenshot(path=f'/root/p2/p20_brand_{theme}_{w}.jpg', quality=45, type='jpeg')
            if theme == 'light':
                busy = []
                pg.on('response', lambda r: busy.append(r.status) if '/brand/picture/' in r.url and r.status >= 500 else None)
                out['edge_390'] = await pg.evaluate("() => { const m = document.querySelector('.bp-page').getBoundingClientRect().right; return Math.max(...[...document.querySelectorAll('.bp-swatch')].map(e => e.getBoundingClientRect().right)) <= m + 0.5 }")
                await pg.set_viewport_size({'width': 1440, 'height': 900})
                out['nav_brand'] = await pg.locator('[data-testid=admin-nav-brand]').count()
                for _ in range(120):
                    await pg.mouse.wheel(0, 1600); await pg.wait_for_timeout(120)
                await pg.wait_for_timeout(9000)
                out['scroll'] = await pg.evaluate("() => ({imgs: document.querySelectorAll('.bp-pair img').length, unloaded: [...document.querySelectorAll('.bp-pair img')].filter(i => !(i.complete && i.naturalWidth)).length, failed: document.querySelectorAll('[data-testid$=-failed]').length})")
                out['scroll_5xx'] = len(busy)
            async with pg.expect_download() as d:
                await pg.click('[data-testid=brand-download-pdf]')
            out[f'pdf_{theme}'] = (await d.value).suggested_filename
            await ctx.close()
        ctx = await br.new_context()
        r = await ctx.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'})
        out['student_login'] = r.status
        for path in ('/api/admin/brand', '/api/admin/brand/sheet.pdf', '/api/admin/brand/picture/before/home__390__light.jpg'):
            out['student ' + path] = (await ctx.request.get(BASE + path)).status
        pg = await ctx.new_page(); await pg.goto(BASE + '/super-admin/brand', wait_until='networkidle')
        out['student_page_url'] = pg.url.replace(BASE, '')
        await br.close()
    print(json.dumps(out))


asyncio.run(main())
