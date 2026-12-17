"""TEST-ONLY Phase 102 M / R / P / U / N / O / V-screens (REQ-629, 635, 636, 639, 640; JRN-551, 557, 558, 560, 561): the preview frontend with
/api/** routed to tests/neet_bridge22.py (a disposable NEET DB with NO content: production-like empty). Run the bridge first:
  cd /app/backend && BRIDGE_OUT=/tmp/w102 BRIDGE_PORT=8794 python -u tests/neet_bridge22.py 900 &   (wait for READY)
  BRIDGE_OUT=/tmp/w102 BRIDGE_PORT=8794 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python ../scripts/neetlive/walk102.py
Student screens at 340 / 390 / 1440: calm Hinglish copy, 0 page / console errors, no sideways overflow. Owner screens (home with
"Ab kya karna hai" + search, Content check, Handbook every section, Upload, Fix, Student Choice, Witcircle) at 390 and 1440: usable, no
overflow, 0 errors. → memory/neetlive/WALK_P102.json, pictures /root/p2/w102_*.png"""
import asyncio, json, os, re, sys
from pathlib import Path
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
SIDE = 'document.documentElement.scrollWidth > document.documentElement.clientWidth + 1'
BROKEN = re.compile(r'\b(undefined|NaN|null|Traceback|Internal Server Error)\b')
STUDENT = [('home', '/home'), ('mock tests', '/exams/neet-ug/mocks'), ('PYQ', '/exams/neet-ug/pyq'), ('chapter-wise', '/exams/neet-ug/chapters'),
           ('Student Choice', '/choice'), ('series', '/series/all-india-neet'), ('leaderboard', '/rank'), ('my tests', '/my-tests')]
OWNER = [('Super Admin home', '/super-admin', 'next-steps'), ('Content check', '/super-admin/content-check', 'content-check-page'),
         ('Handbook', '/super-admin/handbook', 'handbook-page'), ('Master NEET UG (Upload PDF)', '/super-admin/exam/neet-ug', None), ('Fix', '/super-admin/fix', None),
         ('Student Choice settings', '/super-admin/choice', None), ('Witcircle + Wit Card', '/super-admin/witcircle', 'witcard-feed-card')]


async def context(pw, width):
    br = await pw.chromium.launch()
    ctx = await br.new_context(viewport={'width': width, 'height': 900 if width > 500 else 780})

    async def to_bridge(route):
        req = route.request
        if '/api/' not in req.url or not req.url.startswith(BASE):
            return await route.fallback()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd, **({'post_data': req.post_data_buffer} if req.post_data_buffer else {}))
            for h in resp.headers_array:
                if h['name'].lower() == 'set-cookie':
                    n, v = h['value'].split(';', 1)[0].split('=', 1)
                    await ctx.add_cookies([{'name': n.strip(), 'value': v, 'url': BASE}])
            await route.fulfill(response=resp)
        except Exception:  # noqa: BLE001
            await route.abort()
    await ctx.route('**/api/**', to_bridge)
    return br, ctx


async def signin(ctx, path, body):
    pg = await ctx.new_page()
    await pg.goto(BASE + '/about', wait_until='domcontentloaded')
    s = await pg.evaluate("([p, b]) => fetch(p, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(b), credentials: 'include'}).then(r => r.status)", [path, body])
    await pg.close()
    return s


async def visit(ctx, who, name, path, width, wait=None, clicks=()):
    pg = await ctx.new_page(); errors = []
    pg.on('console', lambda m: errors.append(m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)[:160]))
    failed = []
    pg.on('response', lambda r: failed.append(f"{r.status} {r.url.replace(BASE, '')}") if r.status >= 400 else None)
    await pg.goto(BASE + path, wait_until='domcontentloaded', timeout=60000)
    try:
        if wait:
            await pg.wait_for_selector(f'[data-testid="{wait}"]', timeout=25000)
        await pg.wait_for_load_state('networkidle', timeout=12000)
    except Exception:  # noqa: BLE001
        pass
    await pg.wait_for_timeout(800)
    seen = []
    for sel in clicks:
        await pg.locator(f'[data-testid="{sel}"]').click(); await pg.wait_for_timeout(250)
        seen.append(await pg.locator('article').inner_text())
    body = await pg.inner_text('body')
    side = await pg.evaluate(SIDE)
    await pg.screenshot(path=f"/root/p2/w102_{who}_{re.sub(r'[^a-z]+', '-', name.lower())}_{width}.png", full_page=False)
    row = {'who': who, 'screen': name, 'path': path, 'width': width, 'errors': errors, 'sideways': side, 'broken_words': BROKEN.findall(body)[:3], 'chars': len(body.strip()),
           'url': pg.url.replace(BASE, ''), 'found': (await pg.locator(f'[data-testid="{wait}"]').count() > 0) if wait else True, 'sections_read': len(seen), 'failed_requests': failed, **({'text': body[:3000]} if width in (390, 1440) else {})}
    # A 503 {off: true} from a switched-off partner relay is the frozen contract (the page shows its calm off copy); Chrome logs it as a resource error.
    errors = [e for e in errors if not (e.startswith('Failed to load resource') and '503' in e and failed and all(f.startswith('503 /api/witcircle/') for f in failed))]
    row['errors_counted'] = errors
    row['ok'] = not errors and not side and not row['broken_words'] and row['chars'] > 40 and row['found'] and not row['url'].startswith('/login')
    await pg.close()
    return row


async def main():
    out = []
    async with async_playwright() as pw:
        for width in (340, 390, 1440):
            br, ctx = await context(pw, width)
            assert await signin(ctx, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']}) == 200
            for name, path in STUDENT:
                out.append(await visit(ctx, 'student', name, path, width)); print(json.dumps(out[-1])[:300], flush=True)
            await br.close()
        for width in (390, 1440):
            br, ctx = await context(pw, width)
            assert await signin(ctx, '/api/auth/login', B['owner']) == 200
            for name, path, wait in OWNER:
                clicks = [f'handbook-section-{s}' for s in ('01_upload', '02_keys_regrade', '03_series_live_day', '04_score650_hc_matched', '05_guides_pyq_google', '06_connect_day', '07_daily_check')] if name == 'Handbook' else ()
                out.append(await visit(ctx, 'owner', name, path, width, wait, clicks)); print(json.dumps(out[-1])[:300], flush=True)
            await br.close()
    bad = [(r['who'], r['screen'], r['width']) for r in out if not r['ok']]
    Path('/app/memory/neetlive/WALK_P102.json').write_text(json.dumps({'db': 'disposable empty NEET DB (bridge)', 'rows': out, 'failing': bad}, indent=1))
    print(f'WALK102 screens {len(out)} · failing {len(bad)} {bad} · ' + ('PASS' if not bad else 'FAIL'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
