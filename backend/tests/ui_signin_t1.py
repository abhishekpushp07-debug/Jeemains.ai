"""TEST-ONLY independent T1 walk (6 Dec 2026): sign-out lands on '/', homepage sign-in pop-up (5 s), closing, sign-in inside it,
never-shown devices, owner path. Uses signin_walk_kit (browser /api -> disposable bridge). Run:
cd /app/backend && BRIDGE_OUT=/tmp/uibridge_ta_so BRIDGE_PORT=8790 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python tests/ui_signin_t1.py [group]"""
import asyncio
import sys
from playwright.async_api import async_playwright
from signin_walk_kit import B, BASE, open_dev, sign_in, sign_out, say, total, path_of, no_errors

POP = 'signin-pop'
SS = '/app/.screenshots/'


async def pop_count(page):
    return await page.get_by_test_id(POP).count()


# Pocket 1: sign-out from protected + public pages lands on '/', never via /login
async def signout_walk(pw, name, phone, paths):
    br, ctx, page = await open_dev(pw, name)
    try:
        for p in paths:
            await sign_in(page, phone)
            await page.goto(BASE + p, wait_until='domcontentloaded')
            await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
            await page.wait_for_timeout(1200)
            page.navs.clear()
            await sign_out(page)
            try:
                await page.get_by_test_id('free-landing-page').wait_for(timeout=15000)
            except Exception:
                pass
            await page.wait_for_timeout(800)
            say(f'{name} {p}: sign-out lands on /', path_of(page) == '/' and await page.get_by_test_id('public-header-login-link').is_visible(), (page.url, page.navs))
            say(f'{name} {p}: never via /login', not [n for n in page.navs if n.startswith('/login') or n.startswith('/owner-login')], page.navs)
        # one-shot: /home again -> login (SPA + reload)
        await page.evaluate("() => { history.pushState({}, '', '/home'); dispatchEvent(new PopStateEvent('popstate')); }")
        await page.wait_for_timeout(2500)
        say(f'{name}: SPA /home after sign-out -> /login?next=%2Fhome', path_of(page) == '/login?next=%2Fhome', page.url)
        await page.goto(BASE + '/home', wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
        say(f'{name}: reload /home after sign-out -> /login?next=%2Fhome', path_of(page) == '/login?next=%2Fhome', page.url)
        # browser Back after sign-out from /profile
        no_errors(page, name + ' signout')
    finally:
        await br.close()


# Pocket 1: draft dialog cancel / keep / discard
async def draft_walk(pw, name, phone):
    br, ctx, page = await open_dev(pw, name)
    try:
        for choice in ('cancel', 'keep', 'discard'):
            if choice != 'discard' or path_of(page) == '/':
                await sign_in(page, phone)
            await page.goto(BASE + '/profile', wait_until='domcontentloaded')
            await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
            me = await page.evaluate("() => fetch('/api/auth/session').then(r => r.json())")
            uid = (me.get('data') or {}).get('user', me.get('data') or {}).get('id') if isinstance(me.get('data'), dict) else None
            uid = uid or (me.get('data') or {}).get('id')
            await page.evaluate("(u) => localStorage.setItem('tejas-draft-' + u + '-t1-attempt', JSON.stringify({q1: 'A'}))", uid)
            await sign_out(page, choice)
            await page.wait_for_timeout(3000)
            if choice == 'cancel':
                say(f'{name} draft cancel: stays signed in on /profile', path_of(page) == '/profile' and await page.get_by_test_id('app-header-profile-menu').is_visible(), page.url)
            else:
                say(f'{name} draft {choice}: lands on /', path_of(page) == '/', page.url)
                left = await page.evaluate("(u) => localStorage.getItem('tejas-draft-' + u + '-t1-attempt')", uid)
                say(f'{name} draft {choice}: key {"kept" if choice == "keep" else "removed"}', (left is not None) == (choice == 'keep'), left)
        no_errors(page, name + ' draft')
    finally:
        await br.close()


# Pocket 2: pop-up timing, contents, layout, closing
async def pop_walk(pw, name, dark=False):
    br, ctx, page = await open_dev(pw, name)
    try:
        if dark:
            await page.goto(BASE + '/privacy', wait_until='load')
            await page.wait_for_timeout(1500)
            await page.evaluate("() => localStorage.setItem('jeelive-theme', 'dark')")
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        await page.get_by_test_id('free-landing-page').wait_for(timeout=30000)
        await page.wait_for_timeout(3000)
        say(f'{name}: no pop at ~3 s', await pop_count(page) == 0)
        await page.get_by_test_id(POP).wait_for(timeout=6000)
        say(f'{name}: pop appears ~5 s', True)
        await page.wait_for_timeout(700)
        for t in ['signin-pop-title', 'signin-pop-phone', 'signin-pop-pin', 'signin-pop-submit', 'signin-pop-forgot', 'signin-pop-signup', 'signin-pop-privacy', 'signin-pop-close']:
            say(f'{name}: {t} visible', await page.get_by_test_id(t).is_visible())
        g = await page.evaluate("""() => { const b = document.querySelector('[data-testid=signin-pop]').getBoundingClientRect(); const cs = getComputedStyle(document.querySelector('[data-testid=signin-pop]'));
          return {l: b.left, r: innerWidth - b.right, b: innerHeight - b.bottom, t: b.top, w: b.width, vw: innerWidth, sx: document.documentElement.scrollWidth > innerWidth,
           bg: cs.backgroundImage + '|' + cs.backgroundColor, fp: parseFloat(getComputedStyle(document.querySelector('[data-testid=signin-pop-phone]')).fontSize),
           fn: parseFloat(getComputedStyle(document.querySelector('[data-testid=signin-pop-pin]')).fontSize), focus: document.activeElement && document.activeElement.closest('[data-testid=signin-pop]') ? 'inside' : 'outside',
           dark: document.documentElement.classList.contains('dark'), prefix: document.querySelector('.sp .country-prefix') ? document.querySelector('.sp .country-prefix').textContent : null}; }""")
        print('GEOM', name, g)
        if g['vw'] >= 768:
            say(f'{name}: right card 24px, <=384 wide', abs(g['r'] - 24) < 2 and abs(g['b'] - 24) < 2 and g['w'] <= 384.5, g)
        else:
            say(f'{name}: full-width bottom sheet', g['l'] < 1 and g['r'] < 1 and g['b'] < 1, g)
        say(f'{name}: fits (top>=0), no sideways scroll', g['t'] >= 0 and not g['sx'], g)
        say(f'{name}: inputs >=16px', g['fp'] >= 16 and g['fn'] >= 16, g)
        say(f'{name}: focus not stolen', g['focus'] == 'outside', g)
        say(f'{name}: +91 prefix', g['prefix'] == '+91', g)
        if dark:
            say(f'{name}: dark theme on', g['dark'], g)
        await page.screenshot(path=f'{SS}t1_pop_{name}{"_dark" if dark else ""}.jpg', quality=40, full_page=False)
        # scroll behind
        y0 = await page.evaluate('scrollY')
        await page.evaluate('scrollBy(0, 600)'); await page.wait_for_timeout(400)
        say(f'{name}: page scrolls, card stays', await page.evaluate('scrollY') > y0 and await pop_count(page) == 1)
        if dark:
            return
        # close via X
        await page.get_by_test_id('signin-pop-close').click()
        await page.wait_for_timeout(300)
        say(f'{name}: X closes', await pop_count(page) == 0)
        await page.wait_for_timeout(6000)
        say(f'{name}: stays closed for this visit', await pop_count(page) == 0)
        # logo re-opens homepage -> back in 5 s
        await page.evaluate('scrollTo(0,0)')
        await page.get_by_test_id('public-header-logo').click()
        await page.wait_for_timeout(6500)
        print('INFO same-page logo click on / after close -> pop count', await pop_count(page))
        await page.evaluate("() => { history.pushState({}, '', '/privacy'); dispatchEvent(new PopStateEvent('popstate')); }")
        await page.wait_for_timeout(1500)
        await page.evaluate('scrollTo(0,0)')
        await page.get_by_test_id('public-header-logo').click()
        await page.wait_for_timeout(3000)
        logo_stayed = await pop_count(page) == 0
        await page.wait_for_timeout(3000)
        say(f'{name}: logo click -> pop again after 5 s (not earlier)', logo_stayed and await pop_count(page) == 1, (logo_stayed, path_of(page)))
        # Esc with focus inside
        await page.get_by_test_id('signin-pop-phone').focus()
        await page.keyboard.press('Escape'); await page.wait_for_timeout(300)
        say(f'{name}: Esc closes', await pop_count(page) == 0)
        # reload -> back; outside tap on theme toggle closes + toggles
        await page.reload(wait_until='domcontentloaded')
        await page.get_by_test_id(POP).wait_for(timeout=12000)
        dark0 = await page.evaluate("() => document.documentElement.classList.contains('dark')")
        await page.get_by_test_id('theme-toggle').click(); await page.wait_for_timeout(500)
        say(f'{name}: outside click closes', await pop_count(page) == 0)
        say(f'{name}: outside click still toggles theme', await page.evaluate("() => document.documentElement.classList.contains('dark')") != dark0)
        await page.get_by_test_id('theme-toggle').click()
        # leave '/' at 3s, pop not on /privacy, back to '/' restarts timer
        await page.reload(wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
        await page.evaluate("() => { history.pushState({}, '', '/privacy'); dispatchEvent(new PopStateEvent('popstate')); }")
        await page.wait_for_timeout(4000)
        say(f'{name}: not on /privacy after leaving / mid-count', await pop_count(page) == 0, path_of(page))
        for p in ['/login', '/signup', '/forgot-pin']:
            await page.goto(BASE + p, wait_until='domcontentloaded'); await page.wait_for_timeout(6000)
            say(f'{name}: no pop on {p}', await pop_count(page) == 0)
        # links in card
        for tid, title in [('signin-pop-signup', 'Create your student account.'), ('signin-pop-forgot', 'Set a new PIN.')]:
            await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.get_by_test_id(POP).wait_for(timeout=12000)
            await page.get_by_test_id(tid).click()
            await page.get_by_test_id('auth-title').wait_for(timeout=15000)
            say(f'{name}: {tid} -> {title}', (await page.get_by_test_id('auth-title').inner_text()).strip() == title and await pop_count(page) == 0, path_of(page))
        no_errors(page, name + ' pop')
    finally:
        await br.close()


# Pocket 2: sign-in inside the card (wrong once, then right), then sign-out from /home -> '/', pop again in 5 s
async def pop_signin_walk(pw, name, phone, wrong=True):
    br, ctx, page = await open_dev(pw, name)
    try:
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        await page.get_by_test_id(POP).wait_for(timeout=15000)
        await page.get_by_test_id('signin-pop-phone').fill(phone)
        if wrong:
            await page.get_by_test_id('signin-pop-pin').fill('0000' if B['pin'] != '0000' else '1111')
            await page.get_by_test_id('signin-pop-submit').click()
            await page.locator('[data-testid=signin-pop-error] [data-testid=request-error]').wait_for(timeout=20000)
            txt = await page.locator('[data-testid=signin-pop-error]').inner_text()
            say(f'{name}: wrong PIN -> error incorrect, card stays', 'incorrect' in txt.lower() and await pop_count(page) == 1, txt)
        await page.get_by_test_id('signin-pop-pin').fill(B['pin'])
        await page.get_by_test_id('signin-pop-submit').click()
        await page.get_by_test_id('home-greeting').wait_for(timeout=45000)
        say(f'{name}: right PIN -> /home signed in, card gone', path_of(page) == '/home' and await pop_count(page) == 0 and await page.get_by_test_id('app-header-profile-menu').is_visible(), page.url)
        # signed-in visitor on '/': no pop
        await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.wait_for_timeout(7000)
        say(f'{name}: signed-in on / -> no pop', await pop_count(page) == 0, path_of(page))
        await page.goto(BASE + '/home', wait_until='domcontentloaded'); await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
        await page.wait_for_timeout(1000); page.navs.clear()
        await sign_out(page)
        await page.get_by_test_id('free-landing-page').wait_for(timeout=15000)
        await page.wait_for_timeout(3200)
        early = await pop_count(page)
        await page.get_by_test_id(POP).wait_for(timeout=6000)
        say(f'{name}: after sign-out on /, pop again ~5 s later', early == 0 and path_of(page) == '/', (early, page.navs))
        no_errors(page, name + ' pop sign-in')
    finally:
        await br.close()


# Pocket 2: never shown (Android, bot)
async def never_walk(pw, name, switch=False):
    br, ctx, page = await open_dev(pw, name, switch)
    try:
        await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.wait_for_timeout(8000)
        say(f'{name} switch={switch}: no pop', await pop_count(page) == 0, path_of(page))
        print('PATH', name, switch, path_of(page))
    finally:
        await br.close()


# Pocket 1 unchanged: Android sign-out (Off -> '/', no pop; On -> glimpse /home), owner -> owner-login
async def android_signout(pw, name, phone, switch):
    br, ctx, page = await open_dev(pw, name, switch)
    try:
        await sign_in(page, phone); await page.wait_for_timeout(1200)
        await sign_out(page); await page.wait_for_timeout(8000)
        if switch:
            say(f'{name} On: sign-out -> glimpse /home', path_of(page) == '/home' and await page.get_by_test_id('exam-home-page').count() == 1 and await page.get_by_test_id('glimpse-header-profile').count() == 1, page.url)
        else:
            say(f'{name} Off: sign-out -> / no pop', path_of(page) == '/' and await page.get_by_test_id('free-landing-page').count() == 1 and await pop_count(page) == 0, page.url)
    finally:
        await br.close()


async def owner(pw, name):
    br, ctx, page = await open_dev(pw, name)
    try:
        await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
        await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
        await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
        await page.get_by_test_id('login-submit-button').click()
        await page.wait_for_function("() => location.pathname.startsWith('/super-admin')", timeout=30000)
        await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000); await page.wait_for_timeout(1500)
        await sign_out(page); await page.wait_for_timeout(4000)
        say(f'{name} owner: -> /owner-login?next=', path_of(page).startswith('/owner-login?next='), page.url)
        await page.wait_for_timeout(3000)
        say(f'{name} owner: no pop on owner-login', await pop_count(page) == 0)
    finally:
        await br.close()


# iPhone switch On: pop open, tap Play badge -> pop closes + Apple card
async def iphone_apple(pw):
    br, ctx, page = await open_dev(pw, 'iphone', True)
    try:
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        await page.get_by_test_id(POP).wait_for(timeout=15000)
        await page.evaluate("() => { const b = document.querySelector('[data-testid=landing-play-badge]'); window.scrollTo(0, b.getBoundingClientRect().top + window.scrollY - 140); }")
        await page.wait_for_timeout(500)
        await page.get_by_test_id('landing-play-badge').tap()
        await page.get_by_test_id('apple-rapid-card').wait_for(timeout=15000)
        say('iphone On: play badge tap closes pop + opens Apple card', await pop_count(page) == 0)
        await page.get_by_test_id('apple-rapid-close').tap(); await page.wait_for_timeout(500)
        say('iphone On: apple card closes', await page.get_by_test_id('apple-rapid-card').count() == 0)
    finally:
        await br.close()


# Regression: Rapid Fire header (768-1023) + landing card still open arena
async def rapid(pw, name):
    br, ctx, page = await open_dev(pw, name)
    try:
        await page.route('https://jeelive-mobile.emergent.host/**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
        await page.set_viewport_size({'width': 900, 'height': 1000})
        await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.get_by_test_id('free-landing-page').wait_for(timeout=30000)
        for tid in ['landing-rapid-fire-card', 'SIGNIN', 'header-rapid-fire']:
            if tid == 'SIGNIN':
                await sign_in(page, B['phones'][1]); await page.wait_for_timeout(1500); continue
            el = page.get_by_test_id(tid).first
            if await el.count() == 0:
                say(f'{name}: {tid} present', False); continue
            await el.scroll_into_view_if_needed()
            try:
                async with ctx.expect_page(timeout=8000) as np:
                    await el.click()
                newp = await np.value; await newp.wait_for_load_state()
                say(f'{name}: {tid} opens arena', 'jeelive-mobile' in newp.url, newp.url); await newp.close()
            except Exception:
                await page.wait_for_timeout(2000)
                say(f'{name}: {tid} opens arena (same tab)', 'jeelive-mobile' in page.url, page.url)
                await page.goto(BASE + '/', wait_until='domcontentloaded'); await page.get_by_test_id('free-landing-page').wait_for(timeout=30000)
    finally:
        await br.close()


async def main(group):
    P = B['phones']
    async with async_playwright() as pw:
        if group in ('a', 'all'):
            await signout_walk(pw, 'laptop', P[0], ['/home', '/mission', '/exams/jee-main/pyq', '/rank'])
            await signout_walk(pw, 'iphone', P[0], ['/profile', '/jee-main/2027'])
            await signout_walk(pw, 'ipad_new', P[0], ['/home'])
            await draft_walk(pw, 'mac', P[0])
        if group in ('b', 'all'):
            await pop_walk(pw, 'desktop')
            await pop_walk(pw, 'iphone')
            await pop_walk(pw, 'ipad_old', dark=True)
            await pop_walk(pw, 'iphone_se', dark=True)
            await pop_walk(pw, 'laptop', dark=True)
        if group in ('c', 'all'):
            await pop_signin_walk(pw, 'laptop', P[1], wrong=True)
            await pop_signin_walk(pw, 'iphone', P[0], wrong=False)
            for n, s in [('android_phone', False), ('android_phone', True), ('android_phone_side', False), ('android_tab', False), ('android_tab', True), ('bot', False)]:
                await never_walk(pw, n, s)
            await android_signout(pw, 'android_phone', P[0], False)
            await android_signout(pw, 'android_phone', P[0], True)
            await owner(pw, 'laptop')
            await owner(pw, 'mac')
            await iphone_apple(pw)
            pass
        if group in ('r', 'all'):
            await rapid(pw, 'laptop')
    total()


asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'all'))
