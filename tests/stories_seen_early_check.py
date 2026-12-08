# Stories seen marks on a new phone whose clock is 3 days behind, when a story is opened BEFORE our server's first
# answer (GET /api/app/stories held back 6 s in the browser): once the answer comes, the story is seen in the server's
# edition (src/stories/seen.ts marks it again). TEST A (9000004281), read-only (every non-GET under /api/jl outside
# /auth is stopped). Usage: python3 tests/stories_seen_early_check.py [width]
import asyncio, sys, time
sys.path.insert(0, "/app/tests")
exec(open("/app/tests/stories_edition_check.py").read().split("async def main")[0])  # BASE, W, tid, check, helpers

async def run():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        await ctx.add_init_script(BEHIND)
        got = []
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.url); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        async def stories(route):
            resp = await route.fetch(); body = await resp.json()
            now = int(time.time() * 1000)
            body.update(now=now, edition=edition_of(now), next_at=next_at(now))
            await asyncio.sleep(6); got.append(time.time())
            await route.fulfill(status=200, json=body, headers={"cache-control": "no-store"})
        await ctx.route("**/api/jl/**", jl); await ctx.route("**/api/app/stories", stories)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        check("the phone's clock is 3 days behind", time.time() * 1000 - await page.evaluate("Date.now()") > 2.9 * 864e5)
        check("our server has not answered yet", not got)
        await open_close(page, "pyq", stay=1.0)
        check("JEE PYQs seen at once", "pyq" not in await new_rings(page))
        for _ in range(40):
            if got:
                break
            await asyncio.sleep(0.25)
        await asyncio.sleep(2)
        check("the answer came", bool(got))
        rings = await new_rings(page)
        check("after the answer JEE PYQs is still seen (the server's edition)", "pyq" not in rings and "bitsat" in rings, rings)
        await page.reload()
        await page.wait_for_selector(tid("home-stories"), timeout=90000)
        for _ in range(40):
            if len(got) > 1:
                break
            await asyncio.sleep(0.25)
        await asyncio.sleep(2)
        check("after a reload it stays seen", "pyq" not in await new_rings(page), await new_rings(page))
        check("no page errors / no website writes", not errs and not blocked, (errs[:2], blocked[:2]))
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(run())
