"""TEST-ONLY T1 (iteration 292): confirm the 'rk-profile-glint' overflow flag on mobile Cut off is decorative (clipped by an overflow:hidden parent)."""
import asyncio, sys
sys.path.insert(0, '/app/backend/tests')
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE  # noqa: E402

JS = """() => { const g = document.querySelector('.rk-profile-glint'); let clip = null;
  if (g) for (let p = g.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (s.overflowX === 'hidden' || s.overflow === 'hidden' || s.overflowX === 'clip') { clip = [p.className.toString().slice(0, 40), Math.round(p.getBoundingClientRect().right)]; break; } }
  return {sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, bsw: document.body.scrollWidth,
          glint: g ? Math.round(g.getBoundingClientRect().right) : null, clip}; }"""


async def main():
    async with async_playwright() as pw:
        br, page, bad, logs = await open_as(pw, 'student', 'mob')
        await page.goto(BASE + '/rank')
        await page.get_by_test_id('rank-tool-cutoff').first.click()
        await page.get_by_test_id('cut-pick').first.click()
        await page.get_by_test_id('cut-pick-sheet-hit-0').first.click()
        await page.get_by_test_id('cut-row-0-trend').first.wait_for(timeout=20000)
        d = await page.evaluate(JS)
        await page.evaluate('window.scrollTo(500, window.scrollY)')
        d['scrollX_after_try'] = await page.evaluate('window.scrollX')
        print(('PASS' if d['sw'] <= d['cw'] and d['scrollX_after_try'] == 0 and d['clip'] else 'FAIL') + ' mob Cut off real overflow check :: ' + str(d))
        await page.screenshot(path='/root/p2/uibridge291/t1_cutoff_mob.png', quality=40, type='jpeg')
        await br.close()

asyncio.run(main())
