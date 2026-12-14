"""TEST-ONLY (NeetLive Phase 28, JRN-235 / 236): Super Admin › Student Choice on the NEET bridge at 390 / 1440 × light / dark —
the four-subject sum line (45 × 1.4 + 45 × 1.0 + 45 × 0.8 + 45 × 0.8 = 180), no 25 + 25 + 25, no sideways, no page errors."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402


async def main():
    out = {}
    async with async_playwright() as pw:
        for w, dark in ((390, False), (390, True), (1440, False), (1440, True)):
            br, ctx, pg = await context(pw, w, dark)
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await signin(pg, '/api/auth/login', B['owner'])
            tag = f"{w}_{'dark' if dark else 'light'}"
            await pg.goto(BASE + '/super-admin/choice', wait_until='networkidle')
            try:
                await pg.wait_for_selector('[data-testid=admin-choice-sum-line]', timeout=20000)
                line = await pg.inner_text('[data-testid=admin-choice-sum-line]')
            except Exception as e:   # noqa: BLE001
                line = 'MISSING ' + str(e)[:80]
            body = await pg.inner_text('body')
            out[tag] = {'sum_line': line, 'jee_75': '25 + 25 + 25' in body, 'sideways': await pg.evaluate(SIDE), 'errors': errs}
            if await pg.locator('[data-testid=admin-choice-sum-line]').count():
                await pg.locator('[data-testid=admin-choice-sum-line]').scroll_into_view_if_needed()
            else:
                out[tag]['body'] = body[:500]
            await pg.screenshot(path=f'/root/p2/p28_admin_choice_{tag}.jpg', quality=45, type='jpeg')
            await br.close()
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
