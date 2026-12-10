# TEST-ONLY (iteration 370): glass worst case on a student sheet (Rank branch picker sheet, role=dialog), light + dark.
import asyncio, json, sys
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE
from p19_walk import GLASS


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            c = await b.new_context(viewport={'width': 390, 'height': 844}); await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
            pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'})
            await pg.goto(BASE + '/rank', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            n = await pg.locator('.rk-picker').count()
            if not n and await pg.locator('.rk-college-main').count():
                await pg.locator('.rk-college-main').first.click(); await pg.wait_for_timeout(1500); n = await pg.locator('.rk-picker').count()
            if not n:
                print(th, 'testids', await pg.evaluate("()=>[...document.querySelectorAll('[data-testid]')].map(e=>e.dataset.testid).filter(t=>/pick|sheet|branch|college|open/i.test(t)).slice(0,15)"))
            print(th, 'pickers', n)
            if not n:
                await pg.locator('[data-testid=rank-tool-college]').first.click(); await pg.wait_for_timeout(1500)
                if await pg.locator('[role=dialog]').count() == 0:
                    await pg.wait_for_timeout(2000)
                    for sel in ['.rk-picker', '.rk-college-main']:
                        if await pg.locator(sel).count():
                            await pg.locator(sel).first.click(); await pg.wait_for_timeout(1200)
                            if sel == '.rk-college-main' and await pg.locator('.rk-picker').count():
                                await pg.locator('.rk-picker').first.click(); await pg.wait_for_timeout(1200)
                            break
                if await pg.locator('[role=dialog]').count() == 0:
                    print(th, 'no dialog after rank-tool-college; url', pg.url.replace(BASE, '')); await c.close(); continue
            else:
                await pg.locator('.rk-picker').first.click(); await pg.wait_for_timeout(800)
            d = await pg.evaluate("()=>[...document.querySelectorAll('[role=dialog]')].map(e=>{const c=getComputedStyle(e);return {tid:e.dataset.testid,cls:e.className.toString().slice(0,40),bg:c.backgroundColor,bgi:c.backgroundImage.slice(0,50),bf:c.backdropFilter}})")
            print(th, 'DIALOGS', json.dumps(d))
            g = await pg.evaluate(GLASS); dl = [x for x in g if 'rk-sheet' in x['g'] or 'rank' in x['g'].lower() or 'sheet' in x['g']]
            print(th, 'SHEET rows', len(dl), 'min', min([min(x['w'], x['b']) for x in dl] or [None]), 'fails', [x for x in dl if x['fail'] and not x['dis']][:4])
            await pg.screenshot(path=f'/tmp/p370_rksheet_{th}.jpg', type='jpeg', quality=40)
            await c.close()
        await b.close()
asyncio.run(main())
