# T1 independent walk: header Rapid Fire at 768-1023 px + arena warm-up (dns-prefetch/preconnect) + sign-out cleanup
import asyncio, json, os, re
from playwright.async_api import async_playwright

BASE = re.search(r'REACT_APP_BACKEND_URL=(\S+)', open('/app/frontend/.env').read()).group(1).rstrip('/')
API = 'http://127.0.0.1:8787'
B = json.load(open('/tmp/uibridge_rf_ta/bridge.json'))
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
ORIGIN = 'https://jeelive-mobile.emergent.host'
PLAY = 'https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15'
SHOT = '/app/.screenshots/rapid_mid_ta'; os.makedirs(SHOT, exist_ok=True)
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15'
IPAD = 'Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
ATAB = 'Mozilla/5.0 (Linux; Android 13; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
APHONE = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
HIDE = '.header-nav .header-rapid{display:none!important}'
R = []


def say(name, ok, info=''):
    R.append((name, ok)); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {info}'))


MEASURE = """() => { const n=document.querySelector('[data-testid=header-nav]'); const a=document.querySelector('[data-testid=header-rapid-fire]');
 const vis=e=>{if(!e)return false;const s=getComputedStyle(e);const r=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&r.width>0&&r.height>0};
 const act=document.querySelector('.header-actions'); const nr=n?n.getBoundingClientRect():null; const ar=act?act.getBoundingClientRect():null;
 const sp=a?[...a.querySelectorAll('span')].find(x=>x.textContent.trim()&&getComputedStyle(x).display!=='contents')||null:null; const img=a?a.querySelector('img'):null; const hdr=document.querySelector('[data-testid=simple-header]');
 const links=['header-nav-home','header-nav-rank','header-my-tests','header-nav-mission'].map(i=>vis(document.querySelector(`[data-testid=${i}]`)));
 const items=n?[...n.querySelectorAll('a')].filter(vis):[]; let maxR=0; for(const c of items) maxR=Math.max(maxR,c.getBoundingClientRect().right);
 return {nav:vis(n), navH:nr?Math.round(nr.height):0, hdrH:hdr?Math.round(hdr.getBoundingClientRect().height):0, mark:vis(a), label:vis(sp), iconW:img?Math.round(img.getBoundingClientRect().width):0,
  links, overlap: ar&&nr? (maxR > ar.left+0.5) : null, hscroll: document.documentElement.scrollWidth>window.innerWidth,
  tops: items.map(c=>Math.round(c.getBoundingClientRect().top+c.getBoundingClientRect().height/2))};}"""
WARM = "() => [...document.querySelectorAll('link[data-rapid-warm]')].map(l=>[l.rel,l.href])"


async def open_dev(br, w, h, ua=None, touch=False, signed=True, mac_touch=False):
    kw = {'viewport': {'width': w, 'height': h}, 'has_touch': touch}
    if ua: kw['user_agent'] = ua
    ctx = await br.new_context(**kw)
    if mac_touch:
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype,'maxTouchPoints',{get:()=>5})")
    if signed:
        await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in B[os.environ.get('T1_KEY','hero')].items()])
    reqs = []
    ctx.on('request', lambda r: reqs.append(r.url) if r.url.startswith(ORIGIN) else None)

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.abort()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            await route.fulfill(response=await route.fetch(url=req.url.replace(BASE, API), headers=hd))
        except Exception as e:  # noqa
            print('route err', req.url[-60:], e); await route.abort()
    await ctx.route('**/api/**', to_bridge)
    await ctx.route(ORIGIN + '/**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
    await ctx.route('https://play.google.com/**', lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    await ctx.route('https://us.i.posthog.com/**', lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
    page = await ctx.new_page()
    return ctx, page, reqs


async def go_home(page):
    await page.goto(BASE + '/home'); await page.get_by_test_id('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(800)


async def header_checks(page, tag, expect, android=False):
    s = await page.evaluate(MEASURE)
    if expect is None:
        say(f'{tag}: no header Rapid Fire', s['nav'] and not s['mark'], s); return s
    say(f'{tag}: header button {expect}', s['mark'] and s['label'] == (expect == 'label') and s['iconW'] >= 16, s)
    st = await page.add_style_tag(content=HIDE); await page.wait_for_timeout(200)
    off = await page.evaluate(MEASURE); await st.evaluate('e=>e.remove()'); await page.wait_for_timeout(200)
    say(f'{tag}: one line, same nav/header height as hidden', s['navH'] == off['navH'] and s['hdrH'] == off['hdrH'] and max(s['tops']) - min(s['tops']) <= 4, (s, off))
    say(f'{tag}: 4 links visible, no overlap, no h-scroll', all(s['links']) and s['overlap'] is False and not s['hscroll'], s)
    a = page.get_by_test_id('header-rapid-fire')
    at = {k: await a.get_attribute(k) for k in ('href', 'target', 'rel', 'aria-label', 'title')}
    if android:
        say(f'{tag}: android -> Play new tab', at['href'] == PLAY and at['target'] == '_blank' and at['rel'] == 'noopener noreferrer', at)
    else:
        say(f'{tag}: browser arena same tab', at['href'] == ARENA and at['target'] is None and at['aria-label'] == 'Rapid Fire: play in your browser' and bool(at['title']), at)
    return s


async def click_check(ctx, page, tag, android):
    a = page.get_by_test_id('header-rapid-fire')
    if android:
        async with ctx.expect_page(timeout=10000) as np:
            await a.click()
        p2 = await np.value; await p2.wait_for_load_state()
        say(f'{tag}: click opens Play in NEW tab', p2.url.startswith(PLAY) and page.url.startswith(BASE), (p2.url, page.url))
        await p2.close()
    else:
        n = len(ctx.pages)
        await a.click(); await page.wait_for_url(ARENA + '**', timeout=15000)
        say(f'{tag}: click opens arena SAME tab', page.url.startswith(ARENA) and len(ctx.pages) == n, page.url)


async def main():
    async with async_playwright() as p:
        ch = await p.chromium.launch(); wk = await p.webkit.launch()
        # 1. desktop UA widths
        ctx, page, reqs = await open_dev(ch, 1440, 900)
        await go_home(page)
        for w, exp in [(767, None), (768, 'icon'), (800, 'icon'), (819, 'icon'), (820, 'label'), (900, 'label'), (1023, 'label'), (1024, 'label'), (1440, 'label')]:
            await page.set_viewport_size({'width': w, 'height': 900}); await page.wait_for_timeout(300)
            if w == 767:
                s = await page.evaluate(MEASURE); say('desktop 767: header nav hidden as before', not s['nav'] and not s['mark'], s); continue
            await header_checks(page, f'desktop {w}', exp)
            if w in (768, 820, 1440):
                await page.screenshot(path=f'{SHOT}/desktop_{w}.jpeg', quality=40, clip={'x': 0, 'y': 0, 'width': w, 'height': 120})
        await page.set_viewport_size({'width': 800, 'height': 900}); await click_check(ctx, page, 'desktop 800', False)
        await ctx.close()

        # 2. iPads (webkit)
        for tag, w, h, ua, mac, exp in [('old iPad 768', 768, 1024, IPAD, False, 'icon'), ('old iPad 810', 810, 1080, IPAD, False, 'icon'), ('new iPad 834', 834, 1194, MAC, True, 'label')]:
            ctx, page, reqs = await open_dev(wk, w, h, ua, True, True, mac)
            await go_home(page); await header_checks(page, tag, exp)
            await page.screenshot(path=f'{SHOT}/{tag.replace(" ", "_")}.jpeg', quality=40, clip={'x': 0, 'y': 0, 'width': w, 'height': 120})
            if mac:
                await page.wait_for_timeout(1200); wl = await page.evaluate(WARM)
                say('new iPad: 2 warm tags', sorted(r for r, _ in wl) == ['dns-prefetch', 'preconnect'] and all(hh.rstrip('/') == ORIGIN for _, hh in wl), wl)
            await click_check(ctx, page, tag, False)
            await ctx.close()

        # 3. Android tablet
        for w, h, exp in [(800, 1280, 'icon'), (1000, 700, 'label')]:
            ctx, page, reqs = await open_dev(ch, w, h, ATAB, True)
            await go_home(page); await header_checks(page, f'Android tablet {w}', exp, True)
            await page.wait_for_timeout(1500)
            say(f'Android tablet {w}: zero warm tags', await page.evaluate(WARM) == [])
            await page.get_by_test_id('header-rapid-fire').hover(); await page.wait_for_timeout(300)
            say(f'Android tablet {w}: zero warm tags after hover', await page.evaluate(WARM) == [])
            await click_check(ctx, page, f'Android tablet {w}', True)
            say(f'Android tablet {w}: no request to app server', reqs == [], reqs)
            await ctx.close()

        # 4. Android phone sideways + upright
        for w, h in [(851, 393), (915, 412)]:
            ctx, page, reqs = await open_dev(ch, w, h, APHONE, True)
            await go_home(page); await header_checks(page, f'Android phone sideways {w}', None)
            await page.wait_for_timeout(1500); say(f'Android phone {w}: zero warm tags', await page.evaluate(WARM) == [])
            await page.screenshot(path=f'{SHOT}/aphone_{w}.jpeg', quality=40, full_page=False)
            await ctx.close()
        ctx, page, reqs = await open_dev(ch, 390, 844, APHONE, True)
        await go_home(page); await page.wait_for_timeout(1500)
        say('Android phone 390: zero warm tags', await page.evaluate(WARM) == [])
        q = page.get_by_test_id('bottom-tab-rapid-fire')
        at = {k: await q.get_attribute(k) for k in ('href', 'target')}
        async with ctx.expect_page(timeout=10000) as np:
            await q.click()
        p2 = await np.value; await p2.wait_for_load_state()
        say('Android phone 390: QUIZ orb -> Play new tab', at == {'href': PLAY, 'target': '_blank'} and p2.url.startswith(PLAY), (at, p2.url))
        say('Android phone: no request to app server', reqs == [], reqs)
        await ctx.close()

        # 5. Warm-up + re-arm on desktop
        ctx, page, reqs = await open_dev(ch, 1280, 800)
        await go_home(page); await page.wait_for_timeout(1500)
        w1 = await page.evaluate(WARM)
        say('desktop 1280: exactly 2 warm tags', sorted(r for r, _ in w1) == ['dns-prefetch', 'preconnect'] and all(hh.rstrip('/') == ORIGIN for _, hh in w1), w1)
        await page.evaluate("()=>document.querySelectorAll('link[data-rapid-warm]').forEach(l=>l.dataset.gen='1')")
        await page.get_by_test_id('header-rapid-fire').hover(); await page.wait_for_timeout(300)
        g = await page.evaluate("()=>[...document.querySelectorAll('link[data-rapid-warm]')].map(l=>l.dataset.gen||'new')")
        say('desktop: hover within 8 s changes nothing', g == ['1', '1'], g)
        await page.mouse.move(5, 400); await page.wait_for_timeout(8500)
        await page.get_by_test_id('header-rapid-fire').hover(); await page.wait_for_timeout(300)
        g = await page.evaluate("()=>[...document.querySelectorAll('link[data-rapid-warm]')].map(l=>l.dataset.gen||'new')")
        say('desktop: hover after 8 s -> 2 fresh tags (no pile-up)', g == ['new', 'new'], g)
        say('desktop: no request to app server', reqs == [], reqs)
        # 6. Sign-out (last)
        await page.get_by_test_id('app-header-profile-menu').click(); await page.wait_for_timeout(400)
        lo = page.get_by_test_id('logout')
        if not await lo.count():
            lo = page.get_by_role('menuitem', name=re.compile('sign out|log ?out', re.I))
        await lo.first.click(); await page.wait_for_timeout(800)
        d = page.get_by_test_id('signout-draft-discard-button')
        if await d.count() and await d.is_visible():
            await d.click()
        await page.wait_for_function("()=>location.pathname==='/'", timeout=15000); await page.wait_for_timeout(1500)
        say('sign-out: warm tags gone', await page.evaluate(WARM) == [], await page.evaluate(WARM))
        c = page.get_by_test_id('landing-rapid-fire-card')
        if await c.count():
            await c.first.hover(); await page.wait_for_timeout(300)
        say('sign-out: hovering landing card adds none', await page.evaluate(WARM) == [], await c.count())
        say('sign-out flow: no request to app server', reqs == [], reqs)
        await ctx.close()

        print(f'\nRESULT {sum(o for _, o in R)}/{len(R)}')
        await ch.close(); await wk.close()


async def signed_out_and_iphone():
    async with async_playwright() as p:
        ch = await p.chromium.launch(); wk = await p.webkit.launch()
        # signed-out landing desktop + iPhone
        for tag, br, w, h, ua, t in [('signed-out desktop', ch, 1280, 800, None, False), ('signed-out iPhone', wk, 390, 844, IPHONE, True)]:
            ctx, page, reqs = await open_dev(br, w, h, ua, t, signed=False)
            await page.goto(BASE + '/'); await page.wait_for_load_state('load'); await page.wait_for_timeout(2500)
            say(f'{tag}: zero warm tags', await page.evaluate(WARM) == [])
            c = page.get_by_test_id('landing-rapid-fire-card')
            n = await c.count()
            if n:
                await c.first.scroll_into_view_if_needed()
                if t:
                    await c.first.dispatch_event('touchstart')
                else:
                    await c.first.hover()
                await page.wait_for_timeout(400)
            say(f'{tag}: card present, interaction adds no tags', n > 0 and await page.evaluate(WARM) == [], n)
            say(f'{tag}: no request to app server', reqs == [], reqs)
            await ctx.close()
        # iPhone signed-in warm + re-arm via touchstart
        ctx, page, reqs = await open_dev(wk, 390, 844, IPHONE, True)
        await go_home(page); await page.wait_for_timeout(1500)
        w1 = await page.evaluate(WARM)
        say('iPhone: exactly 2 warm tags', sorted(r for r, _ in w1) == ['dns-prefetch', 'preconnect'] and all(hh.rstrip('/') == ORIGIN for _, hh in w1), w1)
        await page.evaluate("()=>document.querySelectorAll('link[data-rapid-warm]').forEach(l=>l.dataset.gen='1')")
        q = page.get_by_test_id('bottom-tab-rapid-fire')
        await q.dispatch_event('touchstart'); await page.wait_for_timeout(300)
        g = await page.evaluate("()=>[...document.querySelectorAll('link[data-rapid-warm]')].map(l=>l.dataset.gen||'new')")
        say('iPhone: touch within 8 s changes nothing', g == ['1', '1'], g)
        await page.wait_for_timeout(8500)
        await q.dispatch_event('touchstart'); await page.wait_for_timeout(300)
        g = await page.evaluate("()=>[...document.querySelectorAll('link[data-rapid-warm]')].map(l=>l.dataset.gen||'new')")
        say('iPhone: touch after 8 s -> 2 fresh tags', g == ['new', 'new'], g)
        await page.evaluate("()=>document.querySelectorAll('link[data-rapid-warm]').forEach(l=>l.dataset.gen='2')")
        await q.dispatch_event('touchstart'); await page.wait_for_timeout(300)
        g = await page.evaluate("()=>[...document.querySelectorAll('link[data-rapid-warm]')].map(l=>l.dataset.gen||'new')")
        say('iPhone: second touch within 8 s changes nothing', g == ['2', '2'], g)
        at = {k: await q.get_attribute(k) for k in ('href', 'target')}
        await q.click(); await page.wait_for_url(ARENA + '**', timeout=15000)
        say('iPhone: QUIZ orb opens arena same tab', at == {'href': ARENA, 'target': None} and page.url.startswith(ARENA), (at, page.url))
        say('iPhone: no request to app server before click', all(u.startswith(ARENA) for u in reqs) and len(reqs) >= 1, reqs)
        await ctx.close()
        print(f'\nRESULT {sum(o for _, o in R)}/{len(R)}')
        await ch.close(); await wk.close()



async def signout_only():
    # Sign-out walk on its own (T1_KEY session); prints URL trail for diagnosis
    async with async_playwright() as p:
        ch = await p.chromium.launch()
        ctx, page, reqs = await open_dev(ch, 1280, 800)
        trail = []
        page.on('framenavigated', lambda f: trail.append(f.url) if f == page.main_frame else None)
        page.on('response', lambda r: trail.append(f'{r.status} {r.url[-50:]}') if '/auth/' in r.url else None)
        await go_home(page); await page.wait_for_timeout(1500)
        say('signout: warm tags before', len(await page.evaluate(WARM)) == 2, await page.evaluate(WARM))
        await page.get_by_test_id('app-header-profile-menu').click(); await page.wait_for_timeout(500)
        await page.get_by_test_id('logout').click(); await page.wait_for_timeout(1500)
        d = page.get_by_test_id('signout-draft-discard-button')
        if await d.count() and await d.is_visible():
            print('draft dialog shown'); await d.click()
        await page.wait_for_timeout(4000)
        print('URL', page.url, 'TRAIL', trail)
        await page.screenshot(path=f'{SHOT}/after_signout.jpeg', quality=40, full_page=False)
        say('signout: landed on public page', await page.evaluate("()=>location.pathname") == '/', page.url)
        say('signout: warm tags gone', await page.evaluate(WARM) == [], await page.evaluate(WARM))
        c = page.get_by_test_id('landing-rapid-fire-card')
        if await c.count():
            await c.first.scroll_into_view_if_needed(); await c.first.hover(); await page.wait_for_timeout(300)
        say('signout: landing card hover adds none', await c.count() > 0 and await page.evaluate(WARM) == [], await c.count())
        say('signout: no request to app server', reqs == [], reqs)
        await ch.close()
        print(f'\nRESULT {sum(o for _, o in R)}/{len(R)}')


if __name__ == '__main__':
    import sys
    asyncio.run(signout_only() if 'signout' in sys.argv else signed_out_and_iphone() if 'part2' in sys.argv else main())
