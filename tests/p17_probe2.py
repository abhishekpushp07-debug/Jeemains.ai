# Phase 17 probe 2 (TEST-ONLY): injected Studio badges per state, checked Switch clone, s-stored badge contrast, real PairView dialog check.
import asyncio
from playwright.async_api import async_playwright
BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
JS = r"""() => {
 const P=s=>s.match(/[\d.]+/g).map(Number);const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 const CR=(a,b)=>{const x=L(a),y=L(b);return +((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(2)};
 const host=document.querySelector('.mt-tabs')||document.body;const out={};
 for(const s of ['stored','applied','ready','resolved','confirmed','checking','refused','failed','disputed','needs_review','paused','kept','removed','suggested']){
  const b=document.createElement('span');b.className='mt-badge s-'+s;b.textContent=s;host.appendChild(b);const c=getComputedStyle(b);
  const bg=P(c.backgroundColor),fg=P(c.color);out[s]=[c.backgroundColor,c.color,bg.length>3&&bg[3]<1?'translucent':CR(bg,fg)];b.remove();}
 const sw=document.querySelector('[role=switch]');if(sw){const k=sw.cloneNode(true);k.setAttribute('data-state','checked');sw.parentElement.appendChild(k);out.switch_checked=getComputedStyle(k).backgroundColor;out.switch_off=getComputedStyle(sw).backgroundColor;k.remove();}
 const real=document.querySelector('.mt-badge.s-stored');if(real){let a=[];for(let e=real;e;e=e.parentElement){const c=getComputedStyle(e);if(c.backgroundImage!=='none')a.push((e.className||e.tagName)+' :: '+c.backgroundImage.slice(0,40));}out.real_stored_ancestors_with_bgimage=a.slice(0,3);real.scrollIntoView();}
 return out;}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for theme in ['light', 'dark']:
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, storage_state='/tmp/p17_owner_state.json')
            await ctx.add_init_script(f"localStorage.setItem('jeelive-theme','{theme}')")
            pg = await ctx.new_page()
            await pg.goto(BASE + '/super-admin/matched?tab=january'); await pg.wait_for_timeout(4000)
            r = await pg.evaluate(JS); print(theme, 'january', r)
            await pg.screenshot(path=f'/tmp/p17s/badge_{theme}.jpg', quality=40, type='jpeg')
            await pg.goto(BASE + '/super-admin/score-200'); await pg.wait_for_timeout(4000)
            r = await pg.evaluate(JS); print(theme, 'score200 switch', r.get('switch_checked'), r.get('switch_off'))
            await ctx.close()
        await b.close()
asyncio.run(main())
