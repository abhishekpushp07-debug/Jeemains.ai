"""TEST-ONLY T1 (iteration 340): independent adversarial browser walk for SEO pockets 8/9/10/11 on the fixture build (bridge + same-origin
static server from tests/runners/seo_pyq_build_walk.sh). window.print is stubbed except for one real Chrome page.pdf().
Run: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python3 tests/t1_seo_p11_walk.py http://127.0.0.1:8792"""
import asyncio, json, re, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
PAPER = '/jee-main/pyq/2025-jan-22-shift-1'
STUB = "window.__prints = 0; window.print = () => { window.__prints += 1; };"
R = []


def check(name, ok, detail=''):
    R.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


async def login(page):
    r = await page.request.post(BASE + '/api/auth/login', data=json.load(open('/tmp/seo_bridge.json')))
    return r.ok


async def open_page(page, path, tid):
    await page.goto(BASE + path, wait_until='domcontentloaded')
    await page.get_by_test_id(tid).wait_for(timeout=30000)
    await page.wait_for_timeout(600)


async def student_side(br, label, kw):
    ctx = await br.new_context(**kw)
    await ctx.add_init_script(STUB)
    page = await ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    # the paper page lists its public questions
    await open_page(page, PAPER, 'pyq-paper-page')
    qlinks = await page.evaluate("(P) => [...new Set([...document.querySelectorAll('[data-testid=pyq-paper-page] a[href]')].map(a => a.getAttribute('href')).filter(h => h.startsWith(P + '/q') && /\\/q\\d+$/.test(h)))]", PAPER)
    check(f'{label}: paper page lists its public questions', len(qlinks) >= 1, qlinks)
    # no PDF button on question / subject / chapter pages, signed out
    q1 = qlinks[0] if qlinks else PAPER + '/q1'
    await open_page(page, q1, 'pyq-question-page')
    check(f'{label}: no Save as PDF on a question page (signed out)', await page.locator('[data-pyq-pdf]').count() == 0)
    rep = await page.locator('a[href^="mailto:"]').filter(has_text='Report a mistake').count()
    how = await page.locator('a[href="/how-we-check"]').count()
    check(f'{label}: question page has "Report a mistake" mailto and "/how-we-check" link', rep >= 1 and how >= 1, (rep, how))
    mail = await page.locator('a[href^="mailto:"]').filter(has_text='Report a mistake').first.get_attribute('href') if rep else ''
    check(f'{label}: mailto names the question (subject has the path)', 'subject=' in mail and 'q' in mail, mail)
    chapters = await page.evaluate("() => [...document.querySelectorAll('a[href^=\"/jee-main/pyq/physics\"],a[href^=\"/jee-main/pyq/chemistry\"],a[href^=\"/jee-main/pyq/mathematics\"]')].map(a => a.getAttribute('href'))")
    for path in (chapters[:2] or []):
        r = await page.request.get(BASE + path)
        body = await r.text()
        check(f'{label}: no Save as PDF on subject/chapter page {path}', r.ok and 'data-pyq-pdf' not in body, r.status)
    # in-app hop: question -> paper, label stays the sign-in one; keyboard Enter on the link goes to sign-in in the app
    await page.evaluate("() => { window.__same = 1; }")
    hop = page.locator(f'[data-testid=pyq-question-page] a[href="{PAPER}"]').first
    if await hop.count():
        await hop.click()
        await page.get_by_test_id('pyq-paper-page').wait_for(timeout=15000)
        pdf = page.locator('[data-testid=pyq-paper-page] [data-testid=pyq-pdf]')
        check(f'{label}: in-app hop to paper, signed-out label kept', (await pdf.inner_text()).strip() == 'Save as PDF (free sign-in)')
        await pdf.focus()
        await page.keyboard.press('Enter')
        await page.get_by_test_id('auth-title').wait_for(timeout=15000)
        check(f'{label}: keyboard Enter on signed-out PDF link -> /login?next=paper in the app (no reload), no print',
              page.url.endswith('/login?next=%2Fjee-main%2Fpyq%2F2025-jan-22-shift-1') and await page.evaluate('window.__same') == 1 and await page.evaluate('window.__prints') == 0,
              (page.url, await page.evaluate('window.__same')))
    else:
        check(f'{label}: question page links back to its paper', False, 'no link')
    # signed in
    check(f'{label}: (setup) TEST owner signed in', await login(page))
    await open_page(page, q1, 'pyq-question-page')
    check(f'{label}: signed in, still no PDF button on a question page', await page.locator('[data-pyq-pdf]').count() == 0)
    await page.evaluate("() => { window.__same = 2; }")
    hop = page.locator(f'[data-testid=pyq-question-page] a[href="{PAPER}"]').first
    if await hop.count():
        await hop.click()
        await page.get_by_test_id('pyq-paper-page').wait_for(timeout=15000)
        try:
            await page.wait_for_function("() => (document.querySelector('[data-testid=pyq-paper-page] [data-testid=pyq-pdf]')||{}).textContent === 'Save as PDF'", timeout=8000)
            ok = True
        except Exception:
            ok = False
        check(f'{label}: signed in, in-app hop from question to paper relabels to "Save as PDF"', ok, await page.locator('[data-testid=pyq-pdf]').first.inner_text())
    pdf = page.locator('[data-testid=pyq-paper-page] [data-testid=pyq-pdf]')
    await pdf.focus()
    await page.keyboard.press('Enter')
    await page.wait_for_function('() => window.__prints >= 1', timeout=10000)
    check(f'{label}: keyboard Enter prints (stays on paper, same app)', page.url.endswith(PAPER) and await page.evaluate('window.__same') == 2, page.url)
    await pdf.click()
    await page.wait_for_function('() => window.__prints >= 2', timeout=10000)
    info = await page.evaluate("""() => { const b = [...document.querySelectorAll('#pyq-print')];
      const qs = b[0] ? [...b[0].querySelectorAll('.pp-q')] : [];
      return {boxes: b.length, qs: qs.length, opts: qs.map(q => q.querySelectorAll('.pp-opts li').length),
        steps: qs.map(q => q.querySelectorAll('.pp-steps li').length), kerr: b[0] ? b[0].querySelectorAll('.katex-error').length : -1,
        head: b[0] ? b[0].querySelector('.pp-head p').textContent : '', brokenImgs: b[0] ? [...b[0].querySelectorAll('img')].filter(i => i.complete && !i.naturalWidth).length : -1,
        ids: b[0] ? /[0-9a-f]{8}-[0-9a-f]{4}-/.test(b[0].innerHTML) : null}; }""")
    check(f'{label}: clicking twice before afterprint leaves exactly one #pyq-print', info['boxes'] == 1, info)
    check(f'{label}: print copy has one section per public question on the paper', info['qs'] == len(qlinks), (info['qs'], len(qlinks)))
    check(f'{label}: header count matches ("N of the paper\'s M questions")', info['head'].startswith(f"{len(qlinks)} of the paper's"), info['head'])
    check(f'{label}: every MCQ has 4 options, numericals 0; every question has >=1 step', all(o in (0, 4) for o in info['opts']) and all(s >= 1 for s in info['steps']), info)
    check(f'{label}: no KaTeX errors, no broken pictures, no internal ids', info['kerr'] == 0 and info['brokenImgs'] == 0 and not info['ids'], info)
    await page.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
    check(f'{label}: afterprint cleans up', await page.evaluate("() => !document.getElementById('pyq-print') && !document.body.classList.contains('pyq-printing')"))
    # Ctrl+P on the site without the button: the normal page prints (root not hidden)
    await page.emulate_media(media='print')
    check(f'{label}: plain browser print without the button still shows the page', await page.evaluate("() => getComputedStyle(document.getElementById('root')).display") != 'none')
    await page.emulate_media(media='screen')
    check(f'{label}: no page errors', not errs, errs)
    await ctx.close()


async def admin_side(br, label, kw):
    ctx = await br.new_context(**kw)
    page = await ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    await ctx.request.post(BASE + '/api/auth/login', data=json.load(open('/tmp/seo_bridge.json')))
    await page.goto(BASE + '/super-admin', wait_until='domcontentloaded')
    card = page.get_by_test_id('seo-search-students')
    await card.wait_for(timeout=30000)
    await page.get_by_test_id('seo-students-summary').wait_for(timeout=15000)
    order = await page.evaluate("""() => { const all = [...document.querySelectorAll('[data-testid]')].map(e => e.dataset.testid);
      return {google: all.findIndex(t => t.startsWith('seo-pyq')), students: all.indexOf('seo-search-students'), indexnow: all.indexOf('seo-indexnow')}; }""")
    check(f'{label}: Search se students card comes after the Google pages card; IndexNow inside', order['google'] >= 0 and order['students'] > order['google'] and order['indexnow'] > order['google'], order)
    await page.get_by_test_id('seo-students-days-90').focus()
    await page.keyboard.press('Enter')
    await page.wait_for_function("() => (document.querySelector('[data-testid=seo-students-summary]')||{}).innerText?.includes(' 90 din')", timeout=10000)
    pressed = [await page.get_by_test_id(f'seo-students-days-{n}').get_attribute('aria-pressed') for n in (7, 30, 90)]
    check(f'{label}: keyboard Enter on 90 din switches; only it is pressed', pressed == ['false', 'false', 'true'], pressed)
    await page.get_by_test_id('seo-students-days-7').press('Space')
    await page.wait_for_function("() => (document.querySelector('[data-testid=seo-students-summary]')||{}).innerText?.includes(' 7 din')", timeout=10000)
    check(f'{label}: Space on 7 din works', await page.get_by_test_id('seo-students-days-7').get_attribute('aria-pressed') == 'true')
    txt = await card.inner_text()
    check(f'{label}: card shows counts only (no names / phone numbers)', not re.search(r'TEST_|\+91|\b9\d{9}\b|qa-seo', txt), txt[:200])
    vw = kw['viewport']['width']
    lay = await page.evaluate("""(vw) => { const r = s => { const e = document.querySelector(`[data-testid=${s}]`); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.right)]; };
      return {sw: document.documentElement.scrollWidth, card: r('seo-search-students'), idx: r('seo-indexnow'), btn: r('seo-indexnow-send'), d90: r('seo-students-days-90')}; }""", vw)
    inside = all(v is None or (v[0] >= 0 and v[1] <= vw + 1) for k, v in lay.items() if k != 'sw')
    check(f'{label}: no sideways scroll, cards and buttons inside the screen', lay['sw'] <= vw + 1 and inside, lay)
    tap = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=seo-students-days-],[data-testid=seo-indexnow-send]')].map(b => Math.round(b.getBoundingClientRect().height))")
    check(f'{label}: day buttons and Abhi bhejo are at least 32px tall (tap size)', all(h >= 32 for h in tap), tap)
    await page.screenshot(path=f'/app/.screenshots/t1_340_admin_{label}.jpg', quality=40, full_page=False)
    st = await page.get_by_test_id('seo-indexnow').inner_text()
    check(f'{label}: IndexNow line says "preview se nahi bhejta"', 'preview se nahi bhejta' in st, st)
    if 'preview se nahi bhejta' in st:
        await page.get_by_test_id('seo-indexnow-send').click()
        t = page.locator('[data-sonner-toast]').filter(has_text='Preview: kuch nahi bheja')
        await t.first.wait_for(timeout=10000)
        check(f'{label}: Abhi bhejo -> toast "Preview: kuch nahi bheja"', True)
    for tid in ('app-first-switch', 'seo-pyq-switch'):
        n = await page.locator(f'[data-testid^={tid}]').count()
        print(f'INFO {label}: [data-testid^={tid}] count {n}')
    check(f'{label}: no page errors', not errs, errs)
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        ch = await pw.chromium.launch()
        await student_side(ch, 'chrome1440', {'viewport': {'width': 1440, 'height': 900}})
        await admin_side(ch, 'chrome1440', {'viewport': {'width': 1440, 'height': 900}})
        await ch.close()
        wk = await pw.webkit.launch()
        iphone = {**pw.devices['iPhone 13'], 'viewport': {'width': 390, 'height': 844}}
        await student_side(wk, 'webkit390', iphone)
        await admin_side(wk, 'webkit390', iphone)
        await wk.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')


asyncio.run(main())
