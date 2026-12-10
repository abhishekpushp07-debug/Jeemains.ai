# TEST-ONLY: 390px dark+light contrast spot-check (reuses p17_walk PROBE) + Super Admin header glass check
import asyncio, sys
sys.argv = ['x']
from playwright.async_api import async_playwright
src = open('/app/tests/p17_walk.py').read()
PROBE = src.split('PROBE = r"""', 1)[1].split('"""', 1)[0]
BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
URLS = ['/super-admin/', '/super-admin/high-chance', '/super-admin/score-200', '/super-admin/choice', '/super-admin/library', '/super-admin/matched?tab=january', '/super-admin/matched?tab=issues', '/super-admin/matched?tab=mocks']
HDR = "()=>[...document.querySelectorAll('header,.simple-header,.master-topbar')].map(e=>[e.tagName+'.'+String(e.className).slice(0,40),getComputedStyle(e).backdropFilter,getComputedStyle(e).backgroundColor])"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for theme in ['dark', 'light']:
            ctx = await b.new_context(viewport={'width': 390, 'height': 844}, storage_state='/tmp/p17_owner_state.json')
            await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
            pg = await ctx.new_page()
            for u in URLS:
                await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(4000)
                r = await pg.evaluate(PROBE)
                print(theme, 390, u, 'chk', r['checked'], 'low', r['nlow'], [x for x in r['low']][:4], 'white', r['white'], 'orange', len(r['orange']))
            print(theme, 'headers', await pg.evaluate(HDR))
            await pg.screenshot(path=f'/tmp/p17s/r3_390_{theme}.jpg', quality=40, type='jpeg')
            await ctx.close()
        await b.close()
asyncio.run(main())
