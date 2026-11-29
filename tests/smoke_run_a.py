"""The whole-app smoke run (tests/smoke_all.py) with TEST account A (never the owner's), at one width.

    python3 /app/tests/smoke_run_a.py [width] [height]      # 390 x 844 by default

Read only: every write to the website and to /api/rf (but the sign-in and the pass) is stopped in the browser.
The "Result of a finished paper" screen opens account A's own finished chapter test."""
import asyncio
import re
import sys

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402
import smoke_all  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = int(sys.argv[2]) if len(sys.argv) > 2 else 844
smoke_all.SCREENS = [(n, "/result/" + AID if p.startswith("/result/") else p, t) for n, p, t in smoke_all.SCREENS]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})

        async def guard(route):
            req = route.request
            if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
                await route.fallback(); return
            await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
        await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)
        page = await ctx.new_page()
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        rows = await smoke_all.run(page, width=W, height=H)
        await ctx.unroute_all(behavior="ignoreErrors")
        await b.close()
    sys.exit(1 if [r for r in rows if r[1] != "ok"] or len(rows) != len(smoke_all.SCREENS) else 0)


asyncio.run(main())
