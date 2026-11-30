# Iteration 181: Score 200 v2 UI (phases, Create card, stats, toast, unknown track, real state) + Home / BITSAT / attempt smoke.
# READ-ONLY: every non-GET under /api/jl outside /auth is stopped (418) and listed; /api/rf/dream writes are faked.
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
from shine_helpers import sign_in

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OK, BAD = [], []
def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))

blocked, s200_reqs, faked, mytests = [], [], [], []

async def guard(page):
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url:
            blocked.append(f"{r.method} {r.url}")
            await route.fulfill(status=418, body="{}")
        else:
            await route.continue_()
    async def dream(route):
        if route.request.method != "GET":
            faked.append(f"{route.request.method} {route.request.url}")
            await route.fulfill(status=200, content_type="application/json", body="{}")
        else:
            await route.continue_()
    await page.route("**/api/jl/**", jl)
    await page.route("**/api/rf/dream**", dream)
    page.on("request", lambda r: s200_reqs.append(f"{r.method} {r.url}") if "/api/score200" in r.url else None)
    async def on_resp(r):
        if "/my/tests" in r.url and r.request.method == "GET":
            try: mytests.append((r.url, await r.json()))
            except Exception: pass
    page.on("response", on_resp)

async def txt(page, tid):
    return (await page.locator(f'[data-testid="{tid}"]').first.inner_text()).strip()

async def sample_track(page, tid, name, target):
    s200_reqs.clear()
    await page.goto(f"{BASE}/score200/{tid}?look=sample")
    await page.wait_for_selector(f'[data-testid="s200-track-{tid}"]', timeout=30000)
    await page.wait_for_selector('[data-testid="s200-mocks"]', timeout=15000)
    names = ["ACCURACY BASELINE", "FLUENCY", "ROUTE RECOGNITION", "TIMED SELECTION", "MIXED TRANSFER", "READINESS CHECK"]
    for p in range(1, 7):
        ph = page.locator(f'[data-testid="s200-mocks"] [data-testid="s200-phase-{p}"]')
        t = await ph.inner_text()
        rng = f"{(p-1)*4+1:02d}–{p*4:02d}"
        check(f"{tid} phase {p} header", f"PHASE {p} · {names[p-1]}" in t and rng in t, t.split("\n")[:2])
        rows = await ph.locator('[data-testid^="s200-mock-"]').evaluate_all("els => els.map(e => e.dataset.testid).filter(x => /^s200-mock-\\d+$/.test(x))")
        check(f"{tid} phase {p} rows", rows == [f"s200-mock-{n}" for n in range((p-1)*4+1, p*4+1)], rows)
    meta = await txt(page, "s200-mock-12")
    check(f"{tid} row meta", "75 Qs · 3 hrs" in meta, meta.replace("\n", " | "))
    # stats
    st = page.locator('[data-testid="s200-stat-target"]')
    check(f"{tid} target value", (await st.inner_text()).strip() == f"{target}+", await st.inner_text())
    box = await page.locator('[data-testid="s200-stats"] > div').nth(2).locator("div[dir], div").last.bounding_box()
    label_txt = await page.locator('[data-testid="s200-stats"] > div').nth(2).inner_text()
    check(f"{tid} TARGET label", "TARGET" in label_txt, label_txt.replace("\n", "|"))
    lab = page.locator('[data-testid="s200-stats"] > div').nth(2).get_by_text("TARGET", exact=True)
    lb = await lab.bounding_box()
    check(f"{tid} TARGET label one line", lb and lb["height"] < 20, lb)
    # fresh card
    fc = f"s200-fresh-{tid}"
    check(f"{tid} fresh title", await txt(page, f"{fc}-title") == f"Create {name} mock", await txt(page, f"{fc}-title"))
    chips = await page.locator(f'[data-testid^="{fc}-ref-"]').count()
    check(f"{tid} 24 chips", chips == 24, chips)
    sel = await page.locator(f'[data-testid="{fc}-ref-3"]').get_attribute("aria-selected")
    check(f"{tid} default chip 3 selected", sel == "true", sel)
    check(f"{tid} make text default", await txt(page, f"{fc}-make") == "Create my mock · Mock 03 recipe", await txt(page, f"{fc}-make"))
    c24 = await page.locator(f'[data-testid="{fc}-ref-24"]').bounding_box()
    check(f"{tid} chips scroll horizontally (24 off-screen)", c24 and c24["x"] > 390, c24 and c24["x"])
    await page.click(f'[data-testid="{fc}-ref-7"]')
    await page.wait_for_timeout(300)
    check(f"{tid} make text after chip 7", await txt(page, f"{fc}-make") == "Create my mock · Mock 07 recipe", await txt(page, f"{fc}-make"))
    check(f"{tid} chip 7 selected / 3 not", await page.locator(f'[data-testid="{fc}-ref-7"]').get_attribute("aria-selected") == "true"
          and await page.locator(f'[data-testid="{fc}-ref-3"]').get_attribute("aria-selected") != "true")
    await page.locator(f'[data-testid="{fc}-ref-24"]').scroll_into_view_if_needed()
    await page.click(f'[data-testid="{fc}-ref-24"]')
    await page.wait_for_timeout(300)
    check(f"{tid} make text after chip 24", await txt(page, f"{fc}-make") == "Create my mock · Mock 24 recipe", await txt(page, f"{fc}-make"))
    mb = await page.locator(f'[data-testid="{fc}-make"]').bounding_box()
    check(f"{tid} make button >=44 tall", mb and mb["height"] >= 44, mb and mb["height"])
    n_before = len(s200_reqs) + len(blocked)
    await page.click(f'[data-testid="{fc}-make"]')
    await page.wait_for_timeout(800)
    err = await page.locator(f'[data-testid="{fc}-error"]').count()
    check(f"{tid} sample make error", err and await txt(page, f"{fc}-error") == "Preview: the website makes the real paper.")
    check(f"{tid} sample make no network", len(s200_reqs) + len(blocked) == n_before and not s200_reqs, s200_reqs)
    await page.screenshot(path=f"/tmp/s200_{tid}_fresh.jpg", quality=40, full_page=False)
    # toast
    await page.locator('[data-testid="s200-mock-1"]').scroll_into_view_if_needed()
    await page.click('[data-testid="s200-mock-1"]')
    await page.wait_for_selector('[data-testid="s200-track-note"]', timeout=5000)
    nb = await page.locator('[data-testid="s200-track-note"]').bounding_box()
    check(f"{tid} toast at bottom", nb and nb["y"] + nb["height"] > 700, nb)
    await page.screenshot(path=f"/tmp/s200_{tid}_toast.jpg", quality=40, full_page=False)
    await page.click('[data-testid="s200-track-note"]')
    await page.wait_for_timeout(400)
    check(f"{tid} toast dismissed", await page.locator('[data-testid="s200-track-note"]').count() == 0)
    check(f"{tid} url unchanged after sample row tap", "/score200/" + tid in page.url, page.url)
    check(f"{tid} sample: no /api/score200 request", not s200_reqs, s200_reqs)
    await page.evaluate("window.scrollTo(0,0)")
    await page.screenshot(path=f"/tmp/s200_{tid}_top.jpg", quality=40, full_page=False)

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await guard(page)
        await page.goto(BASE + "/entry")
        await sign_in(page)
        check("signed in, Home", True)
        await page.wait_for_selector('[data-testid="home-tile-score200"]', timeout=20000)
        check("home-tile-score200 visible", await page.locator('[data-testid="home-tile-score200"]').is_visible())
        await page.screenshot(path="/tmp/s200_home.jpg", quality=40, full_page=False)
        for tid, name, target in (("wingfire", "WingFire", 200), ("bloodline", "Bloodline", 160)):
            try: await sample_track(page, tid, name, target)
            except Exception as e: check(f"{tid} sample flow exception", False, str(e)[:300])
        # unknown track
        try:
            s200_reqs.clear()
            await page.goto(BASE + "/score200/xyz")
            await page.wait_for_selector('[data-testid="s200-track-missing"]', timeout=20000)
            await page.wait_for_timeout(2500)
            check("xyz missing shown", True)
            check("xyz no /api/score200 request", not s200_reqs, s200_reqs)
        except Exception as e: check("xyz flow", False, str(e)[:200])
        # real state
        for tid in ("wingfire", "bloodline"):
            try:
                s200_reqs.clear()
                await page.goto(f"{BASE}/score200/{tid}")
                await page.wait_for_selector('[data-testid="s200-track-soon"]', timeout=30000)
                check(f"real {tid} soon", True)
                body = await page.locator('[data-testid="s200-mocks"]').inner_text()
                check(f"real {tid} 24 Coming soon", body.count("Coming soon") == 24, body.count("Coming soon"))
                check(f"real {tid} 6 phases", all([await page.locator(f'[data-testid="s200-phase-{p}"]').count() == 1 for p in range(1, 7)]))
                check(f"real {tid} no fresh card", await page.locator(f'[data-testid="s200-fresh-{tid}"]').count() == 0)
                check(f"real {tid} asked /api/score200/{tid}", any(f"/api/score200/{tid}" in r for r in s200_reqs), s200_reqs)
            except Exception as e: check(f"real {tid}", False, str(e)[:200])
        await page.screenshot(path="/tmp/s200_real.jpg", quality=40, full_page=False)
        # BITSAT
        try:
            await page.goto(BASE + "/exam/bitsat")
            await page.wait_for_timeout(5000)
            t = await page.locator("body").inner_text()
            check("/exam/bitsat renders", "BITSAT" in t.upper() and "Unmatched" not in t, t[:120].replace("\n", " | "))
            await page.screenshot(path="/tmp/s200_bitsat.jpg", quality=40, full_page=False)
        except Exception as e: check("bitsat", False, str(e)[:200])
        # My Tests: any in-progress attempt?
        try:
            await page.goto(BASE + "/tests")
            await page.wait_for_selector('[data-testid="my-tests-screen"]', timeout=20000)
            await page.wait_for_timeout(5000)
            prog = []
            for url, d in mytests:
                items = ((d or {}).get("data") or {}).get("items") or (d or {}).get("items") or []
                prog += [i for i in items if isinstance(i, dict) and str(i.get("status", "")).lower() in ("in_progress", "active")]
            print("my/tests urls:", [u for u, _ in mytests][:5], "in_progress:", len(prog))
            check("My Tests renders", True)
            if prog:
                aid = prog[0].get("attempt_id") or prog[0].get("id")
                print("IN PROGRESS attempt (owner's):", aid)
        except Exception as e: check("my tests", False, str(e)[:200])
        check("no page errors", not errs, errs[:3])
        print("BLOCKED writes:", blocked)
        print("FAKED dream writes:", faked)
        print(f"\nRESULT {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()

if __name__ == "__main__":
    asyncio.run(main())
