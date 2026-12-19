"""T1 (Dec 2026): hi-res look at the Mission corner ribbon in JEE and NEET (read-only; same guard as t1_no_ai_word_scan)."""
import asyncio, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright
import t1_no_ai_word_scan as k
import t1_makers_word_check as m  # noqa: E402  (runs nothing at import? it does: guarded below)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for exam in ("JEE", "NEET"):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3)
            page = await ctx.new_page()
            await page.route("**/api/**", k.guard)
            await m.choose(page, exam)
            await m.sign_in(page)
            await page.goto(k.BASE + "/mission", wait_until="domcontentloaded")
            await page.wait_for_timeout(9000)
            rib = page.locator('text=/100% MADE BY/').first
            await rib.scroll_into_view_if_needed()
            await page.wait_for_timeout(3000)
            card = page.locator('[data-testid="mission-card"]').first
            if await card.count():
                bb = await card.bounding_box()
                print(exam, "card box", bb)
                await page.screenshot(path=f"{m.SHOTS}/{exam.lower()}_ribbon_zoom.png", clip={"x": bb["x"] + bb["width"] - 140, "y": bb["y"], "width": 140, "height": 130})
            else:
                await page.screenshot(path=f"{m.SHOTS}/{exam.lower()}_ribbon_zoom.png", clip={"x": 230, "y": 300, "width": 160, "height": 160})
            await ctx.close()
        await b.close()


asyncio.run(main())
