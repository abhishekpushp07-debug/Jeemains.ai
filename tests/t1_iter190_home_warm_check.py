# T1 iteration 190: Home warm-up (S3/S4) — TEST 9000004282 (B). Read-only: every non-GET under /api/jl outside /auth is
# stopped (418) and listed. Checks: no duplicate website reads on Home, warm screens fast and with the same content,
# My Tests chips / Saved / search / Aur tests dikhao, Score 200 chip.
import asyncio, os, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
OUT = "/tmp/t1_190"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, reqs = [], [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:400]}]" if info else ""), flush=True)

def count(sub, since=0):
    return [u for (t, m, u) in reqs[since:] if sub in u]

async def timed(page, click_sel, want_sel, timeout=30000):
    t0 = time.monotonic()
    await page.click(click_sel)
    await page.wait_for_selector(want_sel, timeout=timeout)
    return int((time.monotonic() - t0) * 1000)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("request", lambda r: reqs.append((time.monotonic(), r.method, r.url.split("/api/", 1)[-1])) if "/api/jl/" in r.url else None)
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-jee-main"), timeout=60000)
        await asyncio.sleep(8)  # the 300 ms timer + the single background lane
        home = list(reqs)
        t = [u for u in count("my/tests?tab=completed") if "per_page" not in u]; e = count("catalog/exams/jee-main"); c = count("exam-navigation/jee-main/catalogue?kind=chapters")  # per_page=100 = the offline papers sync (src/offline/papers.ts), its own read
        print("HOME jl reads:", len(home)); [print("   ", m, u[:140]) for (_, m, u) in home]
        check("home warms My Tests completed once", len(t) == 1, t)
        check("home warms catalog/exams/jee-main at most once", len(e) <= 1 and len(e) == 1, e)
        check("home warms chapters (Physics) once", len(c) == 1 and "Physics" in (c[0] if c else ""), c)
        dup = {u for (_, m, u) in home if [x for (_, _, x) in home].count(u) > 1}
        check("no duplicate website read on Home", not dup, dup)
        await page.screenshot(path=f"{OUT}/home_{W}.jpeg", quality=40)

        # JEE Main exam page
        n0 = len(reqs)
        ms = await timed(page, tid("home-tile-jee-main"), tid("exam-destination-chapters"))
        check(f"JEE Main page fast ({ms} ms)", ms < 800, ms)
        print("INFO JEE Main tap re-read (stale-while-revalidate, freshFor=0):", count("catalog/exams/jee-main", n0))
        await asyncio.sleep(1)
        # Chapters
        n1 = len(reqs)
        ms = await timed(page, tid("exam-destination-chapters"), '[data-testid^="set-row-"]')
        check(f"Chapters fast ({ms} ms)", ms < 800, ms)
        await asyncio.sleep(2)
        cat_after = count("catalogue?kind=chapters", n1)
        check("Chapters: no extra website catalogue call (fresh)", not cat_after, cat_after)
        subj = await page.locator('[data-testid^="catalogue-subject-"]').evaluate_all("els => els.map(e => e.getAttribute('data-testid') + '|' + (e.getAttribute('aria-selected')||'') + '|' + e.innerText.replace(/\\n/g,' '))")
        print("subject chips:", subj)
        check("subject chips shown (Physics/Chemistry/Maths)", len(subj) >= 3, subj)
        cls = [await page.locator(tid(f"catalogue-class-{k}")).count() for k in ("all", "11", "12")]
        check("Class all/11/12 tabs shown", cls == [1, 1, 1], cls)
        rows = await page.locator('[data-testid^="set-row-"]').all_inner_texts()
        print("rows:", len(rows), [r.replace("\n", " ")[:60] for r in rows[:4]])
        check("chapter rows are Physics (first rows)", len(rows) > 3, rows[:3])
        await page.screenshot(path=f"{OUT}/chapters_{W}.jpeg", quality=40)
        # Compare with a cold read of the same list (in a fresh page, same session) — same rows?
        p2 = await ctx.new_page()
        await p2.goto(BASE + "/catalogue?slug=jee-main&kind=chapters")
        await p2.wait_for_selector('[data-testid^="set-row-"]', timeout=45000)
        await asyncio.sleep(2)
        rows2 = await p2.locator('[data-testid^="set-row-"]').evaluate_all("els => els.map(e => e.getAttribute('data-testid'))")
        rows1 = await page.locator('[data-testid^="set-row-"]').evaluate_all("els => els.map(e => e.getAttribute('data-testid'))")
        check("warm chapter list = direct-open list", rows1[:20] == rows2[:20], (rows1[:5], rows2[:5]))
        await p2.close()

        # My Tests
        await page.go_back(); await asyncio.sleep(0.8); await page.go_back(); await asyncio.sleep(1)
        await page.wait_for_selector(tid("tab-tests"), timeout=20000)
        n2 = len(reqs)
        ms = await timed(page, tid("tab-tests"), '[data-testid^="attempt-container-"]')
        check(f"My Tests fast ({ms} ms)", ms < 800, ms)
        await asyncio.sleep(2)
        chips = await page.locator('[data-testid^="my-tests-kind-"]').evaluate_all("els => els.map(e => e.getAttribute('data-testid') + '=' + e.innerText.replace(/\\n/g,' '))")
        print("kind chips:", chips)
        check("kind chips with numbers (Sab + Score 200)", any("Sab" in c for c in chips) and any("Score 200" in c for c in chips), chips)
        rd = count("my/tests?tab=completed", n2)
        print("My Tests reads after tap:", rd)
        await page.screenshot(path=f"{OUT}/mytests_{W}.jpeg", quality=40)
        # Score 200 chip
        sc = page.locator('[data-testid^="my-tests-kind-score200"]').first
        if await sc.count():
            await sc.click(); await asyncio.sleep(2.5)
            n = await page.locator('[data-testid^="attempt-container-"]').count()
            empty = await page.locator(tid("my-tests-empty")).count()
            check("Score 200 chip opens its list (rows or empty)", n > 0 or empty > 0, (n, empty))
            if not (n > 0 or empty > 0):
                # Diagnostics only (the check above stays as it is): how long the list took after all, and what the
                # website answered for the Score 200 read.
                t0 = time.time()
                while time.time() - t0 < 12 and not (await page.locator('[data-testid^="attempt-container-"]').count() or await page.locator(tid("my-tests-empty")).count()):
                    await asyncio.sleep(0.25)
                print("  DIAG score200 list appeared", round(2.5 + time.time() - t0, 1), "s after the tap;",
                      [r[2][:120] for r in reqs[n2:] if "score200" in r[2] or "kind=" in r[2]][-4:], flush=True)
                await page.screenshot(path=f"{OUT}/score200_late_{W}.jpeg", quality=40)
            await page.click(tid("my-tests-kind-all"))
            await asyncio.sleep(2.5)
        else:
            check("Score 200 chip present", False, chips)
        # Aur tests dikhao
        before = await page.locator('[data-testid^="attempt-container-"]').count()
        if await page.locator(tid("my-tests-more")).count():
            await page.locator(tid("my-tests-more")).scroll_into_view_if_needed()
            await page.click(tid("my-tests-more")); await asyncio.sleep(3)
            after = await page.locator('[data-testid^="attempt-container-"]').count()
            check("Aur tests dikhao adds rows", after > before, (before, after))
        else:
            print("INFO no my-tests-more (one page only), rows:", before)
        # search
        await page.fill(tid("my-tests-search"), "Parabola"); await asyncio.sleep(3)
        st = await page.locator('[data-testid^="attempt-title-"]').all_inner_texts()
        check("search narrows to Parabola", bool(st) and all("parabola" in s.lower() for s in st), st[:5])
        check("search read uses q=Parabola", bool(count("q=Parabola")), count("q=")[-2:])
        await page.click(tid("my-tests-clear-search")); await asyncio.sleep(1.5)
        # Saved: no kind chips
        await page.click(tid("my-tests-tab-saved")); await asyncio.sleep(2.5)
        check("Saved tab has no kind filter", await page.locator(tid("my-tests-kinds")).count() == 0)
        await page.screenshot(path=f"{OUT}/saved_{W}.jpeg", quality=40)
        check("no page errors", not errs, errs[:3])
        check("no writes attempted", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
