"""TEST-ONLY parts shared by ui_signout_home.py and ui_signin_pop.py (6 Dec 2026): the devices, a browser whose /api goes to the disposable
tests/signin_bridge.py (the cookies it sets are kept in the browser), the app's own sign-in and sign-out, and PASS / FAIL lines."""
import json
import os
import re

B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ['BRIDGE_PORT']
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
IPAD = 'Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
TAB = 'Mozilla/5.0 (Linux; Android 13; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
PHONE = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
BOT = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
# name: (engine, width, height, user agent, touch)
DEVICES = {
    'laptop': ('chromium', 1280, 800, None, False),
    'desktop': ('chromium', 1920, 1080, None, False),
    'mac': ('webkit', 1440, 900, MAC, False),
    'ipad_new': ('webkit', 834, 1194, MAC, True),
    'ipad_old': ('webkit', 768, 1024, IPAD, True),
    'iphone': ('webkit', 390, 844, IPHONE, True),
    'iphone_se': ('webkit', 375, 667, IPHONE, True),
    'phone_340': ('webkit', 340, 740, IPHONE, True),
    'android_phone': ('chromium', 390, 844, PHONE, True),
    'android_phone_side': ('chromium', 851, 393, PHONE, True),
    'android_tab': ('chromium', 800, 1280, TAB, True),
    'bot': ('chromium', 1280, 800, BOT, False),
    'laptop_1024': ('chromium', 1024, 700, None, False),
    'laptop_900': ('chromium', 900, 700, None, False),
    'laptop_800': ('chromium', 800, 700, None, False),
    'laptop_768': ('chromium', 768, 700, None, False),
    'ipad_new_side': ('webkit', 1194, 834, MAC, True),
    'ipad_old_side': ('webkit', 1024, 768, IPAD, True),
    'android_tab_side': ('chromium', 1280, 800, TAB, True),
    'iphone_side': ('webkit', 852, 393, IPHONE, True),
}
RESULT = []
# The preview's CDN (Cloudflare) adds /cdn-cgi/challenge-platform/.../main.js to every full page load; it starts a blob: worker, and WebKit
# reports that blob as a page error when the walk loads the next page mid-way (probe /root/p2/probe_blob.py, 6 Dec). Not the app's code:
# counted apart and printed, never hidden; any other page error still fails.
CDN_BLOB = re.compile(r'(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|tribeapp\.pro/api/collect/\S*) due to access control checks\.?$')


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


def total():
    bad = [n for n, ok in RESULT if not ok]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(bad)} FAIL {len(bad)}', flush=True)


def path_of(page):
    return page.url.replace(BASE, '') or '/'


def no_errors(page, tag):
    if page.cdn:
        print(f'NOTE {tag}: {len(page.cdn)} third-party notice(s) (Cloudflare challenge / tribeapp.pro analytics, not the app):', page.cdn[0][-90:], flush=True)
    say(tag + ': no page errors', not page.errs, page.errs)


async def open_dev(pw, name, switch=False):
    """switch: what /api/app-first answers on Android / Apple (the preview's real answer is Off)."""
    engine, w, h, ua, touch = DEVICES[name]
    br = await getattr(pw, engine).launch()
    ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=touch, **({'user_agent': ua} if ua else {}))
    if ua == MAC and touch:  # iPadOS Safari calls itself a Mac; its five touch points give it away
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype, 'maxTouchPoints', {get: () => 5})")
    page = await ctx.new_page(); page.errs, page.navs, page.cdn = [], [], []

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):  # e.g. the app's /api/arena: left to the stubs below
            return await route.fallback()
        if req.url.split('?')[0].endswith('/api/app-first'):
            return await route.fulfill(status=200, content_type='application/json',
                                       body=json.dumps({'data': {'on': switch}, 'error': None, 'meta': {'api_version': '1', 'request_id': 'walk'}}))
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd)
            for hdr in resp.headers_array:
                if hdr['name'].lower() != 'set-cookie':
                    continue
                cname, _, rest = hdr['value'].partition('='); value = rest.split(';', 1)[0]; low = hdr['value'].lower()
                if not value or 'max-age=0' in low or '1970' in low:
                    await ctx.clear_cookies(name=cname.strip())
                else:
                    await ctx.add_cookies([{'name': cname.strip(), 'value': value, 'url': BASE}])
            await route.fulfill(response=resp)
        except Exception as e:  # noqa: BLE001
            print('route err', req.url[-80:], e); await route.abort()
    await page.route('**/api/**', to_bridge)
    await ctx.route('https://jeelive-mobile.emergent.host/**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
    await ctx.route('https://play.google.com/**', lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    await ctx.route('https://us.i.posthog.com/**', lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))
    page.on('pageerror', lambda e: (page.cdn if CDN_BLOB.search(str(e)) else page.errs).append(str(e)[:200]))
    page.on('framenavigated', lambda f: page.navs.append(f.url.replace(BASE, '') or '/') if f == page.main_frame else None)
    return br, ctx, page


async def sign_in(page, phone=None):
    await page.goto(BASE + '/login', wait_until='domcontentloaded')
    await page.get_by_test_id('student-login-phone-input').fill(phone or B['phones'][0])
    await page.get_by_test_id('student-pin-input').fill(B['pin'])
    await page.get_by_test_id('student-login-continue-button').click()
    await page.get_by_test_id('home-greeting').wait_for(timeout=45000)


async def sign_out(page, draft_choice=None):
    await page.get_by_test_id('app-header-profile-menu').click()
    await page.get_by_test_id('logout').click()
    if draft_choice:
        await page.get_by_test_id('signout-draft-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('signout-draft-' + draft_choice + '-button').click()
