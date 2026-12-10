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


async def owner(pw, out):
    br, ctx, pg = await context(pw, 1440)
    r = {'login': await signin(pg, '/api/auth/login', B['owner'])}
    await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-list]', timeout=20000)
    head = await pg.evaluate("document.querySelector('[data-testid=master-exam-title]').parentElement.innerText")
    r['four_subjects'] = 'Physics · Chemistry · Botany · Zoology' in head
    r['master_exam_ss'] = sorted(set(SS.findall(await text(pg))))
    r['type_list_text'] = (await pg.inner_text('[data-testid=master-type-list]')).split('\n')[:40]
    links = await pg.eval_on_selector_all('[data-testid=master-type-list] a', 'es => es.map(e => e.getAttribute("href"))')
    r['types'] = []
    for href in links:
        await pg.goto(BASE + href, wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
        await pg.wait_for_timeout(400)
        t = await text(pg)
        r['types'].append({'href': href, 'title': (await pg.inner_text('[data-testid=master-type-title]')).split('\n')[:3],
                           'path': await pg.inner_text('[data-testid=student-path]') if await pg.locator('[data-testid=student-path]').count() else None,
                           'ss': sorted(set(SS.findall(t))), 'has_subtitle_pyq': 'Choose a year. Start the full paper or revisit your results.' in t})
    # Mock type jodo -> custom
    await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='networkidle'); await pg.click('[data-testid=master-add-type]')
    await pg.wait_for_timeout(400)
    r['dialog_ss'] = sorted(set(SS.findall(await pg.inner_text('[role=dialog]'))))
    await pg.click('[data-testid=type-kind-custom]'); await pg.wait_for_timeout(300)
    r['custom_defaults'] = [await pg.input_value(f'[data-testid=type-{k}]') for k in ('minutes', 'correct', 'wrong')]
    await pg.fill('[data-testid=type-name]', 'TEST T1 Revision'); await pg.click('[data-testid=type-dialog-save]')
    await pg.wait_for_timeout(2500); r['after_create_url'] = pg.url
    cat = await jget(pg, '/api/admin/catalog')
    r['admin_catalog_status'] = cat['s']
    try:
        ex = [e for e in cat['j']['items'] if e.get('slug') == 'neet-ug'][0] if 'items' in (cat['j'] or {}) else None
    except Exception:
        ex = None
    r['catalog_keys'] = list((cat['j'] or {}).keys())[:10]
    r['catalog_snip'] = json.dumps(cat['j'])[:1500] if not ex else None
    await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-list]', timeout=20000)
    await pg.click('[data-testid=master-type-list] a:has-text("TEST T1 Revision")'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000)
    r['new_type_path'] = await pg.inner_text('[data-testid=student-path]')
    r['new_type_text'] = (await text(pg))[:600]
    # also the Mocks kind via dialog: defaults
    await pg.goto(BASE + '/super-admin/exam/neet-ug', wait_until='networkidle'); await pg.click('[data-testid=master-add-type]'); await pg.wait_for_timeout(300)
    kinds = await pg.eval_on_selector_all('[data-testid^=type-kind-]', 'es => es.map(e => [e.dataset.testid, e.disabled, e.innerText.slice(0,60)])')
    r['dialog_kinds'] = kinds
    await pg.keyboard.press('Escape')
    # PYQ write: typed own title, year 2025 (taken) and 2023 (free)
    pyq = '/super-admin/exam/neet-ug/neet-ug:pyq'
    writes = []
    for year, title in (('2023', ''), ('2025', 'TEST my own title'), ('2024', '')):
        await pg.goto(BASE + pyq, wait_until='networkidle'); await pg.wait_for_selector('[data-testid=type-write]', timeout=20000)
        await pg.click('[data-testid=type-write]'); await pg.wait_for_timeout(300)
        await pg.fill('[data-testid=write-year]', year); await pg.wait_for_timeout(200)
        w = {'year': year, 'warning': await pg.locator('[data-testid=write-year-warning]').count(),
             'warning_text': await pg.inner_text('[data-testid=write-year-warning]') if await pg.locator('[data-testid=write-year-warning]').count() else '',
             'shift_field': await pg.locator('[data-testid=write-shift]').count(),
             'title_placeholder': await pg.get_attribute('[data-testid=write-title]', 'placeholder'),
             'dialog_ss': sorted(set(SS.findall(await pg.inner_text('[role=dialog]'))))}
        await pg.fill('[data-testid=write-title]', title)
        w['enabled'] = await pg.is_enabled('[data-testid=write-create]')
        await pg.click('[data-testid=write-create]')
        try:
            await pg.wait_for_url(re.compile('/super-admin/write/'), timeout=15000); w['url'] = pg.url.split('/super-admin/')[1]
        except Exception as e:  # noqa: BLE001
            w['url'] = 'NOT NAVIGATED ' + str(e)[:80]
        writes.append(w)
    r['writes'] = writes
    await pg.goto(BASE + pyq, wait_until='networkidle'); await pg.wait_for_selector('[data-testid=master-type-title]', timeout=20000); await pg.wait_for_timeout(600)
    r['pyq_page_titles'] = re.findall(r'[^\n]*PYQ[^\n]*', await text(pg))[:20]
    await pg.screenshot(path='/root/p2/t1_master_pyq.jpg', quality=40, type='jpeg')
    # Upload dialog year warning
    up = {}
    if await pg.locator('[data-testid=type-upload]').count():
        await pg.click('[data-testid=type-upload]'); await pg.wait_for_timeout(400)
        for y in ('2025', '2022'):
            await pg.fill('[data-testid=upload-year]', y); await pg.wait_for_timeout(200)
            up[y] = await pg.locator('[data-testid=upload-year-warning]').count()
        up['ss'] = sorted(set(SS.findall(await pg.inner_text('[role=dialog]'))))
        await pg.screenshot(path='/root/p2/t1_upload.jpg', quality=40, type='jpeg')
        await pg.keyboard.press('Escape')
    else:
        up['missing'] = await pg.eval_on_selector_all('[data-testid^=type-]', 'es => es.map(e => e.dataset.testid)')
    r['upload'] = up
    await pg.goto(BASE + '/super-admin/library', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=library-exam-tabs]', timeout=20000)
    r['library_tabs'] = (await pg.inner_text('[data-testid=library-exam-tabs]')).split('\n')
    r['openapi'] = (await jget(pg, '/api/openapi.json'))['s']
    r['errors'] = pg.errs
    out['owner'] = r
    await br.close()


async def student(pw, width, dark, out):
    br, ctx, pg = await context(pw, width, dark)
    tag = f"{width}_{'dark' if dark else 'light'}"
    r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})}
    if width == 1440 and not dark:
        api = await jget(pg, '/api/catalog/exams/neet-ug')
        r['api_sections'] = [(s.get('slug'), s.get('kind'), s.get('order'), s.get('live_count'), s.get('name')) for s in (api['j'] or {}).get('sections', [])]
        r['api_keys'] = list((api['j'] or {}).keys())
        r['openapi_student'] = (await jget(pg, '/api/openapi.json'))['s']
        r['neet2027_page'] = (await jget(pg, '/api/catalog/exams/neet-ug/sections/neet-2027'))['s']
    await pg.goto(BASE + '/exams/neet-ug', wait_until='networkidle'); await pg.wait_for_selector('[data-testid=exam-hub-card-grid]', timeout=20000)
    cards = await pg.eval_on_selector_all('[data-testid=exam-hub-card-grid] a[data-testid]', 'es => es.map(e => e.dataset.testid)')
    r['hub'] = [c.replace('exam-hub-card-', '') for c in cards if not c.endswith(('-title', '-description', '-action'))]
    r['hub_bad'] = sorted(set(BAD.findall(await text(pg)))); r['hub_side'] = await pg.evaluate(SIDE)
    await pg.screenshot(path=f'/root/p2/t1_hub_{tag}.jpg', quality=40, type='jpeg')
    for slug in ('mocks', 'chapters', 'pyq', 'aits', 'neet-2027'):
        await pg.goto(BASE + f'/exams/neet-ug/{slug}', wait_until='networkidle'); await pg.wait_for_timeout(900)
        t = await text(pg)
        has = await pg.locator('[data-testid=exam-section-title]').count()
        r[slug] = {'title': await pg.inner_text('[data-testid=exam-section-title]') if has else None,
                   'desc': await pg.inner_text('[data-testid=exam-section-description]') if has and await pg.locator('[data-testid=exam-section-description]').count() else None,
                   'bad': sorted(set(BAD.findall(t))), 'side': await pg.evaluate(SIDE), 'url': pg.url.replace(BASE, ''),
                   'cards': await pg.locator('[data-testid^=exams-set-card-]').count(), 'snip': t[:160].replace('\n', ' | ') if not has else None}
        if slug == 'chapters':
            r[slug]['subjects'] = await pg.eval_on_selector_all('[data-testid=chapters-subject-grid] a[data-testid^=chapters-subject-]', 'es => es.map(e => e.dataset.testid)')
        if slug == 'pyq':
            r[slug]['pyq_titles'] = re.findall(r'[^\n]*20\d\d[^\n]*', t)[:8]
        if slug in ('mocks', 'chapters', 'pyq'):
            await pg.screenshot(path=f'/root/p2/t1_{slug}_{tag}.jpg', quality=40, type='jpeg')
    r['errors'] = pg.errs
    out['student_' + tag] = r
    await br.close()


async def main():
    out = {}
    async with async_playwright() as pw:
        try:
            await owner(pw, out)
        except Exception as e:  # noqa: BLE001
            out['owner_fail'] = str(e)[:300]
        for width in (390, 1440):
            for dark in (False, True):
                try:
                    await student(pw, width, dark, out)
                except Exception as e:  # noqa: BLE001
                    out[f'student_fail_{width}_{dark}'] = str(e)[:300]
    print(json.dumps(out, indent=1, ensure_ascii=False))


asyncio.run(main())
