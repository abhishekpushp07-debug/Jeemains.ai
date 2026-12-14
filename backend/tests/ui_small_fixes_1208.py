"""TEST-ONLY browser walk (8 Dec 2026): two small fixes. (1) staff login boxes 16px on iPhone (no zoom), student boxes unchanged;
(2) the shared main button (.ch-btn) readable in dark mode, light mode and the ghost button unchanged. Preview frontend, /api routed to
tests/signin_bridge.py (disposable DB, TEST owner). Run: bash tests/runners/signin_ui.sh ui_small_fixes_1208"""
import asyncio

from playwright.async_api import async_playwright

from signin_walk_kit import B, BASE, open_dev, no_errors, say, total

LOOK = """(sel) => { const el = document.querySelector(sel); if (!el) return null; const cs = getComputedStyle(el);
  const parse = c => c.match(/[\\d.]+/g).map(Number);
  const under = e => { e = e.parentElement; while (e) { const p = parse(getComputedStyle(e).backgroundColor); if ((p[3] ?? 1) >= 1) return p; e = e.parentElement; } return [255,255,255,1]; };
  const flat = c => { const p = parse(c), a = p[3] ?? 1; if (a >= 1) return p.slice(0,3); const u = under(el); return [0,1,2].map(i => p[i]*a + u[i]*(1-a)); };
  const lum = c => { const [r,g,b] = flat(c).map(v => { v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); }); return 0.2126*r+0.7152*g+0.0722*b; };
  const grads = (cs.backgroundImage.match(/rgba?\\([^)]*\\)/g) || []);
  const fills = grads.length ? grads : [cs.backgroundColor];
  const worst = Math.min(...fills.map(f => { const a = lum(cs.color), b = lum(f); return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05); }));
  return {color: cs.color, fills, contrast: Math.round(worst*10)/10, bg: cs.backgroundColor}; }"""


async def boxes(page, path):
    await page.goto(BASE + path, wait_until='domcontentloaded')
    await page.locator('input').first.wait_for(timeout=30000)
    return await page.evaluate("() => Object.fromEntries([...document.querySelectorAll('input:not([type=checkbox]):not([type=hidden])')].map(i => [i.id, getComputedStyle(i).fontSize]))")


async def theme(page, dark):
    t = page.get_by_test_id('theme-toggle')
    if (await t.get_attribute('aria-pressed') == 'true') != dark:
        await t.click(); await page.wait_for_timeout(400)


async def main():
    async with async_playwright() as pw:
        br, ctx, page = await open_dev(pw, 'android_phone')
        s = await boxes(page, '/owner-login')
        say('390px /owner-login: staff email and password boxes are 16px (no iPhone zoom)', s == {'login-email-input': '16px', 'login-password-input': '16px'}, s)
        s = await boxes(page, '/login')
        say('390px /login: student boxes unchanged (phone 19px, PIN 16px)', s == {'student-login-phone-input': '19px', 'student-pin-input': '16px'}, s)
        s = await boxes(page, '/signup')
        say('390px /signup: unchanged', s.get('student-pin-input') == '16px' and s.get('student-confirm-pin-input') == '16px', s)
        no_errors(page, '390px login pages')
        await br.close()

        for name in ('desktop', 'android_phone'):
            br, ctx, page = await open_dev(pw, name)
            await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
            await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
            await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
            await page.get_by_test_id('login-submit-button').click()
            await page.wait_for_url('**/super-admin**', timeout=45000)
            await page.goto(BASE + '/super-admin/matched?tab=settings', wait_until='domcontentloaded')
            await page.get_by_test_id('matched-settings-save').wait_for(timeout=45000)
            await theme(page, False)
            light = await page.evaluate(LOOK, '[data-testid="matched-settings-save"]')
            say(f'{name} light: main button unchanged (maroon #8A1538, white text, no gradient)', light and light['bg'] == 'rgb(138, 21, 56)' and light['fills'] == ['rgb(138, 21, 56)']
                and light['color'] == 'rgb(255, 255, 255)' and light['contrast'] >= 4.5, light)
            ghost_light = await page.evaluate(LOOK, '[data-testid="matched-ai-run"]')
            await theme(page, True)
            dark = await page.evaluate(LOOK, '[data-testid="matched-settings-save"]')
            say(f'{name} dark: main button readable (white on red, contrast >= 4.5 at its lightest)', dark and dark['color'] == 'rgb(255, 255, 255)' and dark['contrast'] >= 4.5, dark)
            ghost = await page.evaluate(LOOK, '[data-testid="matched-ai-run"]')
            say(f'{name} dark: ghost button keeps its own look (no fill)', ghost is None or (ghost['fills'] == ['rgba(0, 0, 0, 0)'] and ghost_light['fills'] == ['rgba(0, 0, 0, 0)']), (ghost_light, ghost))
            await page.screenshot(path=f'/root/p2/small_fixes_{name}_dark.png')
            pill = await page.evaluate(LOOK, '.storage-badge.warn')
            say(f'{name} dark: the waiting storage pill is readable (contrast >= 4.5)', pill is None or pill['contrast'] >= 4.5, pill)
            await theme(page, False)
            pill = await page.evaluate(LOOK, '.storage-badge.warn')
            say(f'{name} light: the waiting storage pill unchanged (cream #fff8e8)', pill is None or pill['bg'] == 'rgb(255, 248, 232)', pill)
            no_errors(page, f'{name} super admin')
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
