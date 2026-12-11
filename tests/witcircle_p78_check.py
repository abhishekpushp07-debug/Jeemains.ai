"""Witcircle parts 7 and 8 in the app (web preview) at 390 x 844 and 340 x 720.

    python3 tests/witcircle_p78_check.py

The owner's "brand" switch is given to this browser only (/api/app/switches changed on the way; the preview's own stays
off). Nothing is written anywhere: no one signs in except on the sign-in screen's own picture.

7. "brand" off: JEELIVE's logo, as today. "brand" on: the owner's Witcircle logo (brand-mark-witcircle) in its place,
   whole and inside the screen, on the sign-in screen, in JEE's crimson and in NEET Blue alike (the logo is neither's).
8. The control room (/api/owner/witcircle) without the owner's sign-in: only "Sign in first", no switch shown."""
import sys
import time
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
SHOTS = Path("/app/plan/witcircle/part7")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def context(browser, w, h, flags, neet=False):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    ctx.route("**/api/**", lambda route: route.continue_() if route.request.method in ("GET", "HEAD", "OPTIONS") else route.fulfill(status=200, json={}))

    def switches(route):
        resp = route.fetch()
        data = resp.json()
        data["witcircle"] = {"safe": False, "neet": False, "choose": False, "confirm": False, "brand": False, **flags}  # exactly the switches this check asks for
        route.fulfill(response=resp, json=data)
    ctx.route("**/api/app/switches*", switches)
    if neet:
        kept = json.dumps(json.dumps(json.dumps({"exam": "NEET", "cls": "12", "at": int(time.time() * 1000)})))
        ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { localStorage.setItem('wc.paint.v1', 'NEET'); "
                            f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('wc_seeded', '1'); }}")
    return ctx


def brand(page, w):
    page.goto(URL + "/entry")
    page.locator('[data-testid="entry-screen"]:visible').first.wait_for(timeout=90000)
    page.wait_for_timeout(3000)
    mark = page.locator('[data-testid="entry-brand"]:visible').first
    box = mark.bounding_box() if mark.count() else None
    logo = page.locator('[data-testid="entry-brand-witcircle"]:visible')
    img = page.evaluate("""() => { const e = document.querySelector('[data-testid$="-witcircle"]'); if (!e) return null;
        const i = e.tagName === 'IMG' ? e : e.querySelector('img'); const bg = getComputedStyle(e).backgroundImage;
        return { src: i ? i.currentSrc || i.src : bg, complete: i ? i.complete && i.naturalWidth > 0 : bg !== 'none' }; }""")
    return box, logo.count(), img


def run(browser, w, h):
    shot = lambda page, name: page.screenshot(path=str(SHOTS / f"{name}_{w}.jpg"), type="jpeg", quality=60)  # noqa: E731
    ctx = context(browser, w, h, {})
    page = ctx.new_page()
    box, n, _ = brand(page, w)
    check(f"{w} 7: brand off: JEELIVE's logo as today", box is not None and n == 0, (box, n))
    ctx.close()
    for neet in (False, True):
        ctx = context(browser, w, h, {"brand": True, **({"neet": True} if neet else {})}, neet=neet)
        page = ctx.new_page()
        box, n, img = brand(page, w)
        look = "NEET" if neet else "JEE"
        check(f"{w} 7: brand on ({look}): the Witcircle logo in its place", n == 1 and img and "witcircle-logo" in (img.get("src") or ""), img)
        check(f"{w} 7: brand on ({look}): the logo loaded, whole and inside the screen",
              img and img.get("complete") and box and box["x"] >= 0 and box["x"] + box["width"] <= w and box["height"] >= 40, (img, box))
        shot(page, f"entry_brand_{look.lower()}")
        ctx.close()
    ctx = browser.new_context(viewport={"width": w, "height": h})
    page = ctx.new_page()
    page.goto(URL + "/api/owner/witcircle")
    page.locator('[data-testid="wc-control-signin"]').wait_for(state="visible", timeout=30000)
    check(f"{w} 8: control room without sign-in: only 'Sign in first'",
          page.locator('[data-testid="wc-control-signin"]').is_visible() and not page.locator('[data-testid="wc-control-switches"]').is_visible()
          and page.locator('[data-testid^="wc-switch-"]').count() == 0)
    shot(page, "control_signin")
    ctx.close()


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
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
