# TEST-ONLY (iteration 369b): element crops at 340 light for the walk's low-contrast hits + find the 1px sideways scroll on /super-admin/high-chance
import asyncio, sys
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, OWNER, mocks
HITS = [('/home', 'exam-home-ribbon-jee-main-jan-2027'), ('/mission', 'mission-card'), (f'/results/{AID}', 'a2-share-scorecard'), (f'/results/{AID}', 'a2-view-solutions'),
        ('/series/all-india-jee', 'series-chip-5'), ('/score-200', 's2-hub-card-wingfire')]
WIDE = """()=>{const W=document.documentElement.clientWidth; return [...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect(); return r.right>W+0.5&&e.checkVisibility()}).slice(0,8).map(e=>{let p=e.parentElement,clip=false;while(p){const o=getComputedStyle(p).overflowX;if(o!=='visible'){clip=true;break}p=p.parentElement} return (e.dataset.testid||e.tagName+'.'+e.className.toString().slice(0,40))+' right='+e.getBoundingClientRect().right.toFixed(1)+' clipped='+clip})}"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c = await b.new_context(viewport={'width': 340, 'height': 800}, device_scale_factor=2)
        await c.add_init_script("try{localStorage.setItem('jeelive-theme','light')}catch(e){}")
        pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); await mocks(pg, result=True)
        last = None
        for u, tid in HITS:
            if u != last: await pg.goto(BASE + u, wait_until='domcontentloaded'); await pg.wait_for_timeout(4500); last = u
            loc = pg.locator(f'[data-testid="{tid}"]').first
            try:
                await loc.scroll_into_view_if_needed(); await pg.wait_for_timeout(400)
                await loc.screenshot(path=f'/tmp/p19h_{tid[:20]}.png')
                info = await loc.evaluate("e=>{const c=getComputedStyle(e);return c.position+' '+c.color+' '+c.backgroundColor+' '+c.backgroundImage.slice(0,60)}")
                print(tid, info)
            except Exception as e: print(tid, 'ERR', str(e)[:100])
        await c.close()
        c = await b.new_context(viewport={'width': 340, 'height': 800}, storage_state=OWNER); pg = await c.new_page()
        await pg.goto(BASE + '/super-admin/high-chance', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
        print('hs', await pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth"), await pg.evaluate(WIDE))
        await c.close(); await b.close()
asyncio.run(main())
