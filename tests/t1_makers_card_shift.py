"""T1 (Dec 2026): NEET Mission card without scrollIntoView (is the card content shifted on its own?) + card scrollLeft. Read-only."""
import asyncio, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright
import t1_no_ai_word_scan as k
import t1_makers_word_check as m


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        await page.route("**/api/**", k.guard)
        await m.choose(page, "NEET")
        await m.sign_in(page)
        await page.goto(k.BASE + "/mission", wait_until="domcontentloaded")
        await page.wait_for_timeout(9000)
        await page.mouse.move(195, 500)
        await page.mouse.wheel(0, 300)
        await page.wait_for_timeout(2500)
        info = await page.evaluate("""() => { const c = document.querySelector('[data-testid="mission-card"]');
          const r = c.getBoundingClientRect(); const out = {card: [r.left, r.top, r.right, r.bottom], scroll: []};
          let e = c; const all = [c, ...c.querySelectorAll('*')];
          for (const x of all) if (x.scrollLeft || x.scrollTop) out.scroll.push([x.getAttribute('data-testid'), x.scrollLeft, x.scrollTop]);
          return out; }""")
        print("before scrollIntoView:", info)
        await page.screenshot(path=f"{m.SHOTS}/neet_mission_card_plain.jpg", quality=40)
        await page.locator('text=/100% MADE BY/').first.scroll_into_view_if_needed()
        await page.wait_for_timeout(800)
        info2 = await page.evaluate("""() => { const c = document.querySelector('[data-testid="mission-card"]');
          const out = []; for (const x of [c, ...c.querySelectorAll('*')]) if (x.scrollLeft || x.scrollTop) out.push([x.getAttribute('data-testid'), x.scrollLeft, x.scrollTop]);
          return out; }""")
        print("after scrollIntoView, scrolled boxes in card:", info2)
        await b.close()


asyncio.run(main())
