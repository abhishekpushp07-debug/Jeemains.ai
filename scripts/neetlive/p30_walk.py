"""TEST-ONLY (NeetLive Phase 30, JRN-246 / 247 / 250): on the NEET bridge at 390 / 1440 — Home series card + title → hub with a calm
"Series coming soon" (series hidden); old /series/all-india-jee, a deeper old address and the id address redirect to /series/all-india-neet;
/exams/neet-ug/aits opens the hub; /exams/neet-ug/neet-2027 waits calmly; owner Master › NEET UG › All India Test Series with its path line
and placeholder note. No sideways scroll, no page errors, no all-india-jee API call."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

JEE = re.compile(r'JEE|Mathematics|\bMaths\b')


async def text(pg, sel, t=15000):
    try:
        await pg.wait_for_selector(sel, timeout=t)
        return (await pg.inner_text(sel))[:200]
    except Exception as e:   # noqa: BLE001
        return 'MISSING ' + str(e)[:60]


async def main():
    out = {}
    async with async_playwright() as pw:
        for w in (390, 1440):
            br, ctx, pg = await context(pw, w, False)
            errs, calls = [], []
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            pg.on('request', lambda r: calls.append(r.url) if '/api/' in r.url and 'all-india-jee' in r.url else None)
            row = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})}
            await pg.goto(BASE + '/home', wait_until='networkidle')
            row['home_label'] = await text(pg, '[data-testid=home-series-view-all]')
            row['home_card'] = await text(pg, '[data-testid=series-feature-card]')
            row['home_sideways'] = await pg.evaluate(SIDE)
            await pg.screenshot(path=f'/root/p2/p30_home_{w}.jpg', quality=45, type='jpeg')
            await pg.click('[data-testid=series-feature-cta]')
            await pg.wait_for_load_state('networkidle')
            row['hub_url'] = pg.url.replace(BASE, '')
            row['hub_title'] = await text(pg, '[data-testid=series-hub-title]')
            row['coming_soon'] = await text(pg, '[data-testid=series-coming-soon]')
            row['hub_jee'] = sorted(set(JEE.findall(await pg.inner_text('body'))))
            row['hub_sideways'] = await pg.evaluate(SIDE)
            await pg.screenshot(path=f'/root/p2/p30_hub_{w}.jpg', quality=45, type='jpeg')
            for old in ('/series/all-india-jee', '/series/all-india-jee/analysis', '/series/all-india-neet-2026-27', '/exams/neet-ug/aits'):
                await pg.goto(BASE + old, wait_until='networkidle')
                await pg.wait_for_timeout(800)
                row['go ' + old] = pg.url.replace(BASE, '')
            await pg.goto(BASE + '/exams/neet-ug/neet-2027', wait_until='networkidle')
            row['year_paper'] = await text(pg, '[data-testid=attempt-coming-soon]')
            row['year_sideways'] = await pg.evaluate(SIDE)
            await pg.screenshot(path=f'/root/p2/p30_year_{w}.jpg', quality=45, type='jpeg')
            row['errors'], row['old_api_calls'] = errs, calls
            await br.close()
            br, ctx, pg = await context(pw, w, False)
            errs2 = []
            pg.on('pageerror', lambda e: errs2.append(str(e)[:160]))
            await signin(pg, '/api/auth/login', B['owner'])
            await pg.goto(BASE + '/super-admin/exam/neet-ug/' + 'neet-ug%3Aaits', wait_until='networkidle')
            row['master_path'] = await text(pg, '[data-testid=student-path]', 25000)
            row['master_title'] = await text(pg, '[data-testid=master-type-title]')
            row['master_placeholder'] = await text(pg, '[data-testid=series-placeholder-note]')
            row['master_sideways'], row['master_errors'] = await pg.evaluate(SIDE), errs2
            await pg.screenshot(path=f'/root/p2/p30_master_{w}.jpg', quality=45, type='jpeg')
            await br.close()
            out[str(w)] = row
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
