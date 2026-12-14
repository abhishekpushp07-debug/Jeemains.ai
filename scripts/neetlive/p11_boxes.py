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
  const low = []; let checked = 0, skipped = 0, whiteOnOrange = 0; const iconLow = []; let iconChecked = 0; const tealOff = []; let glassChecked = 0;
  const Lof = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const mix = (g, base) => g[2].map((v, i) => g[1] * v + (1 - g[1]) * base[i]);
  // the ground under an element: solid colour, the worst opaque stop of a gradient, and (Phase 19) glass composited over its base AND over white and black (worst case)
  const ground = el => { let e = el, glass = null, frosted = false;
    while (e) { const s2 = getComputedStyle(e);
      if (s2.backgroundImage !== 'none') {
        const bi = s2.backgroundImage, clips = s2.backgroundClip.split(','), layers = []; let depth = 0, cur = '';
        for (const ch of bi) { if (ch === '(') depth++; if (ch === ')') depth--; if (ch === ',' && !depth) { layers.push(cur); cur = ''; } else cur += ch; } layers.push(cur);
        let st = [];
        if (window.__P18 && !bi.includes('url(')) for (let i = 0; i < layers.length && !st.length; i++) {
          if ((clips[i % clips.length] || '').trim() === 'border-box' && layers.length > 1) continue;
          st = (layers[i].match(/rgba?\([^)]*\)|color\([^)]*\)/g) || []).map(lum).filter(b => b && b[1] > 0.9); }
        if (st.length) return {grounds: st.map(b => glass ? mix(glass, b[2]) : b[2]), kind: 'grad', glass: !!glass, frosted, g: glass};
        return null; }
      const b = lum(s2.backgroundColor);
      if (b && b[1] > 0.9) { const gr = [glass ? mix(glass, b[2]) : b[2]]; if (glass && frosted && window.__P19) gr.push(mix(glass, [255, 255, 255]), mix(glass, [0, 0, 0]));
        return {grounds: gr, kind: glass ? 'glass' : 'solid', glass: !!glass, frosted, g: glass, e}; }
      if (b && b[1] > 0.05 && !glass) { glass = b; frosted = /blur/.test(s2.backdropFilter || s2.webkitBackdropFilter || ''); }
      e = e.parentElement; }
    return null; };
  const worst = (fg, gr) => gr.reduce((w, g) => { const r = (Math.max(fg, Lof(g)) + 0.05) / (Math.min(fg, Lof(g)) + 0.05); return r < w[0] ? [r, g] : w; }, [99, null]);
  if (window.__P15) for (const el of document.querySelectorAll('body *')) {
    if (!el.childNodes.length || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const cs = getComputedStyle(el); const r = (cs.display === 'contents' && el.parentElement ? el.parentElement : el).getBoundingClientRect(); if (r.width < 1 || r.height < 1 || cs.visibility === 'hidden' || +cs.opacity === 0 || (!window.__P17 && r.top > 900)) continue;
    const fg0 = lum(cs.color); if (!fg0 || fg0[1] < 0.5) { skipped++; continue; }
    const gd = ground(el); if (!gd) { skipped++; continue; }
    const fgRgb = fg0[1] < 0.99 ? mix(fg0, gd.grounds[0]) : fg0[2];
    checked++; if (gd.glass) glassChecked++; const [ratio, bgw] = worst(Lof(fgRgb), gd.grounds);
    const big = parseFloat(cs.fontSize) >= 24 || (parseFloat(cs.fontSize) >= 18.66 && +cs.fontWeight >= 700); const need = big ? 3 : 4.5;
    const [R, G, B] = bgw; if (Lof(fgRgb) > 0.9 && R > 200 && G > 100 && G < 200 && B < 90) whiteOnOrange++;
    if (window.__P19) { const [fr, fgg, fb] = fgRgb.map(Math.round), mx = Math.max(fr, fgg, fb), mn = Math.min(fr, fgg, fb), hex = '#' + [fr, fgg, fb].map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase();
      let h = 0; if (mx !== mn) { const d = mx - mn; h = mx === fr ? ((fgg - fb) / d) % 6 : mx === fgg ? (fb - fr) / d + 2 : (fr - fgg) / d + 4; h = (h * 60 + 360) % 360; }
      const sat = mx ? (mx - mn) / mx : 0; if (h >= 160 && h <= 190 && sat > 0.25 && !['#0D6B66', '#A9E0D9'].includes(hex)) tealOff.push([el.textContent.trim().slice(0, 24), hex]); }
    if (ratio < need) { if (window.__P19) el.setAttribute('data-p19low', low.length); low.push([el.textContent.trim().slice(0, 30), cs.color, gd.kind + ':rgb(' + bgw.map(Math.round).join(',') + ')', Math.round(ratio * 100) / 100, (el.className.toString() || ("^" + (el.parentElement && el.parentElement.className.toString()))).slice(0, 40), [r.left, r.top, r.width, r.height].map(Math.round)]); }
  }
  if (window.__P19) for (const el of document.querySelectorAll('svg.lucide')) {  // icons: 3 : 1 against their ground
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el); if (r.width < 1 || r.height < 1 || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
    if (el.closest('button:disabled,[aria-hidden="true"] [aria-hidden="true"]')) continue;
    const fg0 = lum(cs.stroke && cs.stroke !== 'none' ? cs.stroke : cs.color); const gd = ground(el); if (!fg0 || fg0[1] < 0.5 || !gd) continue;
    iconChecked++; const [ratio, bgw] = worst(Lof(fg0[1] < 0.99 ? mix(fg0, gd.grounds[0]) : fg0[2]), gd.grounds);
    if (ratio < 3) iconLow.push([(el.getAttribute('class') || '').replace('lucide ', '').slice(0, 30), cs.color, gd.kind + ':rgb(' + bgw.map(Math.round).join(',') + ')', Math.round(ratio * 100) / 100, ((el.parentElement && el.parentElement.className.toString()) || '').slice(0, 30)]);
  }
  const mc = document.querySelector('.ms-chips');
  return {text: window.__P17 ? document.body.innerText : null, ms_chips: mc ? [mc.children.length, getComputedStyle(mc).gridTemplateColumns, [...mc.children].map(c => getComputedStyle(c).display)] : null, contrast: {checked, skipped, low: low.slice(0, 60), nlow: low.length, whiteOnOrange, wide: window.__P19 && document.documentElement.scrollWidth > innerWidth + 1 ? [document.documentElement.scrollWidth + '/' + innerWidth + '/' + document.documentElement.clientWidth, ...[...document.querySelectorAll('body *')].filter(e => { const c = getComputedStyle(e); return e.scrollWidth > e.clientWidth + 1 && c.overflowX === 'visible' && e.clientWidth > 0; }).slice(-8).map(e => e.tagName + '.' + (e.className.toString() || '').slice(0, 40) + ' sw ' + e.scrollWidth + ' cw ' + e.clientWidth + ' ' + (e.getAttribute('data-testid') || ''))] : null, icons: iconChecked, iconLow: iconLow.slice(0, 40), tealOff: tealOff.slice(0, 20), glassChecked, small: window.__P19 ? [...document.querySelectorAll('a[href],button,[role=button],[role=tab],input:not([type=hidden]),select,textarea,[role=switch]')].filter(e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none' && (r.width < 44 || r.height < 44); }).length : null}, feats, theme_color: document.querySelector('meta[name="theme-color"]')?.content, html_bg: getComputedStyle(document.documentElement).backgroundColor, body_bg: getComputedStyle(document.body).backgroundColor,
          header: box(header), first: box(first), logo: box(logo), logo_src: logo ? logo.getAttribute('src') : null, logo_alt: logo ? logo.alt : null,
          logo_natural: logo ? [logo.naturalWidth, logo.naturalHeight] : null,
          sideways: document.documentElement.scrollWidth > innerWidth + 1, wide2: document.documentElement.scrollWidth > innerWidth + 1 ? [document.documentElement.scrollWidth, ...[...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1).slice(0, 6).map(e => e.tagName + '.' + (e.className.toString() || '').slice(0, 40) + ' ' + Math.round(e.getBoundingClientRect().right))] : null, testids: document.querySelectorAll('[data-testid]').length,
          footer: foot ? foot.textContent.trim() : null, title: document.title};
}"""


SUBJ4 = ['Physics', 'Chemistry', 'Botany', 'Zoology']
P18_DAYS = [{'day': d, 'date': f'2026-12-0{d}', 'attempt_id': f'test-day-{d}', 'mode': 'live', 'score': 300 + 40 * d, 'maximum': 720, 'accuracy': 60 + 3 * d, 'attempt_rate': 70 + 2 * d,
             'correct': 90 + d, 'incorrect': 30, 'skipped': 60 - d, 'minutes': 170 - d, 'sec_per_attempted': 50, 'class': {'state': 'ready', 'average': 330, 'topper': 560, 'n': 40},
             'subjects': {n: {'score': 60 + 10 * d + 15 * i, 'maximum': 180, 'accuracy': 55 + 4 * i + d, 'attempted': 40, 'count': 45} for i, n in enumerate(SUBJ4)}} for d in (1, 2, 3, 4)]
P18_INSIGHTS = {'total_days': 30, 'days': P18_DAYS, 'chapters': [], 'chapters_tagged': False,
                'subjects': [{'subject': n, 'points': [{'day': d['day'], 'score': d['subjects'][n]['score'], 'maximum': 180, 'accuracy': d['subjects'][n]['accuracy']} for d in P18_DAYS],
                              'average': 85 + 15 * i, 'best': 100 + 15 * i, 'maximum': 180, 'direction': 'up', 'change': 10, 'lost': 300 - 20 * i, 'accuracy': 60 + 4 * i} for i, n in enumerate(SUBJ4)],
                'overall': {'days': 4, 'live_days': 4, 'average': 400, 'best': 460, 'direction': 'up', 'change': 40, 'accuracy': 67, 'accuracy_direction': 'up', 'accuracy_change': 3,
                            'minutes': 167, 'compared_days': 4, 'above_average_days': 3}}
P18_HISTORY = {'total': 4, 'items': [{'id': f'test-day-{d}', 'series_date': f'2026-12-0{d}', 'title': f'TEST Day {d}', 'mode': 'series_live', 'resumable': False,
                                      'submitted_at': f'2026-12-0{d}T10:00:00+00:00', 'started_at': f'2026-12-0{d}T07:00:00+00:00'} for d in (1, 2, 3, 4)]}


async def run():
    res, brand_kb = {}, {}
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for who in ('out', 'student', 'owner'):
            for theme in ('light', 'dark'):
                for width in (340, 390, 1440):
                    for dpr in ((1, 2) if (who, width) in (('out', 390), ('out', 1440)) else (1,)):
                        ctx = await br.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=dpr)
                        await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}" + (";window.__P15=1" if os.environ.get('P15') else '') + (";window.__P17=1" if os.environ.get('P17') else '') + (";window.__P18=1" if os.environ.get('P18') or os.environ.get('P19') else '') + (";window.__P19=1" if os.environ.get('P19') else ''))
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
                        aid = None; sid = None; pid = None
                        if who == 'student' and (P13 or os.environ.get('P18') or os.environ.get('P19') or os.environ.get('P19_FOCUS')):
                            from pymongo import MongoClient
                            sid = MongoClient('mongodb://localhost:27017')[os.environ['BRIDGE_DB']].tejas_sets.find_one({}, {'id': 1})['id']
                            aid = await pg.evaluate("""async (sid) => { const j = async (u, m, b) => (await fetch(u, {method: m, headers: {'Content-Type': 'application/json'}, body: b ? JSON.stringify(b) : undefined, credentials: 'include'})).json();
                              const a = (await j(`/api/sets/${sid}/start`, 'POST', {start_key: crypto.randomUUID()})).data; if (!a) return null;
                              await j(`/api/attempts/${a.id}/answers/${a.questions[0].id}`, 'PUT', {value: 'A', revision: 1, request_id: crypto.randomUUID()});
                              await j(`/api/attempts/${a.id}/submit`, 'POST'); return a.id; }""", sid)
                            if os.environ.get('P19_FOCUS'):  # Phase 19: an open paper for the player keyboard walk
                                pid = await pg.evaluate("""async (sid) => ((await (await fetch(`/api/sets/${sid}/start`, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({start_key: crypto.randomUUID()}), credentials: 'include'})).json()).data || {}).id""", sid)
                        pages = {'out': [('landing', '/'), ('owner_login', '/owner-login')] + ([('seo_mocks', '/jee-main/free-mock-tests')] if os.environ.get('P15') else []), 'student': [('home', '/home')] + ([('section_list', '/exams/jee-main/mocks')] if os.environ.get('P11_SECTION') or P13 else []) + ([('series_hub', '/series/all-india-jee'), ('result', f'/results/{aid}')] if P13 and aid else []) + ([('exams_hub', '/exams'), ('pyq', '/exams/jee-main/pyq'), ('mission', '/mission'), ('rank', '/rank'), ('guides', '/guides')] if os.environ.get('P15') else []), 'owner': [('super_admin', '/super-admin')]}[who]
                        if os.environ.get('P19_FOCUS'):  # Phase 19: keyboard walk (REQ-185)
                            pages = {'out': [('landing', '/')], 'student': [('home', '/home'), ('player', f'/attempts/{pid}'), ('result', f'/results/{aid}'), ('series_hub', '/series/all-india-jee'), ('rank', '/rank')], 'owner': [('sa_home', '/super-admin')]}.get(who, [])
                        elif os.environ.get('P19'):  # Phase 19: the whole branded site, student + Super Admin + Matched
                            sa = ['', 'fix', 'reports', 'upload', 'library', 'students', 'team', 'choice', 'high-chance', 'solution', 'guides', 'matched', 'levels', 'final-check', 'score-200']
                            mt = ['upload', 'mocks', 'review', 'cards', 'papers', 'students', 'yaad', 'bank', 'january', 'exams', 'issues', 'settings']
                            pages = {'out': [('landing', '/'), ('signin', '/signin'), ('owner_login', '/owner-login')],
                                     'student': [('home', '/home'), ('exams', '/exams'), ('mission', '/mission'), ('rank', '/rank'), ('instructions', f'/sets/{sid}'), ('result', f'/results/{aid}'),
                                                 ('analysis', f'/series/all-india-jee/analysis/{aid}'), ('series_hub', '/series/all-india-jee'), ('series_analysis', '/series/all-india-jee/analysis'),
                                                 ('my_tests', '/my-tests'), ('practice', '/practice'), ('score200', '/score-200'), ('profile', '/profile'), ('guides', '/guides')],
                                     'owner': [('sa_' + (t or 'home').replace('-', '_'), '/super-admin/' + t) for t in sa] + [('mt_' + t, '/super-admin/matched?tab=' + t) for t in mt]}.get(who, [])
                        elif os.environ.get('P18'):  # Phase 18: screens with JS / SVG / chart colours
                            pages = {'student': [('home', '/home'), ('mission', '/mission'), ('rank', '/rank'), ('result', f'/results/{aid}'), ('analysis', f'/series/all-india-jee/analysis/{aid}'),
                                                 ('series_analysis', '/series/all-india-jee/analysis'), ('score200', '/score-200'), ('series_hub', '/series/all-india-jee'), ('my_tests', '/my-tests'), ('exams', '/exams')],
                                     'owner': [('sa_matched', '/super-admin/matched'), ('sa_score_200', '/super-admin/score-200'), ('sa_levels', '/super-admin/levels'), ('sa_library', '/super-admin/library')]}.get(who, [])
                        elif os.environ.get('P17'):  # Phase 17: every Super Admin tab and every Matched tab
                            sa = ['', 'fix', 'reports', 'upload', 'library', 'students', 'team', 'choice', 'high-chance', 'solution', 'guides', 'matched', 'levels', 'final-check', 'score-200']
                            mt = ['upload', 'mocks', 'review', 'cards', 'papers', 'students', 'yaad', 'bank', 'january', 'exams', 'issues', 'settings']
                            pages = {'owner': [('sa_' + (t or 'home').replace('-', '_'), '/super-admin/' + t) for t in sa] + [('mt_' + t, '/super-admin/matched?tab=' + t) for t in mt]}.get(who, [])
                        elif os.environ.get('P161'):  # Phase 16.1: the glass screens
                            pages = {'out': [('landing', '/'), ('owner_login', '/owner-login')], 'owner': [('super_admin', '/super-admin')],
                                     'student': [('home', '/home'), ('exams_hub', '/exams'), ('series_hub', '/series/all-india-jee'), ('instructions', f'/sets/{sid}'), ('result', f'/results/{aid}')]}.get(who, [])
                        elif os.environ.get('P16'):  # Phase 16: the paper and practice screens only
                            aid2 = None
                            if who == 'student':
                                aid2 = await pg.evaluate("""async (sid) => { const r = await fetch(`/api/sets/${sid}/start`, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({start_key: crypto.randomUUID()}), credentials: 'include'}); const j = await r.json(); return j.data && j.data.id; }""", sid)
                            pages = {'out': [('login', '/login'), ('signup', '/signup'), ('privacy', '/privacy'), ('contact', '/contact'), ('accessibility', '/accessibility')],
                                     'student': [('instructions', f'/sets/{sid}'), ('player', f'/attempts/{aid2}'), ('result', f'/results/{aid}'), ('analysis', f'/series/all-india-jee/analysis/{aid}'), ('misfire', '/misfire'),
                                                 ('my_tests', '/my-tests'), ('choice', '/choice'), ('high_chance', '/high-chance'), ('score200', '/score-200'), ('test_pass', '/test-pass'), ('matched', '/matched'),
                                                 ('chapters', '/exams/jee-main/chapters'), ('competitions', '/competitions'), ('profile', '/profile')]}.get(who, [])
                        if os.environ.get('P17_ONLY'):
                            pages = [x for x in pages if x[0] in os.environ['P17_ONLY'].split(',')]
                        for name, path in pages:
                            key = f'{name}__{width}__{theme}__x{dpr}'
                            if name == 'series_analysis':  # Phase 18: four-subject TEST series picture (the bridge paper has three subjects and no series days)
                                await ctx.route('**/api/series/*/history?page=*', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(P18_HISTORY)))
                                await ctx.route('**/api/series/*/insights', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(P18_INSIGHTS)))
                            for _try in range(4):  # Phase 17: a bot-check page or a half-loaded tab is retried, not measured
                                sizes.clear()
                                await pg.goto(BASE + path, wait_until='domcontentloaded')
                                try:
                                    await pg.wait_for_load_state('networkidle', timeout=12000)
                                except Exception:  # noqa: BLE001
                                    pass
                                await pg.wait_for_timeout(700 + 1500 * _try)
                                res[key] = await pg.evaluate(MEASURE)
                                if os.environ.get('P19') and (res[key].get('contrast') or {}).get('nlow'):  # pixel check of each low text: hide all text, sample the real ground under its box
                                    tag = await pg.add_style_tag(content='*{color:transparent!important;text-shadow:none!important;caret-color:transparent!important}')
                                    for i, l in enumerate(res[key]['contrast']['low']):
                                        x, y, w, h = l[5]; bb = {'x': x, 'y': y, 'width': w, 'height': h}
                                        if w < 2 or h < 2 or y < 0 or y + h > pg.viewport_size['height']:
                                            l.append(None); continue
                                        from PIL import Image as _I
                                        import io as _io
                                        im = _I.open(_io.BytesIO(await pg.screenshot(clip=bb))).convert('RGB'); px = sorted(im.getdata(), key=sum)
                                        g = px[len(px) // 2]; fg = [float(x) for x in re.findall(r'[\d.]+', l[1])[:3]]
                                        fg = [v * 255 if 'srgb' in l[1] else v for v in fg]
                                        lf = lambda c: sum(w * ((v / 255) / 12.92 if v / 255 <= 0.03928 else (((v / 255) + 0.055) / 1.055) ** 2.4) for w, v in zip((0.2126, 0.7152, 0.0722), c))
                                        a, b2 = lf(fg), lf(g); l.append(round((max(a, b2) + 0.05) / (min(a, b2) + 0.05), 2))
                                    await tag.evaluate('t => t.remove()')
                                t = res[key].get('text')
                                if t is None or ('security verification' not in t and 'This service is busy' not in t and len(t) > 400):
                                    break
                            if os.environ.get('P19_FOCUS') and width == 1440:  # Tab through the page; every focused control must show a ring (outline or a box-shadow it did not have)
                                seen, rows = set(), []
                                await pg.evaluate("document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0)")
                                for _ in range(int(os.environ.get('P19_TABS', '45'))):
                                    await pg.keyboard.press('Tab'); await pg.wait_for_timeout(60)
                                    f = await pg.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body) return null;
                                      const c = getComputedStyle(e), id = e.getAttribute('data-testid') || (e.tagName + '.' + (e.className.toString() || '').slice(0, 30));
                                      const fo = c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) >= 1 && !/, 0\\)$/.test(c.outlineColor) ? c.outlineStyle + c.outlineWidth + c.outlineColor : '', fs = c.boxShadow, fb = c.borderColor;
                                      e.blur(); const r0 = getComputedStyle(e), ro = r0.outlineStyle !== 'none' && parseFloat(r0.outlineWidth) >= 1 ? r0.outlineStyle + r0.outlineWidth + r0.outlineColor : '', rs = r0.boxShadow, rb = r0.borderColor; e.focus();
                                      const ring = (fo && fo !== ro) || (fs !== 'none' && fs !== rs) || (fb !== rb);
                                      const num = x => (x.match(/[\\d.]+/g) || []).map(Number), L = v => { const f = u => { u /= 255; return u <= 0.03928 ? u / 12.92 : Math.pow((u + 0.055) / 1.055, 2.4); }; return 0.2126 * f(v[0]) + 0.7152 * f(v[1]) + 0.0722 * f(v[2]); };
                                      let g = e.parentElement, bg = null; while (g && !bg) { const q = getComputedStyle(g), m = (q.backgroundImage.match(/rgba?\\([^)]*\\)/) || [])[0];
                                        const b = num(q.backgroundColor); if (b.length >= 3 && (b[3] === undefined || b[3] > 0.9)) bg = b; else if (m && (num(m)[3] === undefined || num(m)[3] > 0.9)) bg = num(m); g = g.parentElement; }
                                      const oc = num(c.outlineColor), hs = (c.boxShadow.match(/rgba?\\([^)]*\\)/) || [])[0], halo = hs && num(hs), cr = (a, b) => (Math.max(L(a), L(b)) + 0.05) / (Math.min(L(a), L(b)) + 0.05);
                                      const rr = bg && oc.length >= 3 ? Math.max(cr(oc, bg), halo && halo.length >= 3 && (halo[3] === undefined || halo[3] > 0.9) ? cr(oc, halo) : 0) : null;
                                      return [id, ring, c.outlineStyle + ' ' + c.outlineWidth + ' ' + c.outlineColor, c.boxShadow.slice(0, 60), rr && Math.round(rr * 100) / 100]; }""")
                                    if not f or f[0] in seen:
                                        continue
                                    if f[1] and f[4] is not None and f[4] < 3:  # DOM guess is low: read the ring on real pixels (ring band 3-4 px outside the box vs 8-9 px outside and the 1 px halo)
                                        bb = await pg.evaluate("() => { document.activeElement.scrollIntoView({block: 'center'}); const r = document.activeElement.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
                                        await pg.wait_for_timeout(150)
                                        x, y, w, h = bb
                                        if x > 12 and y > 12 and y + h + 12 < pg.viewport_size['height']:
                                            from PIL import Image as _I
                                            import io as _io
                                            im = _I.open(_io.BytesIO(await pg.screenshot(clip={'x': x - 12, 'y': y - 12, 'width': w + 24, 'height': h + 24}))).convert('RGB')
                                            band = lambda d: sorted([im.getpixel((12 + int(w / 2), 12 - d)), im.getpixel((12 + int(w / 2), 12 + int(h) + d - 1)), im.getpixel((12 - d, 12 + int(h / 2))), im.getpixel((12 + int(w) + d - 1, 12 + int(h / 2)))], key=sum)[1]
                                            lf = lambda c: sum(k * ((v / 255) / 12.92 if v / 255 <= 0.03928 else (((v / 255) + 0.055) / 1.055) ** 2.4) for k, v in zip((0.2126, 0.7152, 0.0722), c))
                                            cr = lambda a, b: (max(lf(a), lf(b)) + 0.05) / (min(lf(a), lf(b)) + 0.05)
                                            ring, out, halo = band(4), band(10), band(1)
                                            im.save(f'/root/p2/ring_{f[0][:30]}_{theme}.png')
                                            inset, inner = band(-1), band(-8)  # a ring drawn just inside the edge (outline-offset -4 px)
                                            f[4] = round(max(cr(ring, out), cr(ring, halo), cr(inset, inner)), 2); f.append(['pixel', ring, out, halo, inset, inner])
                                    seen.add(f[0]); rows.append(f)
                                res[key]['focus'] = {'controls': len(rows), 'no_ring': [r for r in rows if not r[1]], 'ring_low': [r for r in rows if r[1] and r[4] is not None and r[4] < 3]}
                                if name == 'result' and theme == 'light':  # print styles of the report page (pocket U)
                                    await pg.emulate_media(media='print'); await pg.wait_for_timeout(300)
                                    res[key]['print'] = await pg.evaluate("() => ({hidden: ['header', '.bottom-tabs', '[data-testid=theme-toggle]'].map(q => { const e = document.querySelector(q); return [q, e ? getComputedStyle(e).display : 'absent']; }), ground: getComputedStyle(document.body).backgroundColor, ink: getComputedStyle(document.body).color})")
                                    await pg.screenshot(path='/root/p2/p19_print_result.jpg', quality=50, type='jpeg', full_page=False); await pg.emulate_media(media='screen')
                            if os.environ.get('P18') and theme == 'light' and width == 1440:  # Phase 18: charts recolour on a theme switch, no reload
                                PAINT = """() => [...document.querySelectorAll('main svg *, .si-row i, .si-bar, .recharts-surface *')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; }).slice(0, 400)
                                  .map(e => { const c = getComputedStyle(e); return [e.tagName, c.stroke, c.fill, c.backgroundColor].join('|'); })"""
                                a1 = await pg.evaluate(PAINT); n0 = await pg.evaluate('performance.getEntriesByType("navigation").length + ":" + location.href')
                                await pg.click('[data-testid="theme-toggle"]'); await pg.wait_for_timeout(500)
                                a2 = await pg.evaluate(PAINT); n1 = await pg.evaluate('performance.getEntriesByType("navigation").length + ":" + location.href')
                                res[key]['toggle'] = {'painted': len(a1), 'changed': sum(x != y for x, y in zip(a1, a2)), 'same_page': n0 == n1,
                                                      'dark_now': await pg.evaluate("document.documentElement.classList.contains('dark')"),
                                                      'subject_swatches': await pg.evaluate("[...document.querySelectorAll('.si-row i')].map(e => getComputedStyle(e).backgroundColor)")}
                                await pg.click('[data-testid="theme-toggle"]'); await pg.wait_for_timeout(300)
                            if os.environ.get('P161') and width == 390:  # Phase 16.1: frame time while scrolling, 4x CPU throttle
                                cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
                                res[key]['frames'] = await pg.evaluate("""() => new Promise(done => { const d = []; let last = performance.now(), t0 = last; const H = document.documentElement.scrollHeight;
                                  const step = now => { d.push(now - last); last = now; window.scrollTo(0, ((now - t0) / 3000) * Math.min(H, 4000)); if (now - t0 < 3000) requestAnimationFrame(step); else { d.shift(); d.sort((a, b) => a - b); done({n: d.length, p50: d[Math.floor(d.length * .5)], p95: d[Math.floor(d.length * .95)], max: d[d.length - 1]}); } };
                                  requestAnimationFrame(step); })""")
                                await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1}); await pg.evaluate('window.scrollTo(0, 0)')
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
