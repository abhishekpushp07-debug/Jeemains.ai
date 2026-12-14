"""TEST-ONLY (iteration_364 Mission chip text overflow; from iteration_363, Phase 15 check): signed-in TEST student via bridge; reads computed colours of header / active nav / Mission card / series hub
today card / --ui-green, tile overflow, and first paint (app JS blocked). Run inside bridge_run.sh. Writes /root/p2/p15_probe.json + jpg crops in /root/p2/p15_probe/."""
import asyncio, json, os
from dotenv import dotenv_values
from playwright.async_api import async_playwright

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
OUT = '/root/p2/p15_ovf'
os.makedirs(OUT, exist_ok=True)
QUIET = ['https://us.i.posthog.com/**', 'https://us-assets.i.posthog.com/**', 'https://play.google.com/**']
READ = """() => { const mc=document.querySelector('.ms-chips'); if(!mc) return {none:true, path:location.pathname};
 const kids=[...mc.querySelectorAll('*')].filter(e=>getComputedStyle(e).display!=='contents'&&e.parentElement&&getComputedStyle(e.parentElement).display==='contents'||e.parentElement===mc&&getComputedStyle(e).display!=='contents'); const out=[];
 for (const k of kids){ const kr=k.getBoundingClientRect(); const cs=getComputedStyle(k);
   const w=document.createTreeWalker(k, NodeFilter.SHOW_TEXT); let n; while((n=w.nextNode())){ if(!n.textContent.trim()) continue; const r=document.createRange(); r.selectNodeContents(n); const b=r.getBoundingClientRect();
     out.push({t:n.textContent.trim().slice(0,24), textRight:+b.right.toFixed(1), tileRight:+(kr.right-parseFloat(cs.borderRightWidth)-parseFloat(cs.paddingRight)).toFixed(1), tileOuter:+kr.right.toFixed(1), disp:cs.display}); } }
 return {cols:getComputedStyle(mc).gridTemplateColumns, out}; }"""



async def main():
    res = {}
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        # first paint with app JS blocked
        for theme in ('light', 'dark'):
            ctx = await br.new_context(viewport={'width': 390, 'height': 900})
            await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
            await ctx.route('**/static/js/**', lambda r: r.abort())
            for s in QUIET:
                await ctx.route(s, lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
            pg = await ctx.new_page()
            await pg.goto(BASE + '/', wait_until='domcontentloaded')
            res[f'firstpaint_{theme}'] = await pg.evaluate("() => ({bg: getComputedStyle(document.documentElement).backgroundColor, inline: document.documentElement.getAttribute('style'), cls: document.documentElement.className, meta: document.querySelector('meta[name=theme-color]').content})")
            await ctx.close()
        for theme in ('light',):
            for width in (340, 390, 1440):
                ctx = await br.new_context(viewport={'width': width, 'height': 900})
                await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
                for s in QUIET:
                    await ctx.route(s, lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))

                async def to_bridge(route):
                    req = route.request
                    hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
                    hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
                    try:
                        resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd)
                        for h in resp.headers_array:
                            if h['name'].lower() == 'set-cookie':
                                n, _, rest = h['value'].partition('='); v = rest.split(';', 1)[0]
                                if v and 'max-age=0' not in h['value'].lower():
                                    await ctx.add_cookies([{'name': n.strip(), 'value': v, 'url': BASE}])
                        await route.fulfill(response=resp)
                    except Exception:  # noqa: BLE001
                        await route.abort()
                await ctx.route(BASE + '/api/**', to_bridge)
                pg = await ctx.new_page()
                await pg.goto(BASE + '/privacy', wait_until='domcontentloaded')
                st = await pg.evaluate("async ([p,b]) => (await fetch(p, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(b), credentials:'include'})).status", ['/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']}])
                print('signin', theme, width, st)
                for name, path in (('mission', '/mission'),):
                    await pg.goto(BASE + path, wait_until='domcontentloaded')
                    await pg.wait_for_timeout(3500)
                    k = f'{name}__{width}__{theme}'
                    res[k] = await pg.evaluate(READ)
                    await pg.screenshot(path=f'{OUT}/{k}.jpg', quality=60, full_page=False)
                    if name == 'mission':
                        el = await pg.query_selector('.ms-chips')
                        if el:
                            await el.scroll_into_view_if_needed()
                            card = await pg.query_selector('.ms-chips >> xpath=ancestor::*[3]')
                            await (card or el).screenshot(path=f'{OUT}/{k}_card.jpg', quality=70)
                    print(k, res[k])
                await ctx.close()
        await br.close()
    json.dump(res, open('/root/p2/p15_ovf.json', 'w'), indent=1)


asyncio.run(main())
