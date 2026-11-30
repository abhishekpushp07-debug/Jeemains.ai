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

        # 1. /choice random mock rule line
        await page.goto(BASE + "/choice", wait_until="domcontentloaded")
        await page.wait_for_selector(tid("choice-screen"), timeout=40000)
        await page.wait_for_timeout(4000)
        print("BANK", BANK.get("real"), BANK.get("subjects"))
        if await page.locator(tid("choice-way-random")).count():
            await page.click(tid("choice-way-random"))
            await page.wait_for_timeout(800)
        for n in ("75", "30"):
            if await page.locator(tid("choice-random-input")).count():
                await page.fill(tid("choice-random-input"), n)
                await page.wait_for_timeout(500)
                rule = await txt(page, "choice-random-rule")
                want = "3 hr" if n == "75" else None
                check(f"/choice random {n}: rule line", rule and (want is None or rule.endswith(want)), rule)
            else:
                check(f"/choice random {n}: input present", False, "no choice-random-input")
        await page.screenshot(path="/tmp/t1_179_choice_random.png", quality=40, type="jpeg")
        print("time note:", await txt(page, "choice-time-note"))

        # 2. /choice/pick -> tick Maths chapters -> /choice/shuffle with 75 Maths
        await page.goto(BASE + "/choice/pick", wait_until="domcontentloaded")
        await page.wait_for_selector(tid("choice-pick-screen"), timeout=40000)
        await page.wait_for_timeout(3000)
        ids = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="choice-chapter-"]')].map(e => e.getAttribute('data-testid'))""")
        rows = [i for i in ids if re.fullmatch(r"choice-chapter-[^ ]+", i) and not re.search(r"-(fixed|more|picked|subject|list)$", i)]
        print("chapter rows", len(rows), rows[:3])
        # Maths tab if the pick screen has subject tabs
        for t in ("choice-pick-subject-mathematics", "choice-subject-mathematics", "choice-pick-tab-mathematics"):
            if await page.locator(tid(t)).count():
                await page.click(tid(t))
                await page.wait_for_timeout(1500)
                break
        ids = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="choice-chapter-"]')].map(e => e.getAttribute('data-testid'))""")
        rows = [i for i in ids if not re.search(r"-(fixed|more|picked|subject|list|title)$", i)]
        print("pick rows", len(rows))
        for r_ in rows[:5]:
            await page.locator(tid(r_)).first.click()
            await page.wait_for_timeout(250)
        await page.screenshot(path="/tmp/t1_179_pick.png", quality=40, type="jpeg")
        print("pick bar:", await txt(page, "choice-pick-bar"), "| shuffle btn:", await page.locator(tid("choice-pick-shuffle")).count())
        if await page.locator(tid("choice-pick-shuffle")).count():
            await page.locator(tid("choice-pick-shuffle")).first.click()
            await page.wait_for_selector(tid("choice-shuffle-screen"), timeout=20000)
            await page.wait_for_timeout(1500)
            print("shuffle most:", await txt(page, "choice-shuffle-most"), "| rooms:", [await txt(page, f"choice-shuffle-room-{s}") for s in ("physics", "chemistry", "mathematics")])
            quick = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="choice-shuffle-quick"]')].map(e => e.getAttribute('data-testid'))""")
            print("quick:", quick)
            target = "choice-shuffle-quick-75" if "choice-shuffle-quick-75" in quick else (quick[-1] if quick else "")
            if target:
                await page.click(tid(target))
                await page.wait_for_timeout(600)
            for _ in range(60):
                more = page.locator(tid("choice-shuffle-all-more5") if await page.locator(tid("choice-shuffle-all-more5")).count() else tid("choice-shuffle-all-more1"))
                if not await more.count() or await more.first.get_attribute("aria-disabled") == "true":
                    break
                await more.first.click()
                await page.wait_for_timeout(60)
            t = await txt(page, "choice-shuffle-time")
            bar = await txt(page, "choice-shuffle-bar")
            maths = await txt(page, "choice-shuffle-mathematics-value") or await txt(page, "choice-shuffle-mathematics")
            print("maths count:", maths)
            check("/choice/shuffle time (75 Maths => 3 hr)", "3 hr" in t and "4 hr" not in t, t)
            check("/choice/shuffle bar time", "3 hr" in bar and "4 hr" not in bar, bar)
            await page.screenshot(path="/tmp/t1_179_shuffle.png", quality=40, type="jpeg")
            # Each subject's share line sums to the paper time
            shares = {s: await txt(page, f"choice-shuffle-makeup-{s}-time") for s in ("physics", "chemistry", "mathematics")}
            print("makeup shares:", shares, "| makeup:", (await txt(page, "choice-shuffle-makeup"))[:200])
            # 3. /choice/questions bar
            await page.go_back()
            await page.wait_for_selector(tid("choice-pick-screen"), timeout=20000)
            await page.locator(tid("choice-pick-bar-go")).first.click()
            await page.wait_for_selector(tid("choice-questions-screen"), timeout=20000)
            await page.wait_for_timeout(4000)
            qs = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="choice-q-"]')].map(e => e.getAttribute('data-testid')).filter(t => !/-(number|text|picture-\\d+)$/.test(t))""")
            print("questions on screen:", len(qs))
            chs = [q for q in qs if q.startswith("choice-q-chapter-") and not q.endswith("-count")]
            if chs:
                await page.locator(tid(chs[0])).first.click()
                await page.wait_for_timeout(5000)
            qs = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="choice-q-"]')].map(e => e.getAttribute('data-testid')).filter(t => !/-(number|text|count|picture-\\d+)$/.test(t) && !t.startsWith('choice-q-chapter-'))""")
            print("qs sample:", qs[:4])
            for q in qs[:4]:
                await page.locator(tid(q)).first.click(force=True)
                await page.wait_for_timeout(400)
                print(q[-8:], "checked:", await page.locator(tid(q)).first.get_attribute("aria-checked"))
            qbar = await txt(page, "choice-questions-bar")
            n = len(qs[:4])
            check("/choice/questions bar shows time for picks", ("min" in qbar or "hr" in qbar) and f"{n * 4} marks" in qbar, qbar)
            # pick up to 75 Maths questions over the ticked chapters
            sel = """() => [...document.querySelectorAll('[data-testid^="choice-q-"]')].filter(e => !/-(number|text|count|picture-\\d+)$/.test(e.getAttribute('data-testid')) && !e.getAttribute('data-testid').startsWith('choice-q-chapter-') && e.getAttribute('aria-checked') !== 'true').map(e => e.getAttribute('data-testid'))"""
            for ch in chs[:5]:
                await page.locator(tid(ch)).first.click()
                await page.wait_for_timeout(3500)
                for _ in range(12):
                    todo = await page.evaluate(sel)
                    if not todo:
                        await page.mouse.wheel(0, 2500)
                        await page.wait_for_timeout(700)
                        todo = await page.evaluate(sel)
                        if not todo:
                            break
                    for q in todo:
                        await page.locator(tid(q)).first.click(force=True)
                        await page.wait_for_timeout(120)
                    qbar = await txt(page, "choice-questions-bar")
                    if qbar.startswith("75 /"):
                        break
                if qbar.startswith("75 /"):
                    break
            qbar = await txt(page, "choice-questions-bar")
            check("/choice/questions bar with 75 Maths = 3 hr", qbar.startswith("75 /") and "3 hr" in qbar and "4 hr" not in qbar, qbar)
            await page.screenshot(path="/tmp/t1_179_questions.png", quality=40, type="jpeg")
        else:
            check("/choice/pick shuffle button", False, "choice-pick-shuffle not shown")

        # 3. Misfire Mock new
        await page.goto(BASE + "/misfire/mock/new", wait_until="domcontentloaded")
        await page.wait_for_timeout(8000)
        state = [t for t in ("mock-new-screen", "mock-new-empty", "mock-new-error", "mock-new-loading") if await page.locator(tid(t)).count()]
        print("misfire states:", state)
        for s in ("physics", "chemistry", "mathematics"):
            if await page.locator(tid(f"mock-subject-{s}")).count():
                await page.click(tid(f"mock-subject-{s}"))
                await page.wait_for_timeout(300)
            for n in (25, 20, 15, 10, 5):
                chip = page.locator(tid(f"mock-count-{s}-{n}"))
                if await chip.count() and await chip.first.get_attribute("aria-disabled") != "true":
                    await chip.first.click()
                    await page.wait_for_timeout(300)
                    print("misfire", s, "->", n)
                    break
        mt, mbar = await txt(page, "mock-count-time"), await txt(page, "mock-new-bar")
        print("misfire count-time:", mt, "| bar:", mbar, "| count:", await txt(page, "mock-new-count"))
        check("/misfire/mock/new renders", "mock-new-screen" in state, state)
        await page.screenshot(path="/tmp/t1_179_misfire.png", quality=40, type="jpeg")

        # 4. Account + deletion screens (look only)
        await page.goto(BASE + "/account", wait_until="domcontentloaded")
        await page.wait_for_timeout(5000)
        ids = await page.evaluate("""() => [...document.querySelectorAll('[data-testid*="delet"]')].map(e => e.getAttribute('data-testid'))""")
        print("account deletion ids:", ids)
        await page.screenshot(path="/tmp/t1_179_account.png", quality=40, type="jpeg")
        print("page errors:", errs[:5])
        print("STOPPED writes:", STOPPED)
        await b.close()
    print(f"{sum(RES)} / {len(RES)} passed")

asyncio.run(main())
