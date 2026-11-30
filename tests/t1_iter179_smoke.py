"""T1 iteration 179: Student Choice / Misfire Mock time capped at 180 min, at 390x844, review account A (read-only).
Every non-GET to our server or the website is answered in the browser (listed), except sign-in (/auth) and /api/rf/access.
GET /api/choice/bank is our own server's answer; with `wide` the browser turns "shuffle" on and lets one subject reach 75."""
import asyncio
import json
import re
import sys
from dotenv import dotenv_values
from playwright.async_api import async_playwright

BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
PHONE, PIN = "9000004291", "5205"  # review account A (memory/test_credentials.md)
STOPPED, RES, BANK = [], [], {}
tid = lambda t: f'[data-testid="{t}"]'  # noqa: E731


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {info}" if info != "" else ""), flush=True)


async def txt(page, t):
    loc = page.locator(tid(t))
    return (await loc.first.inner_text()).replace("\n", " | ").strip() if await loc.count() else ""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})

        async def guard(route):
            req = route.request
            u = req.url.split("?")[0]
            if req.method in ("GET", "HEAD", "OPTIONS") or "/auth/" in u or u.endswith("/api/rf/access"):
                await route.fallback()
                return
            STOPPED.append(f"{req.method} {u.replace(BASE, '')}")
            await route.fulfill(status=418, content_type="application/json", body='{"data":null,"error":{"code":"t1","message":"stopped by T1"},"meta":{"api_version":"1"}}')
        await ctx.route(re.compile(r".*/api/.*"), guard)

        async def bank(route):
            r = await route.fetch()
            data = await r.json()
            BANK["real"] = {k: v for k, v in data.items() if k not in ("subjects",)}
            BANK["subjects"] = [(s["name"], len(s["chapters"]), sum(c.get("count", 0) for c in s["chapters"])) for s in data.get("subjects", [])]
            data["shuffle"] = True
            data["max_per_subject"] = 75
            data["max_questions"] = 75
            await route.fulfill(response=r, body=json.dumps(data))
        await ctx.route(re.compile(r".*/api/choice/bank.*"), bank)

        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await page.wait_for_selector(tid("entry-phone-input"), timeout=60000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-choice"), timeout=45000)
        check("signed in, Home shows", True)
        await page.screenshot(path="/tmp/t1_179_home.png", quality=40, type="jpeg")

        await page.goto(BASE + "/account", wait_until="domcontentloaded")
        await page.wait_for_selector(tid("account-deletion"), timeout=40000)
        await page.screenshot(path="/tmp/t1_179_account.png", quality=40, type="jpeg")
        await page.locator(tid("account-deletion")).first.click()
        await page.wait_for_timeout(4000)
        print("URL", page.url)
        ids = await page.evaluate("""() => [...document.querySelectorAll('[data-testid]')].map(e => e.getAttribute('data-testid')).filter(t => /delet/i.test(t))""")
        print("deletion ids:", ids[:30])
        check("deletion screen renders", any("delet" in i for i in ids))
        await page.screenshot(path="/tmp/t1_179_delete.png", quality=40, type="jpeg")
        print("page errors:", errs[:5])
        print("STOPPED writes:", STOPPED)
        await b.close()
    print(f"{sum(RES)} / {len(RES)} passed")

asyncio.run(main())
