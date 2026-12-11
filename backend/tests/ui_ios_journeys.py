"""TEST-ONLY Safari-engine walk (6 Dec 2026): the website's main journeys on iPhone 15, iPhone SE, a new iPad and Mac Safari, in
Playwright's WebKit (closest thing to a real iPhone here; not the same: no notch, real keyboard, iOS fonts or Safari's toolbar).
Signed out: landing, login, sign-up (iPhone keypads), free mock tests, AITS. Signed in: a 3-question High Chance paper (no AI) from
Start -> Get Ready -> answer -> reload (answer kept by the server) -> submit -> result -> solutions.
Preview frontend with /api routed to tests/sol_bridge328.py (isolated test DB). Run via tests/runners/ios_journeys_ui.sh
"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

B = json.load(open(os.environ.get('BRIDGE_OUT', '/root/p2/uibridge328') + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ.get('BRIDGE_PORT', '8806')
SS = '/app/.screenshots/ios_journeys'; os.makedirs(SS, exist_ok=True)
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
# Phase 54 C3: on a NEET site the JeeLive-only checks (AITS, Rapid Fire, High Chance) are stripped; the iPad tap checks stay
NEET = 'NEET' in json.load(open('/app/frontend/src/exam-site.json')).get('profile', {}).get('key', '')
IOS17 = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15'
NOISE = ('/dream', '/mission/me', '/collect/', '/question-tags/')
TOUCH = ('iphone15', 'iphone_se', 'ipad_new')
PHONES = ('iphone15', 'iphone_se')
JS_SET = """async () => { const k = 'TESTios' + Math.random().toString(16).slice(2, 10);
  const p = await (await fetch('/api/high-chance/papers', {method: 'POST', headers: {'Content-Type': 'application/json'}, credentials: 'include',
    body: JSON.stringify({exam: 'jee-main', request_key: k, mode: 'random', counts: {Physics: 3, Chemistry: 0, Mathematics: 0}})})).json();
  return p.data.set_id; }"""
RESULT = []


def devices(pw):
    d = {k: {x: y for x, y in v.items() if x != 'default_browser_type'} for k, v in pw.devices.items()}
    return {'iphone15': d['iPhone 15'],
            'iphone_se': {**d['iPhone SE'], 'user_agent': IOS17},
            'ipad_new': {'viewport': {'width': 834, 'height': 1194}, 'device_scale_factor': 2, 'has_touch': True, 'user_agent': MAC},
            'mac_safari': {'viewport': {'width': 1440, 'height': 900}, 'user_agent': MAC}}


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


async def open_dev(br, dev, who):
    ctx = await br.new_context(**DEV[dev])
    if dev == 'ipad_new':  # iPadOS Safari calls itself a Mac; its five touch points give it away (this engine reports 0)
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype, 'maxTouchPoints', {get: () => 5})")
    if who:
        await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in B[who].items()])
    page = await ctx.new_page(); bad, errs = [], []

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.abort()  # an outside /api/ address (analytics) never leaves the test
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            await route.fulfill(response=await route.fetch(url=req.url.replace(BASE, API), headers=hd))
        except Exception as e:  # noqa: BLE001
            print('route err', req.url[-80:], e); await route.abort()
    await page.route('**/api/**', to_bridge)
    await page.route(ARENA + '**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
    await ctx.route('https://play.google.com/**', lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    page.on('response', lambda r: bad.append((r.status, r.url.split('/api')[-1][:90])) if r.url.startswith(BASE + '/api/') and r.status >= 400 else None)
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    return ctx, page, bad, errs


# This CPU-only Safari engine paints heavy pages at a few frames/s, so taps get more time and pictures skip the "stable" wait.
async def press(dev, loc, force=False):
    await loc.evaluate("e => e.scrollIntoView({block: 'center'})"); await loc.page.wait_for_timeout(300)
    await (loc.tap(timeout=60000, force=force) if dev in TOUCH else loc.click(timeout=60000, force=force))


async def tap_answer(page, dev, letter):
    """A real touch (or mouse click) in the middle of the visible answer tile, as a student does (the radio inside is 1 px)."""
    tile = page.get_by_test_id(f'player-option-{letter}').locator('xpath=..')
    await tile.evaluate("e => e.scrollIntoView({block: 'center'})")
    # Phase 46 T4 (C4): on this slow engine the tile is still moving 400 ms after the scroll (iPad layout); tap only once its box holds still
    b, last = None, None
    for _ in range(40):
        await page.wait_for_timeout(150)
        b = await tile.bounding_box()
        if b and last and all(abs(b[k] - last[k]) < 0.5 for k in ('x', 'y', 'width', 'height')):
            break
        last = b
    x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
    await (page.touchscreen.tap(x, y) if dev in TOUCH else page.mouse.click(x, y))
    try:   # the answer is checked when the app says so, not after a fixed sleep
        await page.wait_for_function(f"() => document.querySelector('[data-testid=player-option-{letter}]')?.checked === true", timeout=20000)
    except Exception:  # noqa: BLE001  the check that follows reports it
        pass


async def snap(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpeg', quality=45, type='jpeg', timeout=60000)


async def no_overflow(page, tag):
    vw = await page.evaluate('document.documentElement.clientWidth'); sw = await page.evaluate('document.documentElement.scrollWidth')
    say(f'{tag}: no sideways scroll', sw <= vw + 1, (vw, sw))


def clean(dev, tag, bad, errs):
    real = [b for b in bad if not any(n in b[1] for n in NOISE) and not (NEET and b[0] == 404 and '/series/all-india-neet' in b[1])]   # this JEE-era bridge seeds no NEET series
    say(f'{dev} {tag}: no page errors, no failing website calls', not errs and not real, (errs, real))


async def visit(page, dev, path, wait, label):
    await page.goto(BASE + path); loc = page.locator(wait).first
    await loc.wait_for(timeout=45000)
    say(f'{dev} {label} opens', await loc.is_visible(), path)
    if dev in PHONES:
        await no_overflow(page, f'{dev} {label}')


async def signed_out(br, dev):
    ctx, page, bad, errs = await open_dev(br, dev, None)
    T = page.get_by_test_id
    try:
        await visit(page, dev, '/', '[data-testid=public-header-logo]' if NEET else '[data-testid=landing-play]', 'landing')
        await visit(page, dev, '/login', '[data-testid=student-login-phone-input]', 'login')
        ph, pin = T('student-login-phone-input'), T('student-pin-input')
        kp = (await ph.get_attribute('type'), await ph.get_attribute('inputmode'), await pin.get_attribute('type'), await pin.get_attribute('inputmode'))
        say(f'{dev} login: phone opens the phone keypad, PIN the number keypad and stays hidden', kp == ('tel', 'tel', 'password', 'numeric'), kp)
        await press(dev, ph); await ph.type('98765'); await press(dev, pin); await pin.type('12')
        say(f'{dev} login: typing works in both fields (nothing sent)', await ph.input_value() != '' and await pin.input_value() == '12')
        await snap(page, f'{dev}_login')
        await visit(page, dev, '/signup', '[data-testid=student-confirm-pin-input]', 'sign-up')
        await visit(page, dev, '/neet-ug/free-mock-tests' if NEET else '/jee-main/free-mock-tests', 'h1', 'free mock tests')
        if not NEET:
            await visit(page, dev, '/series/all-india-jee', 'h1', 'AITS')
            await snap(page, f'{dev}_aits')
        clean(dev, 'signed out', bad, errs)
    finally:
        await ctx.close()


async def paper(br, dev):
    ctx, page, bad, errs = await open_dev(br, dev, 'student')
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000)
        if not NEET:
            await page.goto(BASE + '/high-chance'); await page.wait_for_timeout(1500)
        sid = await page.evaluate(JS_SET)
        await page.goto(BASE + '/sets/' + sid); await T('set-preflight-start-button').wait_for(timeout=45000)
        await press(dev, T('set-preflight-start-button'))
        await T('get-ready-screen').wait_for(timeout=45000)
        await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
        await press(dev, T('get-ready-begin'))
        a = T('player-option-A'); await a.wait_for(state='attached', timeout=45000)
        aid = page.url.split('/attempts/')[-1].split('?')[0].split('/')[0]
        say(f'{dev} paper: Start -> Get Ready -> Begin opens the player', '/attempts/' in page.url and await T('player-submit-button').count() > 0, page.url)
        await tap_answer(page, dev, 'A'); await page.wait_for_timeout(1500)
        say(f'{dev} paper: tapping option A selects it', await a.is_checked())
        if dev in PHONES:
            await no_overflow(page, f'{dev} player')
        await snap(page, f'{dev}_player')
        await page.reload(); await page.wait_for_timeout(1500)
        if await T('get-ready-begin').count():
            await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=90000)
            await press(dev, T('get-ready-begin'))
        await T('player-option-A').wait_for(state='attached', timeout=45000)
        try:   # Phase 46 T4: the saved answer arrives with the attempt; wait for it instead of 800 ms
            await page.wait_for_function("() => document.querySelector('[data-testid=player-option-A]')?.checked === true", timeout=20000)
        except Exception:  # noqa: BLE001
            pass
        say(f'{dev} paper: after a reload the answer is still A (saved by the server)', await T('player-option-A').is_checked())
        if dev in PHONES:  # on a phone the navigator (with its submit) is folded: Next to the last question, then its Review & submit
            for _ in range(5):
                if await T('player-finish').count():
                    break
                await press(dev, T('player-next'))
            await press(dev, T('player-finish'))
        else:
            await press(dev, T('player-submit-button').first)
        await T('confirm-accept').wait_for(timeout=20000)
        await press(dev, T('confirm-accept')); await page.wait_for_url('**/results/**', timeout=90000)
        await T('results-score-total').wait_for(timeout=90000)
        score = (await T('results-score-total').inner_text()).strip()
        say(f'{dev} paper: submit -> result with a score', aid in page.url and score != '', (page.url, score))
        rf = T('results-rapid-fire')
        if not NEET:
            say(f'{dev} result: "Revise in Rapid Fire" is there', await rf.count() == 1 and await rf.get_attribute('href') == ARENA)
        if dev in PHONES:
            await no_overflow(page, f'{dev} result')
        await snap(page, f'{dev}_result')
        await page.goto(f'{BASE}/results/{aid}?view=solutions'); await T('solution-question-navigation').wait_for(timeout=90000)
        say(f'{dev} result: solutions open', await T('solution-question-navigation').is_visible())
        if dev in PHONES:
            await no_overflow(page, f'{dev} solutions')
        await snap(page, f'{dev}_solutions')
        clean(dev, 'paper journey', bad, errs)
    finally:
        await ctx.close()


async def main():
    global DEV
    async with async_playwright() as pw:
        DEV = devices(pw)
        br = await pw.webkit.launch()
        print('engine: WebKit', br.version, flush=True)
        try:
            for dev in DEV:
                for step in (signed_out, paper):
                    try:
                        await step(br, dev)
                    except Exception as e:  # noqa: BLE001  one broken step is a FAIL, the walk goes on
                        say(f'{dev} {step.__name__} ran to the end', False, e)
        finally:
            await br.close()
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


DEV = {}
asyncio.run(main())
