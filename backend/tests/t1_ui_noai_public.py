"""TEST-ONLY (T1, 8 Dec 2026): public pages signed out (expected new words, no "AI" word, raw prerendered HTML too, layout at 340/390/1280),
signed-in student pages, Home card at 340, one Super Admin page renders. Needs tests/t1_noai_results_bridge.py running.
Run: BRIDGE_OUT=/tmp/t1noai BRIDGE_PORT=8790 python tests/t1_ui_noai_public.py"""
import asyncio
import re

import requests
from playwright.async_api import async_playwright

import signin_walk_kit as K
from signin_walk_kit import BASE, B, no_errors, open_dev, say, sign_in, total
from ui_no_ai_words1208 import SEEN, found

K.DEVICES['chrome_340'] = ('chromium', 340, 740, K.PHONE, True)
SHOT = '/app/.screenshots/t1_noai/'
PUBLIC = ['/', '/mission', '/series/all-india-jee', '/guides', '/how-we-check', '/about', '/jee-main/free-mock-tests', '/jee-main/pyq',
          '/privacy', '/contact', '/login', '/signup']
EXPECT = {'/': ['100% Astra', 'Are worked solutions available?'], '/series/all-india-jee': ['100% Astra', 'Score 200+', 'Created by Astra'],
          '/mission': ['100% MADE BY ASTRA', 'Maine ise apne kharche par, bahut mehnat se banaya hai.']}
POP = ['PYQ analysed test series', '80-factor analysis on PYQs']
LAYOUT = """() => { const out = []; const d = document.documentElement; if (d.scrollWidth > d.clientWidth + 1) out.push('sideways ' + d.scrollWidth + '>' + d.clientWidth);
  const W = d.clientWidth; document.querySelectorAll('main *, [data-testid] *, .page *').forEach(e => { if (e.closest('[aria-hidden="true"]')) return;
    const r = e.getBoundingClientRect(); if (!r.width || !r.height || e.children.length) return; const cs = getComputedStyle(e);
    if (cs.visibility === 'hidden' || cs.position === 'fixed') return;
    if ((e.innerText || '').trim() && (r.right > W + 1 || r.left < -1)) { let p = e.parentElement, scroller = false;
      while (p) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll') { scroller = true; break; } p = p.parentElement; }
      if (!scroller) out.push('off-screen ' + e.tagName + ' "' + e.innerText.slice(0, 30) + '"'); }
    if ((cs.textOverflow === 'ellipsis' || cs.overflow === 'hidden') && e.scrollWidth > e.clientWidth + 1 && (e.innerText || '').trim()) out.push('clipped "' + e.innerText.slice(0, 30) + '"'); });
  return [...new Set(out)].slice(0, 6); }"""
PILL = """() => { const p = document.querySelector('.sf-foot .sf-ai'); if (!p) return 'missing'; const f = p.parentElement; const a = p.getBoundingClientRect();
  const s = f.children[0].getBoundingClientRect(); const fb = f.getBoundingClientRect(); const overl = a.left < s.right - 1 && s.left < a.right - 1 && a.top < s.bottom - 1 && s.top < a.bottom - 1;
  return {overlap: overl, inside: a.right <= fb.right + 1 && a.left >= fb.left - 1, clipped: p.scrollWidth > p.clientWidth + 1, wrapped: a.top >= s.bottom - 1}; }"""


def raw_html_check():
    for path in PUBLIC:
        r = requests.get(BASE + path, timeout=30)
        html = r.text
        heads = re.findall(r'<title>[^<]*</title>|<meta[^>]+>|alt="[^"]*"|aria-label="[^"]*"|title="[^"]*"', html)
        txt = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', html)
        txt = re.sub(r'<[^>]+>', ' ', txt)
        hit = found('\n'.join(heads) + '\n' + txt)
        say(f'raw HTML (what Google reads) {path}: no "AI" word in title / meta / alt / text', r.status_code == 200 and not hit, (r.status_code, hit[:3]))


async def main():
    raw_html_check()
    async with async_playwright() as pw:
        for name in ('chrome_340', 'android_phone', 'laptop'):
            br, ctx, page = await open_dev(pw, name)
            for path in PUBLIC:
                await page.goto(BASE + path, wait_until='domcontentloaded')
                await page.wait_for_timeout(2500)
                hit = found(await page.evaluate(SEEN))
                say(f'{name} signed out {path}: no "AI" word', not hit, hit[:4])
                body = await page.inner_text('body')
                for w in EXPECT.get(path, []):
                    say(f'{name} {path} shows "{w}"', w.lower() in body.lower() or w.lower() in (await page.content()).lower(), '')
                lay = await page.evaluate(LAYOUT)
                say(f'{name} {path}: nothing cut off / sideways', not lay, lay)
                if path == '/':
                    pill = await page.evaluate(PILL)
                    say(f'{name} landing series card: "100% Astra" pill clean (no overlap/clip/outside)', isinstance(pill, dict) and not pill['overlap'] and pill['inside'] and not pill['clipped'], pill)
                    if isinstance(pill, dict):
                        print('  pill wrapped to own line:', pill['wrapped'])
                        await page.locator('.sf-foot').first.scroll_into_view_if_needed()
                        await page.screenshot(path=f'{SHOT}{name}_landing_card.png', quality=40, type='jpeg')
                if path in ('/mission', '/series/all-india-jee'):
                    await page.screenshot(path=f'{SHOT}{name}_pub{path.replace("/", "_")}.png', quality=40, type='jpeg')
            await page.goto(BASE + '/series/all-india-jee', wait_until='domcontentloaded')
            await page.get_by_test_id('series-about').click(timeout=30000)
            dlg = page.get_by_test_id('series-explainer')
            await dlg.wait_for(timeout=15000)
            t = await dlg.inner_text()
            for w in POP:
                say(f'{name} pop-up shows "{w}"', w in t, t[:200])
            hit = found(await page.evaluate(SEEN))
            say(f'{name} pop-up: no "AI" word', not hit, hit[:4])
            ov = await page.evaluate("() => { const d = document.querySelector('[data-testid=series-explainer]').getBoundingClientRect(); return [d.left >= -1, d.right <= innerWidth + 1]; }")
            say(f'{name} pop-up fits the screen width', all(ov), ov)
            await page.screenshot(path=f'{SHOT}{name}_popup.png', quality=40, type='jpeg')
            # Signed in student
            await sign_in(page)
            for path in ('/home', '/profile', '/rank', '/exams/jee-main', '/my-tests'):
                await page.goto(BASE + path, wait_until='domcontentloaded')
                await page.wait_for_timeout(3000)
                hit = found(await page.evaluate(SEEN))
                say(f'{name} signed in {path}: no "AI" word', not hit, hit[:4])
                lay = await page.evaluate(LAYOUT)
                say(f'{name} signed in {path}: nothing cut off / sideways', not lay, lay)
            await page.goto(BASE + '/home', wait_until='domcontentloaded')
            await page.locator('.sf-foot .sf-ai').first.wait_for(timeout=30000)
            pill = await page.evaluate(PILL)
            say(f'{name} Home card pill "100% Astra" clean', isinstance(pill, dict) and not pill['overlap'] and pill['inside'] and not pill['clipped'], pill)
            await page.locator('.sf-foot').first.scroll_into_view_if_needed()
            await page.screenshot(path=f'{SHOT}{name}_home_card.png', quality=40, type='jpeg')
            no_errors(page, name)
            await br.close()
        # Super Admin still renders (intentionally unchanged)
        br, ctx, page = await open_dev(pw, 'laptop')
        await page.goto(BASE + '/owner-login', wait_until='domcontentloaded')
        await page.get_by_test_id('login-email-input').fill(B['owner']['email'])
        await page.get_by_test_id('login-password-input').fill(B['owner']['password'])
        await page.get_by_test_id('login-submit-button').click()
        await page.wait_for_url('**/super-admin**', timeout=45000)
        for p in ('/super-admin/matched?tab=papers', '/super-admin/high-chance'):
            await page.goto(BASE + p, wait_until='domcontentloaded')
            await page.wait_for_timeout(5000)
            body = await page.inner_text('body')
            say(f'owner {p} renders (length {len(body)}), still says AI: {bool(found(body))}', len(body) > 200 and 'Something went wrong' not in body, body[:200])
            await page.screenshot(path=f'{SHOT}owner{p.split("?")[0].replace("/", "_")}.png', quality=40, type='jpeg')
        no_errors(page, 'owner')
        await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
