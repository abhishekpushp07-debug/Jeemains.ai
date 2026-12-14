"""TEST-ONLY walk (6 Dec 2026), SEO Phase 1 pocket 6 "Try It Free": on the built PYQ question pages (same-origin test server
/root/p2/pyq_static.py -> tests/seo_pyq_bridge.py, isolated DB, no AI) a student taps an option or types a number and sees right or wrong,
then the solution opens. Chrome 1440 + WebKit iPhone 390. Nothing is sent or saved by the try.
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/seo_pyq_try_walk.py http://127.0.0.1:8792"""
import asyncio
import sys

from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
P = '/jee-main/pyq/2025-jan-22-shift-1'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


async def state(page, root='[data-testid=pyq-question-page]'):
    return await page.evaluate("""r => { const q = document.querySelector(r + ' .pyq-q'); if (!q) return null;
      const b = [...q.querySelectorAll('.pyq-opt')].map(x => ({k: x.dataset.key, d: x.disabled, c: x.className}));
      const v = q.querySelector('.pyq-verdict'), d = document.querySelector(r + ' .pyq-reveal');
      return {answer: q.dataset.answer, type: q.dataset.type, tried: q.dataset.tried || '', b, verdict: v ? v.textContent : null,
              vclass: v ? v.className : '', open: !!(d && d.open), shell: !!document.getElementById('seo-shell')}; }""", root)


async def walk(br, label, vw, vh, ua=None):
    kw = {'user_agent': ua, 'is_mobile': True, 'has_touch': True} if ua else {}
    ctx = await br.new_context(viewport={'width': vw, 'height': vh}, **kw)
    page = await ctx.new_page()
    errs, posts = [], []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('request', lambda r: r.method != 'GET' and r.url.startswith(BASE) and '/collect' not in r.url and posts.append(r.method + ' ' + r.url.replace(BASE, '')))
    raw = await (await page.request.get(BASE + P + '/q2')).text()
    check(f'{label}: built q2 has 4 option buttons, an empty verdict and a folded solution before any script',
          raw.count('class="pyq-opt"') == 4 and 'data-testid="pyq-option-D"' in raw and '<p class="pyq-verdict" role="status"' in raw
          and 'Pick an option to check your answer' in raw and '<details class="pyq-reveal" open' not in raw)
    raw21 = await (await page.request.get(BASE + P + '/q21')).text()
    check(f'{label}: built q21 (numerical) has the answer box and Check, no options', 'data-testid="pyq-num-input"' in raw21
          and 'data-testid="pyq-num-check"' in raw21 and 'class="pyq-opt"' not in raw21)

    await page.goto(BASE + P + '/q2', wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    s = await state(page)
    check(f'{label}: q2 drawn by the app: nothing tried, solution folded', s and not s['tried'] and not s['open'] and s['verdict'] == ''
          and not await page.locator('.pyq-solution').is_visible(), s)
    keys = s['answer'].split(',')
    wrong = next(k for k in 'ABCD' if k not in keys)
    await page.get_by_test_id(f'pyq-option-{wrong}').click()
    s = await state(page)
    shown = ' or '.join(f'({k})' for k in keys)
    check(f'{label}: a wrong tap says so and names the answer', s['tried'] == 'wrong' and s['verdict'] == f'Not this one. The answer is {shown}.'
          and 'is-wrong' in s['vclass'], s)
    check(f'{label}: the tapped option is marked wrong, the answer marked, all four locked',
          all(x['d'] for x in s['b']) and all(('is-key' in x['c']) == (x['k'] in keys) for x in s['b'])
          and 'is-wrong' in next(x['c'] for x in s['b'] if x['k'] == wrong), s['b'])
    check(f'{label}: the solution opens after the try', s['open'] and await page.locator('.pyq-solution').is_visible())
    await page.locator('.pyq-options').scroll_into_view_if_needed()
    await page.screenshot(path=f'/root/p2/try_{label}_q2.png')
    await page.get_by_test_id(f'pyq-option-{keys[0]}').click(force=True)
    s2 = await state(page)
    check(f'{label}: a second tap changes nothing', s2['verdict'] == s['verdict'] and s2['tried'] == 'wrong', s2)

    await page.locator('.pyq-next').first.click()
    await page.wait_for_function("() => (document.querySelector('[data-testid=pyq-question-page] h1') || {}).textContent?.includes('Question 3')", timeout=15000)
    s = await state(page)
    check(f'{label}: next question (in the app) starts fresh', s and not s['tried'] and s['verdict'] == '' and not s['open']
          and not any(x['d'] for x in s['b']), s)
    k3 = s['answer'].split(',')
    if ua:
        await page.get_by_test_id(f'pyq-option-{k3[0]}').tap()
    else:
        await page.get_by_test_id(f'pyq-option-{k3[0]}').focus()
        await page.keyboard.press('Enter')
    s = await state(page)
    check(f'{label}: the right answer ({"tap" if ua else "keyboard Enter"}) says Correct', s['tried'] == 'right'
          and s['verdict'] == 'Correct! The answer is ' + ' or '.join(f'({k})' for k in k3) + '.' and 'is-right' in s['vclass'] and s['open'], s)
    if ua:
        sw = await page.evaluate('() => document.documentElement.scrollWidth - window.innerWidth')
        check(f'{label}: no sideways scroll with the option buttons', sw <= 1, sw)

    await page.goto(BASE + P + '/q21', wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    s = await state(page)
    n_keys = s['answer'].split(',')
    box = page.locator('[data-testid=pyq-question-page] [data-testid=pyq-num-input]')
    fs = await box.evaluate('e => getComputedStyle(e).fontSize')
    check(f'{label}: the answer box is 16px (no iPhone zoom)', fs == '16px', fs)
    await box.fill('abc')
    await page.locator('[data-testid=pyq-question-page] [data-testid=pyq-num-check]').click()
    s = await state(page)
    check(f'{label}: not a number -> a hint, nothing locked, solution still folded', s['verdict'] == 'Type a number, like 12 or 2.5.'
          and not s['tried'] and not s['open'] and page.url.endswith('/q21'), s)
    try:
        right = str(float(n_keys[0].split('-')[0]) if '.' in n_keys[0] else int(n_keys[0].split('-')[0]))
    except ValueError:
        right = n_keys[0]
    await box.fill(right)
    await box.press('Enter')
    s = await state(page)
    check(f'{label}: the right number (Enter) says Correct, box locked, solution open', s['tried'] == 'right'
          and s['verdict'] == f'Correct! The answer is {" or ".join(n_keys)}.' and s['open'] and await box.is_disabled() and page.url.endswith('/q21'), (s, right))

    await page.reload(wait_until='domcontentloaded')
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    await box.fill('999999')
    await page.locator('[data-testid=pyq-question-page] [data-testid=pyq-num-check]').click()
    s = await state(page)
    check(f'{label}: a wrong number says so and names the answer', s['tried'] == 'wrong'
          and s['verdict'] == f'Not this one. The answer is {" or ".join(n_keys)}.', s)

    # a try on the built page while the app is still loading stays when the app draws its own copy
    slow = asyncio.Event()

    async def hold(route):
        await slow.wait()
        await route.continue_()
    await page.route('**/api/public/pyq/**', hold)
    asked = page.wait_for_event('request', lambda r: '/api/public/pyq/' in r.url, timeout=30000)
    await page.goto(BASE + P + '/q4', wait_until='domcontentloaded')
    await asked
    await page.wait_for_timeout(300)
    s = await state(page, '#seo-shell')
    k4 = s['answer'].split(',')
    w4 = next(k for k in 'ABCD' if k not in k4)
    await page.locator(f'#seo-shell [data-testid=pyq-option-{w4}]').click()
    s = await state(page, '#seo-shell')
    check(f'{label}: on the built page (app still loading) the try works', s['tried'] == 'wrong' and s['shell'] and s['open'], s)
    slow.set()
    await page.locator('#seo-shell').wait_for(state='detached', timeout=30000)
    await page.get_by_test_id('pyq-question-page').wait_for(timeout=30000)
    s = await state(page)
    check(f'{label}: the app\'s copy keeps that try (same answer, solution open)', s['tried'] == 'wrong' and s['open']
          and 'is-wrong' in next(x['c'] for x in s['b'] if x['k'] == w4), s)
    await page.unroute('**/api/public/pyq/**')

    check(f'{label}: no page errors', not errs, errs)
    check(f'{label}: a try sends nothing (no POST / PUT)', not posts, posts)
    await ctx.close()

    nojs = await br.new_context(viewport={'width': vw, 'height': vh}, java_script_enabled=False, **kw)
    pg = await nojs.new_page()
    await pg.goto(BASE + P + '/q2', wait_until='domcontentloaded')
    await pg.locator('#seo-shell .pyq-reveal summary').click()
    check(f'{label}: without JavaScript the 4 buttons show and the solution still opens', await pg.locator('#seo-shell .pyq-opt').count() == 4
          and await pg.locator('#seo-shell .pyq-solution').is_visible())
    await nojs.close()


async def main():
    async with async_playwright() as pw:
        ch = await pw.chromium.launch()
        await walk(ch, 'chrome1440', 1440, 900)
        await ch.close()
        wk = await pw.webkit.launch()
        await walk(wk, 'iphone390', 390, 844, IPHONE)
        await wk.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)


asyncio.run(main())
