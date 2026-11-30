"""TEST-ONLY (T1 iteration 248): Pocket A follow-ups. 'Dobara padho' disabled while state is received/reading; .book-confirm text readable.
Bridge tests/cut_bridge210.py on 127.0.0.1:8772. Run: BRIDGE_OUT=/root/p2/uibridge210 python tests/ui_reread_followup_t1.py"""
import asyncio, json, sys
sys.path.insert(0, '/app/backend/tests')
from playwright.async_api import async_playwright
import ui_cut210 as U
R = []
def say(n, ok, d=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:400]), flush=True)

LUM = """(c) => { const m = c.match(/[\\d.]+/g).map(Number).slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * m[0] + .7152 * m[1] + .0722 * m[2]; }"""

async def state_walk(pw, bid, state):
    br, page, bad, logs = await U.open_as(pw, 'owner', 'desk')
    async def patch(route):
        r = await route.fetch(url=route.request.url.replace(U.BASE, U.API), headers={**route.request.headers, 'cookie': '; '.join(f"{c['name']}={c['value']}" for c in await page.context.cookies(U.BASE)), 'origin': U.BASE})
        txt = await r.text()
        try:
            j = json.loads(txt); d = j.get('data', j)
            if isinstance(d, dict) and d.get('id') == bid: d['state'] = state
            txt = json.dumps(j)
        except Exception: pass
        await route.fulfill(response=r, body=txt)
    await page.route(f'**/api/admin/books/{bid}', patch); await page.route(f'**/api/admin/books/{bid}?*', patch)
    try:
        await page.goto(f'{U.BASE}/super-admin/upload?book={bid}')
        btn = page.get_by_test_id('book-reread'); await btn.wait_for(timeout=30000)
        say(f'{state}: Dobara padho disabled', not await btn.is_enabled())
    except Exception as e:
        say(f'{state} walk', False, e)
    await br.close()


async def contrast(pw, bid, size, theme_dark):
    br, page, bad, logs = await U.open_as(pw, 'owner', size)
    try:
        await page.goto(f'{U.BASE}/super-admin/upload?book={bid}')
        btn = page.get_by_test_id('book-reread'); await btn.wait_for(timeout=30000)
        cur = await page.evaluate("document.documentElement.classList.contains('dark')")
        if cur != theme_dark:
            await page.evaluate(f"document.documentElement.classList.{'add' if theme_dark else 'remove'}('dark')")
        await btn.click(); dlg = page.get_by_test_id('book-control-confirm'); await dlg.wait_for(timeout=5000)
        res = await dlg.evaluate("""d => { const bg = getComputedStyle(d).backgroundColor; return {bg, h: getComputedStyle(d.querySelector('h2')).color, p: getComputedStyle(d.querySelector('p')).color}; }""")
        lb = await page.evaluate(LUM, res['bg'])
        for k in ('h', 'p'):
            lf = await page.evaluate(LUM, res[k]); ratio = (max(lb, lf) + .05) / (min(lb, lf) + .05)
            say(f'{size} {"dark" if theme_dark else "light"}: confirm {k} contrast >= 4.5', ratio >= 4.5, (res, round(ratio, 2)))
        await page.screenshot(path=f'/app/.screenshots/ui300r/confirm_{size}_{int(theme_dark)}.jpg', quality=40)
        await page.get_by_test_id('book-cancel-action').click()
    except Exception as e:
        say(f'contrast {size} walk', False, e)
    await br.close()


async def main():
    held = U.F['held'][0]
    async with async_playwright() as pw:
        for st in ('received', 'reading'):
            await state_walk(pw, held, st)
        for size in ('desk', 'mob'):
            for dark in (False, True):
                await contrast(pw, held, size, dark)
    print('TOTAL', len(R), 'PASS', sum(R), 'FAIL', len(R) - sum(R))

asyncio.run(main())
