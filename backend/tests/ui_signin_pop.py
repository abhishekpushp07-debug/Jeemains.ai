"""TEST-ONLY browser walk (6 Dec 2026), pocket 2: the homepage sign-in pop-up. Laptop, desktop, Mac, iPad (old + new), iPhone: signed
out, 5 s after the homepage opens a card (right side; a sheet from the bottom on phones) with mobile number + 4-digit PIN and Sign up below;
✕ / Esc closes it; it comes back every time the homepage opens; signing in there opens Home. Never on Android (phone, sideways, tablet;
switch Off or On), never for Googlebot, never signed in. Preview frontend with /api routed to tests/signin_bridge.py (disposable DB).
Run: bash tests/runners/signin_ui.sh ui_signin_pop
"""
import asyncio
import os
import time

from playwright.async_api import async_playwright

from signin_walk_kit import B, BASE, DEVICES, path_of, open_dev, no_errors, say, sign_in, sign_out, total

SHOTS = '/app/.screenshots/signin_pop/'
POP = 'signin-pop'


async def open_home(page):
    await page.goto(BASE + '/', wait_until='domcontentloaded')
    await page.get_by_test_id('free-landing-page').wait_for(timeout=45000)
    return time.time()


async def appears(page, t0, tag):
    """Not before ~5 s, then there by ~8 s."""
    await page.wait_for_timeout(max(0, int((t0 + 3.5 - time.time()) * 1000)))
    say(tag + ': not there before 5 s', await page.get_by_test_id(POP).count() == 0)
    try:
        await page.get_by_test_id(POP).wait_for(timeout=6000)
    except Exception:  # noqa: BLE001
        pass
    took = time.time() - t0
    say(tag + ': appears about 5 s after the homepage opens', await page.get_by_test_id(POP).is_visible() and 4.5 <= took <= 8.5, round(took, 1))


async def basics(pw, name):
    br, ctx, page = await open_dev(pw, name)
    _, vw, vh, _, _ = DEVICES[name]
    try:
        t0 = await open_home(page)
        await appears(page, t0, name)
        pop = page.get_by_test_id(POP)
        for t in ('signin-pop-title', 'signin-pop-phone', 'signin-pop-pin', 'signin-pop-submit', 'signin-pop-forgot', 'signin-pop-signup', 'signin-pop-privacy', 'signin-pop-close'):
            say(f'{name}: {t} visible inside the card', await pop.get_by_test_id(t).is_visible())
        say(f'{name}: Sign up opens /signup, Forgot PIN /forgot-pin',
            await page.get_by_test_id('signin-pop-signup').get_attribute('href') == '/signup' and await page.get_by_test_id('signin-pop-forgot').get_attribute('href') == '/forgot-pin')
        await page.wait_for_timeout(600)  # the entrance animation
        b = await pop.bounding_box()
        if vw >= 768:
            ok = abs(vw - (b['x'] + b['width']) - 24) <= 3 and abs(vh - (b['y'] + b['height']) - 24) <= 3 and b['width'] <= 386 and b['y'] >= 0
            say(f'{name}: a card on the right, 24 px from the edges, fits the screen', ok, b)
        else:
            ok = abs(b['x']) <= 1 and abs(b['width'] - vw) <= 1 and abs(vh - (b['y'] + b['height'])) <= 2 and b['y'] >= 0
            say(f'{name}: a sheet from the bottom, full width, fits the screen', ok, b)
        say(f'{name}: no sideways scroll', await page.evaluate('() => document.documentElement.scrollWidth') <= vw)
        sizes = await page.evaluate("() => ['signin-pop-phone', 'signin-pop-pin'].map(t => parseFloat(getComputedStyle(document.querySelector('[data-testid=' + t + ']')).fontSize))")
        say(f'{name}: inputs 16 px or more (iPhone does not zoom)', min(sizes) >= 16, sizes)
        small = await page.evaluate("() => [...document.querySelectorAll('[data-testid=signin-pop] .sp-note, [data-testid=signin-pop] .field small')].map(e => parseFloat(getComputedStyle(e).fontSize))")
        say(f'{name}: the note and the helper line 11 px or more', len(small) == 2 and min(small) >= 11, small)
        say(f'{name}: the pop-up does not take the keyboard focus', await page.evaluate("() => !document.activeElement || !document.activeElement.closest('[data-testid=signin-pop]')"))
        say(f'{name}: opaque card', await page.evaluate("() => getComputedStyle(document.querySelector('[data-testid=signin-pop]')).backgroundColor") not in ('rgba(0, 0, 0, 0)', 'transparent'))
        await page.screenshot(path=SHOTS + name + '.jpeg', quality=45)
        if vw >= 768:
            await page.mouse.wheel(0, 700)
        else:
            await page.evaluate('() => window.scrollBy(0, 700)')
        await page.wait_for_timeout(500)
        say(f'{name}: the page behind still scrolls, the card stays', await page.evaluate('() => window.scrollY') > 0 and await pop.is_visible())
        await page.get_by_test_id('signin-pop-close').click()
        await page.wait_for_timeout(400)
        say(f'{name}: ✕ closes it', await page.get_by_test_id(POP).count() == 0)
        await page.wait_for_timeout(6000)
        say(f'{name}: stays closed on the same visit', await page.get_by_test_id(POP).count() == 0)
        await page.get_by_test_id('public-header-logo').click()
        await appears(page, time.time(), name + ' logo clicked on the homepage')
        await page.get_by_test_id('signin-pop-close').click()
        await page.wait_for_timeout(400)
        await page.get_by_test_id('footer-privacy').click()
        await page.wait_for_function("() => location.pathname === '/privacy'", timeout=15000)
        await page.wait_for_timeout(6000)
        say(f'{name}: not on other pages', await page.get_by_test_id(POP).count() == 0)
        await page.get_by_test_id('public-header-logo').click()
        await page.get_by_test_id('free-landing-page').wait_for(timeout=15000)
        await appears(page, time.time(), name + ' homepage opened again')
        if vw >= 768:
            await page.get_by_test_id('signin-pop-phone').focus()
            await page.keyboard.press('Escape')
            await page.wait_for_timeout(400)
            say(f'{name}: Esc closes it', await page.get_by_test_id(POP).count() == 0)
        await page.reload(wait_until='domcontentloaded')
        await page.get_by_test_id('free-landing-page').wait_for(timeout=45000)
        await appears(page, time.time(), name + ' after a reload')
        dark = await page.evaluate("() => document.documentElement.classList.contains('dark')")
        toggle = page.get_by_test_id('theme-toggle')
        await (toggle.tap() if DEVICES[name][4] else toggle.click())
        await page.wait_for_timeout(500)
        say(f'{name}: a tap elsewhere (theme button) closes it', await page.get_by_test_id(POP).count() == 0)
        say(f'{name}: ...and that tap still does its job (theme changed)', await page.evaluate("() => document.documentElement.classList.contains('dark')") != dark)
        await (toggle.tap() if DEVICES[name][4] else toggle.click())
        await page.wait_for_timeout(5800)
        say(f'{name}: stays closed after being ignored on this visit', await page.get_by_test_id(POP).count() == 0)
        no_errors(page, name)
    finally:
        await br.close()


async def sign_in_here(pw, name, phone, wrong_first=False):
    br, ctx, page = await open_dev(pw, name)
    try:
        t0 = await open_home(page)
        await appears(page, t0, name + ' sign-in')
        if wrong_first:
            await page.get_by_test_id('signin-pop-phone').fill(phone)
            await page.get_by_test_id('signin-pop-pin').fill('0000' if B['pin'] != '0000' else '1111')
            await page.get_by_test_id('signin-pop-submit').click()
            await page.get_by_test_id('signin-pop-error').get_by_test_id('request-error').wait_for(timeout=15000)
            msg = await page.get_by_test_id('request-error').inner_text()
            say(f'{name}: a wrong PIN shows the sign-in message inside the card', 'incorrect' in msg.lower(), msg)
            say(f'{name}: the card stays open after a wrong PIN', await page.get_by_test_id(POP).is_visible() and path_of(page) == '/')
        await page.get_by_test_id('signin-pop-phone').fill(phone)
        await page.get_by_test_id('signin-pop-pin').fill(B['pin'])
        await page.get_by_test_id('signin-pop-submit').click()
        await page.get_by_test_id('home-greeting').wait_for(timeout=30000)
        say(f'{name}: signing in in the card opens Home, signed in', path_of(page) == '/home' and await page.get_by_test_id('app-header-profile-menu').is_visible(), page.url)
        say(f'{name}: the card is gone once signed in', await page.get_by_test_id(POP).count() == 0)
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        await page.get_by_test_id('free-landing-page').wait_for(timeout=45000)
        await page.wait_for_timeout(7000)
        say(f'{name}: signed in, no pop-up on the homepage', await page.get_by_test_id(POP).count() == 0)
        await sign_out(page)
        await page.wait_for_function("() => location.pathname === '/'", timeout=15000)
        await page.get_by_test_id('free-landing-page').wait_for(timeout=15000)
        await appears(page, time.time(), name + ' after signing out on the homepage itself')
        await page.get_by_test_id('signin-pop-signup').click()
        await page.wait_for_function("() => location.pathname === '/signup'", timeout=15000)
        say(f'{name}: Sign up opens the sign-up page', 'Create your student account' in await page.get_by_test_id('auth-title').inner_text())
        await page.wait_for_timeout(6000)
        say(f'{name}: no pop-up on the sign-up page', await page.get_by_test_id(POP).count() == 0)
        no_errors(page, name + ' sign-in')
    finally:
        await br.close()


async def out_from_home(pw, name):
    br, ctx, page = await open_dev(pw, name)
    try:
        await sign_in(page)
        await page.wait_for_timeout(1500)
        await sign_out(page)
        await page.wait_for_function("() => location.pathname === '/'", timeout=15000)
        await page.get_by_test_id('free-landing-page').wait_for(timeout=15000)
        await appears(page, time.time(), name + ' signed out on /home')
        no_errors(page, name + ' signed out on /home')
    finally:
        await br.close()


async def other_ways(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await open_home(page)
        await page.get_by_test_id('public-header-login-link').click()
        await page.wait_for_function("() => location.pathname === '/login'", timeout=15000)
        await page.wait_for_timeout(7000)
        say('laptop: Log in before 5 s -> login page, no pop-up there', await page.get_by_test_id(POP).count() == 0)
        t0 = await open_home(page)
        await appears(page, t0, 'laptop forgot')
        await page.get_by_test_id('signin-pop-forgot').click()
        await page.wait_for_function("() => location.pathname === '/forgot-pin'", timeout=15000)
        say('laptop: Forgot PIN opens the new-PIN page', 'Set a new PIN' in await page.get_by_test_id('auth-title').inner_text())
        await page.evaluate("() => localStorage.setItem('jeelive-theme', 'dark')")
        t0 = await open_home(page)
        await appears(page, t0, 'laptop dark')
        await page.wait_for_timeout(600)
        say('laptop dark: opaque card', await page.evaluate("() => getComputedStyle(document.querySelector('[data-testid=signin-pop]')).backgroundColor") not in ('rgba(0, 0, 0, 0)', 'transparent'))
        await page.screenshot(path=SHOTS + 'laptop_dark.jpeg', quality=45)
        no_errors(page, 'laptop other ways')
    finally:
        await br.close()


async def apple_on(pw):
    br, ctx, page = await open_dev(pw, 'iphone', switch=True)
    try:
        t0 = await open_home(page)
        await appears(page, t0, 'iphone switch On')
        await page.evaluate("() => { const b = document.querySelector('[data-testid=landing-play-badge]'); window.scrollTo(0, b.getBoundingClientRect().top + window.scrollY - 140); }")
        await page.wait_for_timeout(500)
        await page.get_by_test_id('landing-play-badge').tap()
        await page.get_by_test_id('apple-rapid-card').wait_for(timeout=15000)
        say('iphone switch On: tapping the Play badge closes the sign-in card...', await page.get_by_test_id(POP).count() == 0)
        say('iphone switch On: ...and still opens the Apple card', await page.get_by_test_id('apple-rapid-card').is_visible())
        await page.get_by_test_id('apple-rapid-close').tap()
        await page.wait_for_timeout(5800)
        say('iphone switch On: the sign-in card stays closed after it', await page.get_by_test_id(POP).count() == 0)
        no_errors(page, 'iphone switch On')
    finally:
        await br.close()


async def never(pw, name, switch=False, signed=False):
    br, ctx, page = await open_dev(pw, name, switch=switch)
    tag = f'{name}{" switch On" if switch else ""}{" signed in" if signed else ""}'
    try:
        if signed:
            await sign_in(page)
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        await page.wait_for_timeout(8500)
        where = path_of(page)
        say(tag + ': no sign-in pop-up', await page.get_by_test_id(POP).count() == 0, where)
        if name.startswith('android') and switch:
            say(tag + ': the Android glimpse Home, as before', where == '/home', where)
        no_errors(page, tag)
    finally:
        await br.close()


async def main():
    os.makedirs(SHOTS, exist_ok=True)
    async with async_playwright() as pw:
        for name in ('laptop', 'desktop', 'mac', 'ipad_new', 'ipad_old', 'iphone', 'iphone_se'):
            await basics(pw, name)
        await sign_in_here(pw, 'laptop', B['phones'][1], wrong_first=True)
        await sign_in_here(pw, 'iphone', B['phones'][0])
        await sign_in_here(pw, 'ipad_new', B['phones'][0])
        await out_from_home(pw, 'laptop')
        await out_from_home(pw, 'iphone')
        await out_from_home(pw, 'mac')
        await other_ways(pw)
        await apple_on(pw)
        for name in ('android_phone', 'android_phone_side', 'android_tab'):
            await never(pw, name)
        await never(pw, 'android_phone', switch=True)
        await never(pw, 'android_tab', switch=True)
        await never(pw, 'bot')
        await never(pw, 'laptop', signed=True)
        await never(pw, 'iphone', signed=True)
    total()

asyncio.run(main())
