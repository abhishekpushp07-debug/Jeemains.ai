# Iteration 181: My Tests "In progress" look + (if any) open the attempt player read-only (writes stopped), no answer edits.
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
from shine_helpers import sign_in
from iter181_score200_ui import BASE, guard, blocked, mytests

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        page = await (await b.new_context(viewport={"width": 390, "height": 844})).new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await guard(page)
        await page.goto(BASE + "/entry")
        await sign_in(page)
        await page.goto(BASE + "/tests")
        await page.wait_for_selector('[data-testid="my-tests-screen"]', timeout=20000)
        await page.click('[data-testid="my-tests-tab-progress"]')
        await page.wait_for_timeout(5000)
        prog = []
        for url, d in mytests:
            if "progress" in url:
                data = (d or {}).get("data") or d or {}
                prog += data.get("items") or []
                print("URL", url, "items", len(data.get("items") or []))
        await page.screenshot(path="/tmp/s200_inprogress.jpg", quality=40, full_page=False)
        if prog:
            it = prog[0]
            aid = it.get("attempt_id") or it.get("id")
            print("in-progress item keys", list(it.keys())[:12], "attempt", aid)
            await page.goto(f"{BASE}/attempt/{aid}")
            await page.wait_for_timeout(9000)
            t = await page.locator("body").inner_text()
            print("player body:", t[:300].replace("\n", " | "))
            print("player-load-error:", await page.locator('[data-testid="player-load-error"]').count())
            await page.screenshot(path="/tmp/s200_player.jpg", quality=40, full_page=False)
        else:
            print("NO in-progress attempt: player not opened")
        print("page errors:", errs[:3])
        print("BLOCKED writes:", blocked)
        await b.close()

asyncio.run(main())
