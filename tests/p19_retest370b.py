# TEST-ONLY (iteration 370): popover solid check, glass worst case on a student dialog (start sheet), Wing Fire chip pixels.
import asyncio, json, sys, io
sys.path.insert(0, '/app/tests')
from PIL import Image
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, mocks, cr, rgba
from p19_walk import GLASS

POP = """()=>{const e=document.querySelector('[data-testid^=a2-info-pop-]'); if(!e) return null; const c=getComputedStyle(e); return {tid:e.dataset.testid,role:e.getAttribute('role'),bg:c.backgroundColor,bf:c.backdropFilter,color:c.color}}"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            c = await b.new_context(viewport={'width': 390, 'height': 844}); await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
            pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); await mocks(pg, result=True)
            await pg.goto(BASE + f'/results/{AID}', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            await pg.locator('[data-testid=a2-info-rank]').first.click(); await pg.wait_for_timeout(600)
            print(th, 'POP', json.dumps(await pg.evaluate(POP)))
            g = await pg.evaluate(GLASS); pop = [x for x in g if 'a2-info-pop' in x['g'] or 'dialog' in x['g']]
            print(th, 'POP glass rows', len(pop), 'min', min([min(x['w'], x['b']) for x in pop] or [None]), 'fails', [x for x in pop if x['fail']][:3])
            # start sheet on the series hub
            await pg.goto(BASE + '/series/all-india-jee', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            opened = False
            cands = await pg.evaluate("()=>[...document.querySelectorAll('[data-testid^=series-chip-],[data-testid^=series-day-],[data-testid=today-marks-button],[data-testid^=series-calendar-day-]')].filter(e=>e.checkVisibility()&&!e.disabled).map(e=>e.dataset.testid)")
            for tid in cands[:25]:
                try:
                    await pg.locator(f'[data-testid="{tid}"]').first.click(timeout=2000); await pg.wait_for_timeout(700)
                except Exception: continue
                if await pg.locator('[data-testid=series-start-confirm]').count():
                    opened = tid; break
                if '/series/' not in pg.url:
                    await pg.goto(BASE + '/series/all-india-jee', wait_until='domcontentloaded'); await pg.wait_for_timeout(3000)
            print(th, 'START SHEET opened via', opened, 'cands', len(cands))
            if opened:
                cs = await pg.evaluate("()=>{const e=document.querySelector('[data-testid=series-start-confirm]'); const c=getComputedStyle(e); return {bg:c.backgroundColor,bf:c.backdropFilter}}")
                g = await pg.evaluate(GLASS); dl = [x for x in g if 'sh-start' in x['g'] or 'series-start' in x['g']]
                print(th, 'SHEET', json.dumps(cs), 'rows', len(dl), 'min', min([min(x['w'], x['b']) for x in dl] or [None]), 'fails', [x for x in dl if x['fail'] and not x['dis']][:4])
                await pg.screenshot(path=f'/tmp/p370_sheet_{th}.jpg', type='jpeg', quality=40)
            await c.close()
        # Wing Fire chip pixel contrast (text white vs real chip ground pixels)
        for th in ('light', 'dark'):
            c = await b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2); await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
            pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'})
            await pg.goto(BASE + '/score-200', wait_until='domcontentloaded'); await pg.wait_for_timeout(4000)
            await pg.add_style_tag(content='*{animation:none!important;transition:none!important}'); await pg.wait_for_timeout(300)
            for loc in [pg.locator('.s2-card.wf .s2-chips span').nth(i) for i in range(2)]:
                t = await loc.text_content()
                await loc.evaluate("e=>e.style.color='transparent'"); im = Image.open(io.BytesIO(await loc.screenshot())).convert('RGB'); await loc.evaluate("e=>e.style.color=''")
                W, H = im.size; px = [im.getpixel((x, y)) for x in range(W // 6, W * 5 // 6, 3) for y in range(H // 4, H * 3 // 4, 2)]
                rs = sorted(cr([255, 255, 255], q) for q in px)
                print(th, 'WF CHIP', t, 'min', round(rs[0], 2), 'p10', round(rs[len(rs) // 10], 2), 'median', round(rs[len(rs) // 2], 2))
            await c.close()
        await b.close()
asyncio.run(main())
