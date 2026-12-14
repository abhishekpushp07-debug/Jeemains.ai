# Phase 4 safety: signed-out preview landing + /login must make 0 requests to jeelive / tribeapp hosts
import asyncio, os
from urllib.parse import urlparse
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("REACT_APP_BACKEND_URL")][0]


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for path in ("/", "/login"):
            ctx = await br.new_context(viewport={"width": 390, "height": 844})
            page = await ctx.new_page()
            hosts, errs = {}, []
            page.on("request", lambda r: hosts.__setitem__(urlparse(r.url).hostname, hosts.get(urlparse(r.url).hostname, 0) + 1))
            page.on("console", lambda m: m.type == "error" and errs.append(m.text[:120]))
            await page.goto(BASE + path, wait_until="networkidle", timeout=60000)
            await page.wait_for_timeout(2000)
            bad = {h: n for h, n in hosts.items() if h and ("jeelive" in h or "tribeapp" in h)}
            print(path, "hosts", hosts, "BAD", bad, "console_errors", len(errs), errs[:2])
            await ctx.close()
        await br.close()

asyncio.run(main())
