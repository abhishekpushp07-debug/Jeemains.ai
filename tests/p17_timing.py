# TEST-ONLY: time-series of High-chance active subject pill + switch colours to rule out stale/transition reads
import asyncio
from playwright.async_api import async_playwright
BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
JS = r"""()=>{const s=document.querySelector('.ch-subject.is-on');const w=document.querySelector('[role=switch]');
 const sheets=[...document.styleSheets].map(x=>x.href||'inline').length;
 let rule=null;for(const sh of document.styleSheets){try{for(const r of sh.cssRules){if(r.selectorText&&r.selectorText.includes('ch-subject.is-on.is-physics'))rule=r.cssText.slice(0,160)}}catch(e){}}
 return {pill:s?[s.className,getComputedStyle(s).backgroundColor]:null,sw:w?[w.getAttribute('data-state'),getComputedStyle(w).backgroundColor]:null,rule,dark:document.documentElement.className}}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for theme in ['dark', 'light']:
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, storage_state='/tmp/p17_owner_state.json')
            await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
            pg = await ctx.new_page()
            for path in ['/super-admin/high-chance', '/super-admin/score-200']:
                await pg.goto(BASE + path, wait_until='domcontentloaded')
                for t in [1500, 2000, 4000]:
                    await pg.wait_for_timeout(t); print(theme, path, t, await pg.evaluate(JS))
            await ctx.close()
        await b.close()
asyncio.run(main())
