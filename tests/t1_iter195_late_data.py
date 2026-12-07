# T1 iter195: live data arriving late (GET /api/jl delayed in the browser). Independent timing checks:
#  hero  <delay>: no tap; the plain hero is replaced by the real hero with a FRESH full ~5 s bar.
#  rank  <delay>: tap to the plain Rank slide; when the real slides arrive the student stays on the Rank slide.
# Usage: python3 tests/t1_iter195_late_data.py <width> hero|rank <delay_s>. TEST A, read-only (non-GET /api/jl -> 418).
import asyncio, sys, time
from playwright.async_api import async_playwright
W, H, MODE, DELAY = int(sys.argv[1]), 667, sys.argv[2], float(sys.argv[3])
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []
S = {"slow": False}
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:400]}]" if info else ""), flush=True)

SNAP = """() => {
  const pg = document.querySelector('[data-testid=story-page-pyq]'); if (!pg) return null;
  const v = document.querySelector('[data-testid=story-viewer]'); const l = v && v.querySelector('[aria-label]');
  const bars = [...pg.querySelectorAll('[data-testid^=story-bar-]')].map(t => { const r = t.getBoundingClientRect(); const f = t.firstElementChild.getBoundingClientRect(); return r.width ? f.width / r.width : 0; });
  return { lab: l ? l.getAttribute('aria-label') : '', bars, gem: pg.querySelectorAll('[data-testid=story-gem]').length, slide: pg.querySelectorAll('[data-testid=story-slide]').length };
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}"); return
            if S["slow"] and "/api/jl/auth" not in r.url: await asyncio.sleep(DELAY)
            try: await route.continue_()
            except Exception: pass
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(2)
        S["slow"] = True
        await page.goto(BASE); await page.wait_for_selector(tid("home-stories"), timeout=90000)
        await page.locator(tid("story-ring-pyq")).click(); t0 = time.time()
        tl, tapped = [], False
        while time.time() - t0 < 16:
            s = await page.evaluate(SNAP)
            if s: tl.append((round(time.time() - t0, 2), s))
            if MODE == "rank" and not tapped and s and s["slide"] and s["lab"] == "JEE PYQs: JEE PYQs" and time.time() - t0 > 2.6:
                tapped = True; await page.mouse.click(W * 0.85, H * 0.35); print("tap at", round(time.time() - t0, 2))
            await asyncio.sleep(0.1)
        # Compact timeline: label changes + bar count
        prev = None
        for t, s in tl:
            k = (s["lab"], len(s["bars"]))
            if k != prev: print(f"  {t:5.2f}s  bars={len(s['bars'])} gem={s['gem']} lab={s['lab']!r} fill={[round(x, 2) for x in s['bars']]}"); prev = k
        nbars = [len(s["bars"]) for _, s in tl if s["slide"]]
        swap = next((i for i, (_, s) in enumerate(tl) if s["slide"] and len(s["bars"]) > 2 and (MODE != "hero" or s["lab"] != "JEE PYQs: JEE PYQs")), None)
        if swap is not None and MODE == "hero":
            tr = [(t, [round(v, 2) for v in s["bars"]]) for t, s in tl[:swap] if len(s["bars"]) > 2]
            if tr: print("NOTE transitional frames (3 bars, old label/fill) before the reset:", tr)
        check("plain slides (2 bars) shown before the data", nbars and nbars[0] == 2, nbars[:3])
        check("real slides arrived (>2 bars)", swap is not None, max(nbars) if nbars else None)
        if swap is not None:
            ts, s = tl[swap]; before = next(x for _, x in reversed(tl[:swap]) if len(x["bars"]) == 2)
            print("swap at", ts, "before:", before["lab"], [round(x, 2) for x in before["bars"]], "after:", s["lab"], [round(x, 2) for x in s["bars"]])
            if MODE == "hero":
                check("before swap: still on the plain hero (no tap)", before["lab"] == "JEE PYQs: JEE PYQs", before["lab"])
                check("after swap: on bar 0 (real hero, not a spotlight)", s["bars"][0] < 0.25 and all(x == 0 for x in s["bars"][1:]), [round(x, 2) for x in s["bars"]])
                # How long the real hero stays: until bar 0 is full / the label changes
                hl = s["lab"]; end = next((t for t, x in tl[swap:] if x["lab"] != hl), None)
                dur = (end - ts) if end else None
                check("real hero gets a fresh ~5 s bar (4.3-5.8 s)", dur is not None and 4.3 <= dur <= 5.8, f"dur={dur}")
                mid = next((x for t, x in tl[swap:] if t >= ts + 2.4), None)
                check("real hero bar about half at +2.5 s", mid and 0.3 <= mid["bars"][0] <= 0.7, mid and [round(v, 2) for v in mid["bars"]])
            else:
                check("before swap: on the plain Rank slide (gem)", before["gem"] == 1 and before["bars"][0] == 1, before)
                last = len(s["bars"]) - 1
                check("after swap: still the Rank slide = last bar, gem shown", s["gem"] == 1 and all(x == 1 for x in s["bars"][:last]), s)
                later = [x for t, x in tl[swap:] if t < ts + 2]
                check("no jump back to a spotlight in the 2 s after the swap", all(x["gem"] == 1 for x in later if x["slide"]), [x["lab"] for x in later][:6])
        check("no page errors", not errs, errs[:3]); check("no non-GET /api/jl", not blocked, blocked[:4])
        print(f"RESULT {MODE} {W} delay={DELAY}: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
