"""TEST-ONLY (NeetLive Phase 84, JRN-400 / 401 / 402 / 406 / 407): the Witcircle screens on the PREVIEW, with no env key or address set.
- real preview: Off. No Rank / Rapid Fire entry in the nav or on Home; /rank shows the calm shell; the TEST student stays signed in.
- stand-in states (Playwright answers /api/witcircle/* inside this browser only, from the stand-in's TEST replies; the preview server is
  never changed): not connected (503 try again), connected (Rank, Dream 0–720, Mission, Rapid Fire On) and Rapid Fire's play entry.
340 / 390 / 1440 × light + dark: no JEE / IIT / JoSAA / BITSAT / Maths / shift word, no sideways scroll, calm copy, no page error.
Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/p84_witcircle_walk.py"""
import asyncio, json, os, re, sys, time
sys.path.insert(0, '/app/backend/tests'); sys.path.insert(0, '/app/scripts/neetlive')
from witcircle_inbound_standin import REPLIES  # noqa: E402
import httpx  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')


def jar():
    """The TEST student 9000054055 (test_credentials.md), as cookies."""
    c = httpx.Client(base_url=BASE, timeout=60)
    for wait in (0, 5, 15, 30):
        time.sleep(wait)
        r = c.post('/api/auth/phone', json={'phone': '9000054055', 'pin': '5455'})
        if r.status_code == 200:
            break
    assert r.status_code == 200, r.text[:120]
    return [{'name': k, 'value': v, 'url': BASE} for k, v in c.cookies.items()]
WORDS = re.compile(r'\b(JEE|IIT|IITs|JoSAA|BITSAT|COMEDK|Maths|Mathematics|shift)\b', re.I)
CALM = 'Abhi jud nahi paaya. Thodi der baad try karein.'
SIZES = [(340, 760, 'p340'), (390, 844, 'p390'), (1440, 900, 'laptop')]
EYE = '/app/memory/neetlive/p84_eye/'; os.makedirs(EYE, exist_ok=True)
BAD, N = [], [0]


def flag(where, what, info=None):
    BAD.append((where, what)); print('BAD', where, what, str(info)[:200], flush=True)


def standin(state):
    async def handle(route):
        u = route.request.url.split('/api/witcircle/', 1)[-1].split('?')[0]
        if u == 'status':
            return await route.fulfill(json={'rank': state != 'off', 'rapid_fire': state == 'connected'})
        if state == 'retry':
            return await route.fulfill(status=503, json={'off': False, 'retry': True, 'message': CALM})
        return await route.fulfill(json={**REPLIES[u], 'off': False})   # plain JSON, exactly as the relay answers
    return handle


async def look(pg, where, shot):
    N[0] += 1
    body = await pg.inner_text('body')
    if WORDS.search(body):
        flag(where, 'forbidden word', WORDS.findall(body)[:5])
    sw = await pg.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    if sw > 1:
        flag(where, 'sideways scroll', sw)
    if pg.errs:
        flag(where, 'page error', pg.errs[:2]); pg.errs.clear()
    await pg.screenshot(path=EYE + shot + '.jpeg', quality=30)
    return body


async def walk(br, w, h, tag, theme, cookies):
    ctx = await br.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 500, has_touch=w < 1000)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    await ctx.add_cookies(cookies)
    pg = await ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:160]))
    k = f'{tag}_{theme}'
    # real preview: Off
    await pg.goto(BASE + '/home'); await pg.wait_for_selector('[data-testid=home-for-you]', timeout=30000); await pg.wait_for_timeout(800)
    nav = await pg.locator('[data-testid=bottom-tab-rank], [data-testid=header-nav] a[href="/rank"]').count()
    rf = await pg.locator('[data-testid=home-for-you-rapid-fire]').count()
    if nav or rf:
        flag(f'home {k}', 'Rank / Rapid Fire entry visible while Off', (nav, rf))
    await look(pg, f'home-off {k}', f'home-off_{k}')
    await pg.goto(BASE + '/rank'); await pg.wait_for_selector('[data-testid=wc-rank-calm]', timeout=20000)
    b = await look(pg, f'rank-off {k}', f'rank-off_{k}')
    if 'NEET rank & college predictor' not in b or CALM not in b:
        flag(f'rank-off {k}', 'calm shell missing')
    me = await pg.evaluate("fetch('/api/auth/me',{credentials:'include'}).then(r=>r.status)")
    if me != 200:
        flag(f'rank-off {k}', 'signed out', me)
    # stand-in: not connected, then connected
    for state in ('retry', 'connected'):
        await pg.route('**/api/witcircle/**', standin(state))
        await pg.goto(BASE + '/rank')
        if state == 'retry':
            await pg.wait_for_selector('[data-testid=wc-rank-calm-retry]', timeout=20000)
            await pg.click('[data-testid=wc-rank-calm-retry]'); await pg.wait_for_selector('[data-testid=wc-rank-calm]', timeout=20000)
            await look(pg, f'rank-retry {k}', f'rank-retry_{k}')
        else:
            await pg.wait_for_selector('[data-testid=wc-dream]', timeout=20000)
            await pg.fill('[data-testid=wc-score-input]', '612'); await pg.click('[data-testid=wc-predict]')
            await pg.wait_for_selector('[data-testid=wc-rank-result]', timeout=20000)
            b = await look(pg, f'rank-connected {k}', f'rank-connected_{k}')
            if '/ 720' not in b or 'AIIMS Patna' not in b or 'shared' not in b.lower():
                flag(f'rank-connected {k}', 'dream / rank / mission missing', b[:200])
            await pg.goto(BASE + '/home'); await pg.wait_for_selector('[data-testid=home-for-you-rapid-fire]', timeout=20000)
            if not await pg.locator('[data-testid=bottom-tab-rank], [data-testid=header-nav] a[href="/rank"]').count():
                flag(f'home-on {k}', 'Rank entry missing while On')
            await look(pg, f'home-on {k}', f'home-on_{k}')
            await pg.click('[data-testid=home-for-you-rapid-fire]'); await pg.wait_for_selector('[data-testid=wc-rapid-play]', timeout=20000)
            await look(pg, f'rapid-on {k}', f'rapid-on_{k}')
        await pg.unroute('**/api/witcircle/**')
    await ctx.close()


async def main():
    cookies = jar()
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for w, h, tag in SIZES:
            for theme in ('light', 'dark'):
                try:
                    await walk(br, w, h, tag, theme, cookies)
                except Exception as e:  # noqa: BLE001
                    flag(f'walk {tag}_{theme}', 'did not finish', repr(e)[:200])
        await br.close()
    print(f'P84 WITCIRCLE WALK screens {N[0]} BAD {len(BAD)}', flush=True)


asyncio.run(main())
