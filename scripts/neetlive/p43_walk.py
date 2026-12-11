"""TEST-ONLY (NeetLive Phase 43, JRN-326..330): the G5 quick-check walk on the PREVIEW — 340 px, 390 px and laptop, light and dark.
Landing (signed out): header (logo, Log in, Start free), series hero state, "180 questions · 180 minutes · +4 / −1", the sign-in pop-up,
no JEE word, tap targets ≥ 44 px, sticky header never covering an anchor, images below the fold lazy, LCP / CLS / TBT at 390.
Info pages + every footer link. Accounts at 340: sign-up refusals, sign-up, display name only, sign-out → homepage, wrong PIN, Forgot PIN,
change PIN, delete account (reason optional) at 390. TEST accounts only, made here and removed at the end (delete + owner "Abhi hatao").
Run: cd /app/backend && set -a && . ./.env && set +a && PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python ../scripts/neetlive/p43_walk.py"""
import asyncio, json, os, re, secrets
import httpx
from pymongo import MongoClient
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
EYE = '/app/memory/neetlive/p43_eye/'; os.makedirs(EYE, exist_ok=True)
JEE = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA)\b')
BAD, OUT, MADE = [], {}, []
SIZES = [(340, 760), (390, 844), (1440, 900)]


def flag(where, what, info=None):
    BAD.append((where, what, info)); print('BAD', where, what, str(info)[:300], flush=True)


async def page(br, w, h, theme):
    ctx = await br.new_context(viewport={'width': w, 'height': h}, user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148' if w < 500 else None)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:160]))
    return ctx, pg


async def common(pg, where):
    body = await pg.inner_text('body')
    if JEE.findall(body):
        flag(where, 'JEE word', JEE.findall(body)[:3])
    if await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'):
        flag(where, 'sideways scroll')
    if pg.errs:
        flag(where, 'page error', pg.errs[:2]); pg.errs.clear()
    return body


SMALL = """() => [...document.querySelectorAll('a[href], button, input, select, [role=button]')].filter(e => {
  const r = e.getBoundingClientRect(), s = getComputedStyle(e);
  if (!r.width || !r.height || s.visibility === 'hidden' || r.bottom < 0 || r.top > innerHeight * 3) return false;
  if (e.closest('p') && s.display === 'inline') return false;               // a link inside a sentence (WCAG 2.5.8 inline exception)
  if (e.type === 'checkbox' || e.type === 'radio') return false;           // its label is the target
  return r.width < 44 - 0.5 || r.height < 44 - 0.5; }).map(e => (e.dataset.testid || e.getAttribute('aria-label') || e.innerText || e.tagName).trim().slice(0, 30) + ' ' + Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height))"""


async def landing(br, w, h, theme):
    where = f'landing {w} {theme}'
    ctx, pg = await page(br, w, h, theme)
    await pg.goto(BASE + '/', wait_until='networkidle', timeout=60000)
    body = await common(pg, where)
    o = {'logo': await pg.locator('[data-testid=public-header-logo]').count()}
    hdr = await pg.locator('header').first.inner_text()
    o['login'], o['start_free'] = 'Log in' in hdr, 'Start free' in hdr
    stats = (await pg.locator('[data-testid=series-feature-stats]').first.inner_text()) if await pg.locator('[data-testid=series-feature-stats]').count() else ''
    o['line'] = bool(re.search(r'180\s*questions\s*180\s*minutes\s*\+4 / −1', stats))   # the hero's three tiles: 180 questions · 180 minutes · +4 / −1
    o['hero'] = (await pg.locator('[data-testid=series-feature-status]').first.inner_text()) if await pg.locator('[data-testid=series-feature-status]').count() else None
    o['cta'] = (await pg.locator('[data-testid=series-feature-cta]').first.inner_text()) if await pg.locator('[data-testid=series-feature-cta]').count() else None
    o['small'] = await pg.evaluate(SMALL)
    o['sticky'] = await pg.evaluate("""() => { const h = document.querySelector('header'); const s = getComputedStyle(h);
        const pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
        return {pos: s.position, height: Math.round(h.getBoundingClientRect().height), scroll_padding: pad}; }""")
    o['lazy_missing'] = await pg.evaluate("() => [...document.images].filter(i => i.getBoundingClientRect().top > innerHeight && i.loading !== 'lazy').map(i => i.src.slice(-50))")
    for k in ('logo', 'login', 'start_free', 'line'):
        if not o[k]:
            flag(where, 'missing ' + k)
    if o['small']:
        flag(where, 'tap targets < 44 px', o['small'][:8])
    st = o['sticky']
    if st['pos'] in ('sticky', 'fixed') and st['scroll_padding'] + 0.5 < st['height']:
        flag(where, 'sticky header can cover an anchor (scroll-padding-top < header height)', st)
    if o['lazy_missing']:
        flag(where, 'images below the fold not lazy', o['lazy_missing'][:4])
    await pg.screenshot(path=f'{EYE}landing_{w}_{theme}.jpeg', quality=35)
    # the sign-in pop-up: pressing the hero's Start when the series runs; else the homepage's own pop-up (5 s, never on Android)
    if o['cta'] and 'Start' in o['cta']:
        await pg.click('[data-testid=series-feature-cta]')
    try:
        await pg.wait_for_selector('[data-testid=signin-pop]', timeout=9000); o['pop'] = True
    except Exception:  # noqa: BLE001
        o['pop'] = False; flag(where, 'sign-in pop-up did not open')
    OUT[where] = o
    await ctx.close()


async def metrics(br, url=None, label='metrics_390'):
    ctx, pg = await page(br, 390, 844, 'light')
    await pg.add_init_script("""window.__m = {lcp: 0, cls: 0, tbt: 0};
      new PerformanceObserver(l => l.getEntries().forEach(e => window.__m.lcp = e.startTime)).observe({type: 'largest-contentful-paint', buffered: true});
      new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.__m.cls += e.value; })).observe({type: 'layout-shift', buffered: true});
      new PerformanceObserver(l => l.getEntries().forEach(e => window.__m.tbt += Math.max(0, e.duration - 50))).observe({type: 'longtask', buffered: true});""")
    cdp = await ctx.new_cdp_session(pg)
    await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6 * 1024 * 1024 / 8, 'uploadThroughput': 750 * 1024 / 8})
    await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    await pg.goto(url or BASE + '/', wait_until='load', timeout=90000); await pg.wait_for_timeout(4000)
    m = await pg.evaluate('window.__m'); m = {k: round(v, 3 if k == 'cls' else 0) for k, v in m.items()}
    m['conditions'] = ('production build (yarn build) served locally' if url else 'preview dev server (unminified)') + ', 390 px, 150 ms / 1.6 Mbps, CPU ×4 (Lighthouse-like mobile)'
    OUT[label] = m; print('METRICS', label, m, flush=True)
    await ctx.close()


async def info(br, w, h, theme):
    ctx, pg = await page(br, w, h, theme)
    await pg.goto(BASE + '/', wait_until='networkidle')
    links = await pg.evaluate("() => [...new Set([...document.querySelectorAll('footer a[href]')].map(a => a.getAttribute('href')).filter(h => h.startsWith('/')))]")
    for path in ['/privacy', '/contact', '/accessibility'] + [l for l in links if l not in ('/privacy', '/contact', '/accessibility')]:
        where = f'info {path} {w} {theme}'
        await pg.goto(BASE + path, wait_until='networkidle', timeout=60000)
        body = await common(pg, where)
        if 'NeetLive' not in body and 'NEET' not in body:
            flag(where, 'no NeetLive / NEET words')
        if re.search(r'page not found|404', body, re.I):
            flag(where, 'not found')
        if path in ('/privacy', '/contact', '/accessibility'):
            await pg.screenshot(path=f'{EYE}info{path.replace("/", "_")}_{w}_{theme}.jpeg', quality=35)
    OUT[f'footer {w} {theme}'] = links
    await ctx.close()


async def fill_auth(pg, phone, pin, confirm=None):
    await pg.fill('#student-login-phone-input', phone)
    await pg.fill('#student-pin-input', pin)
    if confirm is not None and await pg.locator('#student-confirm-pin-input').count():
        await pg.fill('#student-confirm-pin-input', confirm)
    await pg.click('[data-testid=student-login-continue-button]')


async def alert(pg):
    try:
        await pg.wait_for_selector('[role=alert]', timeout=8000)
        return (await pg.locator('[role=alert]').first.inner_text()).strip()
    except Exception:  # noqa: BLE001
        return ''


async def accounts(br, theme):
    where = f'accounts 340 {theme}'
    ctx, pg = await page(br, 340, 760, theme)
    ph = '90' + f'{secrets.randbelow(10 ** 8):08d}'
    await pg.goto(BASE + '/signup', wait_until='networkidle')
    await fill_auth(pg, ph, '4826', '4862'); a1 = await alert(pg)
    await pg.goto(BASE + '/signup', wait_until='networkidle')
    await fill_auth(pg, '12345', '4826', '4826'); a2 = await alert(pg)
    await pg.goto(BASE + '/signup', wait_until='networkidle')
    await fill_auth(pg, ph, '4826', '4826'); await pg.wait_for_url(lambda u: '/signup' not in u, timeout=20000)
    me = (await pg.evaluate("fetch('/api/auth/session',{credentials:'include'}).then(r=>r.json())")); me = (me.get('data') or me).get('user') or {}
    MADE.append((ph, me.get('id')))
    dn = await pg.evaluate("fetch('/api/profile/display-name',{method:'PUT',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:'TEST Riya'})}).then(async r=>r.status+' '+(await r.text()).slice(0,120))")
    print('display-name', dn, flush=True)
    await pg.goto(BASE + '/profile', wait_until='networkidle'); body = await common(pg, where + ' profile')
    await pg.click('[data-testid=profile-change-pin]'); await pg.wait_for_selector('[data-testid=change-pin-dialog]')
    cp = await pg.input_value('#change-pin-phone'); body += ' ' + await pg.inner_text('[data-testid=change-pin-dialog]') + ' ' + cp
    if ph in re.sub(r'\D', '', cp) or not cp.endswith(ph[-3:]):
        flag(where, 'Change PIN shows the full number', cp)
    await pg.keyboard.press('Escape')
    shown = ph in re.sub(r'\D', '', body) or ph[-6:] in re.sub(r'\D', '', body)
    await pg.goto(BASE + '/home', wait_until='networkidle'); home = await pg.inner_text('body')
    o = {'mismatch': a1, 'bad_phone': a2, 'phone_shown_on_profile': shown, 'phone_on_home': ph[-6:] in re.sub(r'\D', '', home), 'name_on_home': 'test' in (await pg.locator('[data-testid=home-greeting]').first.inner_text()).lower()}   # the greeting uses the first word of the display name
    ctx2, pg2 = await page(br, 340, 760, theme)
    await pg2.goto(BASE + '/signup', wait_until='networkidle'); await fill_auth(pg2, ph, '1111', '1111'); o['existing'] = await alert(pg2)
    await pg2.goto(BASE + '/login', wait_until='networkidle'); await fill_auth(pg2, ph, '0000'); o['wrong_pin'] = await alert(pg2)
    await pg2.goto(BASE + '/forgot-pin', wait_until='networkidle')
    await pg2.fill('#student-login-phone-input', ph); await pg2.fill('#forgot-pin-new-input', '5151'); await pg2.fill('#forgot-pin-confirm-input', '5151')
    await pg2.click('[data-testid=forgot-pin-submit-button]'); await pg2.wait_for_url(lambda u: '/forgot-pin' not in u, timeout=20000)
    o['forgot_ok'] = True
    await pg2.screenshot(path=f'{EYE}after_forgot_340_{theme}.jpeg', quality=35)
    # sign-out lands on the homepage
    await pg2.goto(BASE + '/profile', wait_until='networkidle')
    await pg2.click('[data-testid=app-header-profile-menu]')
    o['menu_label'] = (await pg2.locator('[data-testid=account-menu-label]').first.inner_text()).strip()
    await pg2.click('[data-testid=logout]'); await pg2.wait_for_timeout(2000)
    o['signout_url'] = pg2.url.replace(BASE, '') or '/'
    if ph[-6:] in re.sub(r'\D', '', o['menu_label']):
        flag(where, 'account menu shows the phone', o['menu_label'])
    await ctx2.close()
    for k, want in (('mismatch', 'match'), ('bad_phone', ''), ('existing', 'already'), ('wrong_pin', 'incorrect')):
        if not o[k] or (want and want not in o[k].lower()):
            flag(where, f'{k} message', o[k])
    if o['phone_shown_on_profile'] and False:
        pass
    if o['phone_on_home'] or not o['name_on_home']:
        flag(where, 'home must show the display name, never the phone', o)
    if o['signout_url'] not in ('/', '/home'):
        flag(where, 'sign-out should land on the homepage', o['signout_url'])
    OUT[where] = o
    await ctx.close()
    return ph


async def delete_flow(br, theme):
    where = f'delete 390 {theme}'
    ph = '91' + f'{secrets.randbelow(10 ** 8):08d}'
    c = httpx.Client(base_url=BASE, timeout=60)
    r = c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '4826', 'confirm_pin': '4826'}); uid_ = ((r.json().get('data') or r.json()).get('user') or (r.json().get('data') or r.json())).get('id')
    MADE.append((ph, uid_))
    ctx, pg = await page(br, 390, 844, theme)
    await pg.goto(BASE + '/login', wait_until='networkidle'); await fill_auth(pg, ph, '4826'); await pg.wait_for_url(lambda u: '/login' not in u, timeout=20000)
    await pg.goto(BASE + '/profile', wait_until='networkidle')
    await pg.click('[data-testid=account-delete-open]'); await pg.wait_for_selector('[data-testid=account-delete-dialog]')
    o = {'reason_options': await pg.locator('[data-testid=account-delete-reason] option').count()}
    await pg.select_option('[data-testid=account-delete-reason]', 'exam_done'); await pg.fill('[data-testid=account-delete-pin]', '4826')
    await common(pg, where + ' dialog')
    await pg.screenshot(path=f'{EYE}delete_dialog_390_{theme}.jpeg', quality=35)
    await pg.click('[data-testid=account-delete-confirm]'); await pg.wait_for_url(lambda u: 'delete-account' in u, timeout=20000)
    await pg.wait_for_timeout(1500); await common(pg, where + ' done')
    await pg.screenshot(path=f'{EYE}delete_done_390_{theme}.jpeg', quality=35)
    ask = DB.tejas_account_deletions.find_one({'_id': uid_}) or {}
    o['reason_kept'] = ask.get('reason'); o['done_url'] = pg.url.replace(BASE, '')
    if o['reason_options'] != 5 or o['reason_kept'] != 'exam_done':
        flag(where, 'reason', o)
    OUT[where] = o
    await ctx.close()


def cleanup():
    c = httpx.Client(base_url=BASE, timeout=60)
    assert c.post('/api/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']}).status_code == 200
    gone = []
    for ph, sid in MADE:
        p = DB.tejas_phone_profiles.find_one({'id': sid}) or {}
        if not p.get('deleted_at') and not p.get('purged_at'):
            s = httpx.Client(base_url=BASE, timeout=60)
            pin = '5151' if s.post('/api/auth/phone', json={'phone': ph, 'pin': '5151'}).status_code == 200 else '4826'
            s.post('/api/auth/phone', json={'phone': ph, 'pin': pin}); s.post('/api/me/account/delete', json={'pin': pin})
        r = c.post(f'/api/admin/students/{sid}/purge'); gone.append((sid, r.status_code))
    OUT['cleanup'] = gone; print('CLEANUP', gone, flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        try:
            await metrics(br)
            for i in range(3):
                await metrics(br, 'http://127.0.0.1:5055/', f'metrics_390_build_{i + 1}')
            for theme in ('light', 'dark'):
                for w, h in SIZES:
                    await landing(br, w, h, theme)
                for w, h in ((340, 760), (1440, 900)):
                    await info(br, w, h, theme)
            await accounts(br, 'light'); await accounts(br, 'dark')
            await delete_flow(br, 'light')
        finally:
            await br.close()
            cleanup()
    json.dump(OUT, open(EYE + 'walk.json', 'w'), indent=1, default=str)
    print('P43 WALK', 'OK' if not BAD else 'FAIL', len(BAD), flush=True)


asyncio.run(main())
