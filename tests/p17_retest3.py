# Phase 17 retest (TEST-ONLY, iteration 366 defects): Studio badge/src contrast, High-chance active subject pill,
# dark off-Switch track vs card (>=3:1), storage-reasons.ok box. Uses saved owner session; no data changes.
import asyncio, json
from playwright.async_api import async_playwright
BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
LIB = r"""
 window.__P=s=>{const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const a=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [a[0],a[1],a[2],a.length>3?a[3]:1]};
 window.__L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 window.__CR=(a,b)=>{const x=__L(a),y=__L(b);return +((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(2)};
 window.__bg=el=>{let st=[];for(let e=el;e;e=e.parentElement){const c=__P(getComputedStyle(e).backgroundColor);if(c&&c[3]>0){st.push(c);if(c[3]>=.99)break;}}
   let base=(__P(getComputedStyle(document.documentElement).backgroundColor)||[255,255,255,1]).slice(0,3);for(let i=st.length-1;i>=0;i--){const c=st[i];base=base.map((v,k)=>v*(1-c[3])+c[k]*c[3]);}return base};
 window.__ratio=el=>{const fg=__P(getComputedStyle(el).color);const b=__bg(el);const f=fg.slice(0,3).map((v,k)=>v*fg[3]+b[k]*(1-fg[3]));return __CR(f,b)};
"""
BADGES = r"""() => {""" + LIB + r"""
 const host=document.querySelector('.mt-tabs')?.parentElement||document.body;const out={};
 const cls=['mt-badge s-stored','mt-badge s-applied','mt-badge s-ready','mt-badge s-resolved','mt-badge s-confirmed','mt-badge s-checking','mt-badge s-refused','mt-badge s-failed','mt-badge s-disputed','mt-badge s-needs_review','mt-badge s-removed','mt-badge s-suggested','mt-badge by-ai','mt-badge by-owner','mt-badge by-tags','mt-src src-owner','mt-src src-A','mt-src src-B','mt-src'];
 for(const k of cls){const b=document.createElement('span');b.className=k;b.textContent='Abhi baaki';host.appendChild(b);const c=getComputedStyle(b);out[k]=[c.backgroundColor,c.color,__ratio(b)];b.remove();}
 const real={};document.querySelectorAll('.mt-badge,.mt-src').forEach(e=>{const k=e.className;if(!real[k])real[k]=[e.textContent.trim().slice(0,20),__ratio(e)]});out.REAL=real;return out;}"""
HC = r"""() => {""" + LIB + r"""
 return [...document.querySelectorAll('.ch-subject')].map(e=>{const c=getComputedStyle(e);return [e.className,e.textContent.trim().slice(0,20),c.backgroundColor,c.color,c.borderColor,__ratio(e.childNodes[0]&&e.childNodes[0].nodeType===1?e.childNodes[0]:e)]});}"""
SW = r"""() => {""" + LIB + r"""
 return [...document.querySelectorAll('[role=switch]')].slice(0,8).map(e=>{const t=__P(getComputedStyle(e).backgroundColor);const par=__bg(e.parentElement);const tt=t.slice(0,3).map((v,k)=>v*t[3]+par[k]*(1-t[3]));return [e.getAttribute('data-state'),getComputedStyle(e).backgroundColor,'card rgb('+par.map(Math.round)+')',__CR(tt,par)]});}"""
SR = r"""() => {""" + LIB + r"""
 const o={};let el=document.querySelector('.storage-reasons.ok');let injected=false;
 if(!el){el=document.createElement('div');el.className='storage-reasons ok';el.innerHTML='<p>All reasons ok</p>';(document.querySelector('main')||document.body).appendChild(el);injected=true;}
 const c=getComputedStyle(el);o.box=[injected?'injected':'real',c.backgroundColor,c.color,c.borderColor];
 o.texts=[...el.querySelectorAll('*')].concat([el]).filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())).slice(0,6).map(e=>[e.textContent.trim().slice(0,30),__ratio(e)]);
 if(injected)el.remove();return o;}"""

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for theme in ['light', 'dark']:
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, storage_state='/tmp/p17_owner_state.json')
            await ctx.add_init_script(f"localStorage.setItem('jeelive-theme','{theme}')")
            pg = await ctx.new_page()
            await pg.goto(BASE + '/super-admin/matched?tab=january'); await pg.wait_for_timeout(4500)
            if '/owner-login' in pg.url: print('SESSION LOST'); return
            r = await pg.evaluate(BADGES); res[f'{theme}_badges'] = r
            for k, v in r.items(): print(theme, 'BADGE', k, v)
            await pg.screenshot(path=f'/tmp/p17s/r3_jan_{theme}.jpg', quality=40, type='jpeg')
            for tab in ['review', 'cards', 'bank', 'issues', 'papers']:
                await pg.goto(BASE + f'/super-admin/matched?tab={tab}'); await pg.wait_for_timeout(3500)
                r2 = await pg.evaluate(BADGES); print(theme, tab, 'REAL', r2['REAL'])
            await pg.goto(BASE + '/super-admin/high-chance'); await pg.wait_for_timeout(4500)
            r = await pg.evaluate(HC); res[f'{theme}_hc'] = r; print(theme, 'HC', r)
            # click Chemistry pill (view filter only, not a saved state)
            chem = pg.locator('.ch-subject', has_text='Chem')
            if await chem.count():
                await chem.first.click(); await pg.wait_for_timeout(1200)
                r = await pg.evaluate(HC); print(theme, 'HC after Chem click', r)
                await pg.screenshot(path=f'/tmp/p17s/r3_hc_{theme}.jpg', quality=40, type='jpeg')
            r = await pg.evaluate(SW); print(theme, 'HC switches', r)
            await pg.goto(BASE + '/super-admin/score-200'); await pg.wait_for_timeout(4500)
            r = await pg.evaluate(SW); print(theme, 'S200 switches', r); res[f'{theme}_sw'] = r
            await pg.screenshot(path=f'/tmp/p17s/r3_s200_{theme}.jpg', quality=40, type='jpeg')
            await pg.goto(BASE + '/super-admin/'); await pg.wait_for_timeout(4500)
            r = await pg.evaluate(SR); print(theme, 'storage-reasons', r)
            await ctx.close()
        await b.close()
    json.dump(res, open('/tmp/p17_retest3.json', 'w'), indent=1)
asyncio.run(main())
