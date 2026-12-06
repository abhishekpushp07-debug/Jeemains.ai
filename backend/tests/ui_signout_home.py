"""TEST-ONLY browser walk (6 Dec 2026), pocket 1: a student who signs out lands on the public home page ('/'), not on the login page.
Laptop, desktop, Mac, iPad (old + new) and iPhone: from pages that need sign-in and from public pages; the sign-out draft dialog's Cancel
keeps the student signed in on the same page; afterwards a page that needs sign-in still asks to sign in (?next=). Android phone /
tablet: switch Off -> '/'; switch On -> the Android glimpse Home, as before. Owner: Super Admin -> owner login, as before.
Preview frontend with /api routed to tests/signin_bridge.py (disposable DB). Run: bash tests/runners/signin_ui.sh ui_signout_home
"""
import asyncio
import json

from playwright.async_api import async_playwright

from signin_walk_kit import B, BASE, path_of, open_dev, no_errors, say, sign_in, sign_out, total

PROTECTED = ['/home', '/profile', '/mission', '/exams/jee-main/pyq']
PUBLIC = ['/rank', '/jee-main/2027']
PLAN = {'laptop': PROTECTED + PUBLIC, 'desktop': ['/home'], 'mac': ['/home', '/profile'], 'ipad_new': ['/home', '/mission'],
        'ipad_old': ['/home'], 'iphone': ['/home', '/profile', '/rank']}


async def landed_home(page, tag):
    try:
        await page.wait_for_function("() => location.pathname === '/'", timeout=15000)
        await page.get_by_test_id('free-landing-page').wait_for(timeout=15000)
        await page.wait_for_timeout(1200)  # a late redirect would show up here
    except Exception as e:  # noqa: BLE001
        print('landing wait', tag, e)
    say(tag + ': lands on the public home page', path_of(page) == '/', page.url)
    say(tag + ': never touched the login page', not [n for n in page.navs if n.startswith('/login') or n.startswith('/owner-login')], page.navs)
    say(tag + ': signed out (Log in shown)', await page.get_by_test_id('public-header-login-link').is_visible())


async def device(pw, name, pages):
    br, ctx, page = await open_dev(pw, name)
    try:
        for p in pages:
            await sign_in(page)
            await page.goto(BASE + p, wait_until='domcontentloaded')
            await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
            await page.wait_for_timeout(1500)
            page.navs.clear()
            await sign_out(page)
            await landed_home(page, f'{name} {p}')
        if name in ('laptop', 'iphone'):  # one-shot: later, a page that needs sign-in still asks for it
            await page.evaluate("() => { history.pushState({}, '', '/home'); dispatchEvent(new PopStateEvent('popstate')); }")
            await page.wait_for_timeout(2500)
            say(f'{name}: after that, opening /home asks to sign in (?next=)', path_of(page).startswith('/login?next=%2Fhome'), page.url)
        no_errors(page, name)
    finally:
        await br.close()


async def drafts(pw, name):
    br, ctx, page = await open_dev(pw, name)
    try:
        await sign_in(page)
        await page.goto(BASE + '/profile', wait_until='domcontentloaded')
        await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
        me = await page.evaluate("() => fetch('/api/auth/session').then(r => r.json())")
        uid = (me.get('data') or me).get('user', {}).get('id')
        say(f'{name} draft: student id read', bool(uid), json.dumps(me)[:200])
        await page.evaluate("(u) => localStorage.setItem('tejas-draft-' + u + '-walk-attempt', JSON.stringify({q1: 'A'}))", uid)
        page.navs.clear()
        await sign_out(page, 'cancel')
        await page.wait_for_timeout(2000)
        say(f'{name} draft Cancel: stays on the same page', path_of(page) == '/profile', page.url)
        say(f'{name} draft Cancel: still signed in', await page.get_by_test_id('app-header-profile-menu').is_visible())
        await sign_out(page, 'keep')
        await landed_home(page, f'{name} draft Keep')
        kept = await page.evaluate("(u) => localStorage.getItem('tejas-draft-' + u + '-walk-attempt')", uid)
        say(f'{name} draft Keep: the draft is kept on this device', kept is not None, kept)
        await sign_in(page)
        await page.goto(BASE + '/mission', wait_until='domcontentloaded')
        await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
        page.navs.clear()
        await sign_out(page, 'discard')
        await landed_home(page, f'{name} draft Discard')
        gone = await page.evaluate("(u) => localStorage.getItem('tejas-draft-' + u + '-walk-attempt')", uid)
        say(f'{name} draft Discard: the draft is removed', gone is None, gone)
        no_errors(page, name + ' draft')
    finally:
        await br.close()


async def android(pw, name, switch):
    br, ctx, page = await open_dev(pw, name, switch=switch)
    tag = f'{name} switch {"On" if switch else "Off"}'
    try:
        await sign_in(page)
        await page.wait_for_timeout(1500)
        page.navs.clear()
        await sign_out(page)
        await page.wait_for_timeout(4000)
        if switch:  # the Android glimpse: Home again, signed out, as before
            say(tag + ': back on the glimpse Home, as before', path_of(page) == '/home' and await page.get_by_test_id('exam-home-page').is_visible(), page.url)
            say(tag + ': glimpse sign-in mark top right', await page.get_by_test_id('glimpse-header-profile').is_visible())
        else:
            await landed_home(page, tag)
        say(tag + ': no sign-in pop-up on Android', await page.get_by_test_id('signin-pop').count() == 0)
        no_errors(page, tag)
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
        await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
        await page.wait_for_timeout(1500)
        before = path_of(page)
        await sign_out(page)
        await page.wait_for_timeout(3500)
        say(f'{name} owner: Super Admin sign-out goes to the owner login, as before', path_of(page).startswith('/owner-login?next='), (before, page.url))
        no_errors(page, name + ' owner')
    finally:
        await br.close()


async def lapsed(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await page.goto(BASE + '/home', wait_until='domcontentloaded')
        await page.wait_for_function("() => location.pathname === '/login'", timeout=30000)
        say('laptop not signed in: /home asks to sign in (?next=), as before', path_of(page).startswith('/login?next=%2Fhome'), page.url)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for name, pages in PLAN.items():
            await device(pw, name, pages)
        await drafts(pw, 'laptop')
        await drafts(pw, 'iphone')
        for name in ('android_phone', 'android_phone_side', 'android_tab'):
            await android(pw, name, False)
        await android(pw, 'android_phone', True)
        await android(pw, 'android_tab', True)
        await owner(pw, 'laptop')
        await owner(pw, 'mac')
        await lapsed(pw)
    total()

asyncio.run(main())
