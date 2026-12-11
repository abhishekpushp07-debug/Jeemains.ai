"""Witcircle part 3, NEET Blue, in the app (web preview) at 390 x 844 and 340 x 720.

    python3 tests/witcircle_p3_check.py

The owner's switches are given to this browser only (/api/app/switches is changed on the way; the preview's own stay
off), the account's type is answered in the browser (nothing about the TEST account changes), and writes other than
signing in and the Rapid Fire pass never leave the browser. A screen's colours are read from every element: JEE's brand
crimson (#D91222, #C1121F) or NEET's sapphire (#124ED9, #1246C1).

A. Nothing kept, switches as the server has them: today's crimson, no restart.
B. Painted NEET, NEET chosen and on: NEET Blue from the first frame, no crimson brand colour left, no restart; Home,
   Rank and Quiz drawn blue (TEST account).
C. Painted NEET but NEET off: the app washes and restarts in JEE's crimson (the paint kept is JEE again).
D. Painted JEE, NEET chosen and NEET on: the app washes and restarts in NEET Blue.
E. Safe mode (with NEET on): back to JEE's crimson."""
import json
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
CREDS = Path("/app/memory/test_credentials.md").read_text()
PHONE, PIN = next((p, n) for p, n in re.findall(r"phone `?(90000042\d\d)`?[^\n]*?PIN `?(\d{4})`?", CREDS)
                  if "review" not in re.findall(r"^## (.+)$", CREDS[: CREDS.index(p)], re.M)[-1].lower())
PASS = ("/api/jl/auth/", "/api/rf/access")
SHOTS = Path("/app/plan/witcircle/part3")
results = []
COUNT = """() => { const fam = {jee: ["rgb(217, 18, 34)", "rgb(193, 18, 31)", "#D91222", "#C1121F"], neet: ["rgb(18, 78, 217)", "rgb(18, 70, 193)", "#124ED9", "#1246C1"], shield: ["#EF3445", "#E11C35", "#B81226"]};
  const n = {jee: 0, neet: 0, shield: 0};
  for (const e of document.querySelectorAll("#root *")) { const s = getComputedStyle(e);
    const vals = [s.color, s.backgroundColor, s.borderTopColor, (e.getAttribute("fill") || "").toUpperCase(), (e.getAttribute("stroke") || "").toUpperCase()];
    for (const k of ["jee", "neet", "shield"]) if (vals.some(v => fam[k].includes(v))) n[k]++; }
  return n; }"""


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def kept_type(exam, cls):
    return json.dumps(json.dumps(json.dumps({"exam": exam, "cls": cls, "at": int(time.time() * 1000)})))



def shut(ctx):
    """Close a context whose routes may still be fetching (Playwright: "Route.fetch: Request context disposed")."""
    ctx.unroute_all(behavior="ignoreErrors")
    ctx.close()

def context(browser, w, h, flags, paint=None, exam=None):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")

    def guard(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS") or any(p in req.url for p in PASS):
            return route.continue_()
        route.fulfill(status=200, content_type="application/json",
                      body='{"data": {}, "error": null, "meta": {"api_version": "1"}}' if "/api/jl/" in req.url else "{}")
    ctx.route("**/api/**", guard)

    def switches(route):
        resp = route.fetch()
        data = resp.json()
        data["witcircle"] = {"safe": False, "neet": False, "choose": False, "confirm": False, "brand": False, **flags}  # exactly the switches this check asks for
        route.fulfill(response=resp, json=data)
    ctx.route("**/api/app/switches*", switches)
    ctx.route("**/api/rf/wc/type*", lambda route: route.fulfill(status=200, json={"type": json.loads(route.request.post_data) if route.request.method == "PUT" else None}))
    seed = []
    if paint:
        seed.append(f"localStorage.setItem('wc.paint.v1', '{paint}');")
    if exam:
        seed.append(f"localStorage.setItem('wc.type.v1', {kept_type(exam, '11')});")
    if seed:  # once per tab: a restart (page reload) keeps what the app wrote since
        ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { " + " ".join(seed) + " sessionStorage.setItem('wc_seeded', '1'); }")
    return ctx


def colours(page):
    page.wait_for_timeout(1500)
    return page.evaluate(COUNT)


def restarted_to(page, want, timeout=45000):
    page.wait_for_function(f"localStorage.getItem('wc.paint.v1') === '{want}'", timeout=timeout)
    page.wait_for_timeout(1500)
    page.locator('[data-testid="entry-screen"]:visible, [data-testid="home-screen"]:visible').first.wait_for(timeout=90000)


def run(browser, w, h):
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = lambda page, name: page.screenshot(path=str(SHOTS / f"{name}_{w}.jpg"), type="jpeg", quality=55)  # noqa: E731

    # A
    ctx = context(browser, w, h, {})
    page = ctx.new_page()
    page.goto(URL + "/entry")
    tid(page, "entry-screen").wait_for(timeout=90000)
    n = colours(page)
    check(f"{w} A: today's crimson, nothing blue", n["jee"] > 0 and n["neet"] == 0, n)
    check(f"{w} A: the website's red shield kept", n["shield"] > 0, n)
    page.wait_for_timeout(3000)
    check(f"{w} A: no restart, nothing kept", page.evaluate("localStorage.getItem('wc.paint.v1')") is None)
    shut(ctx)

    # B
    ctx = context(browser, w, h, {"neet": True}, paint="NEET", exam="NEET")
    page = ctx.new_page()
    page.goto(URL + "/entry")
    tid(page, "entry-screen").wait_for(timeout=90000)
    n = colours(page)
    check(f"{w} B: NEET Blue from the first frame, no crimson brand left", n["neet"] > 0 and n["jee"] == 0, n)
    check(f"{w} B: the shield inked sapphire, no red left in it", n["shield"] == 0, n)
    shot(page, "entry_neet")
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    tid(page, "home-screen").wait_for(timeout=90000)
    n = colours(page)
    check(f"{w} B: Home blue", n["neet"] > 0 and n["jee"] == 0, n)
    shot(page, "home_neet")
    check(f"{w} B: no restart (the paint stays NEET)", page.evaluate("localStorage.getItem('wc.paint.v1')") == "NEET"
          and page.locator('[data-testid="wc-paint-wash"]').count() == 0)
    for tab, name in (("tab-rank", "rank"), ("tab-rapid", "quiz")):
        if page.locator(f'[data-testid="{tab}"]').count():
            page.locator(f'[data-testid="{tab}"]').first.click()
            page.wait_for_timeout(3500)
            n = colours(page)
            check(f"{w} B: {name} blue", n["jee"] == 0, n)
            shot(page, f"{name}_neet")
    shut(ctx)

    # C
    ctx = context(browser, w, h, {}, paint="NEET", exam="NEET")
    page = ctx.new_page()
    page.goto(URL + "/entry")
    try:
        restarted_to(page, "JEE")
        n = colours(page)
        check(f"{w} C: NEET off: restarted in JEE's crimson", n["jee"] > 0 and n["neet"] == 0, n)
    except Exception as e:  # noqa: BLE001
        check(f"{w} C: NEET off: restarted in JEE's crimson", False, str(e).splitlines()[0][:150])
    shut(ctx)

    # D
    ctx = context(browser, w, h, {"neet": True}, exam="NEET")
    page = ctx.new_page()
    page.goto(URL + "/entry")
    try:
        restarted_to(page, "NEET")
        n = colours(page)
        check(f"{w} D: NEET chosen and on: restarted in NEET Blue", n["neet"] > 0 and n["jee"] == 0, n)
    except Exception as e:  # noqa: BLE001
        check(f"{w} D: NEET chosen and on: restarted in NEET Blue", False, str(e).splitlines()[0][:150])
    shut(ctx)

    # E
    ctx = context(browser, w, h, {"neet": True, "safe": True}, paint="NEET", exam="NEET")
    page = ctx.new_page()
    page.goto(URL + "/entry")
    try:
        restarted_to(page, "JEE")
        n = colours(page)
        check(f"{w} E: safe mode: back to JEE's crimson", n["jee"] > 0 and n["neet"] == 0, n)
    except Exception as e:  # noqa: BLE001
        check(f"{w} E: safe mode: back to JEE's crimson", False, str(e).splitlines()[0][:150])
    shut(ctx)


def main():
    assert PHONE.startswith("90000042")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in ((390, 844), (340, 720)):
            try:
                run(browser, w, h)
            except Exception as e:  # noqa: BLE001
                check(f"{w}: ran without exception", False, f"{type(e).__name__}: {str(e).splitlines()[0][:160]}")
        browser.close()
    bad = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(bad)}/{len(results)} passed; failed: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
