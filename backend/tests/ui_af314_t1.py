"""TEST-ONLY T1 probe for iteration 314 App-first guard gaps (keyboard, Radix tabs focus activation, touch taps, unguarded clickables,
sub-pages, footer). Runs against tests/af_bridge314.py (isolated DB). Use: tests/runners/af_ui_t1.sh -> /root/p2/ui314_t1.log
"""
import asyncio
import json
import re

from playwright.async_api import async_playwright

B = json.load(open('/tmp/uibridge314/bridge.json'))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:8814'
SS = '/app/.screenshots/ui314_t1'
UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
PLAY = 'play.google.com/store/apps/details'
RES = []


def say(n, ok, d=''):
    RES.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:400]), flush=True)


async def open_android(pw):
    import os; os.makedirs(SS, exist_ok=True)
    br = await pw.chromium.launch()
    ctx = await br.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, user_agent=UA)
    page = await ctx.new_page(); calls = []

    async def handler(route):
        req = route.request
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['origin'] = BASE
        calls.append((req.method, req.url.split('/api')[-1][:90]))
        try:
            r = await route.fetch(url=req.url.replace(BASE, API), headers=hd); await route.fulfill(response=r)
        except Exception:  # noqa: BLE001
            await route.abort()
    await page.route('**/api/**', handler)
    await ctx.route(re.compile(r'https://play\.google\.com/.*'), lambda r: r.fulfill(status=200, body='PLAY', content_type='text/html'))
    return br, ctx, page, calls


UNGUARDED = """() => { const ACT='a,button,input,select,textarea,label,summary,[role="button"],[role="tab"],[role="link"],[role="checkbox"],[role="radio"],[role="switch"],[role="menuitem"],[role="option"],[tabindex]:not([tabindex="-1"])';
 const out=[]; document.querySelectorAll('main *').forEach(el=>{ if(getComputedStyle(el).cursor==='pointer' && !el.closest(ACT)) out.push((el.tagName+'.'+(el.className||'')+'#'+(el.dataset.testid||'')).slice(0,90));});
 return out.slice(0,10); }"""


async def main():
    async with async_playwright() as pw:
        br, ctx, page, calls = await open_android(pw)
        T = page.get_by_test_id
        try:
            await page.goto(BASE + '/home'); await T('exam-home-exam-card-grid').wait_for(timeout=30000); await page.wait_for_timeout(1000)
            for p in ('/series/all-india-jee?tab=solutions', '/series/all-india-jee?tab=results'):
                await page.goto(BASE + p); await page.wait_for_timeout(2500)
                u = await page.evaluate(UNGUARDED)
                say(f'P: {p}: no pointer-cursor clickable outside the guard list', not u, u)
                say(f'P: {p}: opens (no app card)', await T('glimpse-open-in-app').count() == 0, page.url)
            # Series page: Radix tabs by mouse click
            await page.goto(BASE + '/series/all-india-jee?tab=archive'); await page.wait_for_timeout(2500)
            await page.screenshot(path=f'{SS}/series_tab_archive.png')
            print('series ?tab=archive main:', (await page.locator('main').inner_text())[:300].replace(chr(10),' | '))
            tabs = page.locator('[role="tab"]')
            n = await tabs.count(); say('P: series page has Radix tabs', n > 1, n)
            if n > 1:
                sel0 = await tabs.nth(0).get_attribute('aria-selected')
                async with ctx.expect_page(timeout=6000) as pp:
                    await tabs.nth(2).click()
                tab = await pp.value; await tab.close(); await page.wait_for_timeout(600)
                say('P: series tab click -> Play Store and the tab did NOT switch underneath',
                    await tabs.nth(2).get_attribute('aria-selected') != 'true' and 'tab=archive' in page.url,
                    (await tabs.nth(2).get_attribute('aria-selected'), page.url, sel0))
                await page.goto(BASE + '/series/all-india-jee?tab=archive'); await page.wait_for_timeout(2500)
                try:
                    async with ctx.expect_page(timeout=6000) as pp:
                        await tabs.nth(3).tap()
                    t2 = await pp.value; await t2.close()
                    opened = True
                except Exception:  # noqa: BLE001
                    opened = False
                await page.wait_for_timeout(600)
                say('P: series tab TAP -> Play Store and tab did NOT switch', opened and await tabs.nth(3).get_attribute('aria-selected') != 'true' and 'tab=archive' in page.url,
                    (opened, await tabs.nth(3).get_attribute('aria-selected'), page.url))
                # Keyboard: focus first tab, ArrowRight
                await page.goto(BASE + '/series/all-india-jee?tab=archive'); await page.wait_for_timeout(2500)
                await tabs.nth(1).focus(); await page.keyboard.press('ArrowRight'); await page.wait_for_timeout(600)
                say('P: series tabs keyboard ArrowRight does not switch the tab (keyboard gap)', 'tab=archive' in page.url and await tabs.nth(2).get_attribute('aria-selected') != 'true',
                    (page.url, await tabs.nth(2).get_attribute('aria-selected')))
            # Keyboard Enter on PYQ start
            await page.goto(BASE + '/exams/jee-main/pyq'); await T('pyq-start-g1').wait_for(timeout=15000)
            before = page.url
            try:
                async with ctx.expect_page(timeout=6000) as pp:
                    await T('pyq-start-g1').focus(); await page.keyboard.press('Enter')
                t3 = await pp.value; ok = PLAY in t3.url; await t3.close()
            except Exception as e:  # noqa: BLE001
                ok = False; print('enter err', e)
            await page.wait_for_timeout(500)
            say('P: keyboard Enter on PYQ Start -> Play Store, page stays', ok and page.url == before, page.url)
            # PYQ tap
            try:
                async with ctx.expect_page(timeout=6000) as pp:
                    await T('pyq-start-g1').tap()
                t4 = await pp.value; await t4.close(); ok = True
            except Exception:  # noqa: BLE001
                ok = False
            await page.wait_for_timeout(500)
            say('P: touch tap on PYQ Start -> Play Store, page stays', ok and page.url == before, page.url)
            # sub-pages direct
            for p in ('/exams/jee-main/mocks', '/score-200/bloodline', '/series/all-india-jee/analysis', '/choice/x', '/exams/jee-main/results', '/series/other'):
                await page.goto(BASE + p); await page.wait_for_timeout(2000)
                say(f'P: direct {p} -> app card', await T('glimpse-open-in-app').count() == 1, page.url)
            # app card "Home dekho" works
            await T('glimpse-open-home').click(); await page.wait_for_url('**/home', timeout=8000)
            say('P: app card Home dekho -> /home', page.url.endswith('/home'))
            # footer + header links on /home
            await page.wait_for_timeout(1500)
            fl = await page.evaluate("()=>Array.from(document.querySelectorAll('footer a[href]')).map(a=>a.getAttribute('href')).slice(0,20)")
            print('footer links:', fl)
            hl = await page.evaluate("()=>Array.from(document.querySelectorAll('.site-header a[href], .site-header button')).map(a=>(a.dataset.testid||'')+'>'+(a.getAttribute('href')||'btn'))")
            print('header items:', hl)
            # logo
            if await T('public-header-logo').count():
                await T('public-header-logo').click(); await page.wait_for_timeout(1200)
                say('P: logo in glimpse returns Home', page.url.endswith('/home'), page.url)
            await page.screenshot(path=f'{SS}/home.png')
            w = [c for c in calls if c[0] != 'GET']
            say('P: glimpse made no write calls', not w, w[:5])
            print('non-glimpse GETs:', sorted({c[1] for c in calls if 'glimpse' not in c[1]})[:40])
        finally:
            await br.close()
    print(f'TOTAL {len(RES)} PASS {sum(RES)} FAIL {len(RES) - sum(RES)}')

asyncio.run(main())
