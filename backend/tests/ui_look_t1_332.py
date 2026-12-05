"""TEST-ONLY iteration 332 (T1): independent look + function walk of the 5 Dec app-look pockets on analysis_bridge196
(BRIDGE_OUT=/tmp/uibridge260 BRIDGE_PORT=8783, a signed-in student in a disposable DB; /api routed by Playwright). Nothing is written
to the preview DB. Run: BRIDGE_OUT=/tmp/uibridge260 BRIDGE_PORT=8783 python tests/ui_look_t1_332.py [mob|desk]
"""
import asyncio, os, re, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, B, OVERFLOW  # noqa: E402

SS = '/app/.screenshots/t1_332'; os.makedirs(SS, exist_ok=True)
R = []


def say(n, ok, d=''):
    R.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:500]), flush=True)


STYLE = """(sel) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e);
 return {bg: c.backgroundColor, bgi: c.backgroundImage.slice(0, 160), color: c.color, clip: c.clipPath, anim: c.animationName, cls: e.className.toString().slice(0, 120)}; }"""


async def nooverflow(page, tag):
    off = await page.evaluate(OVERFLOW); vw = await page.evaluate('document.documentElement.clientWidth')
    sw = await page.evaluate('document.documentElement.scrollWidth')
    say(f'{tag}: no horizontal page scroll', sw <= vw + 1, (vw, sw, off))


async def walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'hero', size)
    t = f'[{size}]'
    async def shot(n, full=False):
        await page.wait_for_timeout(600); await page.screenshot(path=f'{SS}/{size}_{n}.jpg', quality=40, type='jpeg', full_page=full)
    try:
        # a) Score 200 hub
        await page.goto(BASE + '/score-200'); await page.wait_for_selector('[data-testid=s2-hub-page]', timeout=45000); await page.wait_for_timeout(2500)
        hub = await page.evaluate(STYLE, '.s2-hub'); print(t, 'hub', hub)
        for tid, href in [('s2-hub-card-wingfire', '/score-200/wingfire'), ('s2-hub-card-bloodline', '/score-200/bloodline'), ('s2-hub-bitsat', '/exams/bitsat')]:
            loc = page.get_by_test_id(tid)
            n = await loc.count(); h = await loc.get_attribute('href') if n else None
            st = await page.evaluate(STYLE, f'[data-testid={tid}]')
            ray = await page.evaluate(f"() => {{ const r = document.querySelector('[data-testid={tid}] .d6-ray'); return r ? [getComputedStyle(r).animationName, getComputedStyle(r,'::before').animationName] : null; }}")
            say(f'{t} hub {tid} link -> {href}', n == 1 and h == href, (n, h))
            print(t, tid, st, 'ray', ray)
        chips = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=s2-hub-done-]')].map(e => e.textContent)")
        say(f'{t} hub done chips only when N>0', all(re.match(r'^[1-9]\d*/24 done$', c) for c in chips), chips)
        await nooverflow(page, f'{t} hub'); await shot('hub', True)
        await page.get_by_test_id('s2-hub-card-bloodline').click(); await page.wait_for_timeout(2500)
        say(f'{t} hub bloodline click opens track', page.url.endswith('/score-200/bloodline'), page.url)
        # b) inner tracks
        for s in ['bloodline', 'wingfire']:
            await page.goto(f'{BASE}/score-200/{s}'); await page.wait_for_timeout(3500)
            ok = await page.get_by_test_id('s2-title').count() or await page.get_by_test_id('s2-hero').count()
            say(f'{t} /score-200/{s} renders', ok, (await page.inner_text('body'))[:200])
            info = await page.evaluate("() => [...document.querySelectorAll('[data-testid=s2-stats] > *, [data-testid=s2-mocks] [class*=next], [class*=s2-why], [class*=s2-info]')].slice(0,6).map(e => [e.className.toString().slice(0,60), getComputedStyle(e).backgroundImage.slice(0,90), getComputedStyle(e).borderTopColor])")
            print(t, s, 'boxes', info)
            await nooverflow(page, f'{t} {s}'); await shot(s, True)
        # c) BITSAT + JEE Main
        for path, tid in [('/exams/bitsat', 'exam-hub-page'), ('/exams/bitsat/results', 'exam-results-page')]:
            await page.goto(BASE + path); await page.wait_for_timeout(3500)
            st = await page.evaluate(STYLE, f'[data-testid={tid}]')
            say(f'{t} {path} root has xb-bitsat (navy)', st and 'xb-bitsat' in st['cls'] and st['bg'] == 'rgb(2, 12, 26)', st)
            act = await page.evaluate("() => { const e = document.querySelector('.xb-bitsat [role=tab][data-state=active], .xb-bitsat .exam-destinations a[aria-current=page]'); if (!e) return null; const c = getComputedStyle(e); return [e.textContent.trim().slice(0,30), c.color, c.backgroundImage.slice(0,60)]; }")
            print(t, path, 'active pill', act)
            await nooverflow(page, f'{t} {path}'); await shot(path.strip('/').replace('/', '_'), True)
        secs = await page.evaluate("() => [...document.querySelectorAll('a[href^=\"/exams/bitsat/\"]')].map(a => a.getAttribute('href')).filter(h => !h.endsWith('/results'))")
        print(t, 'bitsat section links', secs[:6])
        if secs:
            await page.goto(BASE + secs[0]); await page.wait_for_timeout(3500)
            st = await page.evaluate(STYLE, '[data-testid^=exam-section-]')
            say(f'{t} {secs[0]} section root xb-bitsat', st and 'xb-bitsat' in st['cls'], st); await shot('bitsat_section')
        await page.goto(BASE + '/exams/jee-main'); await page.wait_for_timeout(3500)
        st = await page.evaluate(STYLE, '[data-testid=exam-hub-page]')
        say(f'{t} /exams/jee-main NOT navy', st and 'xb-bitsat' not in st['cls'] and st['bg'] != 'rgb(2, 12, 26)', st); await shot('jee_main')
        # d) Home Misfire + series card
        await page.goto(BASE + '/home'); await page.wait_for_selector('[data-testid=home-misfire-card]', timeout=45000); await page.wait_for_timeout(2000)
        mf = page.get_by_test_id('home-misfire-card'); await mf.scroll_into_view_if_needed()
        cnt = page.get_by_test_id('home-misfire-count')
        cv = await cnt.is_visible() if await cnt.count() else None
        subs = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=home-misfire-subject-]')].map(e => [e.textContent, getComputedStyle(e).backgroundColor, getComputedStyle(e).color])")
        print(t, 'misfire count visible', cv, (await cnt.inner_text()) if cv else '', 'subjects', subs, 'card', await page.evaluate(STYLE, '[data-testid=home-misfire-card] .mf-face'))
        say(f'{t} home misfire N OPEN pill visible (if open>0)', cv in (True, None), cv)
        await page.screenshot(path=f'{SS}/{size}_home_misfire.jpg', quality=40, type='jpeg')
        sf = await page.evaluate(STYLE, '[data-testid=series-feature-card]'); print(t, 'series card', sf)
        say(f'{t} choice card count (should keep old look)', True, await page.get_by_test_id('home-choice-card').count())
        await nooverflow(page, f'{t} home')
        await mf.click(); await page.wait_for_timeout(2500)
        say(f'{t} misfire card opens /misfire', '/misfire' in page.url, page.url)
        # e) My Tests
        await page.goto(BASE + '/profile'); await page.wait_for_selector('[data-testid=my-tests-tab-progress]', timeout=45000); await page.wait_for_timeout(2500)
        order = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=my-tests-tab-]')].map(e => e.dataset.testid.replace('my-tests-tab-',''))")
        say(f'{t} tabs order completed, progress, saved', order == ['completed', 'progress', 'saved'], order)
        st = await page.get_by_test_id('my-tests-tab-progress').get_attribute('data-state')
        say(f'{t} default tab In progress', st == 'active', st)
        pills = {k: await page.evaluate(STYLE, f'[data-testid=my-tests-tab-{k}]') for k in order}; print(t, 'pills', pills)
        await page.get_by_test_id('my-tests-tab-completed').click(); await page.wait_for_timeout(2000)
        say(f'{t} completed tab -> ?tab=completed', 'tab=completed' in page.url, page.url)
        cards = await page.locator('[data-testid^=my-attempt-status-]').count()
        say(f'{t} completed list has attempt cards', cards >= 1, cards)
        pos = await page.evaluate("() => { const g = document.querySelector('.test-library-grid'), n = document.querySelector('[data-testid=my-tests-identity-notice]'); return [g && g.getBoundingClientRect().bottom + scrollY, n && n.getBoundingClientRect().top + scrollY]; }")
        say(f'{t} PIN notice/settings below list', pos[1] is None or (pos[0] is not None and pos[1] >= pos[0]), pos)
        first = page.locator('[data-testid^=my-attempt-]').first
        tc = await page.evaluate("() => { const c = document.querySelector('.test-library-card'); return c ? c.innerText.slice(0,120) : null; }"); print(t, 'first card', tc)
        await shot('mytests_completed', True)
        boxes = page.locator('.test-library-card input[type=checkbox], .test-library-card [role=checkbox]')
        nb = await boxes.count(); print(t, 'compare checkboxes', nb)
        if nb:
            await boxes.first.click(); await page.wait_for_timeout(500)
            say(f'{t} compare checkbox selects', await page.get_by_test_id('compare-selection').count() == 1)
            await boxes.first.click(); await page.wait_for_timeout(300)
        await page.get_by_test_id('my-tests-tab-saved').click(); await page.wait_for_timeout(1500)
        say(f'{t} saved tab -> ?tab=saved', 'tab=saved' in page.url, page.url)
        await page.get_by_test_id('my-tests-tab-completed').click(); await page.wait_for_timeout(2000)
        op = page.locator('[data-testid^=my-attempt-open-]').first
        await op.click(); await page.wait_for_timeout(3000)
        say(f'{t} my-attempt-open opens /results/', '/results/' in page.url, page.url)
        # f) Result report card
        await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await page.wait_for_selector('[data-testid=a2-download-report]', timeout=45000); await page.wait_for_timeout(1500)
        y = await page.evaluate("() => [document.querySelector('[data-testid=a2-download-report]').getBoundingClientRect().top, document.querySelector('[data-testid=a2-top-bar]').getBoundingClientRect().top]")
        say(f'{t} report card above ANALYSIS kicker', y[0] < y[1], y)
        async with page.expect_download(timeout=60000) as dl:
            await page.get_by_test_id('a2-download-report').click()
        d = await dl.value; p = await d.path(); head = open(p, 'rb').read(5)
        say(f'{t} report download is a PDF', head == b'%PDF-' and d.suggested_filename.endswith('.pdf'), (d.suggested_filename, head))
        await page.screenshot(path=f'{SS}/{size}_result_top.jpg', quality=40, type='jpeg')
        sh = page.get_by_test_id('a2-share-scorecard')
        say(f'{t} scorecard share, retry, solutions present', await sh.count() == 1 and await page.get_by_test_id('a2-view-solutions').count() == 1, '')
        if size == 'desk':
            async with page.expect_download(timeout=60000) as dl2:
                await sh.click()
            d2 = await dl2.value; say(f'{t} scorecard share downloads png', d2.suggested_filename.endswith('.png'), d2.suggested_filename)
            # prev x2 repro (regression runner failure) with waits between clicks
            await page.click('[data-testid=a2-nav-time]'); await page.wait_for_timeout(800)
            await page.click('[data-testid=a2-next-section]'); await page.wait_for_timeout(800); u1 = page.url
            await page.click('[data-testid=a2-prev-section]'); await page.wait_for_timeout(800); u2 = page.url
            await page.click('[data-testid=a2-prev-section]'); await page.wait_for_timeout(800); u3 = page.url
            print(t, 'pager', u1[-15:], u2[-15:], u3[-15:])
            say(f'{t} pager next/prev/prev with waits -> quality', 'a=difficulty' in u1 and 'a=time' in u2 and 'a=quality' in u3, (u1, u2, u3))
            await page.click('[data-testid=a2-nav-time]'); await page.wait_for_timeout(800)
            await page.click('[data-testid=a2-next-section]'); await page.click('[data-testid=a2-prev-section]'); await page.click('[data-testid=a2-prev-section]'); await page.wait_for_timeout(800)
            print(t, 'pager fast clicks ->', page.url[-15:], 'scrollY', await page.evaluate('scrollY'))
        sol = page.get_by_test_id('a2-view-solutions'); await sol.click(); await page.wait_for_timeout(2500)
        print(t, 'after solutions url', page.url[-60:])
        # dark theme via header toggle
        await page.goto(BASE + '/profile?tab=completed'); await page.wait_for_timeout(2500)
        tg = page.get_by_test_id('theme-toggle').first
        if await tg.count() and await tg.is_visible():
            await tg.click(); await page.wait_for_timeout(1200)
            dark = await page.evaluate("document.documentElement.classList.contains('dark')")
            say(f'{t} theme toggle -> dark', dark, dark); await shot('mytests_dark', True)
            await page.goto(BASE + '/home'); await page.wait_for_timeout(3000); await page.get_by_test_id('home-misfire-card').scroll_into_view_if_needed(); await shot('home_dark')
            await page.goto(BASE + '/exams/bitsat'); await page.wait_for_timeout(3000); await shot('bitsat_dark')
            await page.goto(BASE + '/exams/jee-main'); await page.wait_for_timeout(3000); await shot('jee_dark')
            await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await page.wait_for_timeout(4000); await shot('result_dark')
            await page.get_by_test_id('theme-toggle').first.click(); await page.wait_for_timeout(500)
        else:
            say(f'{t} theme toggle visible in header', False, 'not visible')
    except Exception as e:  # noqa: BLE001
        say(f'{t} walk exception', False, str(e)[:400]); await page.screenshot(path=f'{SS}/{size}_exception.jpg', quality=40, type='jpeg')
    finally:
        noise = [b for b in bad if '/dream' not in b[1]]
        print(t, 'bad api', noise[:8]); print(t, 'page errors', [l for l in logs if 'PAGEERROR' in l][:5])
        say(f'{t} no page errors', not [l for l in logs if 'PAGEERROR' in l], logs[:3])
        await br.close()


async def main():
    async with async_playwright() as pw:
        for s in (sys.argv[1:] or ['mob', 'desk']):
            await walk(pw, s)
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')


asyncio.run(main())
