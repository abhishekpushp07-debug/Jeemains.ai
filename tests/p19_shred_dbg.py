# TEST-ONLY (iteration 370): why the .sh-red inset ring is not drawn — computed styles + DPR2 crop while focused.
import asyncio, json, sys
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE

JS = """()=>{const a=document.activeElement; const e=document.querySelector('[data-testid=today-analysis-button]'); const body=e.querySelector('.sh-red-body');
 const kids=[...e.children].map(k=>({cls:k.className.toString(),pos:getComputedStyle(k).position,z:getComputedStyle(k).zIndex,bs:getComputedStyle(k).boxShadow,bg:getComputedStyle(k).backgroundImage.slice(0,60),r:k.getBoundingClientRect().width}));
 return {same:a===e, fv:e.matches(':focus-visible'), tag:e.tagName, cls:e.className.toString(), shred:!!e.closest('.sh-red'), selfIsShred:e.classList.contains('sh-red'), outline:getComputedStyle(e).outline, bs:getComputedStyle(e).boxShadow,
  body: body?{bs:getComputedStyle(body).boxShadow, pos:getComputedStyle(body).position}:null, kids, outer:e.outerHTML.slice(0,500)}}"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            c = await b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2); await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
            pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'})
            await pg.goto(BASE + '/series/all-india-jee', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            for i in range(90):
                await pg.keyboard.press('Tab')
                if await pg.evaluate("()=>document.activeElement&&document.activeElement.dataset.testid==='today-analysis-button'"): break
            await pg.wait_for_timeout(300)
            print(th, json.dumps(await pg.evaluate(JS))[:300])
            print(th, 'BODY KIDS', json.dumps(await pg.evaluate("""()=>{const b=document.querySelector('[data-testid=today-analysis-button] .sh-red-body'); const br=b.getBoundingClientRect();
              const ps=['::before','::after'].map(p=>{const c=getComputedStyle(b,p); return {p,inset:c.inset,bg:c.backgroundImage.slice(0,80),bgc:c.backgroundColor,z:c.zIndex,pos:c.position}});
              return {br:[br.x,br.y,br.width,br.height], ps, kids:[...b.children].map(k=>{const r=k.getBoundingClientRect(),c=getComputedStyle(k); return {tag:k.tagName,cls:k.className.baseVal??k.className,w:r.width,h:r.height,bg:c.backgroundColor,bgi:c.backgroundImage.slice(0,60)}})}}""")))
            pix = await pg.evaluate("""()=>{const b=document.querySelector('[data-testid=today-analysis-button] .sh-red-body').getBoundingClientRect(); return [b.x,b.y,b.width,b.height]}""")
            print(th, 'body rect', pix)
            await pg.locator('[data-testid=today-analysis-button]').screenshot(path=f'/tmp/p370_shred_{th}.png')
            await pg.evaluate('document.activeElement.blur()'); await pg.mouse.move(5, 5); await pg.wait_for_timeout(300)
            await pg.locator('[data-testid=today-analysis-button]').screenshot(path=f'/tmp/p370_shred_{th}_blur.png')
            await c.close()
        await b.close()
asyncio.run(main())
