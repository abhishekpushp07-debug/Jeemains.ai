"""TEST-ONLY (T1 iteration 374, Phase 22): independent walk through the disposable NEET bridge (routing pattern from p22_walk.py).
Prints JSON; pictures -> /root/p2/t1_*.jpg."""
import asyncio, json, os, re
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
BAD = re.compile(r'\b(shifts?|sessions?|JEE|BITSAT|COMEDK|Mathematics)\b', re.I)
SS = re.compile(r'\b(shifts?|sessions?)\b', re.I)
SIDE = 'document.documentElement.scrollWidth > document.documentElement.clientWidth + 1'


async def context(pw, width, dark=False):
    br = await pw.chromium.launch()
    ctx = await br.new_context(viewport={'width': width, 'height': 900 if width > 500 else 844})
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{'dark' if dark else 'light'}')}}catch(e){{}}")

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.fallback()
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
    await ctx.route('**/api/**', to_bridge)
    page = await ctx.new_page(); page.errs = []
    page.on('pageerror', lambda e: page.errs.append(str(e)[:160]))
    return br, ctx, page


async def signin(pg, path, body):
    await pg.goto(BASE + '/about', wait_until='domcontentloaded')
    return await pg.evaluate("([p, b]) => fetch(p, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(b), credentials: 'include'}).then(r => r.status)", [path, body])


async def jget(pg, path):
    return await pg.evaluate("p => fetch(p, {credentials: 'include'}).then(async r => ({s: r.status, j: await r.json().catch(() => null)}))", path)


async def text(page, sel='main'):
    return await page.inner_text(sel) if await page.locator(sel).count() else await page.inner_text('body')



async def main():
    out = {}
    async with async_playwright() as pw:
        br, ctx, pg = await context(pw, 1440)
        out['login'] = await signin(pg, '/api/auth/login', B['owner'])
        await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:pyq', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=type-upload-pdf]', timeout=20000)
        await pg.click('[data-testid=type-upload-pdf]'); await pg.wait_for_timeout(500)
        for y in ('2025', '2024', '2022'):
            await pg.fill('[data-testid=upload-year]', y); await pg.wait_for_timeout(250)
            loc = pg.locator('[data-testid=upload-year-warning]')
            out['upload_' + y] = await loc.inner_text() if await loc.count() else None
        out['upload_ss'] = sorted(set(SS.findall(await pg.inner_text('[role=dialog]'))))
        await pg.fill('[data-testid=upload-year]', '2025'); await pg.wait_for_timeout(200)
        await pg.screenshot(path='/root/p2/t1_upload.jpg', quality=40, type='jpeg')
        await pg.keyboard.press('Escape')
        # chapters write dialog default minutes, mocks write defaults
        for sid in ('neet-ug:mocks', 'neet-ug:chapters'):
            await pg.goto(BASE + '/super-admin/exam/neet-ug/' + sid, wait_until='networkidle'); await pg.wait_for_selector('[data-testid=type-write]', timeout=20000)
            await pg.click('[data-testid=type-write]'); await pg.wait_for_timeout(300)
            out['write_defaults_' + sid] = [await pg.input_value(f'[data-testid=write-{k}]') for k in ('minutes', 'correct', 'wrong')]
            out['write_ss_' + sid] = sorted(set(SS.findall(await pg.inner_text('[role=dialog]'))))
            await pg.keyboard.press('Escape')
        await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:neet-2027', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=type-write]', timeout=20000)
        await pg.click('[data-testid=type-write]'); await pg.wait_for_timeout(400)
        out['attempt_write_dialog'] = (await pg.inner_text('[role=dialog]'))[:700]
        out['attempt_write_shift_testids'] = await pg.eval_on_selector_all('[role=dialog] [data-testid*=shift]', 'es => es.map(e => e.dataset.testid)')
        await pg.keyboard.press('Escape')
        await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:aits', wait_until='networkidle'); await pg.wait_for_timeout(1500)
        out['aits_owner_text'] = (await text(pg))[:900]
        await pg.screenshot(path='/root/p2/t1_aits_owner.jpg', quality=40, type='jpeg')
        out['errors'] = pg.errs
        await br.close()
        br, ctx, pg = await context(pw, 390)
        out['slogin'] = await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
        for slug in ('aits', 'neet-2027', 'results'):
            await pg.goto(BASE + '/exams/neet-ug/' + slug, wait_until='networkidle'); await pg.wait_for_timeout(1200)
            out['student_' + slug] = {'url': pg.url.replace(BASE, ''), 'text': (await text(pg))[:400], 'side': await pg.evaluate(SIDE)}
            await pg.screenshot(path=f'/root/p2/t1_s_{slug}.jpg', quality=40, type='jpeg')
        out['serrors'] = pg.errs
        await br.close()
    print(json.dumps(out, indent=1, ensure_ascii=False))


asyncio.run(main())
