# TEST-ONLY (iteration 370): retest of the 6 iteration-369 failures. Rings reuse p19_ring.one; misc probes below (read-only).
import asyncio, json, sys, os
sys.path.insert(0, '/app/tests')
from playwright.async_api import async_playwright
import p19_ring
from p18_retest import BASE, cr, rgba

EDGE = """()=>{const host=document.querySelector('.rk-night')||document.querySelector('[class*=rk-]'); const box=document.createElement('div'); box.className='rk-rounds';
 box.innerHTML='<span class="rk-round is-edge"><small>R2 EDGE</small><b>1234</b></span>'; host.appendChild(box); const e=box.querySelector('.is-edge');
 const o={bg:getComputedStyle(e).backgroundColor,small:getComputedStyle(e.querySelector('small')).color,b:getComputedStyle(e.querySelector('b')).color}; box.remove(); return o}"""
POP = """()=>{const e=document.querySelector('[data-testid^=a2-info-pop-]'); if(!e) return null; const c=getComputedStyle(e); return {tid:e.dataset.testid,bg:c.backgroundColor,bf:c.backdropFilter,color:c.color}}"""


async def owner(pg):
    pw = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/backend/.env') if l.startswith('ADMIN_PASSWORD=')][0]
    r = await pg.request.post(BASE + '/api/auth/login', data={'email': 'preview-owner@neetlive.ai', 'password': pw}); return r.status


async def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if mode in ('all', 'ring'):
            for th in ('light', 'dark'):
                for who, url, sel in [('student', '/rank', '.rk-tile'), ('student', '/series/all-india-jee', '[data-testid=today-analysis-button]')]:
                    try: r = await p19_ring.one(b, th, who, url, sel)
                    except Exception as e: r = {'theme': th, 'sel': sel, 'err': str(e)[:200]}
                    print('RING', json.dumps(r), flush=True)
        if mode in ('all', 'misc'):
            for th in ('light', 'dark'):
                c = await b.new_context(viewport={'width': 1440, 'height': 900}); await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
                pg = await c.new_page(); await pg.request.post(BASE + '/api/auth/phone', data={'phone': '6000000933', 'pin': '4821'})
                await pg.goto(BASE + '/rank', wait_until='domcontentloaded'); await pg.wait_for_timeout(4000)
                o = await pg.evaluate(EDGE); o['b_r'] = round(cr(rgba(o['b'])[0], rgba(o['bg'])[0]), 2); o['small_r'] = round(cr(rgba(o['small'])[0], rgba(o['bg'])[0]), 2)
                print(th, 'EDGE', json.dumps(o))
                # real rounds on the page if any
                real = await pg.evaluate("()=>[...document.querySelectorAll('.rk-round.is-edge')].length")
                print(th, 'real edge boxes on page', real)
                await pg.goto(BASE + '/score-200', wait_until='domcontentloaded'); await pg.wait_for_timeout(4000)
                ch = await pg.evaluate("""()=>[...document.querySelectorAll('.s2-card.wf .s2-chips span')].map(e=>({t:e.textContent,c:getComputedStyle(e).color,bg:getComputedStyle(e).backgroundColor,r:(()=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()}))""")
                print(th, 'WF CHIPS', pg.url.replace(BASE, ''), json.dumps(ch))
                if ch:
                    await pg.locator('.s2-card.wf').first.scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
                    await pg.locator('.s2-card.wf').first.screenshot(path=f'/tmp/p370_wf_{th}.png')
                await c.close()
                # high-chance at 340 as owner
                c = await b.new_context(viewport={'width': 340, 'height': 800}); await c.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{th}')}}catch(e){{}}")
                pg = await c.new_page(); st = await owner(pg)
                await pg.goto(BASE + '/super-admin/high-chance', wait_until='domcontentloaded'); await pg.wait_for_timeout(6000)
                hc = await pg.evaluate("""()=>{const d=document.documentElement; const u=document.querySelector('.hc-gaps-units'); return {url:location.pathname, sw:d.scrollWidth, cw:d.clientWidth, bsw:document.body.scrollWidth,
                  units:u?{ov:getComputedStyle(u).overflowX,w:u.getBoundingClientRect().width,sw:u.scrollWidth,cw:u.clientWidth}:null,
                  wide:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>d.clientWidth+0.5 && getComputedStyle(e).position!=='fixed').filter(e=>{let p=e.parentElement; while(p){const o=getComputedStyle(p).overflowX; if(o==='auto'||o==='scroll'||o==='hidden') return false; p=p.parentElement} return true}).slice(0,6).map(e=>e.tagName+'.'+e.className.toString().slice(0,40)+' r='+Math.round(e.getBoundingClientRect().right))}}""")
                await pg.evaluate('window.scrollTo(500,0)'); sx = await pg.evaluate('window.scrollX')
                print(th, 'HC340 login', st, json.dumps(hc), 'scrollX after scrollTo(500)=', sx)
                await pg.screenshot(path=f'/tmp/p370_hc_{th}.jpg', type='jpeg', quality=40)
                await c.close()
        await b.close()
asyncio.run(main())
