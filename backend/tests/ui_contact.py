"""TEST-ONLY browser walk (6 Dec 2026): the Contact page (/contact) and the footer's "Contact us" link. Laptop, desktop, Mac, iPad, iPhone
(small too), Android phone + tablet (App-first switch Off and On): the footer link on public and signed-in pages opens /contact; the card
shows the owner, the company and Email (mailto:) with Copy, and no mobile number (owner, 6 Dec); the page's head is indexable; no sideways scroll; Android with
the switch On keeps /contact (not sent to Home). Preview frontend with /api routed to tests/signin_bridge.py (disposable DB).
Run: bash tests/runners/signin_ui.sh ui_contact
"""
import asyncio
import os

from playwright.async_api import async_playwright

from signin_walk_kit import BASE, DEVICES, path_of, open_dev, no_errors, say, sign_in, total

SHOTS = '/app/.screenshots/contact/'
WANT = {'contact-owner-name': 'Abhishek Pushp', 'contact-owner-role': 'Owner, JEELIVE.AI', 'contact-company': 'KKT 07 Tech Private Limited',
        'contact-email-link': 'witcircle07@gmail.com', 'contact-h1': 'Contact JEELIVE.AI'}


async def card(page, tag, vw):
    await page.get_by_test_id('contact-card').wait_for(timeout=30000)
    await page.wait_for_timeout(700)
    for t, text in WANT.items():
        got = (await page.get_by_test_id(t).inner_text()).strip()
        say(f'{tag}: {t} = {text}', text in got, got)
    say(f'{tag}: Email is mailto:witcircle07@gmail.com', await page.get_by_test_id('contact-email-link').get_attribute('href') == 'mailto:witcircle07@gmail.com')
    say(f'{tag}: Copy button there', await page.get_by_test_id('contact-email-copy').is_visible())
    no_phone = await page.evaluate("() => !/70041|7004186276/.test(document.body.innerText + document.title + (document.querySelector('meta[name=description]') || {}).content) && !document.querySelector('a[href^=\"tel:\"]') && !document.querySelector('[data-testid^=contact-phone]')")
    say(f'{tag}: no mobile number anywhere on the page (owner, 6 Dec)', no_phone)
    say(f'{tag}: no sideways scroll', await page.evaluate('() => document.documentElement.scrollWidth') <= vw)
    pieces = await page.evaluate("""() => { const b = document.querySelector('[data-testid=contact-email-link] b'), w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT), out = [];
      for (let n = w.nextNode(); n; n = w.nextNode()) { if (!n.textContent.trim()) continue; const r = document.createRange(); r.selectNodeContents(n); out.push([n.textContent, r.getClientRects().length]); }
      return out; }""")  # every text piece in one piece on screen (the preview's dev build wraps text in its own spans)
    say(f'{tag}: the email never breaks inside a word (only before @)', ''.join(t for t, _ in pieces) == 'witcircle07@gmail.com' and all(n == 1 for _, n in pieces), pieces)
    bg = await page.evaluate("() => getComputedStyle(document.querySelector('.ct-way-icon')).backgroundColor")
    say(f'{tag}: the icon has the brand colour', bg not in ('rgba(0, 0, 0, 0)', 'transparent'), bg)
    head = await page.evaluate("() => ({t: document.title, c: (document.querySelector('link[rel=canonical]') || {}).href, r: (document.querySelector('meta[name=robots]') || {}).content || ''})")
    say(f'{tag}: title, canonical, indexable', head['t'] == 'Contact JEELIVE.AI | Email Us' and head['c'] == 'https://jeelive.ai/contact' and 'noindex' not in head['r'], head)


async def device(pw, name, switch=False, signed=False):
    br, ctx, page = await open_dev(pw, name, switch=switch)
    _, vw, vh, _, touch = DEVICES[name]
    tag = f'{name}{" switch On" if switch else ""}{" signed in" if signed else ""}'
    tabs = vw < 768 and (signed or (name.startswith('android') and switch))  # phone with the bottom tabs: the footer is hidden (as before)
    try:
        if signed:
            await sign_in(page)
            await page.goto(BASE + '/profile', wait_until='domcontentloaded')
            await page.get_by_test_id('app-header-profile-menu').wait_for(timeout=30000)
        else:
            await page.goto(BASE + '/rank' if switch else BASE + '/', wait_until='domcontentloaded')
        link = page.get_by_test_id('footer-contact')
        await link.wait_for(state='attached', timeout=30000)
        say(f'{tag}: footer "Contact us" link', await link.get_attribute('href') == '/contact' and (tabs or (await link.inner_text()).strip() == 'Contact us'))
        pop = page.get_by_test_id('signin-pop')
        if await pop.count():
            await pop.get_by_test_id('signin-pop-close').click()
        if tabs:
            say(f'{tag}: footer hidden behind the bottom tabs, as before', not await link.is_visible())
        if signed:  # the account menu has it on every device
            await page.get_by_test_id('app-header-profile-menu').click()
            item = page.get_by_test_id('nav-contact')
            await item.wait_for(timeout=10000)
            say(f'{tag}: account menu has "Contact us"', (await item.inner_text()).strip() == 'Contact us')
            await item.click()
        elif tabs:
            await page.goto(BASE + '/contact', wait_until='domcontentloaded')
        else:
            await link.scroll_into_view_if_needed()
            await (link.tap() if touch else link.click())
        await page.wait_for_function("() => location.pathname === '/contact'", timeout=15000)
        await card(page, tag, vw)
        await page.wait_for_timeout(1500)
        say(f'{tag}: stays on /contact (not sent elsewhere)', path_of(page) == '/contact', page.url)
        await page.screenshot(path=SHOTS + tag.replace(' ', '_') + '.jpeg', quality=45)
        await page.goto(BASE + '/contact', wait_until='domcontentloaded')
        await card(page, tag + ' opened directly', vw)
        no_errors(page, tag)
    finally:
        await br.close()


async def copy(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=BASE)
        await page.goto(BASE + '/contact', wait_until='domcontentloaded')
        await page.get_by_test_id('contact-card').wait_for(timeout=30000)
        for t, want in (('contact-email-copy', 'witcircle07@gmail.com'),):
            await page.get_by_test_id(t).click()
            await page.wait_for_timeout(500)
            got = await page.evaluate('() => navigator.clipboard.readText()')
            say(f'laptop: {t} copies {want}', got == want, got)
        say('laptop: a "copied" note shows', 'copied' in (await page.locator('[data-sonner-toaster]').inner_text()).lower())
        await page.evaluate("() => localStorage.setItem('jeelive-theme', 'dark')")
        await page.reload(wait_until='domcontentloaded')
        await page.get_by_test_id('contact-card').wait_for(timeout=30000)
        await page.wait_for_timeout(700)
        await page.screenshot(path=SHOTS + 'laptop_dark.jpeg', quality=45)
        no_errors(page, 'laptop copy')
    finally:
        await br.close()


async def main():
    os.makedirs(SHOTS, exist_ok=True)
    async with async_playwright() as pw:
        for name in ('laptop', 'desktop', 'mac', 'ipad_new', 'iphone', 'iphone_se', 'phone_340', 'android_phone', 'android_tab'):
            await device(pw, name)
        await device(pw, 'android_phone', switch=True)
        await device(pw, 'android_tab', switch=True)
        await device(pw, 'iphone', switch=True)
        await device(pw, 'laptop', signed=True)
        await device(pw, 'iphone', signed=True)
        await copy(pw)
    total()

asyncio.run(main())
