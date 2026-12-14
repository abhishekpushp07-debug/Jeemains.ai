"""TEST-ONLY iteration 316: JEELIVE screen atlas for the NEET Life guide. Every page and the main clicks, phone (390, x2) + laptop (1440),
against the preview frontend with /api routed to one isolated test bridge at a time ("worlds" below; their DBs are throw-away, fake people).
For each world: start its bridge, crawl the app's own links per role (one page per route shape), screenshot each page on both sizes,
press every tab on it, then run the world's curated click flows. Output: /app/memory/neet_life_guide/screens/<world>/NNN-<slug>-<size>.jpg
and one line per shot in screens/manifest.jsonl. JEELIVE code is not touched.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/screens316.py <world>   (worlds: see WORLDS)
"""
import asyncio
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
OUT = Path('/app/memory/neet_life_guide/screens')
SIZES = {'phone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True),
         'laptop': dict(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)}
DENY = re.compile(r'^/(attempts/|logout)|play\.google|^/api/')
MAX_PAGES = int(os.environ.get('MAX_PAGES', '70'))
SHOT_H = 5200  # tallest full-page shot kept (px, CSS)


def shape(path):
    """One page per route shape: ids and day numbers become :id."""
    segs = [(':id' if re.fullmatch(r'[0-9a-f]{24}|[0-9a-f-]{32,36}|\d+|[A-Za-z0-9_-]*\d[A-Za-z0-9_-]{5,}', s) else s) for s in path.split('/')]
    return '/'.join(segs)


class Atlas:
    def __init__(self, world, port, cookies):
        self.world, self.port, self.cookies = world, port, cookies
        self.dir = OUT / world; self.dir.mkdir(parents=True, exist_ok=True)
        self.n = 0
        self.flow_base = {}
        self.man = open(OUT / 'manifest.jsonl', 'a')
        self.seen = set()

    async def open(self, pw, role, size, ua=None):
        br = await pw.chromium.launch()
        ctx = await br.new_context(**SIZES[size], **({'user_agent': ua} if ua else {}))
        if role:
            await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in self.cookies[role].items()])
        page = await ctx.new_page()
        page.set_default_timeout(10000)
        api = f'http://127.0.0.1:{self.port}'

        async def handler(route):
            req = route.request
            hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
            hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
            try:
                await route.fulfill(response=await route.fetch(url=req.url.replace(BASE, api), headers=hd, timeout=60000))
            except Exception:  # noqa: BLE001
                await route.abort()
        await page.route('**/api/**', handler)
        await ctx.route(re.compile(r'https://play\.google\.com/.*'), lambda r: r.fulfill(status=200, body='<h1>Google Play</h1>', content_type='text/html'))
        return br, ctx, page

    async def settle(self, page, ms=1600):
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        await page.wait_for_timeout(ms)
        for _ in range(12):  # wait out "Loading…" placeholders
            busy = await page.evaluate("() => /Loading|Khul raha|Opening/i.test((document.querySelector('main')||document.body).innerText.slice(0,300))")
            if not busy:
                break
            await page.wait_for_timeout(700)

    async def shot(self, page, size, num, slug, title, role, full=True):
        f = self.dir / f'{num}-{slug}-{size}.jpg'
        try:
            h = await page.evaluate('() => document.documentElement.scrollHeight')
            vp = page.viewport_size
            clip = {'x': 0, 'y': 0, 'width': vp['width'], 'height': min(h, SHOT_H)} if full and h > vp['height'] else None
            await page.screenshot(path=str(f), type='jpeg', quality=58, full_page=bool(clip), clip=clip, animations='disabled')
            err = await page.evaluate("() => { const t=(document.querySelector('main')||document.body).innerText; const m=t.match(/.{0,50}(Something went wrong|Page not found|Could not load|failed to load).{0,50}/is); return m ? m[0].replace(/\\s+/g,' ') : '' }")
        except Exception as e:  # noqa: BLE001
            err = 'SHOT FAILED ' + repr(e)[:120]
        url = page.url.replace(BASE, '')
        self.man.write(json.dumps({'world': self.world, 'n': num, 'size': size, 'role': role or 'signed-out', 'slug': slug, 'title': title,
                                   'url': url, 'file': str(f.relative_to(OUT)), 'warn': err}) + '\n'); self.man.flush()
        print(('WARN ' if err else 'SHOT ') + f'{num} {size} {slug} {url[:70]} {err[:80]}', flush=True)

    def step(self):
        self.n += 1
        return f'{self.n:03d}'

    async def crawl(self, pw, role, starts, only=None):
        """Follow the app's own links (laptop size) and return one URL per route shape, in visiting order."""
        br, ctx, page = await self.open(pw, role, 'laptop')
        queue, found = list(starts), []
        try:
            while queue and len(found) < MAX_PAGES:
                u = queue.pop(0); key = shape(u.split('?')[0]) + ('?' + u.split('?')[1].split('&')[0] if '?' in u and re.search(r'[?&](tab|tool|step)=', u) else '')
                if key in self.seen or DENY.search(u) or (only and u not in starts and not re.search(only, u)):
                    continue
                self.seen.add(key)
                try:
                    await page.goto(BASE + u); await self.settle(page, 1200)
                except Exception:  # noqa: BLE001
                    continue
                here = page.url.replace(BASE, '')
                if here.split('?')[0] != u.split('?')[0] and shape(here.split('?')[0]) in self.seen:
                    continue
                found.append(u)
                hrefs = await page.evaluate("() => [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')).filter(h => h && h.startsWith('/'))")
                for h in hrefs:
                    if not DENY.search(h) and h not in queue:
                        queue.append(h)
        finally:
            await br.close()
        return found

    async def pages(self, pw, role, urls, tabs=True, sizes=tuple(SIZES), ua=None):
        start = self.n
        for size in sizes:
            br, ctx, page = await self.open(pw, role, size, ua)
            try:
                for i, u in enumerate(urls):
                    num = f'{start + i + 1:03d}'
                    try:
                        await page.goto(BASE + u); await self.settle(page)
                    except Exception as e:  # noqa: BLE001
                        print('GOTO FAIL', u, repr(e)[:120], flush=True); continue
                    slug = re.sub(r'[^a-z0-9]+', '-', (shape(u.split('?')[0]) + ('-' + u.split('?')[1] if '?' in u else '')).lower()).strip('-')[:60] or 'root'
                    await self.shot(page, size, num, slug, f'Page {u}', role)
                    if tabs:
                        await self.press_tabs(page, size, num, slug, role)
            finally:
                await br.close()
        self.n = start + len(urls)

    async def press_tabs(self, page, size, num, slug, role):
        tabs = page.locator('main [role="tab"]')
        k = await tabs.count()
        for j in range(min(k, 6)):
            t = tabs.nth(j)
            try:
                if await t.get_attribute('aria-selected') == 'true' or not await t.is_visible():
                    continue
                name = re.sub(r'[^a-z0-9]+', '-', ((await t.inner_text()) or f'tab{j}').lower()).strip('-')[:24]
                await t.click(); await self.settle(page, 900)
                await self.shot(page, size, f'{num}.{j}', f'{slug}--tab-{name}', f'Tab "{name}" on {page.url.replace(BASE, "")}', role)
            except Exception:  # noqa: BLE001
                continue


async def ids(port, cookies, role, paths):
    c = httpx.AsyncClient(base_url=f'http://127.0.0.1:{port}', headers={'Origin': BASE, 'cookie': '; '.join(f'{k}={v}' for k, v in cookies[role].items())}, timeout=60)
    out = {}
    for k, p in paths.items():
        try:
            r = await c.get(p); out[k] = r.json() if r.status_code == 200 else None
        except Exception:  # noqa: BLE001
            out[k] = None
    await c.aclose()
    return out


# ---------- worlds ----------
WORLDS = {
    '305': dict(bridge=['python', 'tests/pockets_bridge305.py', '1500'], json='/root/p2/uibridge305/bridge.json', port=8805,
                log='/root/p2/screens316_b305.log'),
    '227': dict(bridge=['python', 'tests/series_hub_bridge227.py', '1500'], json='/tmp/uibridge227/bridge.json', port=8775,
                log='/root/p2/screens316_b227.log'),
    '291': dict(bridge=['python', 'tests/c11_bridge291.py', '1500'], json='/root/p2/uibridge291/bridge.json', port=8801,
                log='/root/p2/screens316_b291.log'),
    '277': dict(bridge=['python', 'tests/hc_bridge277.py', '1500'], json='/root/p2/uibridge277/bridge.json', port=8797,
                log='/root/p2/screens316_b277.log'),
    '306': dict(bridge=['python', 'tests/t200_bridge306.py', '1800'], json='/tmp/uibridge306/bridge.json', port=8806,
                log='/root/p2/screens316_b306.log'),
    '309': dict(bridge=['python', 'tests/tp_bridge309.py', '1500'], json='/tmp/uibridge309/bridge.json', port=8809,
                log='/root/p2/screens316_b309.log'),
    '314': dict(bridge=['python', 'tests/af_bridge314.py', '1500'], json='/tmp/uibridge314/bridge.json', port=8814,
                log='/root/p2/screens316_b314.log'),
    '207': dict(bridge=['python', 'tests/cut_bridge210.py', '1500'], json='/tmp/uibridge210/bridge.json', port=8772,
                log='/root/p2/screens316_b207.log', env={'BRIDGE_OUT': '/tmp/uibridge210', 'BRIDGE_PORT': '8772'}),
}
ANDROID = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
WORLDS['neet'] = {**WORLDS['305'], 'log': '/root/p2/screens316_bneet.log'}
WORLDS['207u'] = {**WORLDS['207'], 'log': '/root/p2/screens316_b207u.log'}
WORLDS['305f'] = {**WORLDS['305'], 'log': '/root/p2/screens316_b305f.log'}
WORLDS['gaps'] = {**WORLDS['207'], 'log': '/root/p2/screens316_bgaps.log'}
WORLDS['preview'] = {**WORLDS['207'], 'log': '/root/p2/screens316_bpreview.log'}
WORLDS['write'] = {**WORLDS['207'], 'log': '/root/p2/screens316_bwrite.log'}


def start_bridge(w):
    cfg = WORLDS[w]
    Path(cfg['json']).unlink(missing_ok=True)
    p = subprocess.Popen(cfg['bridge'], cwd='/app/backend', stdout=open(cfg['log'], 'w'), stderr=subprocess.STDOUT, start_new_session=True,
                         env={**os.environ, **cfg.get('env', {})})
    t = time.time()
    while time.time() - t < 900:
        if Path(cfg['json']).exists() and 'READY' in Path(cfg['log']).read_text(errors='ignore'):
            return p
        if p.poll() is not None:
            raise SystemExit('bridge died: ' + Path(cfg['log']).read_text(errors='ignore')[-800:])
        time.sleep(2)
    raise SystemExit('bridge not ready')


async def world_305(a, pw, B):
    # signed out: the public pages
    pub = ['/', '/login', '/signup', '/forgot-pin', '/owner-login', '/privacy', '/delete-account', '/accessibility', '/no-such-page']
    await a.pages(pw, None, pub, tabs=False)
    # the student's whole website, by its own links
    stu = await a.crawl(pw, 'student', ['/home', '/series/all-india-jee', '/series/all-india-jee?tab=archive', '/exams', '/exams/jee-main',
                                         '/rank', '/my-tests', '/profile', '/mission', '/misfire', '/choice', '/high-chance', '/score-200',
                                         '/matched', '/test-pass', '/saved-drafts', '/exams/jee-main/pyq', '/exams/jee-main/jan-2027',
                                         f"/results/{B['pyq_attempt']}", f"/results/{B['set_attempt']}", f"/results/{B['cset_attempt']}",
                                         f"/series/all-india-jee/analysis/{B['set_attempt']}", '/series/all-india-jee/analysis'])
    print('STUDENT PAGES', len(stu), stu, flush=True)
    await a.pages(pw, 'student', stu)
    own = await a.crawl(pw, 'owner', ['/super-admin', '/super-admin/upload', '/super-admin/library', '/super-admin/exam/jee-main',
                                       '/super-admin/fix', '/super-admin/reports', '/super-admin/students', '/super-admin/team',
                                       '/super-admin/choice', '/super-admin/high-chance', '/super-admin/matched', '/super-admin/levels',
                                       '/super-admin/final-check', '/super-admin/score-200', '/super-admin/uploads', '/studio', '/book-series',
                                       '/competitions'])
    print('OWNER PAGES', len(own), own, flush=True)
    await a.pages(pw, 'owner', own)


async def flow(a, pw, role, size, steps, title, ua=None):
    """Curated clicks: steps = [(slug, caption, action)]; action(page, T) is awaited; one shot after each step.
    A flow keeps the same numbers on every size; a failed step leaves its number empty."""
    base = a.flow_base.setdefault(title, a.n)
    a.n = max(a.n, base + len(steps))
    br, ctx, page = await a.open(pw, role, size, ua)
    T = page.get_by_test_id
    try:
        for i, (slug, caption, act) in enumerate(steps):
            num = f'{base + i + 1:03d}'
            try:
                await act(page, T); await a.settle(page, 1200)
            except Exception as e:  # noqa: BLE001
                print('STEP FAIL', title, size, slug, repr(e)[:160], flush=True); continue
            await a.shot(page, size, num, slug, f'{title}: {caption}', role, full=False)
    finally:
        await br.close()


def go(u):
    return lambda p, T: p.goto(BASE + u)


def tap(tid):
    return lambda p, T: T(tid).first.click()


async def world_227(a, pw, B):
    att = next(iter(B['attempts'].values())) if isinstance(B['attempts'], dict) else B['attempts'][0]
    await a.pages(pw, 'hero', ['/series/all-india-jee', '/series/all-india-jee?tab=archive', '/series/all-india-jee/analysis',
                               f'/series/all-india-jee/analysis/{att}', f'/results/{att}'])


async def player_flow(a, pw, set_id):
    """The student's paper, from its page to the result, one picture after every click (needs a startable, machine-cut paper)."""
    opt = '[data-testid^="player-option-"]:not([data-testid*="label"]):not([data-testid*="math"])'
    confirm = '[role="alertdialog"] button, [role="dialog"] button'
    for size in SIZES:
        await flow(a, pw, 'student', size, [
            ('paper-before-start', 'The paper before Start (rules, marks, time)', go(f'/sets/{set_id}')),
            ('get-ready', 'Start pressed: the get-ready screen', tap('set-preflight-start-button')),
            ('player-first-question', 'Begin pressed: the first question', tap('get-ready-begin')),
            ('player-option-chosen', 'An option tapped', lambda p, T: p.locator(opt).first.click()),
            ('player-marked-review', 'Mark for review pressed', tap('player-mark-review-toggle')),
            ('player-next-question', 'Next pressed', tap('player-next')),
            ('player-question-palette', 'Question palette opened', tap('player-navigator-toggle')),
            ('player-palette-closed', 'Palette closed', lambda p, T: p.keyboard.press('Escape')),
            ('player-submit-dialog', 'Submit pressed: the confirm box', tap('player-submit-button')),
            ('result-after-submit', 'Confirmed: the result page', lambda p, T: p.locator(confirm).filter(has_text=re.compile('submit', re.I)).last.click()),
        ], 'Paper: Start to result')


async def world_291(a, pw, B):
    stu = await a.crawl(pw, 'student', ['/home', '/rank', '/rank?tool=college', '/rank?tool=dream', '/rank?tool=cutoff', '/rank?tool=advanced',
                                         '/rank?tool=wbjee', '/matched', '/misfire'], only=r'^/(rank|matched|misfire)')
    await a.pages(pw, 'student', stu)
    await a.pages(pw, 'owner', await a.crawl(pw, 'owner', ['/super-admin/matched', '/super-admin/levels'], only=r'^/super-admin/(matched|levels)'))


async def world_277(a, pw, B):
    await a.pages(pw, 'student', await a.crawl(pw, 'student', ['/high-chance'], only=r'^/high-chance'))
    await a.pages(pw, 'owner', await a.crawl(pw, 'owner', ['/super-admin/high-chance'], only=r'^/super-admin/high-chance'))


async def world_306(a, pw, B):
    await a.pages(pw, 'student', await a.crawl(pw, 'student', ['/score-200', '/score-200/bloodline', '/score-200/wingfire'], only=r'^/(score-200|sets|results)'))
    await a.pages(pw, 'owner', await a.crawl(pw, 'owner', ['/super-admin/score-200'], only=r'^/super-admin/score-200'))


async def world_309(a, pw, B):
    await a.pages(pw, 'student', await a.crawl(pw, 'student', ['/test-pass'], only=r'^/(test-pass|sets|results)'))
    await a.pages(pw, 'owner', ['/super-admin/students'])


async def world_314(a, pw, B):
    urls = ['/home', '/rank', '/series/all-india-jee', '/exams/jee-main/pyq', '/score-200', '/exams/jee-main/jan-2027', '/choice', '/login']
    await a.pages(pw, None, urls, tabs=False, sizes=('phone',), ua=ANDROID)


async def world_207(a, pw, B):
    F = B['f']
    await player_flow(a, pw, F['live_set'])
    await a.pages(pw, 'student', [f"/results/{F['done_attempt']}"])
    type_url = f"/super-admin/exam/{F['slug']}/{F['chapters']}"
    await upload_flow(a, pw, type_url)
    await a.pages(pw, 'owner', await a.crawl(pw, 'owner', [type_url, '/super-admin/upload', '/super-admin/fix', '/super-admin/library'],
                                             only=r'^/super-admin/(upload|fix|library|exam|write|chapters|reports|final-check)'))


async def world_207u(a, pw, B):
    F = B['f']
    await upload_flow(a, pw, f"/super-admin/exam/{F['slug']}/{F['chapters']}")


async def upload_flow(a, pw, type_url):
    pdf = '/app/data/chapter50/physics.pdf'

    async def pick(p, T):
        await p.set_input_files('[data-testid="upload-main-input"]', pdf)

    async def subject(p, T):
        await T('upload-subject').click(); await p.wait_for_timeout(300); await T('upload-subject-physics').click(force=True)

    async def sending(p, T):
        await T('upload-send').click(); await p.wait_for_timeout(2500)

    async def done(p, T):
        await p.wait_for_selector('[data-testid="upload-dialog"]', state='hidden', timeout=150000)

    async def book(p, T):
        row = p.locator('li[data-testid^="type-upload-"]').filter(has_text=re.compile('physics', re.I)).first
        await row.locator('a').first.click(); await p.wait_for_url(re.compile(r'/super-admin/(chapters/|upload\?book=)'), timeout=20000)

    async def later(p, T):
        await p.wait_for_timeout(30000); await p.reload()

    for size in SIZES:
        await flow(a, pw, 'owner', size, [
            ('chapter-wise-type', 'Super Admin: JEE Main chapter-wise type page', go(type_url)),
            ('upload-dialog', 'Upload PDF pressed', tap('type-upload-pdf')),
            ('upload-file-chosen', 'PDF chosen', pick),
            ('upload-subject', 'Subject chosen (Physics)', subject),
            ('upload-rights', 'Rights box ticked', lambda p, T: p.check('[data-testid="upload-rights"]')),
            ('upload-sending', 'Send pressed: the progress inside the box', sending),
            ('upload-done', 'Upload done: the box closes, the new upload is in the list', done),
            ('book-page', 'The upload\'s Chapters page: where each chapter starts', book),
            ('book-later', 'The same page a little later', later),
        ], 'Upload machine: PDF to questions')


async def world_305f(a, pw, B):
    """Re-shoot world 305's warned pictures (same number, name, role, size) after the fixture fix."""
    a.world, a.dir = '305', OUT / '305'
    p = OUT / 'manifest.jsonl'
    rows = [json.loads(x) for x in open(p)]
    bad = [r for r in rows if r['world'] == '305' and r.get('warn')]
    p.write_text(''.join(json.dumps(r) + '\n' for r in rows if r not in bad))
    for r in bad:
        role = None if r['role'] == 'signed-out' else r['role']
        slug = Path(r['file']).stem[len(r['n']) + 1:-len(r['size']) - 1]
        br, ctx, page = await a.open(pw, role, r['size'])
        try:
            await page.goto(BASE + r['url']); await a.settle(page, 1500)
            await a.shot(page, r['size'], r['n'], slug, r['title'], role)
        finally:
            await br.close()


async def world_gaps(a, pw, B):
    """Routes the other worlds did not reach: older student pages, Studio, upload repair, a shared preview link."""
    F = B['f']
    await a.pages(pw, 'student', ['/exams', f"/exams/{F['slug']}/mocks", '/book-series'])
    await a.pages(pw, 'owner', ['/studio', f"/studio/{F['live_set']}", f"/studio/chapter-books/{F['boxed'][0]}",
                                f"/super-admin/upload?book={F['held'][0]}", f"/super-admin/upload?book={F['draft'][0]}"])
    await world_preview(a, pw, B)


async def world_preview(a, pw, B):
    """An owner makes a section preview link; a signed-out visitor opens it."""
    F = B['f']
    br, ctx, page = await a.open(pw, 'owner', 'laptop')
    try:
        await page.goto(BASE + '/super-admin'); await a.settle(page)
        tok = await page.evaluate("""async s => { const r = await fetch('/api/admin/catalog/sections/' + s + '/preview-link',
            {method: 'POST', credentials: 'include', headers: {'Content-Type': 'application/json'}}); return r.ok ? ((await r.json()).data || {}).token : 'ERR ' + r.status }""", F['section'])
    finally:
        await br.close()
    print('preview token', str(tok)[:10], flush=True)
    if tok and not str(tok).startswith('ERR'):
        await a.pages(pw, None, [f'/preview/s/{tok}'], tabs=False)


async def world_write(a, pw, B):
    """Writing a mock by hand: the Write box, then the editor."""
    F = B['f']
    type_url = f"/super-admin/exam/{F['slug']}/{F['section']}"

    async def box(p, T):
        await T('type-write').click(); await T('write-dialog').wait_for(timeout=20000)

    async def named(p, T):
        await T('write-title').fill(f"TEST Mock {p.viewport_size['width']}")

    async def editor(p, T):
        await T('write-create').click(); await p.wait_for_url(re.compile(r'/super-admin/write/'), timeout=30000); await a.settle(p, 1500)
    for size in SIZES:
        await flow(a, pw, 'owner', size, [
            ('type-page', 'A mock-wise type page (Upload, Write, the mock list)', go(type_url)),
            ('write-box', 'Write: the box that starts a hand-written mock', box),
            ('write-named', 'The mock gets its name', named),
            ('write-editor', 'The editor: add questions one by one or paste a full paper', editor),
        ], 'Write a mock by hand')


async def world_neet(a, pw, B):
    """Three NEET Life Home colour designs (07_theme_designs.json) painted over JEELIVE's Home in the browser only."""
    d = json.load(open('/app/memory/neet_life_guide/07_theme_designs_final.json'))['designs']
    words = """() => {
      const swap = [[/JEELIVE\\.AI|Jeelive\\.ai|JEELIVE/g, 'NEET Life'], [/JEE Main/g, 'NEET UG'], [/\\bJEE\\b/g, 'NEET'], [/Mathematics|Maths/g, 'Biology']];
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n; (n = w.nextNode());) { let t = n.nodeValue; swap.forEach(([r, s]) => { t = t.replace(r, s); }); if (t !== n.nodeValue) n.nodeValue = t; }
      document.querySelectorAll('a.official-brand').forEach(l => { l.innerHTML = '<span style="font:800 23px/1 Figtree,sans-serif;letter-spacing:-.02em;color:var(--blue)">NEET</span><span style="font:800 23px/1 Figtree,sans-serif;letter-spacing:-.02em;color:var(--ink)">&nbsp;Life</span>'; });
      const card = document.querySelector('[data-testid="series-feature-card"]');
      if (card) { const w2 = document.createTreeWalker(card, NodeFilter.SHOW_TEXT); for (let n; (n = w2.nextNode());) { if (n.nodeValue.trim() === '75') n.nodeValue = '180'; } }
    }"""
    for i, (key, v) in enumerate(d.items(), 1):
        css = ':root.light{' + ''.join(f'{k}:{x};' for k, x in v['css_variables'].items()) + '}'
        fd, tb = v['feature_dark'], v['bottom_tab_bar']
        css += (f".feature-dark{{--feature-bg:{fd['background']}!important;--text-muted:{fd['muted_text']};}}"
                f".feature-dark [data-testid='series-feature-cta'],.feature-dark .btn-primary{{background:{fd['cta_background']}!important;color:{fd['cta_text']}!important;}}"
                f".bottom-tabs{{background:{tb['background']}!important;border-top:{tb.get('border_top', 'none')}!important;}}"
                f".bottom-tab{{color:{tb['inactive_color']}!important;}}.bottom-tab.active,.bottom-tab[aria-current='page']{{color:{tb['active_color']}!important;}}")
        if fd.get('text'):  # a light featured card: dark words on baby pink
            css += (f".feature-dark{{--ink:{fd['text']};--navy:{fd['text']};--text:{fd['text']};--line:{fd['line']};--surface-card:{fd['surface']};"
                    f"--card-alt:{fd['surface']};--brand-text:#8A0618;color:{fd['text']}!important;}}"
                    f".feature-dark *:not([data-testid='series-feature-cta']):not([data-testid='series-feature-cta'] *){{color:inherit;}}")
        css += v.get('extra_css', '')
        for size in SIZES:
            br, ctx, page = await a.open(pw, 'student', size)
            try:
                await page.goto(BASE + '/home'); await a.settle(page, 2200)
                await page.add_style_tag(content=css); await page.evaluate(words); await page.wait_for_timeout(500)
                await a.shot(page, size, f'design-{i}', re.sub(r'[^a-z0-9]+', '-', key.lower()).strip('-')[:40], v['name'], 'student')
            finally:
                await br.close()


async def main(w):
    cfg = WORLDS[w]
    p = start_bridge(w)
    try:
        B = json.load(open(cfg['json']))
        roles = {k: v for k, v in B.items() if isinstance(v, dict) and v and all(isinstance(x, str) for x in v.values())}
        a = Atlas(w, cfg['port'], roles)
        async with async_playwright() as pw:
            await globals()['world_' + w](a, pw, B)
        print('WORLD DONE', w, 'shots', len(list(a.dir.glob('*.jpg'))), flush=True)
    finally:
        os.killpg(p.pid, 2)
        try:
            p.wait(60)
        except Exception:  # noqa: BLE001
            os.killpg(p.pid, 9)


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1]))
