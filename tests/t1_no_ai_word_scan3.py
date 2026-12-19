"""T1 (Dec 2026) part 3: guest Rapid Fire arena (/api/arena) word scan + screenshot of the faked ready step-by-step card."""
import asyncio, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright
import t1_no_ai_word_scan as k


async def guard(route):
    if "rf/guest" in route.request.url:
        return await route.continue_()
    return await k.guard(route)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        page.on("pageerror", lambda e: k.ERRORS.append(f"pageerror {page.url}: {str(e)[:200]}"))
        await page.route("**/api/**", guard)
        await k.go(page, "/api/arena", "guest arena")
        ids = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid]')).map(e => e.getAttribute('data-testid')).slice(0, 25)")
        print("arena ids:", ids)
        for tid in ("arena-guest", "guest-button", "rf-guest-button", "entry-guest", "arena-play-guest"):
            el = await page.query_selector(f'[data-testid="{tid}"]')
            if el:
                await el.click(force=True)
                await page.wait_for_timeout(5000)
                await k.scan(page, f"guest arena after {tid}")
        for tab in ("arena", "trophy", "gang", "store"):
            el = await page.query_selector(f'[data-testid="arena-tab-{tab}"]')
            if el:
                await el.click(force=True)
                await page.wait_for_timeout(2500)
                await k.scan(page, f"guest arena tab {tab}")
        await b.close()
    print("\n=== AI HITS ===", len(k.HITS))
    for h in k.HITS:
        print(h)
    print("STOPPED:", sorted(set(k.STOPPED)))
    print("ERRORS:", k.ERRORS[:10])


asyncio.run(main())
