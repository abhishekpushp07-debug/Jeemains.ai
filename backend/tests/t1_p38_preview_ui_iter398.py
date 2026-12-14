# T1 iter 398 (copy of 397 + dialog ZIP copy, guide h3 spacing, single-tick batch bar): preview Library UI (read-only): loads, tabs/filter/search, red destructive buttons, delete dialog gated by tick (Cancel only), no sideways scroll at 1440/390
import asyncio, json
from dotenv import dotenv_values
from playwright.async_api import async_playwright

URL = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
E = dotenv_values('/app/backend/.env')
OUT = '/tmp/t1_p398_'


async def run(pw, w):
    br = await pw.chromium.launch()
    pg = await (await br.new_context(viewport={'width': w, 'height': 900})).new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    res = {}
    try:
        await pg.goto(URL + '/owner-login', wait_until='domcontentloaded')
        st = await pg.evaluate("""([e,p]) => fetch('/api/auth/login',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:e,password:p})}).then(r=>r.status)""", [E['ADMIN_EMAIL'], E['ADMIN_PASSWORD']])
        res['login'] = st
        await pg.goto(URL + '/super-admin/library', wait_until='domcontentloaded')
        await pg.wait_for_selector('[data-testid="library-stats"]', timeout=30000)
        res['stat_tests'] = await pg.inner_text('[data-testid="library-stat-tests"]')
        res['zip_all_visible'] = await pg.is_visible('[data-testid="library-zip-all"]')
        res['zip_all_text'] = (await pg.inner_text('[data-testid="library-zip-all"]')).strip()
        res['exam_tabs'] = await pg.locator('[data-testid^="library-exam-tabs-"]').all_inner_texts()
        res['type_tabs'] = await pg.locator('[data-testid^="library-type-filters-"]').all_inner_texts()
        res['groups'] = await pg.locator('[data-testid^="library-group-toggle-"]').count()
        res['sideways'] = await pg.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth')
        dels = pg.locator('[data-testid^="library-delete-"]:not([data-testid^="library-delete-group-"]):not([data-testid="library-delete-selected"])')
        # open groups so rows show
        for i in range(await pg.locator('[data-testid^="library-group-toggle-"]').count()):
            t = pg.locator('[data-testid^="library-group-toggle-"]').nth(i)
            if await t.get_attribute('aria-expanded') == 'false':
                await t.click()
        res['row_delete_buttons'] = await dels.count()
        if res['row_delete_buttons']:
            res['delete_color'] = await dels.first.evaluate('e => getComputedStyle(e).color')
            await dels.first.click()
            await pg.wait_for_selector('[data-testid="library-delete-dialog"]')
            res['confirm_disabled_before_tick'] = await pg.is_disabled('[data-testid="library-delete-confirm"]')
            await pg.click('[data-testid="library-delete-sure"]')
            res['confirm_enabled_after_tick'] = await pg.is_enabled('[data-testid="library-delete-confirm"]')
            res['confirm_bg'] = await pg.eval_on_selector('[data-testid="library-delete-confirm"]', 'e => getComputedStyle(e).backgroundColor')
            res['dialog_zip_line'] = 'Sab ZIP mein download karo' in await pg.inner_text('[data-testid="library-delete-dialog"]')
            res['dialog_sideways'] = await pg.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth')
            await pg.screenshot(path=OUT + f'dialog_{w}.png')
            await pg.click('[data-testid="library-delete-cancel"]')   # never confirm on preview
            await pg.wait_for_timeout(500)
            res['dialog_closed'] = not await pg.is_visible('[data-testid="library-delete-dialog"]')
        res['guide_h3'] = await pg.evaluate("() => [...document.querySelectorAll('.library-guide-card h3')].map(e => [getComputedStyle(e).letterSpacing, getComputedStyle(e).wordSpacing])")
        cb = pg.locator('[data-testid^="library-check-"], [data-testid^="library-select-"]')
        res['checkboxes'] = await cb.count()
        if res['checkboxes']:
            await cb.first.click()
            await pg.wait_for_timeout(300)
            res['single_bar'] = await pg.is_visible('[data-testid="library-sticky-batch-bar"]')
            res['single_note'] = await pg.locator('[data-testid="library-batch-once-live"]').count()
            res['single_delete_disabled'] = await pg.is_disabled('[data-testid="library-delete-selected"]')
            await pg.click('[data-testid="library-clear-selection"]')
        grp = pg.locator('[data-testid^="library-delete-group-"]')
        res['group_delete'] = [(await grp.nth(i).get_attribute('data-testid'), await grp.nth(i).is_disabled()) for i in range(await grp.count())]
        res['once_live_notes'] = await pg.locator('[data-testid^="library-once-live-"]').count()
        await pg.fill('[data-testid="library-search"]', 'zzzz-no-such-test')
        res['no_match_shown'] = await pg.is_visible('[data-testid="library-no-match"]')
        await pg.fill('[data-testid="library-search"]', '')
        await pg.screenshot(path=OUT + f'library_{w}.png')
    except Exception as e:
        res['exception'] = str(e)[:300]
    res['errors'] = errs
    await br.close()
    return res


async def main():
    async with async_playwright() as pw:
        out = {w: await run(pw, w) for w in (1440, 390)}
    print(json.dumps(out, indent=1))

asyncio.run(main())
