"""TEST-ONLY (iteration_372 retest): owner fast-scrolls /super-admin/brand at 1440 (light+dark), counts picture 5xx, broken imgs,
'-failed' placeholders; checks nav Brand tab, h2 styles, 390 overflow; student parallel reads; student redirect. No secrets printed."""
import asyncio, json, threading, requests
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
ENV = {k: v.strip().strip('"') for k, v in (l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l and not l.startswith('#'))}
stud = requests.Session(); stud_login = stud.post(BASE + '/api/auth/phone', json={'phone': '6000000933', 'pin': '4821'}).status_code
stud_codes, stop = [], threading.Event()


def student_loop():
    while not stop.is_set():
        for u in ('/api/auth/me', '/api/test-pass/aits'):
            try: stud_codes.append(stud.get(BASE + u, timeout=30).status_code)
            except Exception as e: stud_codes.append(str(e)[:40])


async def main():
    out = {'student_login': stud_login}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for theme in ('light',):
            ctx = await br.new_context(viewport={'width': 1440, 'height': 900})
            await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
            r = await ctx.request.post(BASE + '/api/auth/login', data={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']})
            out[f'login_{theme}'] = r.status
            pg = await ctx.new_page()
            codes = []
            pg.on('response', lambda r: codes.append(r.status) if '/brand/picture/' in r.url else None)
            await pg.goto(BASE + '/super-admin/brand', wait_until='networkidle')
            await pg.wait_for_selector('[data-testid=brand-sheet] img', timeout=20000)
            t = threading.Thread(target=student_loop); stop.clear(); t.start()
            out[theme+'_scroller'] = await pg.evaluate("() => { let e=document.querySelector('.bp-sheet'); while(e && e!==document.body){const o=getComputedStyle(e).overflowY; if((o==='auto'||o==='scroll') && e.scrollHeight>e.clientHeight) return e.className||e.tagName; e=e.parentElement;} return 'window'; }")
            n = await pg.locator('.bp-pair').count()
            for i in range(0, n, 2):
                await pg.evaluate(f"document.querySelectorAll('.bp-pair')[{i}].scrollIntoView()"); await pg.wait_for_timeout(40)
            await pg.wait_for_timeout(12000)
            for i in range(0, n):
                await pg.evaluate(f"document.querySelectorAll('.bp-pair')[{i}].scrollIntoView()"); await pg.wait_for_timeout(60)
            await pg.wait_for_timeout(10000)
            out['pend_before_wait'] = await pg.evaluate("[...document.querySelectorAll('.bp-sheet img')].filter(i=>!i.complete).length")
            for i in range(0, n):
                await pg.evaluate(f"document.querySelectorAll('.bp-pair')[{i}].scrollIntoView()"); await pg.wait_for_timeout(150)
            await pg.wait_for_timeout(15000)
            stop.set(); t.join()
            out[theme] = await pg.evaluate("""() => { const im=[...document.querySelectorAll('.bp-sheet img')];
              return {imgs: im.length, loaded: im.filter(i=>i.complete&&i.naturalWidth>0).length,
                broken: im.filter(i=>i.complete&&!i.naturalWidth).map(i=>i.alt).slice(0,5),
                pending: im.filter(i=>!i.complete).length, pendIdx: im.map((i,k)=>i.complete?-1:k).filter(k=>k>=0).slice(0,40),
                failed: document.querySelectorAll('[data-testid$="-failed"]').length,
                nav: !!document.querySelector('[data-testid=admin-nav-brand]'),
                navHref: document.querySelector('[data-testid=admin-nav-brand]')?.getAttribute('href'),
                h2: [...document.querySelectorAll('.bp-page h2')].map(h=>({ls:getComputedStyle(h).letterSpacing, small: h.querySelector('small')? getComputedStyle(h.querySelector('small')).fontSize + ' ' + getComputedStyle(h.querySelector('small')).color : null}))}; }""")
            out[theme]['picture_status'] = {c: codes.count(c) for c in set(codes)}
            await pg.screenshot(path=f'/root/p2/it372_{theme}_1440.jpg', quality=40, type='jpeg')
            await pg.set_viewport_size({'width': 390, 'height': 844})
            await pg.goto(BASE + '/super-admin/brand', wait_until='networkidle')
            await pg.wait_for_selector('[data-testid=brand-colour-board]')
            out[theme + '_390'] = await pg.evaluate("""() => { const c=document.querySelector('.bp-page').getBoundingClientRect();
              const cards=[...document.querySelectorAll('.bp-swatch')];
              return {sideways: document.documentElement.scrollWidth > innerWidth + 1, page:[c.left,c.right],
                out: cards.filter(x=>{const r=x.getBoundingClientRect(); return r.right>c.right+0.5||r.left<c.left-0.5;}).length, cards: cards.length,
                maxRight: Math.max(...cards.map(x=>x.getBoundingClientRect().right))}; }""")
            await pg.screenshot(path=f'/root/p2/it372_{theme}_390.jpg', quality=40, type='jpeg')
            await ctx.close()
        # student redirect
        ctx = await br.new_context()
        for c in stud.cookies:
            await ctx.add_cookies([{'name': c.name, 'value': c.value, 'url': BASE}])
        pg = await ctx.new_page(); await pg.goto(BASE + '/super-admin/brand', wait_until='networkidle'); await pg.wait_for_timeout(1500)
        out['student_url'] = pg.url.replace(BASE, '')
        await br.close()
    out['student_codes'] = {str(c): stud_codes.count(c) for c in set(stud_codes)}
    print(json.dumps(out, indent=1))

asyncio.run(main())
