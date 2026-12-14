"""TEST-ONLY (NeetLive Phase 29, JRN-240 / 243 / 244): Super Admin › High chance on the NEET bridge at 390 / 1440 — the 4 subject panels,
each with its NEET units in Chapter gaps (Physics 20 / Chemistry 20 / Botany 8 / Zoology 8), no MAT- / Mathematics / JEE units, the Tag Bank
per subject; the student High Chance page; no sideways scroll, no page errors."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SUBJ = ('physics', 'chemistry', 'botany', 'zoology')
JEE = re.compile(r'\bMAT-|Mathematics|\bMaths\b|JEE Main|NTA JEE')


async def main():
    out = {}
    async with async_playwright() as pw:
        for w in (390, 1440):
            br, ctx, pg = await context(pw, w, False)
            errs, bad = [], []
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if '/api/' in r.url and r.status == 404 else None)
            await signin(pg, '/api/auth/login', B['owner'])
            await pg.goto(BASE + '/super-admin/high-chance', wait_until='networkidle')
            tag, row = f'{w}', {}
            body = ''
            for s in SUBJ:
                tabs = pg.locator(f'[data-testid^=hc-admin-tab][data-testid$={s}]')
                if await tabs.count():
                    await tabs.first.click()
                p = pg.locator(f'[data-testid=hc-admin-subject-{s}]')
                try:
                    await p.locator('[data-testid^=hc-gaps-unit-]').first.wait_for(timeout=20000)
                except Exception as e:   # noqa: BLE001
                    row[s + '_wait'] = str(e)[:80]
                row[s] = {'tab': await tabs.count(), 'panel': await p.count(), 'units': await p.locator('[data-testid^=hc-gaps-unit-]').count(),
                          'tagbank': await p.locator('[data-testid^=hc-tagbank]').count()}
                body += await pg.inner_text('body')
                if s == 'botany' and await p.locator('[data-testid=hc-gaps]').count():
                    await p.locator('[data-testid=hc-gaps]').scroll_into_view_if_needed()
                    await pg.screenshot(path=f'/root/p2/p29_admin_hc_botany_{tag}.jpg', quality=45, type='jpeg')
            row['maths_panel'] = await pg.locator('[data-testid=hc-admin-subject-mathematics]').count()
            row['jee_words'] = sorted(set(JEE.findall(body)))
            row['source'] = next((l for l in body.splitlines() if 'NMC' in l), '')[:120]
            row['sideways'], row['errors'], row['api_404'] = await pg.evaluate(SIDE), errs, bad
            await pg.screenshot(path=f'/root/p2/p29_admin_hc_{tag}.jpg', quality=45, type='jpeg')
            await br.close()
            br, ctx, pg = await context(pw, w, False)
            errs2, bad2 = [], []
            pg.on('pageerror', lambda e: errs2.append(str(e)[:160]))
            pg.on('response', lambda r: bad2.append(f'{r.status} {r.url[-70:]}') if '/api/high-chance' in r.url and r.status == 404 else None)
            if B.get('phones'):
                row['student_login'] = await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
                await pg.goto(BASE + '/high-chance', wait_until='networkidle')
                await pg.wait_for_timeout(1500)
                sb = await pg.inner_text('body')
                row['student'] = {'boxes': await pg.locator('[data-testid^=hc-box-]').count(), 'jee_words': sorted(set(JEE.findall(sb))),
                                  'sideways': await pg.evaluate(SIDE), 'errors': errs2, 'api_404': bad2}
                await pg.screenshot(path=f'/root/p2/p29_student_hc_{tag}.jpg', quality=45, type='jpeg')
            await br.close()
            out[tag] = row
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
