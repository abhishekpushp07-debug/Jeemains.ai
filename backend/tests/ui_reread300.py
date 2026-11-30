"""TEST-ONLY UI walk for the 'Dobara padho' (reread) button in the book workspace, against the isolated bridge
(tests/cut_bridge210.py on 127.0.0.1:8772). Run: BRIDGE_OUT=/root/p2/uibridge210 python tests/ui_reread300.py"""
import asyncio, json, sys
sys.path.insert(0, '/app/backend/tests')
from playwright.async_api import async_playwright
import ui_cut210 as U

SS = '/app/.screenshots/ui300'
import os; os.makedirs(SS, exist_ok=True)
R = []
def say(n, ok, d=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:400]), flush=True)


async def walk(pw, size, bid, press):
    br, page, bad, logs = await U.open_as(pw, 'owner', size)
    sent = []
    page.on('request', lambda r: sent.append(r.post_data) if r.method == 'POST' and '/control' in r.url else None)
    try:
        await page.goto(f'{U.BASE}/super-admin/upload?book={bid}')
        btn = page.get_by_test_id('book-reread')
        await btn.wait_for(timeout=30000)
        say(f'{size}: Dobara padho visible', await btn.is_visible())
        say(f'{size}: Dobara padho enabled', await btn.is_enabled())
        over = await page.evaluate("() => { const b=document.querySelector('[data-testid=book-reread]').closest('.book-actions'); const r=b.getBoundingClientRect(); return [r.right, innerWidth, document.documentElement.scrollWidth]; }")
        say(f'{size}: action bar no horizontal overflow', over[0] <= over[1] + 1 and over[2] <= over[1] + 1, over)
        ov = await page.evaluate(U.OVERFLOW)
        say(f'{size}: page no overflow', not ov, ov)
        await btn.click()
        dlg = page.get_by_test_id('book-control-confirm')
        await dlg.wait_for(timeout=5000)
        h = await dlg.locator('h2').inner_text(); p = await dlg.locator('p').first.inner_text()
        say(f'{size}: dialog heading Dobara padho', h.strip() == 'Dobara padho', h)
        say(f'{size}: dialog explanation', 'dobara padhe' in p and 'Live mock' in p, p)
        conf = page.get_by_test_id('book-confirm-action')
        say(f'{size}: confirm enabled with empty reason', await conf.is_enabled())
        await page.screenshot(path=f'{SS}/{size}_dialog.jpg', quality=40, type='jpeg')
        if press:
            await conf.click()
            await page.wait_for_timeout(2500)
            body = json.loads(sent[-1]) if sent else {}
            say(f'{size}: control action reread sent', body.get('action') == 'reread', sent)
            toast = await page.locator('[data-sonner-toast]').all_inner_texts()
            say(f'{size}: success toast', any('Dobara padhna shuru' in t for t in toast), toast)
            say(f'{size}: dialog closed', await dlg.count() == 0)
            await page.screenshot(path=f'{SS}/{size}_after.jpg', quality=40, type='jpeg')
            # second press while reading -> 409 surfaced
            await page.wait_for_timeout(500)
            if await btn.is_enabled():
                await btn.click(); await page.get_by_test_id('book-confirm-action').click(); await page.wait_for_timeout(2000)
                t2 = await page.locator('[data-sonner-toast]').all_inner_texts()
                print('second press toasts:', t2, 'bad:', bad[-3:])
        else:
            await page.get_by_test_id('book-cancel-action').click()
            say(f'{size}: cancel closes dialog', await dlg.count() == 0)
        print(size, 'bad responses', bad[:6], 'console', logs[:4])
    except Exception as e:
        say(f'{size}: walk', False, e)
    await br.close()


async def uploading(pw, bid):
    br, page, bad, logs = await U.open_as(pw, 'owner', 'desk')
    async def patch(route):
        r = await route.fetch(url=route.request.url.replace(U.BASE, U.API), headers={**route.request.headers, 'cookie': '; '.join(f"{c['name']}={c['value']}" for c in await page.context.cookies(U.BASE)), 'origin': U.BASE})
        txt = await r.text()
        try:
            j = json.loads(txt); d = j.get('data', j)
            if isinstance(d, dict) and d.get('id') == bid: d['state'] = 'uploading'
            txt = json.dumps(j)
        except Exception: pass
        await route.fulfill(response=r, body=txt)
    await page.route(f'**/api/admin/books/{bid}', patch)
    await page.route(f'**/api/admin/books/{bid}?*', patch)
    try:
        await page.goto(f'{U.BASE}/super-admin/upload?book={bid}')
        btn = page.get_by_test_id('book-reread'); await btn.wait_for(timeout=30000)
        say('uploading: Dobara padho disabled', not await btn.is_enabled())
    except Exception as e:
        say('uploading walk', False, e)
    await br.close()


async def main():
    held, draft = U.F['held'][0], U.F['draft'][0]
    async with async_playwright() as pw:
        await uploading(pw, held)
        await walk(pw, 'mob', held, False)
        await walk(pw, 'desk', draft, True)
    print('TOTAL', len(R), 'PASS', sum(R), 'FAIL', len(R) - sum(R))

asyncio.run(main())
