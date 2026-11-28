"""T1 probe: real taps (no force) on the Rank Card's buttons at 340x740 (the sticky Analysis bar must not cover them)."""
import asyncio, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright  # noqa: E402
import t1_shift_rankcard_pocket5 as m  # noqa: E402


async def run():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await m.new_ctx(b, 340, 740)
        await m.setup(ctx, m.WHOLE, 75, 300, m.BOARD)
        page, _ = await m.open_result(ctx)
        await page.evaluate("() => { window.__o = []; window.open = u => { window.__o.push(String(u).slice(0, 30)); return null; }; }")
        try:
            await page.click('[data-testid="shift-rank-share"]', timeout=8000)
            await page.wait_for_timeout(2500)
            print("share real tap ->", await page.evaluate("() => window.__o"))
        except Exception as e:  # noqa: BLE001
            print("share real tap FAILED", repr(e)[:300])
        try:
            await page.click('[data-testid="shift-rank-colleges"]', timeout=8000)
            await page.wait_for_timeout(3000)
            print("colleges real tap ->", page.url)
        except Exception as e:  # noqa: BLE001
            print("colleges real tap FAILED", repr(e)[:300])
        await ctx.close(); await b.close()

asyncio.run(run())
