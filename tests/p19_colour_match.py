# TEST-ONLY (iteration 369b): colour words vs drawn colours (REQ-189). Result page is route-mocked; Rank cut-off boxes and legend are
# probed by adding throw-away elements with the real class names inside the real Rank page (read-only, nothing saved).
import asyncio, json, sys
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
from p18_retest import BASE, AID, mocks, cr, rgba

RES = """()=>{const g=s=>{const e=document.querySelector(s); return e?getComputedStyle(e):null};
 const you=document.querySelector('[data-testid=a2-distribution-you] i'); const other=document.querySelector('.a2-hist-col:not(.you) i');
 const cells=[...document.querySelectorAll('.a2-qgrid-cells > *')].slice(0,200); const by={}; for(const c of cells){const k=c.className.toString().replace(/\\s+/g,' ').slice(0,40); if(!by[k]) by[k]=getComputedStyle(c).backgroundColor+' | '+getComputedStyle(c).color+' | border '+getComputedStyle(c).borderColor}
 const chh=[...document.querySelectorAll('.pair strong.mute')].slice(0,1).map(e=>({c:getComputedStyle(e).color}));
 return {you: you&&getComputedStyle(you).backgroundColor, other: other&&getComputedStyle(other).backgroundColor, qgrid:by}}"""
RANK = """()=>{const host=document.querySelector('.rk-night')||document.querySelector('[class*=rk-]'); const box=document.createElement('div'); box.className='rk-rounds'; box.innerHTML='<span class="rk-round is-in"><small>R1</small><b>1234</b></span><span class="rk-round is-edge"><small>R2</small><b>1234</b></span><span class="rk-round"><small>R3</small><b>1234</b></span><div class="rk-legend"><span><i class="mark"></i>x</span><span><i class="bar"></i>y</span></div><span class="rk-rung-track"><i class="fill" style="width:50%"></i><i class="fill past" style="width:50%"></i></span>';
 host.appendChild(box); const o={}; for(const [k,s] of [['in','.is-in'],['edge','.is-edge'],['plain','.rk-round:not(.is-in):not(.is-edge)']]){const e=box.querySelector(s),c=getComputedStyle(e),b=getComputedStyle(e.querySelector('b')); o[k]={bg:c.backgroundColor,border:c.borderColor,num:b.color}}
 o.legend_bar=getComputedStyle(box.querySelector('.rk-legend .bar')).backgroundColor; o.fill=getComputedStyle(box.querySelector('.fill')).backgroundImage; o.fill_past=getComputedStyle(box.querySelector('.fill.past')).backgroundColor; box.remove(); return o}"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for th in ('light', 'dark'):
            c = await b.new_context(viewport={'width': 1440, 'height': 900}); await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
            pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'}); await mocks(pg, result=True)
            await pg.goto(BASE + f'/results/{AID}', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            print(th, 'RESULT', json.dumps(await pg.evaluate(RES)))
            await pg.goto(BASE + f'/results/{AID}?view=solutions', wait_until='domcontentloaded'); await pg.wait_for_timeout(5000)
            ch = await pg.evaluate("""()=>[...document.querySelectorAll('.pair strong.mute')].slice(0,3).map(e=>{let p=e,bg='';while(p){const c=getComputedStyle(p).backgroundColor; if(c!=='rgba(0, 0, 0, 0)'){bg=c;break} p=p.parentElement} return {t:e.textContent,c:getComputedStyle(e).color,bg}})""")
            for x in ch: x['r'] = round(cr(rgba(x['c'])[0], rgba(x['bg'])[0]), 2)
            print(th, 'CHHODA', ch)
            await pg.goto(BASE + '/rank', wait_until='domcontentloaded'); await pg.wait_for_timeout(4000)
            r = await pg.evaluate(RANK)
            for k in ('in', 'edge', 'plain'): r[k]['num_vs_bg'] = round(cr(rgba(r[k]['num'])[0], rgba(r[k]['bg'])[0]), 2)
            print(th, 'RANK', json.dumps(r)); await c.close()
        await b.close()
asyncio.run(main())
