# Iteration 182: "Aage ke AITS" TEST pass (Home strip + /test-pass) + Score 200 regression. READ-ONLY on live jeelive.ai:
# every non-GET under /api/jl outside /auth is stopped (418) unless a scenario answers it in the browser.
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"')
BASE = env("EXPO_PUBLIC_BACKEND_URL").rstrip("/")
PHONE, PIN = "9000004282", "4282"
results, blocked, tp_status = [], [], []
STATE = "/tmp/iter182_state.json"

def check(name, ok, info=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  -> {info}" if info != "" else ""))

def env_ok(data, status=200, msg=None):
    return {"status": status, "content_type": "application/json",
            "body": json.dumps({"data": data, "error": ({"message": msg} if msg else None), "meta": {"api_version": "1"}})}

def day(n, date, state="upcoming", ready=True, copy_id=None, attempt=None):
    return {"day": n, "date": date, "state": state, "opens_at": 0, "ready": ready, "title": f"AITS · Test {n:02d}", "copy_id": copy_id, "attempt": attempt}

def pass_body(d1=None):
    return {"series": "All India JEE Mains Test Series", "server_now": 1764500000,
            "days": [d1 or day(1, "2026-12-09"), day(2, "2026-12-10", ready=False)]}

async def ctx_page(b, state=True, pass_data=None, post_resp=None, set404=False):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, storage_state=STATE if state and os.path.exists(STATE) else None)
    page = await ctx.new_page()
    page.errs = []
    page.on("pageerror", lambda e: page.errs.append(str(e)))
    async def jl(route):
        r = route.request
        u = r.url
        if "/test-pass/aits" in u:
            if r.method == "GET" and pass_data is not None:
                return await route.fulfill(**env_ok(pass_data))
            if r.method == "POST" and post_resp is not None:
                return await route.fulfill(**post_resp)
        if set404 and r.method == "GET" and re.search(r"/(my/)?sets/testpass-", u):
            return await route.fulfill(**env_ok(None, 404, "This test is not available."))
        if r.method != "GET" and "/api/jl/auth" not in u:
            blocked.append(f"{r.method} {u}")
            return await route.fulfill(status=418, body="{}")
        await route.continue_()
    await page.route("**/api/jl/**", jl)
    async def dream(route):
        if route.request.method != "GET":
            return await route.fulfill(status=200, content_type="application/json", body="{}")
        await route.continue_()
    await page.route("**/api/rf/dream**", dream)
    page.on("response", lambda r: tp_status.append((r.request.method, r.status)) if "/test-pass/aits" in r.url else None)
    return ctx, page

async def has(page, tid, t=15000):
    try:
        await page.wait_for_selector(f'[data-testid="{tid}"]', timeout=t)
        return True
    except Exception:
        return False

async def txt(page, tid):
    return (await page.locator(f'[data-testid="{tid}"]').first.inner_text()).strip()

async def home(page):
    await page.goto(BASE + "/")
    ok = await has(page, "home-screen", 40000)
    await page.wait_for_timeout(5000)
    return ok

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        # --- sign in once (real website) + A: Home without a pass
        ctx, page = await ctx_page(b, state=False)
        await page.goto(BASE + "/entry")
        await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=60000)
        await page.fill('[data-testid="entry-phone-input"]', PHONE)
        await page.fill('[data-testid="entry-pin-input"]', PIN)
        await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
        check("entry button text 'Sign in'", "Sign in" in await txt(page, "entry-continue-button"), await txt(page, "entry-continue-button"))
        await page.click('[data-testid="entry-continue-button"]')
        check("signed in -> home", await has(page, "home-screen", 45000))
        await page.wait_for_timeout(7000)
        await ctx.storage_state(path=STATE)
        body = await page.locator("body").inner_text()
        check("A no home-testpass-strip", await page.locator('[data-testid="home-testpass-strip"]').count() == 0)
        check("A real GET test-pass = 404", ("GET", 404) in tp_status, tp_status)
        for w in ["All India", "SCORE 200", "For you", "Explore"]:
            check(f"A home has '{w}'", w.lower() in body.lower())
        await page.screenshot(path="/tmp/i182_A_home.jpg", quality=40)
        # E: /test-pass real 404 -> closed -> series
        await page.goto(BASE + "/test-pass")
        check("E tp-closed (real 404)", await has(page, "tp-closed", 20000))
        if await page.locator('[data-testid="tp-closed"]').count():
            check("E closed text", "Yeh TEST pass ab band hai." in await txt(page, "tp-closed"))
            await page.click('[data-testid="tp-closed-series"]')
            await page.wait_for_timeout(3000)
            check("E closed-series -> /live", "/live" in page.url, page.url)
        # E2: sample
        await page.goto(BASE + "/test-pass?look=sample")
        await has(page, "tp-days", 20000)
        for tid in ["tp-result-1", "tp-resume-2", "tp-start-3", "tp-make-4", "tp-not_ready-5"]:
            check(f"E sample {tid}", await page.locator(f'[data-testid="{tid}"]').count() == 1)
        await page.click('[data-testid="tp-make-4"]')
        ok = await has(page, "tp-inline-error", 4000)
        check("E sample make -> preview note", ok and "Preview" in await txt(page, "tp-inline-error"), await txt(page, "tp-inline-error") if ok else "")
        await page.screenshot(path="/tmp/i182_E_sample.jpg", quality=40)
        # G: Score 200 regression
        await page.goto(BASE + "/score200")
        check("G s200-screen", await has(page, "s200-screen", 25000))
        check("G s200-bitsat", await has(page, "s200-bitsat", 5000))
        for tr in ["bloodline", "wingfire"]:
            await page.goto(f"{BASE}/score200/{tr}")
            ok = await has(page, "s200-mocks", 25000)
            await page.wait_for_timeout(3000)
            rows = await page.locator('[data-testid="s200-mocks"] [data-testid^="s200-mock-"]').evaluate_all("els => els.map(e => e.dataset.testid).filter(x => /^s200-mock-\\d+$/.test(x)).length")
            b2 = await page.locator('[data-testid="s200-mocks"]').inner_text() if ok else ""
            check(f"G {tr} 24 rows", rows == 24, rows)
            check(f"G {tr} 'Coming soon'", "coming soon" in b2.lower())
            check(f"G {tr} no weightage card live", await page.locator(f'[data-testid="s200-fresh-{tr}"]').count() == 0)
        await page.goto(f"{BASE}/score200/bloodline?look=sample")
        check("G sample fresh card", await has(page, "s200-fresh-bloodline", 25000))
        await page.click('[data-testid="s200-fresh-bloodline-make"]')
        ok = await has(page, "s200-fresh-bloodline-error", 4000)
        check("G sample make -> preview note", ok, await txt(page, "s200-fresh-bloodline-error") if ok else "")
        print("A/E/G page errors:", page.errs[:3])
        await ctx.close()

        # --- B + C + F: Home WITH pass
        ctx, page = await ctx_page(b, pass_data=pass_body())
        await home(page)
        ok = await has(page, "home-testpass-strip", 15000)
        check("B home-testpass-strip shown", ok)
        if ok:
            st = await txt(page, "home-testpass-strip")
            check("B strip TEST chip + title", "TEST" in st and "Aage ke AITS" in st, st.replace("\n", " | "))
            check("B line text", await txt(page, "home-testpass-line") == "1 aane wale din ka TEST copy", await txt(page, "home-testpass-line"))
            sb = await page.locator('[data-testid="home-testpass-strip"]').bounding_box()
            sv = await page.locator('[data-testid="home-series-view-all"]').bounding_box()
            check("B strip below series section, height>=44", sb and sv and sb["y"] > sv["y"] and sb["height"] >= 44, (sv, sb))
            await page.locator('[data-testid="home-testpass-strip"]').scroll_into_view_if_needed()
            await page.screenshot(path="/tmp/i182_B_home.jpg", quality=40)
            await page.click('[data-testid="home-testpass-strip"]')
            check("B tap -> tp-screen", await has(page, "tp-screen", 10000) and "/test-pass" in page.url, page.url)
            await has(page, "tp-days", 10000)
            hd = await txt(page, "tp-header")
            check("C header title+eyebrow", "Aage ke AITS" in hd and "test · owner ka test account" in hd.lower(), hd.replace("\n", " | "))
            check("C tp-lead", await page.locator('[data-testid="tp-lead"]').count() == 1)
            check("C tp-day-1/2", await page.locator('[data-testid="tp-day-1"]').count() == 1 and await page.locator('[data-testid="tp-day-2"]').count() == 1)
            check("C tp-make-1 label", await page.locator('[data-testid="tp-make-1"]').count() and "TEST copy kholo" in await txt(page, "tp-make-1"))
            check("C tp-not_ready-2 label", await page.locator('[data-testid="tp-not_ready-2"]').count() and "Paper abhi nahi laga" in await txt(page, "tp-not_ready-2"))
            for tid in ["tp-make-1", "tp-back"]:
                bb = await page.locator(f'[data-testid="{tid}"]').bounding_box()
                print(f"   size {tid}: {bb and (round(bb['width']), round(bb['height']))}")
            await page.screenshot(path="/tmp/i182_C_tp.jpg", quality=40)
            await page.click('[data-testid="tp-back"]')
            await page.wait_for_timeout(2500)
            check("F back -> home still renders + strip", await has(page, "home-screen", 8000) and await has(page, "home-testpass-strip", 8000), page.url)
        print("B/C page errors:", page.errs[:3])
        await ctx.close()

        # --- C variants
        variants = [
            ("resume", day(1, "2026-12-09", attempt={"id": "abc-1", "status": "active", "score": None, "maximum": None}), "tp-resume-1", "Resume", "/attempt/abc-1"),
            ("result", day(1, "2026-12-09", attempt={"id": "abc-2", "status": "completed", "score": 186, "maximum": 300}), "tp-result-1", "Result · 186/300", "/result/abc-2"),
            ("start", day(1, "2026-12-09", copy_id="testpass-0123456789abcdef01234567"), "tp-start-1", "Start", "/set/testpass-0123456789abcdef01234567"),
            ("live", day(1, "2026-12-09", state="live"), "tp-opened-1", "Series page se dijiye", None),
        ]
        for name, d1, tid, label, to in variants:
            ctx, page = await ctx_page(b, pass_data=pass_body(d1), set404=True)
            await page.goto(BASE + "/test-pass")
            ok = await has(page, tid, 25000)
            check(f"C {name} {tid} label", ok and label in await txt(page, tid), await txt(page, tid) if ok else "missing")
            if name == "resume":
                await has(page, "home-testpass-strip", 1) # no-op
            if ok and to:
                await page.click(f'[data-testid="{tid}"]')
                await page.wait_for_timeout(3000)
                check(f"C {name} -> {to}", to in page.url, page.url)
                if name == "start":
                    ok2 = await has(page, "error-box", 15000)
                    check("C start set page shows PASS_CLOSED", ok2 and "Yeh TEST pass ab band hai." in await txt(page, "error-box"), await txt(page, "error-box") if ok2 else "")
                await page.go_back()
                await page.wait_for_timeout(1500)
            await ctx.close()

        # --- D: make copy
        ok_post = env_ok({"set_id": "testpass-0123456789abcdef01234567", "date": "2026-12-09"})
        for name, resp in [("200", ok_post), ("409", env_ok(None, 409, "Is din ka paper abhi taiyaar nahi hai.")),
                           ("404", env_ok(None, 404, "Yeh page sirf owner ke test account ke liye hai."))]:
            ctx, page = await ctx_page(b, pass_data=pass_body(), post_resp=resp, set404=True)
            await page.goto(BASE + "/test-pass")
            await has(page, "tp-make-1", 25000)
            await page.click('[data-testid="tp-make-1"]')
            if name == "200":
                await page.wait_for_timeout(3500)
                check("D 200 -> /set/testpass-...", "/set/testpass-0123456789abcdef01234567" in page.url, page.url)
                ok = await has(page, "error-box", 15000)
                check("D 200 set-error PASS_CLOSED", ok and "Yeh TEST pass ab band hai." in await txt(page, "error-box"), await txt(page, "error-box") if ok else "")
                await page.screenshot(path="/tmp/i182_D_set.jpg", quality=40)
            elif name == "409":
                ok = await has(page, "tp-inline-error", 8000)
                check("D 409 inline error exact", ok and "Is din ka paper abhi taiyaar nahi hai." in await txt(page, "tp-inline-error"), await txt(page, "tp-inline-error") if ok else "")
            else:
                check("D 404 owner msg -> tp-closed", await has(page, "tp-closed", 8000))
            await ctx.close()

        # --- F: signed out
        ctx, page = await ctx_page(b, state=False)
        await page.goto(BASE + "/test-pass")
        check("F signed-out tp-closed", await has(page, "tp-closed", 25000), page.url)
        await page.screenshot(path="/tmp/i182_F_signedout.jpg", quality=40)
        await ctx.close()
        await b.close()
    print("BLOCKED writes:", blocked)
    p = sum(1 for _, o in results if o)
    print(f"RESULT {p}/{len(results)} passed; failed: {[n for n, o in results if not o]}")

asyncio.run(main())
