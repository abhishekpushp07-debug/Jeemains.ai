# T1 iter194: hero feature buttons land on the right screen; browser Back never reopens the story. TEST A, read-only.
# Usage: python3 tests/t1_iter194_feature_back.py <width>
import asyncio, sys, time
from playwright.async_api import async_playwright
W, H = int(sys.argv[1]), 844
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []

def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:240]}]" if info else ""), flush=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else: await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)
        for sid in ("friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters"):
            await page.locator(tid(f"story-ring-{sid}")).scroll_into_view_if_needed()
            await page.click(tid(f"story-ring-{sid}")); await page.wait_for_selector(tid(f"story-page-{sid}")); await asyncio.sleep(2.5)
            words = (await page.locator(tid("story-action")).inner_text()).split("\n")[0].strip()
            await page.click(tid("story-action")); await asyncio.sleep(3)
            url = page.url.replace(BASE, "")
            closed = await page.locator(tid("story-viewer")).count() == 0
            await page.go_back(); await asyncio.sleep(3)
            back_url = page.url.replace(BASE, "")
            reopened = await page.locator(tid("story-viewer")).count() > 0
            check(f"{sid}: '{words}' -> {url}; Back -> {back_url}, story not reopened", closed and url not in ("", "/") and not reopened, (closed, reopened))
            if reopened: await page.click(tid("story-close")); await page.wait_for_selector(tid("story-close"), state="detached", timeout=15000); await asyncio.sleep(0.5)  # history back lands first
            if await page.locator(tid("home-stories")).count() == 0:
                await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(2)
        check("no page errors", not errs, errs[:3]); check("no non-GET /api/jl", not blocked, blocked[:4])
        print(f"RESULT {W}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()

asyncio.run(main())
