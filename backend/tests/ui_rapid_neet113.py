"""TEST-ONLY Phase 113 browser walk (JRN-636 / 639 / 640, Q-126): the preview frontend with /api routed to tests/neet_bridge22.py (a disposable
NeetLive DB). The owner makes the Rapid Fire key in Super Admin › App connection; then Rapid Fire's connect visits end on a code or guest=1,
never an error page or a loop: signed out (none / login / signup), the owner signed in, and before any key. The app's neetlive-signin
address is a stand-in page here: nothing reaches the app's host.
Run: cd /app/backend && BRIDGE_OUT=/tmp/w113 BRIDGE_PORT=8796 python tests/ui_rapid_neet113.py"""
import asyncio, base64, hashlib, json, os, secrets, sys
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
sys.path.insert(0, str(Path(__file__).resolve().parent))
import signin_walk_kit as W  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

RET = 'https://jeelive-mobile.emergent.host/api/arena/neetlive-signin'
STATE = 'walk113-state-0123456789'
W.DEVICES['iphone_c'] = ('chromium', 390, 844, W.IPHONE, True)   # WebKit is not installed on this pod: Chromium with the iPhone's size and agent
SHOTS = Path('/root/p2/w113'); SHOTS.mkdir(parents=True, exist_ok=True)


async def stub(route, landed):
    """The app's host is never reached: the neetlive-signin landing (a top-level visit) is recorded and answered by a stand-in page;
    anything else the site asks of that host (the Rapid Fire warm-up) gets an empty answer."""
    req = route.request
    if req.is_navigation_request() and urlsplit(req.url).path == urlsplit(RET).path:
        landed.append(req.url)
        return await route.fulfill(status=200, body='<html><body>ARENA stand-in</body></html>', content_type='text/html')
    await route.fulfill(status=204, body='')


async def answer(route, resp, landed):
    """The door's own 302: a redirect to the app's neetlive-signin is recorded and answered here with the stand-in page (a redirected
    request never reaches the route handlers); a redirect inside this site is passed to the browser as is."""
    loc = resp.headers.get('location', '')
    if loc.startswith('https://jeelive-mobile.emergent.host/'):
        landed.append(loc)
        return await route.fulfill(status=200, body='<html><body>ARENA stand-in</body></html>', content_type='text/html')
    await route.fulfill(status=resp.status, headers={k: v for k, v in resp.headers.items() if k.lower() in ('location', 'cache-control', 'content-type')},
                        body=await resp.body())


def pkce():
    v = secrets.token_urlsafe(48)
    return base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode()


def connect_url(prompt):
    return W.BASE + '/api/rapid-fire/connect?' + urlencode({'return_to': RET, 'state': STATE, 'challenge': pkce(), 'prompt': prompt})


async def device(pw, name):
    br, ctx, page = await W.open_dev(pw, name)
    landed = []

    async def arena(route):
        await stub(route, landed)
    await ctx.unroute('https://jeelive-mobile.emergent.host/**')
    await ctx.route('https://jeelive-mobile.emergent.host/**', arena)

    async def connect_door(route):   # the door answers a 302; the browser follows it itself (relative = this site, else the stand-in)
        req = route.request
        hd = {'cookie': '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(W.BASE)), 'origin': W.BASE,
              'x-forwarded-for': f'49.36.113.{secrets.randbelow(200) + 1}, 104.16.0.1, 10.0.0.1'}
        resp = await route.fetch(url=req.url.replace(W.BASE, W.API), headers=hd, max_redirects=0)
        await answer(route, resp, landed)
    await page.route('**/api/rapid-fire/connect**', connect_door)
    return br, ctx, page, landed


def back(landed):
    if not landed:
        return None
    u = urlsplit(landed[-1])
    return f'{u.scheme}://{u.netloc}{u.path}', {k: v[0] for k, v in parse_qs(u.query).items()}


async def wait_land(page, landed, n):
    for _ in range(150):
        if len(landed) > n:
            return True
        await asyncio.sleep(.2)
    return False


async def owner_key(pw, name, fresh=True):
    br, ctx, page, _ = await device(pw, name)
    await page.goto(W.BASE + '/owner-login', wait_until='domcontentloaded')
    await page.locator('input[type="email"]').fill(W.B['owner']['email'])
    await page.locator('input[type="password"]').fill(W.B['owner']['password'])
    await page.get_by_test_id('login-submit-button').click()
    await page.wait_for_url('**/super-admin**', timeout=45000)
    await page.goto(W.BASE + '/super-admin/app-connection', wait_until='domcontentloaded')
    await page.get_by_test_id('rf-key-status').wait_for(timeout=45000)
    await page.wait_for_function("document.querySelector('[data-testid=rf-key-status]').textContent.trim() !== '…'", timeout=30000)
    before = (await page.get_by_test_id('rf-key-status').text_content()).strip()
    if fresh:
        W.say(f'{name} JRN-636 before any key: the card says no Rapid Fire key yet', 'koi Rapid Fire key nahi' in before, before)
    return br, ctx, page


async def main():
    async with async_playwright() as pw:
        # before any key: a signed-in student goes back as a guest (Q-126 no-key state)
        br, ctx, page, landed = await device(pw, 'desktop')
        await W.sign_in(page)
        await page.goto(connect_url('none'))
        ok = await wait_land(page, landed, 0)
        where = back(landed)
        W.say('Q-126 no key yet: a signed-in student ends on neetlive-signin?guest=1 (no error page)', ok and where == (RET, {'guest': '1', 'state': STATE}), where)
        await br.close()

        # JRN-636 the owner makes the key (1440 desktop), shown once with Copy; after reload only "key bana hua hai"
        br, ctx, page = await owner_key(pw, 'desktop')
        await page.get_by_test_id('rf-key-create').click()
        await page.get_by_test_id('rf-key-fresh').wait_for(timeout=30000)
        key = (await page.get_by_test_id('rf-key-fresh-value').text_content()).strip()
        W.say('JRN-636 the key is shown once (43+ characters) with Copy', len(key) >= 43 and await page.get_by_test_id('rf-key-copy').is_visible(), len(key))
        await page.screenshot(path=str(SHOTS / 'owner_card_fresh_1440.jpeg'), type='jpeg', quality=40, full_page=True)
        await page.reload(wait_until='domcontentloaded')
        await page.get_by_test_id('rf-key-status').wait_for(timeout=45000)
        await page.wait_for_function("document.querySelector('[data-testid=rf-key-status]').textContent.includes('bana hua')", timeout=30000)
        html = await page.content()
        W.say('JRN-636 after reload: "Key bana hua hai · <date>", the key nowhere on the page', key not in html and 'Key bana hua hai' in html)
        await page.screenshot(path=str(SHOTS / 'owner_card_after_1440.jpeg'), type='jpeg', quality=40, full_page=True)
        # the owner signed in: guest=1
        landed = []
        await ctx.unroute('https://jeelive-mobile.emergent.host/**')
        await ctx.route('https://jeelive-mobile.emergent.host/**', lambda r: stub(r, landed))

        async def connect_door(route):
            hd = {'cookie': '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(W.BASE)), 'origin': W.BASE}
            resp = await route.fetch(url=route.request.url.replace(W.BASE, W.API), headers=hd, max_redirects=0)
            await answer(route, resp, landed)
        await page.route('**/api/rapid-fire/connect**', connect_door)
        await page.goto(connect_url('none'))
        ok = await wait_land(page, landed, 0)
        W.say('JRN-640 the owner signed in: neetlive-signin?guest=1', ok and back(landed) == (RET, {'guest': '1', 'state': STATE}), back(landed))
        W.no_errors(page, 'owner desktop')
        await br.close()

        # the card at 390 on a phone
        br, ctx, page = await owner_key(pw, 'iphone_c', fresh=False)   # the card at 390
        await page.wait_for_function("document.querySelector('[data-testid=rf-key-status]').textContent.includes('bana hua')", timeout=30000)
        await page.get_by_test_id('rf-keys').scroll_into_view_if_needed()
        await page.screenshot(path=str(SHOTS / 'owner_card_390.jpeg'), type='jpeg', quality=40)
        W.say('JRN-636 the card at 390: key bana hua hai, the key not on the page', key not in await page.content())
        W.no_errors(page, 'owner iphone')
        await br.close()
        for name in ('desktop', 'iphone_c', 'android_phone'):
            # signed out, prompt=none: guest
            br, ctx, page, landed = await device(pw, name)
            await page.goto(connect_url('none'))
            ok = await wait_land(page, landed, 0)
            W.say(f'{name} JRN-639 signed out + none: guest=1', ok and back(landed) == (RET, {'guest': '1', 'state': STATE}), back(landed))
            # prompt=login: NeetLive's sign-in, then back with a code
            await page.goto(connect_url('login'), wait_until='domcontentloaded')
            await page.get_by_test_id('student-login-phone-input').wait_for(timeout=45000)
            W.say(f'{name} JRN-639 prompt=login: NeetLive sign-in page (with next = /rapid-fire/continue)', '/login' in page.url and 'rapid-fire%2Fcontinue' in page.url, page.url)
            if name == 'iphone_c':
                await page.screenshot(path=str(SHOTS / 'login_390.jpeg'), type='jpeg', quality=40)
            n = len(landed)
            await page.get_by_test_id('student-login-phone-input').fill(W.B['phones'][1])
            await page.get_by_test_id('student-pin-input').fill(W.B['pin'])
            await page.get_by_test_id('student-login-continue-button').click()
            ok = await wait_land(page, landed, n)
            where = back(landed)
            W.say(f'{name} JRN-639 after sign-in: back to neetlive-signin with a 43-char code and the same state', ok and where and where[0] == RET
                  and set(where[1]) == {'code', 'state'} and len(where[1]['code']) == 43 and where[1]['state'] == STATE, where)
            W.no_errors(page, f'{name} login')
            await br.close()
            # prompt=signup: NeetLive's sign-up, then back with a code
            br, ctx, page, landed = await device(pw, name)
            await page.goto(connect_url('signup'), wait_until='domcontentloaded')
            await page.get_by_test_id('student-login-phone-input').wait_for(timeout=45000)
            W.say(f'{name} JRN-639 prompt=signup: NeetLive sign-up page', '/signup' in page.url, page.url)
            await page.get_by_test_id('student-login-phone-input').fill('96' + str(secrets.randbelow(10 ** 8)).zfill(8))
            await page.get_by_test_id('student-pin-input').fill('5813')
            await page.get_by_test_id('student-confirm-pin-input').fill('5813')
            await page.get_by_test_id('student-login-continue-button').click()
            ok = await wait_land(page, landed, 0)
            where = back(landed)
            W.say(f'{name} JRN-639 after sign-up: back with a code', ok and where and where[0] == RET and len(where[1].get('code', '')) == 43, where)
            W.no_errors(page, f'{name} signup')
            await br.close()
    W.total()


if __name__ == '__main__':
    asyncio.run(main())
