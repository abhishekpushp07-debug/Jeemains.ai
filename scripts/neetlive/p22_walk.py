"""TEST-ONLY (NeetLive Phase 22, JRN-183..189): preview frontend with /api/** routed to tests/neet_bridge22.py (disposable NEET DB).
Owner: Master › NEET UG, every section page, "Mock type jodo", PYQ write dialog (2025 twice), Library filters. Student: hub, Mock Tests,
Chapter-wise, PYQ at 390 and 1440, light + dark. Pictures -> /root/p2/p22_*.jpg, numbers -> stdout (JSON)."""
import asyncio, json, os, re
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
BAD = re.compile(r'\b(shift|session|JEE|BITSAT|COMEDK|Mathematics)\b', re.I)
SIDE = 'document.documentElement.scrollWidth > document.documentElement.clientWidth + 1'


async def context(pw, width, dark=False, device=None):
    if device:   # Phase 54 C3: the NeetLive iOS walk — WebKit with the real device profile (touch, Safari user agent)
        br = await pw.webkit.launch()
        ctx = await br.new_context(**pw.devices[device])
    else:
        br = await pw.chromium.launch()
        ctx = await br.new_context(viewport={'width': width, 'height': 900 if width > 500 else 800})
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{'dark' if dark else 'light'}')}}catch(e){{}}")

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.fallback()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd, **({'post_data': req.post_data_buffer} if req.post_data_buffer else {}))   # binary bodies (photos) byte for byte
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
    page.on('pageerror', lambda e: page.errs.append(str(e)[:120]))
    return br, ctx, page


async def signin(pg, path, body):
    await pg.goto(BASE + '/about', wait_until='domcontentloaded')   # the page's own fetch goes through the bridge route
    return await pg.evaluate("([p, b]) => fetch(p, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(b), credentials: 'include'}).then(r => r.status)", [path, body])


async def text(page, sel='main'):
    return await page.inner_text(sel) if await page.locator(sel).count() else await page.inner_text('body')


async def student(pw, width, dark, out):
    br, ctx, pg = await context(pw, width, dark)
    tag = f"{width}_{'dark' if dark else 'light'}"
    res = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})}
    await pg.goto(BASE + '/exams/neet-ug', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=exam-hub-card-grid]', timeout=20000)
    cards = await pg.eval_on_selector_all('[data-testid=exam-hub-card-grid] a[data-testid]', 'es => es.map(e => e.dataset.testid)')
    res['hub_cards'] = [c.replace('exam-hub-card-', '') for c in cards if not c.endswith(('-title', '-description', '-action'))]
    res['hub_bad_words'] = sorted(set(BAD.findall(await text(pg)))); res['hub_sideways'] = await pg.evaluate(SIDE)
    await pg.screenshot(path=f'/root/p2/p22_hub_{tag}.jpg', quality=45, type='jpeg')
    for slug in ('mocks', 'chapters', 'pyq'):
        await pg.goto(BASE + f'/exams/neet-ug/{slug}', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=exam-section-title]', timeout=20000)
        await pg.wait_for_timeout(600)
        t = await text(pg)
        res[slug] = {'title': await pg.inner_text('[data-testid=exam-section-title]'), 'description': await pg.inner_text('[data-testid=exam-section-description]'),
                     'bad_words': sorted(set(BAD.findall(t))), 'sideways': await pg.evaluate(SIDE),
                     'subjects': await pg.eval_on_selector_all('[data-testid^=chapters-subject-]', 'es => es.map(e => e.dataset.testid)') if slug == 'chapters' else None,
                     'cards': await pg.locator('[data-testid^=exams-set-card-]').count()}
        await pg.screenshot(path=f'/root/p2/p22_{slug}_{tag}.jpg', quality=45, type='jpeg')
    res['errors'] = pg.errs
    out['student_' + tag] = res
    await br.close()


async def owner(pw, out):
    br, ctx, pg = await context(pw, 1440)
    res = {'login': await signin(pg, '/api/auth/login', B['owner'])}
    await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-list]', timeout=20000)
    res['master_exam_heading'] = (await pg.evaluate("document.querySelector('[data-testid=master-exam-title]').parentElement.innerText")).split('\n')
    links = await pg.eval_on_selector_all('[data-testid=master-type-list] a', 'es => es.map(e => e.getAttribute("href"))')
    await pg.screenshot(path='/root/p2/p22_master_exam.jpg', quality=45, type='jpeg')
    res['types'] = []
    for href in links:
        await pg.goto(BASE + href, wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
        path = await pg.inner_text('[data-testid=student-path]') if await pg.locator('[data-testid=student-path]').count() else None
        res['types'].append({'title': (await pg.inner_text('[data-testid=master-type-title]')).split('\n')[0], 'path_line': path,
                             'shift_or_session': sorted(set(re.findall(r'\b(shift|session)\b', await text(pg), re.I)))})
    await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='networkidle'); await pg.click('[data-testid=master-add-type]')
    await pg.click('[data-testid=type-kind-custom]')
    res['type_dialog_defaults'] = [await pg.input_value(f'[data-testid=type-{k}]') for k in ('minutes', 'correct', 'wrong')]
    await pg.fill('[data-testid=type-name]', 'TEST Revision Tests'); await pg.click('[data-testid=type-dialog-save]')
    await pg.wait_for_timeout(2500)
    await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-list]', timeout=20000)
    await pg.click('[data-testid=master-type-list] a:has-text("TEST Revision Tests")'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
    res['new_type'] = {'title': (await pg.inner_text('[data-testid=master-type-title]')).split('\n'), 'path_line': await pg.inner_text('[data-testid=student-path]')}
    await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:pyq', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
    titles = []
    for n in range(2):
        await pg.click('[data-testid=type-write]'); await pg.fill('[data-testid=write-year]', '2025')
        warn = await pg.locator('[data-testid=write-year-warning]').count()
        shift = await pg.locator('[data-testid=write-shift]').count()
        auto = await pg.inner_text('[data-testid=write-pyq-title]')
        enabled = await pg.is_enabled('[data-testid=write-create]')
        await pg.click('[data-testid=write-create]'); await pg.wait_for_url(re.compile('/super-admin/write/'), timeout=20000)
        titles.append({'auto_title': auto, 'warning_shown': bool(warn), 'shift_field': bool(shift), 'save_enabled': enabled, 'saved': True})
        await pg.goto(BASE + '/super-admin/exam/neet-ug/neet-ug:pyq', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
    res['pyq_writes'] = titles
    res['pyq_list'] = sorted(set(re.findall(r'NEET UG PYQ · \d{4}', await text(pg))))
    await pg.screenshot(path='/root/p2/p22_master_pyq.jpg', quality=45, type='jpeg')
    await pg.goto(BASE + '/super-admin/library', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=library-exam-tabs]', timeout=20000)
    res['library_tabs'] = (await pg.inner_text('[data-testid=library-exam-tabs]')).split('\n')
    res['errors'] = pg.errs
    out['owner'] = res
    await br.close()


async def main():
    out = {}
    async with async_playwright() as pw:
        await owner(pw, out)
        for width in (390, 1440):
            for dark in (False, True):
                await student(pw, width, dark, out)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
