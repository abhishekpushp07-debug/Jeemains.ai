"""TEST-ONLY iteration 313: the phone bottom bar's Rapid Fire button looks like the app's (owner's 1 Dec screenshot):
a still royal-blue circle, the blue diamond with its flame inside turning clockwise once every 8 s, "QUIZ" in orange-gold; the
diamond never leaves the circle while turning; "reduce motion" stops it; the desktop header mark is unchanged.
Preview frontend with /api routed to tests/tp_bridge309.py (isolated DB). Run via tests/runners/quiz_ui.sh
"""
import asyncio
import math
import os
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge309'); os.environ.setdefault('BRIDGE_PORT', '8809')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import BASE, RESULT, open_as, quiet, say  # noqa: E402
from android_ua import as_android  # noqa: E402  (the Google Play contract is Android's since 5 Dec)

SS = '/app/.screenshots/ui313'; os.makedirs(SS, exist_ok=True)
ANGLE = """() => { const i = document.querySelector('[data-testid="bottom-tab-quiz-orb"] img'); const m = getComputedStyle(i).transform;
  if (!m || m === 'none') return 0; const v = m.match(/matrix\\(([^)]+)\\)/)[1].split(',').map(Number); return Math.round(Math.atan2(v[1], v[0]) * 180 / Math.PI); }"""


async def phone(pw, width):
    tag = f'{width}px'
    br, page, bad, logs = await open_as(pw, 'student', 'mob')
    await as_android(page)
    try:
        await page.set_viewport_size({'width': width, 'height': 780})
        await page.goto(BASE + '/home')
        await page.get_by_test_id('bottom-tab-quiz-orb').wait_for(timeout=30000)
        await page.wait_for_timeout(800)
        T = page.get_by_test_id
        btn = T('bottom-tab-rapid-fire')
        label = await btn.evaluate("a => [...a.querySelectorAll('span')].filter(s => s.textContent.trim() === 'Quiz').pop().innerText.trim()")
        say(f'{tag}: label QUIZ, Play Store link kept', label == 'QUIZ' and 'play.google.com' in (await btn.get_attribute('href') or ''), label)
        g = await page.evaluate("""() => { const o = document.querySelector('[data-testid="bottom-tab-quiz-orb"]'), i = o.querySelector('img'), s = getComputedStyle(o), c = getComputedStyle(i);
          const b = o.getBoundingClientRect(), bar = document.querySelector('[data-testid="bottom-tabs"]').getBoundingClientRect(), l = [...o.closest('a').querySelectorAll('span')].filter(s => s.textContent.trim() === 'Quiz' && s.getBoundingClientRect().height > 0)[0];
          return {w: b.width, h: b.height, top: b.top, barTop: bar.top, radius: s.borderRadius, ow: i.offsetWidth, oh: i.offsetHeight, anim: c.animationName, dur: c.animationDuration,
                  timing: c.animationTimingFunction, orbAnim: s.animationName, color: getComputedStyle(l).color, labelTop: l.getBoundingClientRect().top, orbBottom: b.bottom}; }""")
        want = 52 if width <= 340 else 60
        say(f'{tag}: circle {want}px, round, half above the bar, label below it', round(g['w']) == want and round(g['h']) == want and g['radius'] == '50%'
            and g['top'] < g['barTop'] < g['orbBottom'] and g['labelTop'] >= g['orbBottom'] - 1, g)
        say(f'{tag}: only the diamond turns: 8s linear, circle still', g['anim'] == 'quiz-spin' and g['dur'] == '8s' and g['timing'] == 'linear' and g['orbAnim'] == 'none', g)
        inner = g['w'] / 2 - 2
        say(f'{tag}: diamond tips stay inside the circle at any angle', g['oh'] / 2 < inner and g['ow'] / 2 < inner, (g['oh'] / 2, inner))
        say(f'{tag}: QUIZ is orange-gold', g['color'] in ('rgb(247, 169, 40)',), g['color'])
        a = []
        for k in range(3):
            a.append(await page.evaluate(ANGLE))
            await T('bottom-tabs').screenshot(path=f'{SS}/{width}_bar_{k}.png')
            await page.wait_for_timeout(1000)
        d = [((a[i + 1] - a[i]) % 360) for i in range(2)]
        say(f'{tag}: turning clockwise ~45 deg a second', all(30 <= x <= 60 for x in d), (a, d))
        box = await T('bottom-tab-quiz-orb').bounding_box()
        await page.screenshot(path=f'{SS}/{width}_orb_close.png', clip={'x': box['x'] - 30, 'y': box['y'] - 12, 'width': box['width'] + 60, 'height': box['height'] + 40})
        await page.screenshot(path=f'{SS}/{width}_home.png')
        await page.emulate_media(reduced_motion='reduce')
        await page.wait_for_timeout(300)
        r1 = await page.evaluate(ANGLE); await page.wait_for_timeout(800); r2 = await page.evaluate(ANGLE)
        say(f'{tag}: reduce motion: diamond still', r1 == r2 == 0, (r1, r2))
        b, l = quiet(bad, logs)
        b = [x for x in b if '/collect/v1/batch' not in x[1]]
        say(f'{tag}: no failed calls or page errors', not b and not [y for y in l if '403' not in y], (b, l[:3]))
    finally:
        await br.close()


async def desk(pw):
    br, page, bad, logs = await open_as(pw, 'student', 'desk')
    await as_android(page)
    try:
        await page.goto(BASE + '/home')
        await page.get_by_test_id('header-rapid-fire').wait_for(timeout=30000)
        h = page.get_by_test_id('header-rapid-fire')
        say('desk: header mark unchanged (Rapid Fire words, no circle), bottom bar hidden', (await h.inner_text()).strip().lower().endswith('rapid fire')
            and await h.locator('.quiz-orb').count() == 0 and not await page.get_by_test_id('bottom-tabs').is_visible(), await h.inner_text())
        await page.screenshot(path=f'{SS}/desk_header.png', clip={'x': 0, 'y': 0, 'width': 1920, 'height': 120})
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for w in (390, 340):
            await phone(pw, w)
        await desk(pw)
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


asyncio.run(main())
