"""TEST-ONLY (NeetLive Phase 11, Q-28 / REQ-126 / REQ-135 / JRN-112..114, 118, 120, 121): header and first-content boxes, logo box and source,
sideways scroll, data-testid count, footer brand text and first-load brand KB at 340 / 390 / 1440, light + dark, on a bridge (TEST data).
Usage (inside bridge_run.sh): P11_OUT=<out.json> [P11_SHOTS=<dir>] [P11_FULL=1 first-screen jpgs] [P11_SECTION=1 adds the mocks list]
[P15=1 adds hub, PYQ, Mission, Rank, Guides, an SEO page] [P13=1 adds the mocks list, the series hub and a result of a fresh TEST attempt, plus featured-card / theme-colour reads] p11_boxes.py. Prints a short table; writes JSON."""
import asyncio, json, os, re, sys
from dotenv import dotenv_values
from playwright.async_api import async_playwright

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
OUT, SHOTS = os.environ['P11_OUT'], os.environ.get('P11_SHOTS', '')
JEELIVE = re.compile(r'jeelive\.ai|jeelive-mobile\.emergent\.host|tribeapp\.pro', re.I)
QUIET = ['https://us.i.posthog.com/**', 'https://us-assets.i.posthog.com/**', 'https://play.google.com/**']
MEASURE = """() => {
  const box = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y + scrollY), Math.round(r.width), Math.round(r.height)]; };
  const header = document.querySelector('header.site-header');
  const main = document.querySelector('main') || document.querySelector('#root');
  let first = main && main.firstElementChild; while (first && first.getBoundingClientRect().height === 0 && first.nextElementSibling) first = first.nextElementSibling;
  const logo = header && header.querySelector('img.official-logo');
  const foot = document.querySelector('[data-testid="footer-copyright"]');
  const feats = [...document.querySelectorAll('.feature-dark,.score-card')].slice(0, 4).map(e => [e.className.toString().slice(0, 60), getComputedStyle(e).backgroundImage.slice(0, 140), box(e)]);
  const lum = c => { let m = c.match(/[\d.]+/g); if (!m) return null; if (c.startsWith('color(')) { const alpha = c.includes('/') ? c.split('/')[1] : undefined; m = m.slice(0, 3).map(x => String(+x * 255)); if (alpha !== undefined) m.push(alpha.match(/[\d.]+/)[0]); } const [r, g, b] = m.slice(0, 3).map(x => { x = +x / 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return [0.2126 * r + 0.7152 * g + 0.0722 * b, m[3] === undefined ? 1 : +m[3], m.slice(0, 3).map(Number)]; };
  const low = []; let checked = 0, skipped = 0, whiteOnOrange = 0;
  if (window.__P15) for (const el of document.querySelectorAll('body *')) {
    if (!el.childNodes.length || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || cs.visibility === 'hidden' || +cs.opacity === 0 || r.top > 900) continue;
    const fg = lum(cs.color); if (!fg || fg[1] < 0.5) { skipped++; continue; }
    let e = el, bg = null, img = false;
    while (e) { const s2 = getComputedStyle(e); if (s2.backgroundImage !== 'none') { img = true; break; } const b = lum(s2.backgroundColor); if (b && b[1] > 0.9) { bg = b; break; } e = e.parentElement; }
    if (img || !bg) { skipped++; continue; }
    checked++; const L1 = Math.max(fg[0], bg[0]), L2 = Math.min(fg[0], bg[0]); const ratio = (L1 + 0.05) / (L2 + 0.05);
    const big = parseFloat(cs.fontSize) >= 24 || (parseFloat(cs.fontSize) >= 18.66 && +cs.fontWeight >= 700); const need = big ? 3 : 4.5;
    const [R, G, B] = bg[2]; if (fg[0] > 0.9 && R > 200 && G > 100 && G < 200 && B < 90) whiteOnOrange++;
    if (ratio < need) low.push([el.textContent.trim().slice(0, 30), cs.color, getComputedStyle(e).backgroundColor, Math.round(ratio * 100) / 100, el.className.toString().slice(0, 40)]);
  }
  const mc = document.querySelector('.ms-chips');
  return {ms_chips: mc ? [mc.children.length, getComputedStyle(mc).gridTemplateColumns, [...mc.children].map(c => getComputedStyle(c).display)] : null, contrast: {checked, skipped, low: low.slice(0, 20), nlow: low.length, whiteOnOrange}, feats, theme_color: document.querySelector('meta[name="theme-color"]')?.content, html_bg: getComputedStyle(document.documentElement).backgroundColor, body_bg: getComputedStyle(document.body).backgroundColor,
          header: box(header), first: box(first), logo: box(logo), logo_src: logo ? logo.getAttribute('src') : null, logo_alt: logo ? logo.alt : null,
          logo_natural: logo ? [logo.naturalWidth, logo.naturalHeight] : null,
          sideways: document.documentElement.scrollWidth > innerWidth + 1, testids: document.querySelectorAll('[data-testid]').length,
          footer: foot ? foot.textContent.trim() : null, title: document.title};
}"""


async def run():
    res, brand_kb = {}, {}
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for who in ('out', 'student', 'owner'):
            for theme in ('light', 'dark'):
                for width in (340, 390, 1440):
                    for dpr in ((1, 2) if (who, width) in (('out', 390), ('out', 1440)) else (1,)):
                        ctx = await br.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=dpr)
                        await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}" + (";window.__P15=1" if os.environ.get('P15') else ''))
                        sizes = []

                        async def on_resp(r):
                            if '/brand/' in r.url or r.url.endswith(('.ico', 'manifest.json')):
                                try:
                                    sizes.append((r.url.split('/')[-1], len(await r.body())))
                                except Exception:  # noqa: BLE001
                                    pass
                        ctx.on('response', lambda r: asyncio.ensure_future(on_resp(r)))
                        await ctx.route(JEELIVE, lambda r: r.abort())
                        for s in QUIET:
                            await ctx.route(s, lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))

                        def bridge_for(ctx):
                          async def to_bridge(route):
                            req = route.request
                            hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
                            hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
                            try:
                                resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd)
                                for h in resp.headers_array:
                                    if h['name'].lower() == 'set-cookie':
                                        n, _, rest = h['value'].partition('='); v = rest.split(';', 1)[0]
                                        if v and 'max-age=0' not in h['value'].lower():
                                            await ctx.add_cookies([{'name': n.strip(), 'value': v, 'url': BASE}])
                                await route.fulfill(response=resp)
                            except Exception:  # noqa: BLE001
                                await route.abort()
                          return to_bridge
                        await ctx.route(BASE + '/api/**', bridge_for(ctx))
                        pg = await ctx.new_page()
                        if who != 'out':
                            await pg.goto(BASE + '/privacy', wait_until='domcontentloaded')
                            body, path = (({'phone': B['phones'][0], 'pin': B['pin']}, '/api/auth/phone') if who == 'student'
                                          else ({'email': B['owner']['email'], 'password': B['owner']['password']}, '/api/auth/login'))
                            await pg.evaluate("async ([p,b]) => (await fetch(p, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(b), credentials:'include'})).status", [path, body])
                        P13 = os.environ.get('P13')
                        aid = None; sid = None
                        if who == 'student' and P13:
                            from pymongo import MongoClient
                            sid = MongoClient('mongodb://localhost:27017')[os.environ['BRIDGE_DB']].tejas_sets.find_one({}, {'id': 1})['id']
                            aid = await pg.evaluate("""async (sid) => { const j = async (u, m, b) => (await fetch(u, {method: m, headers: {'Content-Type': 'application/json'}, body: b ? JSON.stringify(b) : undefined, credentials: 'include'})).json();
                              const a = (await j(`/api/sets/${sid}/start`, 'POST', {start_key: crypto.randomUUID()})).data; if (!a) return null;
                              await j(`/api/attempts/${a.id}/answers/${a.questions[0].id}`, 'PUT', {value: 'A', revision: 1, request_id: crypto.randomUUID()});
                              await j(`/api/attempts/${a.id}/submit`, 'POST'); return a.id; }""", sid)
                        pages = {'out': [('landing', '/'), ('owner_login', '/owner-login')] + ([('seo_mocks', '/jee-main/free-mock-tests')] if os.environ.get('P15') else []), 'student': [('home', '/home')] + ([('section_list', '/exams/jee-main/mocks')] if os.environ.get('P11_SECTION') or P13 else []) + ([('series_hub', '/series/all-india-jee'), ('result', f'/results/{aid}')] if P13 and aid else []) + ([('exams_hub', '/exams'), ('pyq', '/exams/jee-main/pyq'), ('mission', '/mission'), ('rank', '/rank'), ('guides', '/guides')] if os.environ.get('P15') else []), 'owner': [('super_admin', '/super-admin')]}[who]
                        if os.environ.get('P16'):  # Phase 16: the paper and practice screens only
                            aid2 = None
                            if who == 'student':
                                aid2 = await pg.evaluate("""async (sid) => { const r = await fetch(`/api/sets/${sid}/start`, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({start_key: crypto.randomUUID()}), credentials: 'include'}); const j = await r.json(); return j.data && j.data.id; }""", sid)
                            pages = {'out': [('login', '/login'), ('signup', '/signup'), ('privacy', '/privacy'), ('contact', '/contact'), ('accessibility', '/accessibility')],
                                     'student': [('instructions', f'/sets/{sid}'), ('player', f'/attempts/{aid2}'), ('result', f'/results/{aid}'), ('analysis', f'/series/all-india-jee/analysis/{aid}'), ('misfire', '/misfire'),
                                                 ('my_tests', '/my-tests'), ('choice', '/choice'), ('high_chance', '/high-chance'), ('score200', '/score-200'), ('test_pass', '/test-pass'), ('matched', '/matched'),
                                                 ('chapters', '/exams/jee-main/chapters'), ('competitions', '/competitions'), ('profile', '/profile')]}.get(who, [])
                        for name, path in pages:
                            sizes.clear()
                            await pg.goto(BASE + path, wait_until='domcontentloaded')
                            try:
                                await pg.wait_for_load_state('networkidle', timeout=12000)
                            except Exception:  # noqa: BLE001
                                pass
                            await pg.wait_for_timeout(700)
                            key = f'{name}__{width}__{theme}__x{dpr}'
                            res[key] = await pg.evaluate(MEASURE)
                            if name == 'landing' and width == 390 and theme == 'light' and dpr == 1:
                                brand_kb = {'files': sorted(set(sizes)), 'kb': round(sum(b for _, b in set(sizes)) / 1024, 1)}
                            if SHOTS:
                                hb = res[key]['header']
                                if os.environ.get('P11_FULL'):  # Phase 12: the first screen, light pictures
                                    await pg.screenshot(path=f'{SHOTS}/{key}.jpg', type='jpeg', quality=60)
                                elif hb:
                                    await pg.screenshot(path=f'{SHOTS}/{key}.png', clip={'x': 0, 'y': 0, 'width': width, 'height': max(hb[1] + hb[3], 60)})
                        await ctx.close()
        await br.close()
    json.dump({'boxes': res, 'brand_first_load_390_light': brand_kb}, open(OUT, 'w'), indent=1)
    for k, v in res.items():
        print(k, 'hdr', v['header'], 'first', v['first'], 'logo', v['logo'], 'ids', v['testids'], 'side', v['sideways'], (v['logo_src'] or '')[-34:])
    print('brand first load 390 light', brand_kb)


asyncio.run(run())
