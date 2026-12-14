"""TEST-ONLY browser walk (6 Dec 2026): the header QUIZ orb. Desktop / laptop browsers (Chromium, any width from 768 px; Mac Safari):
the header's Rapid Fire item is the bottom bar's orb (dark blue circle, spinning diamond, "QUIZ" exactly below), inside the header (same
height, one line), same link as before. Every tablet (iPad old / new, upright / sideways; Android tablet) and phone (iPhone upright /
sideways, Android phone) keeps what it had; the phones' bottom-bar orb is untouched. Preview frontend with /api routed to
tests/signin_bridge.py (disposable DB). Run: bash tests/runners/signin_ui.sh ui_header_orb
"""
import asyncio
import os

from playwright.async_api import async_playwright

from signin_walk_kit import BASE, DEVICES, open_dev, no_errors, say, sign_in, total

SHOTS = '/app/.screenshots/header_orb/'
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
PLAY = 'https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15'
DESK = ['laptop', 'desktop', 'laptop_1024', 'laptop_900', 'laptop_800', 'laptop_768', 'mac']
# name: what the header item looked like before (and still must): label shown, link
OLD = {'ipad_old': (False, ARENA), 'ipad_new': (True, ARENA), 'ipad_new_side': (True, ARENA), 'ipad_old_side': (True, ARENA),
       'android_tab': (False, PLAY), 'android_tab_side': (True, PLAY), 'iphone_side': (True, ARENA)}
GEO = """() => { const a = document.querySelector('[data-testid=header-rapid-fire]'), o = a.querySelector('.quiz-orb'),
  t = document.createTreeWalker(a, NodeFilter.SHOW_TEXT, {acceptNode: n => /quiz/i.test(n.nodeValue) ? 1 : 3}).nextNode(), rg = document.createRange();
  rg.selectNodeContents(t); const s = t.parentElement,
  h = document.querySelector('header'), nav = document.querySelector('[data-testid=header-nav]'), r = e => e.getBoundingClientRect().toJSON();
  return {a: r(a), o: r(o), s: rg.getBoundingClientRect().toJSON(), h: r(h), nav: r(nav), text: a.innerText.trim(), anim: getComputedStyle(o.querySelector('img')).animationName,
    bg: getComputedStyle(o).backgroundImage, col: getComputedStyle(s).color, inner: (() => { const i = h.querySelector('.header-inner') || h; return [i.scrollWidth, i.clientWidth]; })()}; }"""


async def desk(pw, name):
    br, ctx, page = await open_dev(pw, name)
    _, vw, vh, _, _ = DEVICES[name]
    try:
        await page.goto(BASE + '/', wait_until='domcontentloaded')
        await page.get_by_test_id('free-landing-page').wait_for(timeout=45000)
        say(f'{name} signed out: no Rapid Fire item in the header, as before', await page.get_by_test_id('header-rapid-fire').count() == 0)
        await sign_in(page)
        await page.wait_for_timeout(1500)
        orb = page.get_by_test_id('header-quiz-orb')
        say(f'{name}: the QUIZ orb is in the header', await orb.is_visible())
        g = await page.evaluate(GEO)
        say(f'{name}: it says QUIZ', g['text'].upper() == 'QUIZ', g['text'])
        say(f'{name}: QUIZ is exactly below the orb, centred', g['s']['y'] >= g['o']['y'] + g['o']['height'] - 0.5 and abs((g['s']['x'] + g['s']['width'] / 2) - (g['o']['x'] + g['o']['width'] / 2)) <= 1.5, (g['o'], g['s']))
        say(f'{name}: orb and QUIZ sit inside the header', g['o']['y'] >= g['h']['y'] and g['s']['y'] + g['s']['height'] <= g['h']['y'] + g['h']['height'], (g['o'], g['s'], g['h']))
        say(f'{name}: the bottom bar look (dark blue circle, gold QUIZ)', 'radial-gradient' in g['bg'] and g['col'] == 'rgb(247, 169, 40)', (g['bg'][:60], g['col']))
        t1 = await page.evaluate("() => getComputedStyle(document.querySelector('[data-testid=header-quiz-orb] img')).transform")
        await page.wait_for_timeout(700)
        t2 = await page.evaluate("() => getComputedStyle(document.querySelector('[data-testid=header-quiz-orb] img')).transform")
        say(f'{name}: the diamond spins', g['anim'] == 'quiz-spin' and t1 != t2, (g['anim'], t1, t2))
        hh, nh = g['h']['height'], g['nav']['height']
        await page.evaluate("() => { document.querySelector('[data-testid=header-rapid-fire]').style.display = 'none'; }")
        h0, n0 = await page.evaluate("() => [document.querySelector('header').getBoundingClientRect().height, document.querySelector('[data-testid=header-nav]').getBoundingClientRect().height]")
        await page.evaluate("() => { document.querySelector('[data-testid=header-rapid-fire]').style.display = ''; }")
        say(f'{name}: header height unchanged by it', abs(hh - h0) < 0.5, (hh, h0))
        say(f'{name}: the nav pill keeps its height too', abs(nh - n0) < 0.5, (nh, n0))
        say(f'{name}: orb and QUIZ drawn inside the nav pill', g['o']['y'] >= g['nav']['y'] and g['s']['y'] + g['s']['height'] <= g['nav']['y'] + g['nav']['height'], (g['o'], g['s'], g['nav']))
        say(f'{name}: header stays one line, nothing pushed out', g['nav']['height'] <= hh and g['inner'][0] <= g['inner'][1] + 1, (g['nav'], g['inner']))
        a = page.get_by_test_id('header-rapid-fire')
        say(f'{name}: same link as before (browser Rapid Fire, same tab, names kept)', await a.get_attribute('href') == ARENA and await a.get_attribute('target') is None
            and await a.get_attribute('title') == 'Rapid Fire · play in your browser' and await a.get_attribute('aria-label') == 'Rapid Fire: play in your browser')
        say(f'{name}: no bottom bar on this screen', not await page.get_by_test_id('bottom-tabs').is_visible() if await page.get_by_test_id('bottom-tabs').count() else True)
        await page.screenshot(path=SHOTS + name + '_header.jpeg', quality=50, clip={'x': 0, 'y': 0, 'width': vw, 'height': 90})
        if name in ('laptop', 'mac'):
            await page.evaluate("() => localStorage.setItem('jeelive-theme', 'dark')")
            n = len(page.errs)
            await page.reload(wait_until='domcontentloaded')
            await orb.wait_for(timeout=30000)
            await page.wait_for_timeout(800)
            cut = [e for e in page.errs[n:] if e.endswith('due to access control checks.')]  # Safari cancelling in-flight calls on reload
            page.errs[n:] = [e for e in page.errs[n:] if e not in cut]; page.cdn += cut
            await page.screenshot(path=SHOTS + name + '_header_dark.jpeg', quality=50, clip={'x': 0, 'y': 0, 'width': vw, 'height': 90})
            await page.emulate_media(reduced_motion='reduce')
            await page.wait_for_timeout(300)
            say(f'{name}: reduce motion -> the diamond stands still', await page.evaluate("() => getComputedStyle(document.querySelector('[data-testid=header-quiz-orb] img')).animationName") == 'none')
            await page.emulate_media(reduced_motion='no-preference')
            await a.hover()
            await page.wait_for_timeout(300)
            await a.click()
            await page.wait_for_url(ARENA + '**', timeout=15000)
            say(f'{name}: clicking it opens browser Rapid Fire in the same tab', page.url.startswith(ARENA))
        no_errors(page, name)
    finally:
        await br.close()


async def keeps(pw, name):
    br, ctx, page = await open_dev(pw, name)
    try:
        await sign_in(page)
        await page.wait_for_timeout(1500)
        say(f'{name}: no QUIZ orb in the header', await page.get_by_test_id('header-quiz-orb').count() == 0)
        a = page.get_by_test_id('header-rapid-fire')
        if name in OLD:
            label, href = OLD[name]
            say(f'{name}: today\'s Rapid Fire button, as before', await a.is_visible() and await a.get_attribute('href') == href)
            span_on = await page.evaluate("""() => { const a = document.querySelector('[data-testid=header-rapid-fire]'),
              t = document.createTreeWalker(a, NodeFilter.SHOW_TEXT, {acceptNode: n => /rapid fire/i.test(n.nodeValue) ? 1 : 3}).nextNode();
              if (!t) return false; const rg = document.createRange(); rg.selectNodeContents(t); return rg.getBoundingClientRect().width > 0; }""")
            say(f'{name}: its label {"shown" if label else "hidden (icon only)"}, as before', span_on == label)
            if label:
                say(f'{name}: it still says RAPID FIRE', (await a.inner_text()).strip().upper() == 'RAPID FIRE', await a.inner_text())
            say(f'{name}: no bottom bar on this screen', not await page.get_by_test_id('bottom-tabs').is_visible() if await page.get_by_test_id('bottom-tabs').count() else True)
        else:  # phones upright, Android phone sideways: no header item, the bottom bar's orb as before
            say(f'{name}: no Rapid Fire item visible in the header, as before', not await a.is_visible() if await a.count() else True)
            if DEVICES[name][1] < 768:
                b = page.get_by_test_id('bottom-tab-quiz-orb')
                say(f'{name}: the bottom bar QUIZ orb as before', await b.is_visible() and (await page.get_by_test_id('bottom-tab-rapid-fire').inner_text()).strip().upper() == 'QUIZ')
        await page.screenshot(path=SHOTS + name + '.jpeg', quality=45)
        no_errors(page, name)
    finally:
        await br.close()


async def main():
    os.makedirs(SHOTS, exist_ok=True)
    async with async_playwright() as pw:
        for name in DESK:
            await desk(pw, name)
        for name in list(OLD) + ['iphone', 'android_phone', 'android_phone_side']:
            await keeps(pw, name)
    total()

asyncio.run(main())
