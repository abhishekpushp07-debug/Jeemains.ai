# T1 iteration 241 (labels updated in 242 to 'CLICK TO ENTER'): Entry screen's two-portal card (QUIZ blue diamond + RANK red diamond) and Rank as a guest.
# Usage: python3 /app/tests/t1_rank_portal.py guest|narrow|student|neet
# Guest flows make real guests through /api/rf/guest (the app's own way); nothing else is written.
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0].rstrip("/")
SHOTS = "/tmp/t1rank"; os.makedirs(SHOTS, exist_ok=True)
RESULTS = []


def ok(name, cond, info=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f" | {info}" if info else ""), flush=True)


def init(exam="JEE"):
    t = json.dumps(json.dumps(json.dumps({"exam": exam, "cls": "12", "at": int(time.time() * 1000)})))
    return f"localStorage.setItem('wc.paint.v1', {json.dumps(exam)}); localStorage.setItem('wc.type.v1', {t});"


async def vis(page, tid, timeout=15000):
    try:
        await page.wait_for_selector(f'[data-testid="{tid}"]', state="visible", timeout=timeout); return True
    except Exception:
        return False


async def box(page, tid):
    el = page.locator(f'[data-testid="{tid}"]').first
    return await el.bounding_box() if await el.count() else None


async def tap(page, tid):
    # Since iteration 242 a guest's once-a-day sign-up popup (rank-nudge) may cover Rank 5 s after a result: close it first.
    if not tid.startswith("rank-nudge") and await page.locator('[data-testid="rank-nudge-later"]:visible').count():
        print("  (closed rank-nudge popup)"); await page.locator('[data-testid="rank-nudge-later"]').first.click(); await page.wait_for_timeout(800)
    await page.locator(f'[data-testid="{tid}"]').first.click()


async def shot(page, name):
    await page.screenshot(path=f"{SHOTS}/{name}.jpg", quality=40, full_page=False)


async def check_card(page, label, width):
    for t in ["entry-quiz", "entry-rank", "entry-quiz-gem", "entry-rank-gem", "entry-quiz-line", "entry-rank-line", "entry-quiz-motto", "entry-quiz-label", "entry-rank-label"]:
        ok(f"{label}: {t} visible", await vis(page, t, 8000))
    q, r, card = await box(page, "entry-quiz"), await box(page, "entry-rank"), await box(page, "entry-quiz-card")
    if q and r and card:
        ok(f"{label}: portals equal width", abs(q["width"] - r["width"]) < 2, f"quiz {q['width']:.1f} rank {r['width']:.1f}")
        ok(f"{label}: portals side by side", abs(q["y"] - r["y"]) < 2 and r["x"] > q["x"] + q["width"] - 1)
        ok(f"{label}: touch targets >=44", min(q["height"], q["width"], r["height"], r["width"]) >= 44, f"{q['width']:.0f}x{q['height']:.0f}")
        ok(f"{label}: card inside viewport", card["x"] >= 0 and card["x"] + card["width"] <= width + 0.5, f"x {card['x']:.0f} w {card['width']:.0f}")
        ok(f"{label}: portals inside card", q["x"] >= card["x"] and r["x"] + r["width"] <= card["x"] + card["width"] + 0.5)
    sw = await page.evaluate("() => document.documentElement.scrollWidth")
    ok(f"{label}: no horizontal overflow", sw <= width, f"scrollWidth {sw}")
    ql = await page.locator('[data-testid="entry-quiz-label"]').inner_text()
    rl = await page.locator('[data-testid="entry-rank-label"]').inner_text()
    mo = await page.locator('[data-testid="entry-quiz-motto"]').inner_text()
    ok(f"{label}: labels CLICK TO ENTER QUIZ/RANK + motto", ql.strip() == "CLICK TO ENTER\nQUIZ" and rl.strip() == "CLICK TO ENTER\nRANK" and mo.strip() == "NO PEN, ONLY BRAIN.", f"{ql}/{rl}/{mo}")
    return await page.locator('[data-testid="entry-quiz-line"]').inner_text()


def watch(page, calls, errors):
    page.on("response", lambda r: calls.append((r.status, r.request.method, r.url.split("?")[0].replace(BASE, ""))) if "/api/" in r.url else None)
    page.on("pageerror", lambda e: errors.append(str(e)[:200]))


async def gem_colors(page):
    # Read the gem's dominant fill colours (svg/LinearGradient) to tell blue from red.
    return await page.evaluate("""() => ['entry-quiz-gem','entry-rank-gem'].map(id => {
      const el = document.querySelector(`[data-testid="${id}"]`); if (!el) return null;
      const s = new Set(); el.querySelectorAll('*').forEach(n => { ['fill','stop-color','stroke'].forEach(a => { const v = n.getAttribute && n.getAttribute(a); if (v && v !== 'none') s.add(v); });
        const cs = getComputedStyle(n); if (cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)') s.add(cs.backgroundColor); if (cs.backgroundImage && cs.backgroundImage !== 'none') s.add(cs.backgroundImage.slice(0,120)); });
      return [...s].slice(0, 8).join(' ; ');
    })""")


async def guest():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        await ctx.add_init_script(init())
        page = await ctx.new_page(); calls, errors = [], []; watch(page, calls, errors)
        await page.goto(BASE + "/entry"); ok("entry loads", await vis(page, "entry-screen", 60000))
        await page.wait_for_timeout(2500)
        line = await check_card(page, "390 Sign in", 390)
        ok("quiz line PCM", "Physics, Chemistry and Mathematics" in line, line)
        print("GEM COLOURS:", await gem_colors(page))
        await shot(page, "entry_390_login")
        await tap(page, "entry-tab-signup"); await page.wait_for_timeout(800)
        await check_card(page, "390 Create account", 390); await shot(page, "entry_390_signup")
        await tap(page, "entry-tab-login"); await page.wait_for_timeout(500)
        # RANK portal as signed out
        await tap(page, "entry-rank")
        ok("RANK portal -> rank-title", await vis(page, "rank-title", 30000), page.url)
        await page.wait_for_timeout(2500)
        t = await page.locator('[data-testid="rank-title"]').inner_text() if await vis(page, "rank-title", 1000) else ""
        ok("rank title text", t.strip() == "Rank & college world", t)
        ok("url is /rank", "/rank" in page.url, page.url)
        for tid in ["tab-sign-in", "tab-rank", "tab-rapid"]:
            ok(f"guest bar has {tid}", await vis(page, tid, 5000))
        for tid in ["tab-index", "tab-tests", "tab-mission"]:
            ok(f"guest bar hides {tid}", await page.locator(f'[data-testid="{tid}"]:visible').count() == 0)
        si = await page.locator('[data-testid="tab-sign-in"]').inner_text()
        ok("tab-sign-in text SIGN IN", "SIGN IN" in si.upper(), si)
        ok("rank-sign-in link present", await page.locator('[data-testid="rank-sign-in"]').count() == 1)
        rs = await page.locator('[data-testid="rank-sign-in"]').inner_text() if await page.locator('[data-testid="rank-sign-in"]').count() else ""
        ok("rank-sign-in text", "Sign in · tests aur results ke liye" in rs, rs)
        ok("no series/results links", await page.locator('[data-testid="rank-open-series"],[data-testid="rank-open-results"]').count() == 0)
        await shot(page, "guest_rank_top")
        # JEE Rank World
        await page.fill('[data-testid="rp-marks-input"]', "180"); await tap(page, "rp-show")
        ok("Rank World result (rp-card)", await vis(page, "rp-card", 30000))
        if await vis(page, "rp-card-crl", 2000): print("  rp-card-crl:", await page.locator('[data-testid="rp-card-crl"]').inner_text())
        await shot(page, "guest_rank_world")
        # College World
        await tap(page, "rank-tool-college"); await page.wait_for_timeout(1500)
        if await vis(page, "rank-marks-input", 10000):
            await page.fill('[data-testid="rank-marks-input"]', "180"); await tap(page, "rank-show")
            ok("College World result (rank-result)", await vis(page, "rank-result", 30000))
            await page.wait_for_timeout(2000); await shot(page, "guest_college_world")
        else:
            ok("College World input visible", False)
        for t in ["cutoff", "target", "compare", "dream"]:
            before = page.url; n_err = len(errors)
            await tap(page, f"rank-tool-{t}"); await page.wait_for_timeout(2500)
            sel = await page.locator(f'[data-testid="rank-tool-{t}"]').get_attribute("aria-selected")
            ok(f"tool {t} opens, no redirect, no page error", sel == "true" and "/rank" in page.url and len(errors) == n_err, f"sel={sel} url={page.url} errs={errors[n_err:]}")
            await shot(page, f"guest_tool_{t}")
        bad = [c for c in calls if c[0] >= 400]
        ok("no /api/rf/mission/me call", not any("/mission/me" in c[2] for c in calls))
        ok("no 403 calls on Rank", not any(c[0] == 403 for c in calls), str([c for c in calls if c[0] == 403][:5]))
        print("  >=400 calls:", bad[:10])
        # Guest navigation: QUIZ tab -> lobby
        await tap(page, "tab-rapid"); await page.wait_for_timeout(2500)
        ok("tab-rapid -> /rapid lobby", "/rapid" in page.url, page.url); await shot(page, "guest_lobby")
        # arena bar Sign in -> entry -> RANK portal -> back to Rank
        ex = page.get_by_text("EXIT", exact=True)
        if await ex.count() and await ex.first.is_visible():
            await ex.first.click(); await page.wait_for_timeout(1200); print("  closed All India popup")
        signin = page.locator('[data-testid="arena-tab-home"]:visible').first
        print("  arena-tab-home text:", (await signin.inner_text()) if await signin.count() else None)
        if await signin.count():
            tid = await signin.get_attribute("data-testid"); await signin.click()
            ok(f"lobby '{tid}' -> entry", await vis(page, "entry-screen", 15000), page.url)
            await page.wait_for_timeout(1500); await tap(page, "entry-rank")
            ok("entry RANK (guest) -> back on Rank", await vis(page, "rank-title", 20000) and "/rank" in page.url, page.url)
            await page.wait_for_timeout(1000)
            # back-stack check: browser back should not land on entry repeatedly
            print("  history length:", await page.evaluate("history.length"))
        else:
            ok("lobby sign-in control found", False)
        # tab-sign-in from Rank -> entry
        await tap(page, "tab-sign-in")
        ok("tab-sign-in -> entry", await vis(page, "entry-screen", 15000), page.url)
        await page.wait_for_timeout(1000); await tap(page, "entry-rank"); await vis(page, "rank-title", 20000); await page.wait_for_timeout(1000)
        await page.locator('[data-testid="rank-sign-in"]').scroll_into_view_if_needed(); await tap(page, "rank-sign-in")
        ok("rank-sign-in -> entry", await vis(page, "entry-screen", 15000), page.url)
        # QUIZ portal as guest from entry -> lobby
        await page.wait_for_timeout(1000); await tap(page, "entry-quiz"); await page.wait_for_timeout(3000)
        ok("entry QUIZ (guest) -> /rapid", "/rapid" in page.url, page.url)
        # Guest cannot reach student screens
        # A guest lasts while the app runs (a full reload ends it on web, by design), so the paths are typed in-app (pushState + popstate).
        async def go_inapp(path):
            await page.evaluate("p => { history.pushState({}, '', p); dispatchEvent(new PopStateEvent('popstate', {state: history.state})); }", path)
        for path in ["/", "/tests", "/mission", "/live"]:
            await go_inapp(path); await page.wait_for_timeout(4000)
            ok(f"guest typed {path} -> lobby", "/rapid" in page.url, page.url)
        await go_inapp("/rank"); await page.wait_for_timeout(4000)
        ok("guest typed /rank stays on rank", "/rank" in page.url and await vis(page, "rank-title", 5000), page.url)
        print("PAGE ERRORS:", errors[:5])
        await b.close()


async def quiz_fresh(width=390, height=844, label="fresh"):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": width, "height": height}); await ctx.add_init_script(init())
        page = await ctx.new_page(); calls, errors = [], []; watch(page, calls, errors)
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
        await check_card(page, f"{width} Sign in", width); await shot(page, f"entry_{width}_login")
        await tap(page, "entry-tab-signup"); await page.wait_for_timeout(800); await check_card(page, f"{width} Create account", width)
        await shot(page, f"entry_{width}_signup")
        await tap(page, "entry-quiz"); await page.wait_for_timeout(5000)
        ok(f"{label}: QUIZ portal signed-out -> /rapid", "/rapid" in page.url, page.url)
        body = await page.locator("body").inner_text()
        ok(f"{label}: plays as Guest N", "Guest" in body)
        await shot(page, f"quiz_{width}_lobby")
        print("PAGE ERRORS:", errors[:5]); await b.close()


async def student():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}); await ctx.add_init_script(init())
        page = await ctx.new_page(); calls, errors = [], []; watch(page, calls, errors)
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2000)
        # Guest first (via RANK), then sign in as TEST account A from entry
        await tap(page, "entry-rank"); ok("guest via RANK", await vis(page, "rank-title", 30000))
        await tap(page, "tab-sign-in"); await vis(page, "entry-screen", 15000)
        await page.fill('[data-testid="entry-phone-input"]', "9000004281"); await page.fill('[data-testid="entry-pin-input"]', "4281")
        await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
        await tap(page, "entry-continue-button"); await page.wait_for_timeout(8000)
        ok("guest -> student: entry gone", not await vis(page, "entry-screen", 1000), page.url)
        for tid in ["tab-index", "tab-rank", "tab-rapid", "tab-tests", "tab-mission"]:
            ok(f"student bar has {tid}", await vis(page, tid, 15000))
        ok("student bar no tab-sign-in", await page.locator('[data-testid="tab-sign-in"]:visible').count() == 0)
        await shot(page, "student_after_signin")
        await tap(page, "tab-rank"); await vis(page, "rank-title", 20000); await page.wait_for_timeout(2000)
        ok("student rank has series+results", await page.locator('[data-testid="rank-open-series"]').count() == 1 and await page.locator('[data-testid="rank-open-results"]').count() == 1)
        ok("student rank no rank-sign-in", await page.locator('[data-testid="rank-sign-in"]').count() == 0)
        await tap(page, "tab-index"); await page.wait_for_timeout(3000); await shot(page, "student_home")
        print("  >=400 calls:", [c for c in calls if c[0] >= 400][:10]); print("PAGE ERRORS:", errors[:5]); await b.close()


async def neet():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}); await ctx.add_init_script(init("NEET"))
        page = await ctx.new_page(); calls, errors = [], []; watch(page, calls, errors)
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
        line = await check_card(page, "NEET 390", 390)
        ok("NEET quiz line PCB", "Physics, Chemistry and Biology" in line, line); await shot(page, "neet_entry")
        await tap(page, "entry-rank"); await page.wait_for_timeout(6000)
        ok("NEET RANK -> /rank", "/rank" in page.url, page.url)
        ok("NEET guest bar has tab-sign-in", await vis(page, "tab-sign-in", 5000))
        await shot(page, "neet_rank")
        print("  >=400 calls:", [c for c in calls if c[0] >= 400][:10]); print("PAGE ERRORS:", errors[:5]); await b.close()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "guest"
    fn = {"error": (lambda: asyncio.sleep(0)), "guest": guest, "narrow": lambda: quiz_fresh(340, 720, "340"), "quiz": quiz_fresh, "student": student, "neet": neet}[mode]
    try:
        asyncio.run(fn())
    except Exception as e:
        print("EXCEPTION:", str(e)[:500])
    print(f"SUMMARY {mode}: {sum(r for _, r in RESULTS)}/{len(RESULTS)} passed")


async def error_path():
    # /api/rf/guest answered 500 (then 429) in the browser only: each portal shows its retry line, stays on entry, no endless spinner.
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}); await ctx.add_init_script(init())
        page = await ctx.new_page(); state = {"status": 500}
        async def fail(route):
            body = json.dumps({"detail": "Is network se bahut guests ban gaye. Thodi der baad try karo."} if state["status"] == 429 else {"detail": "boom"})
            await route.fulfill(status=state["status"], body=body, content_type="application/json")
        await page.route("**/api/rf/guest**", fail)
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
        await tap(page, "entry-rank"); await page.wait_for_timeout(4000)
        err = await page.locator('[data-testid="entry-quiz-error"]').inner_text() if await vis(page, "entry-quiz-error", 5000) else ""
        ok("RANK 500 -> rank retry line", "Rank abhi khul nahi saka" in err, err[:120])
        ok("RANK 500 stays on entry, no spinner", "/entry" in page.url and await page.locator('[data-testid="entry-quiz-busy"]').count() == 0)
        await shot(page, "error_rank_500")
        await tap(page, "entry-quiz"); await page.wait_for_timeout(4000)
        err = await page.locator('[data-testid="entry-quiz-error"]').inner_text() if await vis(page, "entry-quiz-error", 5000) else ""
        ok("QUIZ 500 -> quiz/server line", len(err) > 0 and "Rank abhi" not in err, err[:120])
        state["status"] = 429
        await tap(page, "entry-rank"); await page.wait_for_timeout(4000)
        err = await page.locator('[data-testid="entry-quiz-error"]').inner_text() if await vis(page, "entry-quiz-error", 5000) else ""
        ok("RANK 429 -> server's words", "bahut guests" in err, err[:120])
        await b.close()

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "error":
    RESULTS.clear()
    asyncio.run(error_path())
    print(f"SUMMARY error: {sum(r for _, r in RESULTS)}/{len(RESULTS)} passed")
