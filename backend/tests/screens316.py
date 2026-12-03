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
        self.man = open(OUT / 'manifest.jsonl', 'a')
        self.seen = set()

    async def open(self, pw, role, size):
        br = await pw.chromium.launch()
        ctx = await br.new_context(**SIZES[size])
        if role:
            await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in self.cookies[role].items()])
        page = await ctx.new_page()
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
            err = await page.evaluate("() => { const t=(document.querySelector('main')||document.body).innerText; return /Something went wrong|Page not found|Could not load|failed to load/i.test(t) ? t.slice(0,160) : '' }")
        except Exception as e:  # noqa: BLE001
            err = 'SHOT FAILED ' + repr(e)[:120]
        url = page.url.replace(BASE, '')
        self.man.write(json.dumps({'world': self.world, 'n': num, 'size': size, 'role': role or 'signed-out', 'slug': slug, 'title': title,
                                   'url': url, 'file': str(f.relative_to(OUT)), 'warn': err}) + '\n'); self.man.flush()
        print(('WARN ' if err else 'SHOT ') + f'{num} {size} {slug} {url[:70]} {err[:80]}', flush=True)

    def step(self):
        self.n += 1
        return f'{self.n:03d}'

    async def crawl(self, pw, role, starts):
        """Follow the app's own links (laptop size) and return one URL per route shape, in visiting order."""
        br, ctx, page = await self.open(pw, role, 'laptop')
        queue, found = list(starts), []
        try:
            while queue and len(found) < MAX_PAGES:
                u = queue.pop(0); key = shape(u.split('?')[0]) + ('?' + u.split('?')[1].split('&')[0] if '?' in u and re.search(r'[?&](tab|tool|step)=', u) else '')
                if key in self.seen or DENY.search(u):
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

    async def pages(self, pw, role, urls, tabs=True):
        start = self.n
        for size in SIZES:
            br, ctx, page = await self.open(pw, role, size)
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
}


def start_bridge(w):
    cfg = WORLDS[w]
    Path(cfg['json']).unlink(missing_ok=True)
    p = subprocess.Popen(cfg['bridge'], cwd='/app/backend', stdout=open(cfg['log'], 'w'), stderr=subprocess.STDOUT, start_new_session=True)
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
