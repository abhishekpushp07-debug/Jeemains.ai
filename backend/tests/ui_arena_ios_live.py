"""TEST-ONLY, READ-ONLY (6 Dec 2026): the app's own browser Rapid Fire (LIVE, app side) opened in Safari's engine (WebKit) on iPhone 15,
a new iPad and Mac Safari. One page view per device; nothing is typed, tapped or sent. Checks that it opens, shows its sign-in
(mobile number + PIN + Create account) without page errors or sideways scroll, and which keypads its fields ask for.
Game play needs an app account and would write to the app's live data, so it is NOT checked here.
Run: cd /app/backend && PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python tests/ui_arena_ios_live.py
"""
import asyncio
import os

from playwright.async_api import async_playwright

ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15'
SS = '/app/.screenshots/arena_ios_live'; os.makedirs(SS, exist_ok=True)
FIELDS = """() => [...document.querySelectorAll('input')].filter(i => i.type !== 'hidden').map(i => [i.type, i.inputMode || '', i.autocomplete || '',
  (i.getAttribute('placeholder') || i.getAttribute('aria-label') || '').slice(0, 30)])"""
RESULT = []


def say(name, ok, detail=''):
    RESULT.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:400]), flush=True)


async def look(br, dev, opts, touch5):
    ctx = await br.new_context(**opts)
    if touch5:
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype, 'maxTouchPoints', {get: () => 5})")
    page = await ctx.new_page(); errs, failed = [], []
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    page.on('response', lambda r: failed.append((r.status, r.url[-70:])) if r.status >= 400 else None)
    try:
        r = await page.goto(ARENA, wait_until='domcontentloaded', timeout=60000)
        await page.wait_for_timeout(9000)
        say(f'{dev}: the browser Rapid Fire answers', r is not None and r.status < 400, r and r.status)
        print(f'   {dev}: landed on {page.url}', flush=True)
        body = await page.evaluate('document.body.innerText')
        fields = await page.evaluate(FIELDS)
        print(f'   {dev}: fields [type, inputmode, autocomplete, hint]: {fields}', flush=True)
        say(f'{dev}: its sign-in shows (a phone field, a PIN field, Create account)',
            any(f[0] == 'tel' or f[1] in ('tel', 'numeric') for f in fields) and any(f[0] == 'password' for f in fields) and 'create account' in body.lower(),
            (fields, body[:200]))
        vw = await page.evaluate('document.documentElement.clientWidth'); sw = await page.evaluate('document.documentElement.scrollWidth')
        say(f'{dev}: no sideways scroll', sw <= vw + 1, (vw, sw))
        say(f'{dev}: no page errors', not errs, errs)
        if failed:
            print(f'   {dev}: calls that failed (not judged, app side): {failed[:6]}', flush=True)
        back = await page.evaluate("[...document.querySelectorAll('a[href]')].map(a => a.href).filter(h => /jeelive\\.ai/.test(h)).slice(0, 3)")
        print(f'   {dev}: links back to jeelive.ai on this page: {back or "none on the sign-in page"}', flush=True)
        await page.screenshot(path=f'{SS}/{dev}.jpeg', quality=45, type='jpeg', timeout=60000)
    finally:
        await ctx.close()


async def main():
    async with async_playwright() as pw:
        d = {k: {x: y for x, y in v.items() if x != 'default_browser_type'} for k, v in pw.devices.items()}
        br = await pw.webkit.launch()
        print('engine: WebKit', br.version, flush=True)
        try:
            await look(br, 'iphone15', d['iPhone 15'], False)
            await look(br, 'ipad_new', {'viewport': {'width': 834, 'height': 1194}, 'device_scale_factor': 2, 'has_touch': True, 'user_agent': MAC}, True)
            await look(br, 'mac_safari', {'viewport': {'width': 1440, 'height': 900}, 'user_agent': MAC}, False)
        finally:
            await br.close()
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


asyncio.run(main())
