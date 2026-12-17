# T1 iteration 242: entry portals "CLICK TO ENTER" labels + Rank guest sign-up popup (rank-nudge), once a day, after 5 s.
# Usage: python3 /app/tests/t1_rank_nudge.py labels|main|college|cutoff|quiz|neet
# Guests are made through the app's own /api/rf/guest; the only sign-in is TEST account A (read-only). Nothing else written.
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0].rstrip("/")
SHOTS = "/tmp/t1nudge"; os.makedirs(SHOTS, exist_ok=True)
RESULTS = []
KEYJS = "() => Object.keys(localStorage).filter(k => k.startsWith('rank.signup.nudge.v1.')).map(k => [k, localStorage.getItem(k)])"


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


async def shown(page, tid):
    return await page.locator(f'[data-testid="{tid}"]:visible').count() > 0


async def tap(page, tid):
    await page.locator(f'[data-testid="{tid}"]').first.click()


async def shot(page, name):
    await page.screenshot(path=f"{SHOTS}/{name}.jpg", quality=40, full_page=False)


async def ctx_page(b, exam="JEE", w=390, h=844):
    ctx = await b.new_context(viewport={"width": w, "height": h}); await ctx.add_init_script(init(exam))
    page = await ctx.new_page(); errs, rank_calls = [], []
    page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    page.on("response", lambda r: rank_calls.append((r.status, r.request.method, r.url.split("?")[0].replace(BASE, ""))) if "/api/rank" in r.url else None)
    return ctx, page, errs, rank_calls


async def guest_rank(page):
    await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
    await tap(page, "entry-rank"); r = await vis(page, "rank-title", 30000); await page.wait_for_timeout(1500); return r


async def rank_world(page, marks="180"):
    if await page.locator('[data-testid="rank-tool-rank"]').get_attribute("aria-selected") != "true":
        await tap(page, "rank-tool-rank"); await page.wait_for_timeout(1200)
    if not await shown(page, "rp-marks-input") and await shown(page, "rp-input-collapsed-edit"):
        await tap(page, "rp-input-collapsed-edit"); await page.wait_for_timeout(600)
    await page.fill('[data-testid="rp-marks-input"]', marks); await tap(page, "rp-show")
    return await vis(page, "rp-card", 30000)


async def college_world(page, marks="180"):
    await tap(page, "rank-tool-college"); await page.wait_for_timeout(1500)
    if not await shown(page, "rank-marks-input") and await shown(page, "rank-input-collapsed-edit"):
        await tap(page, "rank-input-collapsed-edit"); await page.wait_for_timeout(600)
    if not await vis(page, "rank-marks-input", 10000): return False
    await page.fill('[data-testid="rank-marks-input"]', marks); await tap(page, "rank-show")
    return await vis(page, "rank-result", 30000)


async def cutoff(page):
    await tap(page, "rank-tool-cutoff"); await page.wait_for_timeout(1500)
    if not await vis(page, "cut-pick", 10000): return False
    await tap(page, "cut-pick"); await page.wait_for_timeout(1200)
    ids = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"cut-pick-sheet-\"]')].map(e => e.dataset.testid)")
    print("  cut sheet ids:", ids[:8])
    rows = [i for i in ids if not any(i.endswith(x) for x in ["-search", "-on", "-backdrop", "-handle", "-close", "-scroll", "-title", "-body"])]
    if not rows: return False
    row = page.locator(f'[data-testid="{rows[0]}"]').first
    if not await row.count(): return False
    await row.click(); await page.wait_for_timeout(500)
    try:
        await page.wait_for_selector('[data-testid="cut-loading"]', state="detached", timeout=30000)
    except Exception:
        return False
    return True


async def timing(page, label, absent_at=3000, by=6500):
    """Called right after a result shows: absent at ~3 s, present by ~6.5 s."""
    t0 = time.time(); await page.wait_for_timeout(absent_at)
    ok(f"{label}: no popup at ~{absent_at/1000:.0f}s", not await shown(page, "rank-nudge-title"))
    try:
        await page.wait_for_selector('[data-testid="rank-nudge-title"]', state="visible", timeout=by - absent_at + 500)
        ok(f"{label}: popup appears", True, f"at {time.time()-t0:.1f}s after result shown")
        return True
    except Exception:
        ok(f"{label}: popup appears", False, f"not by {time.time()-t0:.1f}s"); return False


async def never(page, label, ms=7000):
    await page.wait_for_timeout(ms)
    ok(f"{label}: no popup after {ms/1000:.0f}s", not await shown(page, "rank-nudge-title"))


async def labels():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for w, h in [(390, 844), (340, 720)]:
            ctx, page, errs, _ = await ctx_page(b, w=w, h=h)
            await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
            for tab in ["login", "signup"]:
                await tap(page, f"entry-tab-{tab}"); await page.wait_for_timeout(800)
                for d, n in [("quiz", "QUIZ"), ("rank", "RANK")]:
                    el = page.locator(f'[data-testid="entry-{d}-label"]')
                    txt = (await el.inner_text()).strip()
                    ok(f"{w} {tab}: entry-{d}-label = CLICK TO ENTER/{n}", txt.replace("\n", " | ") == f"CLICK TO ENTER | {n}", repr(txt))
                    m = await el.evaluate("e => { const r = e.getBoundingClientRect(); const lh = parseFloat(getComputedStyle(e).lineHeight) || 0;"
                                          " return {sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight, h: r.height, w: r.width, lh,"
                                          " ellip: getComputedStyle(e).textOverflow, clamp: getComputedStyle(e).webkitLineClamp} }")
                    dock = await page.locator(f'[data-testid="entry-{d}-dock"]').bounding_box()
                    lb = await el.bounding_box()
                    ok(f"{w} {tab}: entry-{d}-label not truncated", m["sw"] <= m["cw"] + 1 and m["sh"] <= m["ch"] + 1, json.dumps(m))
                    ok(f"{w} {tab}: entry-{d}-label inside dock", dock and lb and lb["x"] >= dock["x"] - 0.5 and lb["x"] + lb["width"] <= dock["x"] + dock["width"] + 0.5
                       and lb["y"] + lb["height"] <= dock["y"] + dock["height"] + 0.5, f"label {lb} dock {dock}")
                sw = await page.evaluate("() => document.documentElement.scrollWidth")
                ok(f"{w} {tab}: no horizontal overflow", sw <= w, str(sw))
                await shot(page, f"labels_{w}_{tab}")
            # Tab bar Quiz key unchanged
            await tap(page, "entry-rank"); await vis(page, "rank-title", 30000); await page.wait_for_timeout(1200)
            t = (await page.locator('[data-testid="tab-rapid-label"]').first.inner_text()).strip() if await page.locator('[data-testid="tab-rapid-label"]').count() else None
            ok(f"{w}: tab-rapid-label still QUIZ", t == "QUIZ", repr(t))
            print("PAGE ERRORS:", errs[:3]); await ctx.close()
        await b.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx, page, errs, rc = await ctx_page(b)
        ok("guest on Rank", await guest_rank(page), page.url)
        ok("Rank World result", await rank_world(page))
        await timing(page, "first result (Rank World)")
        await page.wait_for_timeout(600); await shot(page, "nudge_open")
        for t in ["rank-nudge", "rank-nudge-gem", "rank-nudge-title", "rank-nudge-text", "rank-nudge-signup", "rank-nudge-signin", "rank-nudge-later"]:
            ok(f"content {t} visible", await vis(page, t, 3000))
        print("  title:", await page.locator('[data-testid="rank-nudge-title"]').inner_text())
        for t in ["rank-nudge-signup", "rank-nudge-signin", "rank-nudge-later"]:
            bb = await page.locator(f'[data-testid="{t}"]').bounding_box()
            st = await page.locator(f'[data-testid="{t}"]').evaluate("e => { const s = getComputedStyle(e); const tx = e.querySelector('div[dir], div') ; const all=[...e.querySelectorAll('*')].map(n=>getComputedStyle(n).color); return {txt: e.innerText, bg: s.backgroundColor, border: s.borderTopWidth+' '+s.borderTopColor, colors: [...new Set(all)].slice(0,3)} }")
            ok(f"{t} touch >=44", bb and bb["height"] >= 44, f"{bb and round(bb['width'])}x{bb and round(bb['height'])} {st}")
        si = await page.locator('[data-testid="rank-nudge-signin"]').evaluate("e => ({txt: e.innerText, bw: getComputedStyle(e).borderTopWidth, colors: [...new Set([...e.querySelectorAll('*')].map(n=>getComputedStyle(n).color))]})")
        ok("Sign in outlined + readable light text", si["txt"].strip() == "Sign in" and float(si["bw"].replace("px", "")) >= 1 and any(c.startswith("rgb(2") or c == "rgb(255, 255, 255)" for c in si["colors"]), json.dumps(si))
        su = (await page.locator('[data-testid="rank-nudge-signup"]').inner_text()).strip()
        la = (await page.locator('[data-testid="rank-nudge-later"]').inner_text()).strip()
        ok("signup/later labels", su == "Create account" and la == "Abhi nahi", f"{su}/{la}")
        keys = await page.evaluate(KEYJS); print("  storage:", keys)
        today = await page.evaluate("() => new Date().toLocaleDateString('en-CA', {timeZone: 'Asia/Kolkata'})")
        ok("storage key set to today IST", len(keys) == 1 and today in (keys[0][1] or ""), f"{keys} today={today}")
        await tap(page, "rank-nudge-later"); await page.wait_for_timeout(1200)
        ok("Abhi nahi closes popup", not await shown(page, "rank-nudge-title"))
        # Same day: more results must not show it
        ok("Rank World again", await rank_world(page, "200")); await never(page, "same day Rank World again")
        ok("College World result", await college_world(page)); await never(page, "same day College World")
        ok("Cut off result", await cutoff(page)); await never(page, "same day Cut off"); await shot(page, "sameday_cutoff")
        for t in ["target", "compare"]:
            await tap(page, f"rank-tool-{t}"); await page.wait_for_timeout(1500); await never(page, f"same day {t} open", 6000)
        # Delete key -> shows again
        await page.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('rank.signup.nudge.v1.')).forEach(k => localStorage.removeItem(k))")
        ok("Rank World after key delete", await rank_world(page, "190")); await timing(page, "after key delete")
        await tap(page, "rank-nudge-later"); await page.wait_for_timeout(1000)
        # Leaving within 5 s cancels
        await page.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('rank.signup.nudge.v1.')).forEach(k => localStorage.removeItem(k))")
        ok("Rank World before leaving", await rank_world(page, "170")); await page.wait_for_timeout(1500)
        await tap(page, "tab-rapid"); await page.wait_for_timeout(7000)
        ok("left to QUIZ: on /rapid", "/rapid" in page.url, page.url)
        ok("left within 5s: no popup on lobby", not await shown(page, "rank-nudge-title")); await shot(page, "left_lobby")
        ok("key not set after cancel", len(await page.evaluate(KEYJS)) == 0, str(await page.evaluate(KEYJS)))
        # Reload (new app run) with today's key set: same guest, still once a day
        await page.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('rank.signup.nudge.v1.')).forEach(k => localStorage.removeItem(k))")
        ex = page.get_by_text("EXIT", exact=True)
        await page.goto(BASE + "/rank"); await page.wait_for_timeout(3000)
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
        await tap(page, "entry-rank"); await vis(page, "rank-title", 30000); await page.wait_for_timeout(1500)
        ok("after reload: result", await rank_world(page, "160")); await timing(page, "after reload, key cleared")
        k1 = await page.evaluate(KEYJS); await tap(page, "rank-nudge-later")
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
        await tap(page, "entry-rank"); await vis(page, "rank-title", 30000); await page.wait_for_timeout(1500)
        ok("after 2nd reload: result", await rank_world(page, "165")); await never(page, "after 2nd reload same day")
        k2 = await page.evaluate(KEYJS); ok("same guest id across reloads", k1 == k2, f"{k1} vs {k2}")
        print("  rank calls:", [c for c in rc][-12:]); print("PAGE ERRORS:", errs[:5]); await b.close()


async def leave():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx, page, errs, rc = await ctx_page(b)
        ok("guest on Rank", await guest_rank(page), page.url)
        ok("Rank World before leaving", await rank_world(page, "170")); await page.wait_for_timeout(1500)
        await tap(page, "tab-rapid"); await page.wait_for_timeout(7000)
        ok("left to QUIZ: on /rapid", "/rapid" in page.url, page.url)
        ok("left within 5s: no popup on lobby", not await shown(page, "rank-nudge-title"))
        ok("key not set after cancel", len(await page.evaluate(KEYJS)) == 0)
        ex = page.get_by_text("EXIT", exact=True)
        if await ex.count() and await ex.first.is_visible(): await ex.first.click(); await page.wait_for_timeout(800)
        await page.locator('[data-testid="arena-tab-home"]:visible').first.click(); await vis(page, "entry-screen", 15000)
        await page.wait_for_timeout(1200); await tap(page, "entry-rank"); await vis(page, "rank-title", 20000)
        await page.wait_for_timeout(2500)
        ok("back on Rank: no popup from old result", not await shown(page, "rank-nudge-title"))
        ok("new result after coming back", await rank_world(page, "175")); await timing(page, "after coming back")
        # Create account button
        await tap(page, "rank-nudge-signup")
        ok("signup -> entry", await vis(page, "entry-screen", 15000), page.url)
        await page.wait_for_timeout(1000)
        ok("entry in Create account mode", await page.locator('[data-testid="entry-tab-signup"]').get_attribute("aria-selected") == "true"
           and "next" in page.url and "rank" in page.url, page.url)
        await shot(page, "after_signup_btn")
        # Sign in as TEST account A with next=/rank
        await tap(page, "entry-tab-login"); await page.wait_for_timeout(600)
        await page.fill('[data-testid="entry-phone-input"]', "9000004281"); await page.fill('[data-testid="entry-pin-input"]', "4281")
        await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
        await tap(page, "entry-continue-button"); await page.wait_for_timeout(9000)
        ok("signed in -> back on Rank", "/rank" in page.url and await vis(page, "rank-title", 10000), page.url)
        for tid in ["tab-index", "tab-rank", "tab-rapid", "tab-tests", "tab-mission"]:
            ok(f"student bar has {tid}", await vis(page, tid, 10000))
        ok("student: no tab-sign-in", await page.locator('[data-testid="tab-sign-in"]:visible').count() == 0)
        await shot(page, "student_rank")
        # Student never sees it
        await page.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('rank.signup.nudge.v1.')).forEach(k => localStorage.removeItem(k))")
        ok("student Rank World", await rank_world(page, "185")); await never(page, "student Rank World")
        ok("student College World", await college_world(page)); await never(page, "student College World")
        print("  rank calls:", [c for c in rc][-12:]); print("PAGE ERRORS:", errs[:5]); await b.close()


async def signin_leave():
    # Result, then tap the tab bar's SIGN IN within 5 s: no popup on the entry screen; back on Rank (entry RANK) no stale popup.
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx, page, errs, rc = await ctx_page(b)
        ok("guest on Rank", await guest_rank(page))
        ok("Rank World", await rank_world(page)); await page.wait_for_timeout(1500)
        await tap(page, "tab-sign-in"); ok("tab-sign-in -> entry", await vis(page, "entry-screen", 15000))
        await never(page, "on entry after leaving Rank", 7000); await shot(page, "signin_leave_entry")
        ok("key not set", len(await page.evaluate(KEYJS)) == 0)
        await tap(page, "entry-rank"); await vis(page, "rank-title", 20000); await never(page, "back on Rank, no new result", 6000)
        print("PAGE ERRORS:", errs[:5]); await b.close()


async def noresult():
    # Fresh guest: open every tool and type marks without pressing Predict. Which /api/rank calls fire, and does the popup show?
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx, page, errs, rc = await ctx_page(b)
        ok("guest on Rank", await guest_rank(page))
        for t in ["target", "compare", "dream", "cutoff", "college"]:
            n = len(rc); await tap(page, f"rank-tool-{t}"); await page.wait_for_timeout(6500)
            ok(f"open {t} (no result): no popup", not await shown(page, "rank-nudge-title"), str(rc[n:]))
        await tap(page, "rank-tool-rank"); await page.wait_for_timeout(1000)
        n = len(rc); await page.fill('[data-testid="rp-marks-input"]', "160"); await page.wait_for_timeout(7000)
        ok("typed marks, no Predict tap: no popup", not await shown(page, "rank-nudge-title"), str(rc[n:]))
        await shot(page, "noresult_typed"); print("PAGE ERRORS:", errs[:5]); await b.close()


async def fresh(tool):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx, page, errs, rc = await ctx_page(b)
        ok(f"{tool}: guest on Rank", await guest_rank(page))
        await never(page, f"{tool}: no popup just from opening Rank", 6000)
        got = await (college_world(page) if tool == "college" else cutoff(page))
        ok(f"{tool}: first result", got)
        await timing(page, f"{tool} first result"); await shot(page, f"fresh_{tool}")
        if tool == "college":
            await tap(page, "rank-nudge-signin")
            ok("signin -> entry", await vis(page, "entry-screen", 15000), page.url); await page.wait_for_timeout(800)
            ok("entry in Sign in mode + next=/rank", await page.locator('[data-testid="entry-tab-login"]').get_attribute("aria-selected") == "true" and "rank" in page.url, page.url)
        print("  rank calls:", rc[:12]); print("PAGE ERRORS:", errs[:5]); await b.close()


async def quiz():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx, page, errs, _ = await ctx_page(b)
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
        await tap(page, "entry-quiz"); await page.wait_for_timeout(5000)
        ok("QUIZ portal -> /rapid as guest", "/rapid" in page.url and "Guest" in await page.locator("body").inner_text(), page.url)
        await never(page, "Quiz guest lobby", 8000); await shot(page, "quiz_lobby")
        ok("tab-sign-in visible for quiz guest", await page.locator('[data-testid="tab-sign-in"],[data-testid="arena-tab-home"]').count() > 0)
        print("PAGE ERRORS:", errs[:5]); await b.close()


async def neet():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx, page, errs, rc = await ctx_page(b, "NEET")
        await page.goto(BASE + "/entry"); await vis(page, "entry-screen", 60000); await page.wait_for_timeout(2500)
        ql = (await page.locator('[data-testid="entry-rank-label"]').inner_text()).strip()
        ok("NEET entry label CLICK TO ENTER/RANK", ql.replace("\n", " | ") == "CLICK TO ENTER | RANK", repr(ql))
        await tap(page, "entry-rank"); ok("NEET guest on /rank", await vis(page, "nr-marks-input", 30000), page.url)
        await page.fill('[data-testid="nr-marks-input"]', "600"); await tap(page, "nr-show")
        await page.wait_for_timeout(2500); print("  rank calls:", rc[-4:])
        await timing(page, "NEET first result", absent_at=500, by=4500); await shot(page, "neet_nudge")
        if await shown(page, "rank-nudge-later"):
            await tap(page, "rank-nudge-later"); await page.wait_for_timeout(800)
        if not await shown(page, "nr-marks-input") and await shown(page, "nr-input-collapsed-edit"):
            await tap(page, "nr-input-collapsed-edit"); await page.wait_for_timeout(600)
        await page.fill('[data-testid="nr-marks-input"]', "550"); await tap(page, "nr-show"); await never(page, "NEET second result same day")
        print("  rank calls:", rc[-4:]); print("PAGE ERRORS:", errs[:5]); await b.close()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    fn = {"labels": labels, "main": main, "noresult": noresult, "signin_leave": signin_leave, "leave": leave, "college": lambda: fresh("college"), "cutoff": lambda: fresh("cutoff"), "quiz": quiz, "neet": neet}[mode]
    try:
        asyncio.run(fn())
    except Exception as e:
        print("EXCEPTION:", str(e)[:500])
    print(f"SUMMARY {mode}: {sum(r for _, r in RESULTS)}/{len(RESULTS)} passed")
