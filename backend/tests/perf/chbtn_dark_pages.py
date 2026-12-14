"""TEST-ONLY (8 Dec 2026, testing agent): dark/light .ch-btn contrast on several owner pages + student /choice, production build + bridge.
Run: BRIDGE_OUT=/tmp/sp2b python tests/perf/chbtn_dark_pages.py http://127.0.0.1:8791"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
BASE = sys.argv[1].rstrip('/')
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
LOOK = open(os.path.join(os.path.dirname(__file__), '..', 'ui_small_fixes_1208.py')).read().split('LOOK = """', 1)[1].split('"""', 1)[0].replace('\\\\', '\\')
ALL = """(look) => { const f = eval(look); const out = [];
  document.querySelectorAll('.ch-btn').forEach((el, i) => { if (!el.offsetParent) return; el.setAttribute('data-qa-chb', i);
    const r = f('[data-qa-chb="' + i + '"]'); const b = el.getBoundingClientRect();
    out.push({t: (el.innerText || '').trim().slice(0, 30), cls: el.className, ...r, w: Math.round(b.width), right: Math.round(b.right)}); });
  return {btns: out, vw: innerWidth, sw: document.documentElement.scrollWidth}; }"""
R = []


def say(n, ok, d=''):
    ok = bool(ok); R.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:600]), flush=True)


async def theme(page, dark):
    t = page.get_by_test_id('theme-toggle').first
    if (await t.get_attribute('aria-pressed') == 'true') != dark:
        await t.click(); await page.wait_for_timeout(500)


async def check(page, path, tag, mark=None):
    await page.goto(BASE + path, wait_until='load'); await page.wait_for_timeout(5000)
    if mark:
        await page.locator(mark).first.wait_for(timeout=30000)
    res = {}
    for dark in (False, True):
        await theme(page, dark)
        res[dark] = await page.evaluate(ALL, '(' + LOOK + ')')
        if dark:
            await page.screenshot(path=f'/app/.screenshots/chb_{tag}_{path.strip("/").replace("/", "_")}_dark.jpg', quality=40, type='jpeg')
    lt, dk = res[False]['btns'], res[True]['btns']
    print(f'  {tag} {path}: {len(dk)} visible .ch-btn')
    filled_d = [b for b in dk if 'ghost' not in b['cls'] and 'mx-light' not in b['cls'] and 'ch-shuffle-open' not in b['cls']]
    filled_l = [b for b in lt if 'ghost' not in b['cls'] and 'mx-light' not in b['cls'] and 'ch-shuffle-open' not in b['cls']]
    say(f'{tag} {path} dark: every filled .ch-btn contrast >= 4.5', all(b['contrast'] >= 4.5 for b in filled_d), [(b['t'], b['contrast'], b['fills']) for b in filled_d if b['contrast'] < 4.5])
    say(f'{tag} {path} light: every filled .ch-btn is maroon #8A1538, contrast >= 4.5', all(b['bg'] == 'rgb(138, 21, 56)' and b['contrast'] >= 4.5 for b in filled_l),
        [(b['t'], b['bg'], b['contrast']) for b in filled_l if not (b['bg'] == 'rgb(138, 21, 56)' and b['contrast'] >= 4.5)])
    others = [b for b in dk if b not in filled_d]
    say(f'{tag} {path} dark: ghost/other variants readable >= 4.5', all(b['contrast'] >= 4.5 for b in others), [(b['t'], b['cls'], b['contrast'], b['fills']) for b in others if b['contrast'] < 4.5])
    say(f'{tag} {path}: no sideways overflow, no button past the screen', res[True]['sw'] <= res[True]['vw'] and all(b['right'] <= res[True]['vw'] + 1 for b in dk),
        (res[True]['sw'], res[True]['vw'], [(b['t'], b['right']) for b in dk if b['right'] > res[True]['vw'] + 1]))
    await theme(page, False)


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for tag, w, h in (('desktop', 1920, 1080), ('m390', 390, 844)):
            ctx = await br.new_context(viewport={'width': w, 'height': h}); page = await ctx.new_page(); errs = []
            page.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await page.goto(BASE + '/owner-login', wait_until='load')
            await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
            await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
            await page.get_by_test_id('login-submit-button').click()
            await page.wait_for_url('**/super-admin**', timeout=45000)
            for p in ('/super-admin/choice', '/super-admin/score-200', '/super-admin/high-chance', '/super-admin/matched?tab=settings'):
                try:
                    await check(page, p, tag)
                except Exception as e:  # noqa: BLE001
                    say(f'{tag} {p}: checked', False, e)
            say(f'{tag} owner pages: no page errors', not errs, errs)
            await ctx.close()
            ctx = await br.new_context(viewport={'width': w, 'height': h}); page = await ctx.new_page()
            await page.goto(BASE + '/login', wait_until='load')
            await page.get_by_test_id('student-login-phone-input').fill(B['phones'][0])
            await page.get_by_test_id('student-pin-input').fill(B['pin'])
            await page.get_by_test_id('student-login-continue-button').click()
            await page.get_by_test_id('home-greeting').wait_for(timeout=45000)
            try:
                await check(page, '/choice', tag + '_student')
            except Exception as e:  # noqa: BLE001
                say(f'{tag} /choice: checked', False, e)
            await ctx.close()
        await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')

asyncio.run(main())
