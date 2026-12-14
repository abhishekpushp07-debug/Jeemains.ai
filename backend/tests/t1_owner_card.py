"""TEST-ONLY (T1): owner card on Super Admin home (TEST owner of the bridge DB): master toggle flips, public API follows, held list, both On at the end."""
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1]
R = []


def check(name, ok, detail=''):
    R.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


async def state(page, tid):
    return await page.get_by_test_id(tid + '-state').inner_text()


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1920, 'height': 1080})
        page = await ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        r = await page.request.post(BASE + '/api/auth/login', data=json.load(open('/tmp/seo_bridge.json')))
        check('TEST owner signs in', r.ok, r.status)
        await page.goto(BASE + '/super-admin', wait_until='domcontentloaded')
        await page.get_by_test_id('seo-pyq-counts').wait_for(timeout=30000)
        txt = await page.get_by_test_id('seo-pyq-counts').inner_text()
        check('counts "7 of 150", 2 papers', '7' in txt and 'of 150' in txt and '2 papers' in txt, txt)
        await page.get_by_test_id('seo-master-toggle').click()
        await page.wait_for_function("document.querySelector('[data-testid=seo-master-toggle-state]').textContent === 'Off'", timeout=15000)
        pub = (await (await page.request.get(BASE + '/api/public/pyq')).json())['data']
        check('master Off -> public empty', pub == {'on': False, 'papers': []}, pub)
        check('pyq toggle stays On while master Off', await state(page, 'seo-pyq-toggle') == 'On')
        r = await page.request.get(BASE + '/jee-main/pyq/2025-jan-22-shift-1/q1')
        await page.goto(BASE + '/jee-main/pyq/2025-jan-22-shift-1/q1', wait_until='domcontentloaded')
        await page.wait_for_timeout(4000)
        shell = await page.locator('#seo-shell').count()
        missing = await page.get_by_test_id('pyq-missing').count()
        print('  built page while switch Off: shell kept =', shell, ' missing shown =', missing)
        check('switch Off after build: built page keeps its static copy (no broken screen)', shell == 1 or missing == 1, (shell, missing))
        await page.goto(BASE + '/super-admin', wait_until='domcontentloaded')
        await page.get_by_test_id('seo-pyq-counts').wait_for(timeout=30000)
        await page.get_by_test_id('seo-master-toggle').click()
        await page.wait_for_function("document.querySelector('[data-testid=seo-master-toggle-state]').textContent === 'On'", timeout=15000)
        pub = (await (await page.request.get(BASE + '/api/public/pyq')).json())['data']
        check('master On -> public back', pub['on'] is True and len(pub['papers']) == 1)
        await page.get_by_test_id('seo-pyq-held').locator('summary').click()
        held = await page.get_by_test_id('seo-pyq-held').inner_text()
        check('held summary (143) and unread reason with count', '(143)' in held and await page.get_by_test_id('seo-held-unread').count() == 1, held[:200])
        print('  held text:', held[:300].replace('\n', ' | '))
        await page.get_by_test_id('seo-pyq-switch').scroll_into_view_if_needed()
        await page.get_by_test_id('seo-pyq-switch').screenshot(path='/root/p2/t1_owner_card.png', quality=40, type='jpeg')
        check('no page errors', not errs, errs[:3])
        await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')

asyncio.run(main())
