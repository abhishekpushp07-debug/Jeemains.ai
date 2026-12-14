# TEST-ONLY: inspect High-chance "Chapter-wise" segmented control active pill colours (light/dark)
import asyncio
from playwright.async_api import async_playwright
BASE = [l.split('=', 1)[1].strip().strip('"') for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
JS = r"""()=>{const b=[...document.querySelectorAll('button')].find(e=>e.textContent.trim()==='Sab students');if(!b)return null;
 return [...b.parentElement.children].map(e=>{const c=getComputedStyle(e);return [e.textContent.trim(),e.className,e.getAttribute('aria-pressed')||e.getAttribute('data-state')||e.getAttribute('aria-checked'),c.backgroundColor,c.color]})}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for theme in ['light', 'dark']:
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, storage_state='/tmp/p17_owner_state.json')
            await ctx.add_init_script(f"localStorage.setItem('jeelive-theme','{theme}')")
            pg = await ctx.new_page(); await pg.goto(BASE + '/super-admin/high-chance'); await pg.wait_for_timeout(4500)
            print(theme, await pg.evaluate(JS)); await ctx.close()
        await b.close()
asyncio.run(main())
