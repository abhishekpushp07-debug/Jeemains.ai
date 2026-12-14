"""TEST-ONLY (T1 iterations 385/386, Phase 30): on the NEET bridge — student hub explainer wording, series APIs on the NEET path,
owner sets the series Live (PUT shown true) then student hub shows days; checks JEE wording and placeholder dates on student surfaces.
386: also reads the explainer description, the hub placeholder-dates note, the Home card kicker / dates / CTA, h2 letter-spacing,
and the owner's own hub view (early SlotCards) for JEE paper words.
Run: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/t1_p30_walk.py"""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

JEE = re.compile(r'JEE|Mathematics|\bMaths\b|75 questions|300 marks|9 Dec|27 Jan')
FETCH = "([m, p, b]) => fetch(p, {method: m, headers: {'Content-Type': 'application/json'}, body: b ? JSON.stringify(b) : undefined, credentials: 'include'}).then(async r => [r.status, (await r.text()).slice(0, 400)])"


async def txt(pg, sel, t=12000):
    try:
        await pg.wait_for_selector(sel, timeout=t)
        return (await pg.inner_text(sel))[:500]
    except Exception as e:  # noqa: BLE001
        return 'MISSING ' + str(e)[:60]


async def student(pw, w, out, tag):
    br, ctx, pg = await context(pw, w, False)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    r = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][1], 'pin': B['pin']})}
    await pg.goto(BASE + '/home', wait_until='networkidle')
    r['home_card'] = await txt(pg, '[data-testid=series-feature-card]')
    r['home_kicker'] = await txt(pg, '[data-testid=series-feature-status]', 3000)
    r['home_dates'] = await txt(pg, '[data-testid=series-feature-dates]', 3000)
    r['home_cta'] = await txt(pg, '[data-testid=series-feature-cta]', 3000)
    r['home_sideways'] = await pg.evaluate(SIDE)
    await pg.screenshot(path=f'/root/p2/t1p30_home_{tag}_{w}.jpg', quality=40, type='jpeg')
    await pg.goto(BASE + '/series/all-india-neet', wait_until='networkidle')
    await pg.wait_for_timeout(1500)
    body = await pg.inner_text('body')
    r['hub_jee'] = sorted(set(JEE.findall(body)))
    r['hub_has_feb'] = '1 Feb' in body or 'Feb 2027' in body
    r['coming_soon'] = await pg.locator('[data-testid=series-coming-soon]').count()
    if r['coming_soon']:
        r['cs_h2_ls'] = await pg.evaluate("() => { const h = document.querySelector('.series-coming-soon h2'); return h ? getComputedStyle(h).letterSpacing : 'no h2'; }")
    r['placeholder_note'] = await txt(pg, '[data-testid=series-placeholder-dates]', 3000)
    r['day1'] = await txt(pg, '[data-testid=series-day-1]', 4000)
    r['day_dates'] = [await pg.inner_text(f'[data-testid=series-day-date-{d}]') for d in (1, 2) if await pg.locator(f'[data-testid=series-day-date-{d}]').count()]
    r['sideways'] = await pg.evaluate(SIDE)
    await pg.screenshot(path=f'/root/p2/t1p30_hub_{tag}_{w}.jpg', quality=40, type='jpeg')
    await pg.click('[data-testid=series-about]')
    r['explainer_rules'] = await txt(pg, '[data-testid=series-modal-rules]')
    r['explainer_desc'] = await txt(pg, '[data-testid=series-modal-description]')
    for p in ('history', 'streak', 'my-days', 'insights', 'leaderboard'):
        s, t = await pg.evaluate(FETCH, ['GET', f'/api/series/all-india-neet/{p}', None])
        r['api ' + p] = [s, sorted(set(JEE.findall(t)))]
    s, t = await pg.evaluate(FETCH, ['GET', '/api/series/all-india-neet', None])
    r['api_hub'] = [s, re.findall(r'"(coming_soon|placeholder_dates)":\s*(\w+)', t)]
    r['errors'] = errs
    out[f'student_{tag}_{w}'] = r
    await br.close()


async def owner_view(pw, out, tag):
    br, ctx, pg = await context(pw, 1440, False)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    await signin(pg, '/api/auth/login', B['owner'])
    await pg.goto(BASE + '/series/all-india-neet', wait_until='networkidle')
    await pg.wait_for_timeout(1500)
    body = await pg.inner_text('body')
    stat = [await pg.inner_text(f'[data-testid=series-day-status-{d}]') for d in range(1, 4) if await pg.locator(f'[data-testid=series-day-status-{d}]').count()]
    out[f'owner_hub_{tag}'] = {'jee': sorted(set(JEE.findall(body))), 'status': stat, 'errors': errs}
    return br, pg


async def main():
    out = {}
    async with async_playwright() as pw:
        for w in (390, 1440):
            await student(pw, w, out, 'hidden')
        br, pg = await owner_view(pw, out, 'hidden')
        out['owner_get'] = await pg.evaluate(FETCH, ['GET', '/api/admin/master/series/all-india-neet-2026-27', None])
        out['owner_live'] = await pg.evaluate(FETCH, ['PUT', '/api/admin/master/series/all-india-neet-2026-27', {'shown': True}])
        out['owner_date_edit'] = await pg.evaluate(FETCH, ['PUT', '/api/admin/master/series/all-india-neet-2026-27', {'first_date': '2027-03-01'}])
        await br.close()
        br, pg = await owner_view(pw, out, 'live')
        await br.close()
        for w in (390, 1440):
            await student(pw, w, out, 'live')
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
