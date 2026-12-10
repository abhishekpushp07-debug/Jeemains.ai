# TEST-ONLY zoom helper (iteration 369b): focus a target by Tab, save a 4x crop and report computed ring + stacking of children
import asyncio, sys, re, io
from PIL import Image
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, mocks
from p19_focus import player_mocks
T = [('dark', f'/results/{AID}', '[data-testid^=a2-info-]'), ('dark', f'/results/{AID}', '[data-testid=a2-verdict]'),
     ('light', '/series/all-india-jee', '[data-testid=today-analysis-button]'), ('light', '/rank', '.rk-tile')]
DBG = """(s)=>{const e=document.querySelector(s); const r=e.getBoundingClientRect(); const c=getComputedStyle(e);
 const kids=[...e.querySelectorAll('*')].map(k=>{const q=getComputedStyle(k);return q.position!=='static'||q.zIndex!=='auto'||q.transform!=='none'?k.className.toString().slice(0,30)+':'+q.position+'/'+q.zIndex+'/'+(q.backgroundImage!=='none'?'grad':q.backgroundColor):null}).filter(Boolean);
 let p=e.parentElement, clip=[]; while(p){const q=getComputedStyle(p); if(q.overflow!=='visible') clip.push(p.className.toString().slice(0,30)+':'+q.overflow); p=p.parentElement}
 return {w:r.width,h:r.height,bg:c.backgroundColor,bgi:c.backgroundImage.slice(0,90),oc:c.outlineColor,oo:c.outlineOffset,ov:c.overflow,bs:c.boxShadow,kids:kids.slice(0,5),clip:clip.slice(0,3),fv:e.matches(':focus-visible'),active:document.activeElement===e}}"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th, url, sel in T:
            c = await b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2)
            await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
            pg = await c.new_page()
            await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); await mocks(pg, result=True)
            await pg.goto(BASE + url, wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            await pg.add_style_tag(content='*{transition:none!important;animation:none!important}')
            for i in range(90):
                await pg.keyboard.press('Tab')
                if await pg.evaluate("(s)=>document.activeElement===document.querySelector(s)", sel): break
            await pg.wait_for_timeout(300)
            d = await pg.evaluate(DBG, sel); print(th, sel, d)
            loc = pg.locator(sel).first; bb = await loc.bounding_box()
            await pg.screenshot(path=f"/tmp/p19z_{th}_{re.sub('[^a-z0-9]', '', sel)[:14]}.png", clip={'x': bb['x'] - 12, 'y': bb['y'] - 12, 'width': min(bb['width'] + 24, 260), 'height': min(bb['height'] + 24, 120)})
            await c.close()
        await b.close()
asyncio.run(main())
