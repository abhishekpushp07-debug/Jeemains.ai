"""TEST-ONLY (iteration_363, Phase 15 check): signed-in TEST student via bridge; reads computed colours of header / active nav / Mission card / series hub
today card / --ui-green, tile overflow, and first paint (app JS blocked). Run inside bridge_run.sh. Writes /root/p2/p15_probe.json + jpg crops in /root/p2/p15_probe/."""
import asyncio, json, os
from dotenv import dotenv_values
from playwright.async_api import async_playwright

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
OUT = '/root/p2/p15_probe'
os.makedirs(OUT, exist_ok=True)
QUIET = ['https://us.i.posthog.com/**', 'https://us-assets.i.posthog.com/**', 'https://play.google.com/**']
READ = """() => {
 const cs = (sel) => { const e = document.querySelector(sel); if (!e) return null; const s = getComputedStyle(e); return {bg: s.backgroundColor, bgi: s.backgroundImage.slice(0, 120), color: s.color, text: e.textContent.trim().slice(0, 40), cls: e.className.toString().slice(0, 60)}; };
 const root = getComputedStyle(document.documentElement);
 const out = {header: cs('header.site-header'), simple_header: cs('.simple-header'), nav_active: cs('.header-nav a.is-active'), ui_green: root.getPropertyValue('--ui-green'), success: root.getPropertyValue('--success'), blue: root.getPropertyValue('--blue'), html_class: document.documentElement.className};
 const mc = document.querySelector('.ms-chips');
 if (mc) out.ms_chips = {cols: getComputedStyle(mc).gridTemplateColumns, kids: [...mc.children].map(c => { const r = c.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.y), overflowX: c.scrollWidth > c.clientWidth + 1, texts: [...c.querySelectorAll('*')].filter(x => [...x.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).map(x => { const r2 = x.getBoundingClientRect(); return [x.textContent.trim().slice(0, 30), getComputedStyle(x).color, x.className.toString().slice(0, 30), Math.round(r2.right), Math.round(r.right)]; })}; })};
 const card = mc && mc.closest('[class*="ms-"]')?.parentElement;
 out.ms_texts = [...document.querySelectorAll('[class*="ms-"] *')].filter(x => [...x.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).slice(0, 40).map(x => [x.textContent.trim().slice(0, 28), getComputedStyle(x).color, x.className.toString().slice(0, 30)]);
 out.sh_texts = [...document.querySelectorAll('[class*="sh-"] *')].filter(x => [...x.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).slice(0, 40).map(x => { let e = x, bg = null; while (e) { const s = getComputedStyle(e); if (s.backgroundImage !== 'none' || !s.backgroundColor.endsWith(', 0)')) { bg = s.backgroundImage !== 'none' ? s.backgroundImage.slice(0, 60) : s.backgroundColor; break; } e = e.parentElement; } return [x.textContent.trim().slice(0, 28), getComputedStyle(x).color, x.className.toString().slice(0, 30), bg]; });
 return out;
}"""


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
        for theme in ('light', 'dark'):
            for width in (390, 1440):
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
                for name, path in (('home', '/home'), ('mission', '/mission'), ('series_hub', '/series/all-india-jee')):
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
                    print(k, 'header', res[k]['header'], 'nav', res[k]['nav_active'])
                await ctx.close()
        await br.close()
    json.dump(res, open('/root/p2/p15_probe.json', 'w'), indent=1)


asyncio.run(main())
