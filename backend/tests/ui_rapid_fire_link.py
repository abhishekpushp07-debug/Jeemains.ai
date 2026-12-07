"""TEST-ONLY browser walk (Dec 2026, testing agent): Rapid Fire no-sign-in-wall Phase 1, website side. Preview frontend with /api routed
to tests/signin_bridge.py (disposable DB). /api/rapid-fire/connect is intercepted: its Location is read from the bridge with redirects
OFF and the browser gets a stub page, so the real app arena is never loaded. Run: bash tests/runners/signin_ui.sh ui_rapid_fire_link
"""
import asyncio
import json
import os
import secrets
from urllib.parse import parse_qs, urlencode, urlsplit, quote

from playwright.async_api import async_playwright

from signin_walk_kit import API, B, BASE, open_dev, no_errors, path_of, say, total

RET = 'https://jeelive-mobile.emergent.host/api/arena/website-signin'
STATE = 'TESTstate_' + secrets.token_urlsafe(12)
CH = secrets.token_urlsafe(32)  # 43 chars base64url
QS = urlencode({'return_to': RET, 'state': STATE, 'challenge': CH})
SHOTS = '/app/.screenshots/rf'
TODAY = 'Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo.'
os.makedirs(SHOTS, exist_ok=True)


async def dev(pw, name='desktop'):
    br, ctx, page = await open_dev(pw, name)
    page.connects = []

    async def intercept(route):
        req = route.request
        hd = {'cookie': '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)), 'user-agent': req.headers.get('user-agent', '')}
        loc, status = None, None
        try:
            resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd, max_redirects=0)
            status, loc = resp.status, resp.headers.get('location')
        except Exception as e:  # noqa: BLE001
            print('connect fetch err', e)
        page.connects.append({'url': req.url, 'status': status, 'location': loc})
        await route.fulfill(status=200, content_type='text/html', body='<html><body data-testid="rf-stub">STUB</body></html>')
    await page.route('**/api/rapid-fire/connect**', intercept)
    return br, ctx, page


async def owner_login(page):
    await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
    await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
    await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
    await page.get_by_test_id('login-submit-button').click()
    await page.wait_for_function("() => location.pathname.startsWith('/super-admin')", timeout=30000)
    await page.get_by_test_id('rapid-fire-switch').wait_for(timeout=30000)


async def wait_connect(page, n=1):
    for _ in range(60):
        if len(page.connects) >= n:
            return page.connects[-1]
        await page.wait_for_timeout(250)
    return None


async def card_text(page, tid):
    el = page.get_by_test_id(tid)
    await el.wait_for(timeout=30000)
    await page.wait_for_timeout(2500)  # the /rapid-fire/state answer
    return (await el.inner_text()).strip()


async def public(pw):
    br, ctx, page = await dev(pw)
    try:
        await page.goto(BASE + '/rapid-fire/continue', wait_until='domcontentloaded')
        await page.get_by_test_id('rapid-fire-continue-invalid').wait_for(timeout=30000)
        say('continue with no params: invalid message', True)
        robots = await page.evaluate("() => [...document.querySelectorAll('meta[name=robots]')].map(m => m.content).join('|')")
        say('continue page is noindex', 'noindex' in robots, robots)
        await page.screenshot(path=SHOTS + '/invalid.jpg', quality=40)
        await page.get_by_test_id('rapid-fire-continue-home').click()
        await page.wait_for_timeout(3000)
        say('invalid Home link leaves the page (to /home or a sign-in for it)', not path_of(page).startswith('/rapid-fire'), page.url)
        for label, q in [('bad state', urlencode({'return_to': RET, 'state': 'short', 'challenge': CH})),
                         ('padded challenge', urlencode({'return_to': RET, 'state': STATE, 'challenge': CH[:42] + '='})),
                         ('http return_to', urlencode({'return_to': RET.replace('https', 'http'), 'state': STATE, 'challenge': CH}))]:
            await page.goto(BASE + '/rapid-fire/continue?' + q, wait_until='domcontentloaded')
            await page.get_by_test_id('rapid-fire-continue-invalid').wait_for(timeout=30000)
            say(f'continue with {label}: invalid, no connect', not page.connects, page.connects)
        await page.goto(BASE + '/rapid-fire/continue?' + QS, wait_until='domcontentloaded')
        c = await wait_connect(page)
        say('valid params: navigates to connect', c is not None)
        if c:
            u = urlsplit(c['url'])
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            say('connect URL = BACKEND_URL/api/rapid-fire/connect', f'{u.scheme}://{u.netloc}{u.path}' == BASE + '/api/rapid-fire/connect', c['url'])
            say('connect params: same three + prompt=none, nothing else', q == {'return_to': RET, 'state': STATE, 'challenge': CH, 'prompt': 'none'}, q)
            lq = parse_qs(urlsplit(c['location'] or '').query)
            say('visitor: bridge 302 -> return address with guest=1&state', c['status'] == 302 and (c['location'] or '').startswith(RET + '?')
                and lq == {'guest': ['1'], 'state': [STATE]}, c)
        say('arena never loaded for real (stub only)', 'STUB' in (await page.content()), page.url)
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        t = await card_text(page, 'landing-rapid-fire-card-sub')
        say('landing card words while Off = today', t == TODAY, t)
        no_errors(page, 'public')
    finally:
        await br.close()


async def owner_switch(pw, to_on):
    br, ctx, page = await dev(pw)
    try:
        await owner_login(page)
        st = page.get_by_test_id('rapid-fire-state')
        await page.wait_for_function("() => document.querySelector('[data-testid=rapid-fire-state]').textContent !== '…'", timeout=15000)
        before = (await st.inner_text()).strip()
        say(f'owner: switch state before = {"Off" if to_on else "On"}', before == ('Off' if to_on else 'On'), before)
        if to_on:
            await page.get_by_test_id('rapid-fire-switch').scroll_into_view_if_needed()
            await page.screenshot(path=SHOTS + '/switch_off.jpg', quality=40)
        await page.get_by_test_id('rapid-fire-toggle').click()
        toast = page.locator('[data-sonner-toast]').first
        try:
            await toast.wait_for(timeout=10000); tt = await toast.inner_text()
        except Exception:  # noqa: BLE001
            tt = ''
        say('owner: toggle shows a toast', 'Rapid Fire card' in tt, tt)
        await page.wait_for_timeout(800)
        after = (await st.inner_text()).strip()
        say(f'owner: state now {"On" if to_on else "Off"}', after == ('On' if to_on else 'Off'), after)
        if to_on:
            await page.screenshot(path=SHOTS + '/switch_on.jpg', quality=40)
            await page.reload(wait_until='domcontentloaded')
            await page.get_by_test_id('rapid-fire-switch').wait_for(timeout=30000)
            await page.wait_for_timeout(2500)
            say('owner: On persists after reload', (await st.inner_text()).strip() == 'On')
            # staff in the browser: continue -> connect -> guest
            await page.goto(BASE + '/rapid-fire/continue?' + QS, wait_until='domcontentloaded')
            c = await wait_connect(page)
            say('owner signed in: connect answers guest=1 (staff are guests)', c and 'guest=1' in (c['location'] or ''), c)
        no_errors(page, 'owner')
    finally:
        await br.close()


async def cards_on(pw):
    br, ctx, page = await dev(pw)
    try:
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        t = await card_text(page, 'landing-rapid-fire-card-sub')
        say("switch On, logged out: 'Rapid Fire khelo, no sign-up needed'", t == 'Rapid Fire khelo, no sign-up needed', t)
        await page.screenshot(path=SHOTS + '/landing_on.jpg', quality=40)
        await page.goto(BASE + '/login', wait_until='domcontentloaded')
        await page.get_by_test_id('student-login-phone-input').fill(B['phones'][1])
        await page.get_by_test_id('student-pin-input').fill(B['pin'])
        await page.get_by_test_id('student-login-continue-button').click()
        await page.get_by_test_id('home-greeting').wait_for(timeout=45000)
        t = await card_text(page, 'home-rapid-fire-card-sub')
        say("switch On, student signed in: 'Rapid Fire khelo'", t == 'Rapid Fire khelo', t)
        no_errors(page, 'cards on')
    finally:
        await br.close()


async def return_trip(pw):
    br, ctx, page = await dev(pw)
    try:
        nxt = '/rapid-fire/continue?' + QS
        await page.goto(BASE + '/login?next=' + quote(nxt, safe=''), wait_until='domcontentloaded')
        await page.get_by_test_id('student-login-phone-input').wait_for(timeout=30000)
        await page.screenshot(path=SHOTS + '/login_next.jpg', quality=40)
        await page.get_by_test_id('student-login-phone-input').fill(B['phones'][0])
        await page.get_by_test_id('student-pin-input').fill(B['pin'])
        await page.get_by_test_id('student-login-continue-button').click()
        c = await wait_connect(page)
        say('return trip: after sign-in lands on /rapid-fire/continue', any(n.startswith('/rapid-fire/continue') for n in page.navs), page.navs)
        say('return trip: connect requested with prompt=none', c and parse_qs(urlsplit(c['url']).query).get('prompt') == ['none'], c)
        if c:
            lq = parse_qs(urlsplit(c['location'] or '').query)
            say('return trip: 302 -> return address ?code=<43>&state', c['status'] == 302 and (c['location'] or '').startswith(RET + '?')
                and set(lq) == {'code', 'state'} and len(lq['code'][0]) == 43 and lq['state'] == [STATE], c)
            say('nothing personal in Location', B['phones'][0] not in (c['location'] or '') and 'TEST Walk' not in (c['location'] or ''), c['location'])
        no_errors(page, 'return trip')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for step in (public, lambda p: owner_switch(p, True), cards_on, return_trip, lambda p: owner_switch(p, False)):
            try:
                await step(pw)
            except Exception as e:  # noqa: BLE001
                say('step completed: ' + getattr(step, '__name__', 'switch'), False, repr(e)[:300])
        # final state must be Off
        import httpx
        r = httpx.get(API + '/api/rapid-fire/state')
        j = r.json(); j = j.get('data', j)
        say('final: switch Off in the bridge DB', j == {'one_sign_in': False}, j)
    total()

asyncio.run(main())
