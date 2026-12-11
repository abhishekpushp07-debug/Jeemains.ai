"""Witcircle part 1, the safe base, in the app (web preview) at 390 x 844 and 340 x 720.

    python3 tests/witcircle_p1_check.py            (TEST account from memory/test_credentials.md; never the QA learner)

1. Signed out, no type chosen: every call to our server carries Witcircle's build mark (X-WC-Build) and no type.
2. The TEST student with NEET · Class 11 kept on the phone: after sign-in every call carries X-WC-Type neet.11, and the
   type reaches the account (PUT /api/rf/wc/type). Home stays today's JEE Home: NEET is off (the default).
3. The TEST account is given back JEE · Class 12 as a newer choice (a new change in its history: nothing is deleted).
Writes other than signing in, the Rapid Fire pass and the type are answered in the browser and never sent."""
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
PASS = ("/api/jl/auth/", "/api/rf/access", "/api/rf/wc/type")
OURS = ("/api/app/", "/api/rf/", "/api/jl/", "/api/rank/")
SHOTS = Path("/app/plan/witcircle/part1")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def kept(exam, cls, at):
    # As the app writes it: src/witcircle/type.ts keeps the type's JSON text, src/utils/storage JSON-encodes that text, and
    # this goes into a JS string literal (a third encoding, undone by the browser when it reads the literal).
    return json.dumps(json.dumps(json.dumps({"exam": exam, "cls": cls, "at": at})))


def context(browser, w, h, sent, puts):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")

    def guard(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS") or any(p in req.url for p in PASS):
            return route.continue_()
        route.fulfill(status=200, content_type="application/json",
                      body='{"data": {}, "error": null, "meta": {"api_version": "1"}}' if "/api/jl/" in req.url else "{}")
    ctx.route("**/api/**", guard)

    def seen(req):
        path = req.url.split(URL, 1)[-1].split("?")[0]
        if path.startswith(OURS):
            sent.append((path, req.method, req.headers.get("x-wc-build"), req.headers.get("x-wc-type")))

    def answered(resp):
        if "/api/rf/wc/type" in resp.url and resp.request.method == "PUT":
            try:
                puts.append((resp.status, resp.json()))
            except Exception:  # noqa: BLE001
                puts.append((resp.status, None))
    ctx.on("request", seen)
    ctx.on("response", answered)
    return ctx


def run(browser, w, h):
    # 1. signed out, no type
    sent, puts = [], []
    ctx = context(browser, w, h, sent, puts)
    page = ctx.new_page()
    page.goto(URL + "/entry")
    page.locator('[data-testid="entry-screen"]').wait_for(timeout=90000)
    page.wait_for_timeout(4000)
    ours = [s for s in sent if s[0].startswith(("/api/app/", "/api/rf/"))]
    check(f"{w}: signed out, calls to our server seen", len(ours) >= 1, str(ours[:4]))
    check(f"{w}: every one carries the build mark", all(b == "1" for _, _, b, _ in ours), str([s for s in ours if s[2] != "1"][:3]))
    check(f"{w}: no type before one is chosen", all(t is None for *_, t in ours), str([s for s in ours if s[3]][:3]))
    ctx.close()

    # 2. the TEST student, NEET · Class 11 kept on the phone
    sent, puts = [], []
    ctx = context(browser, w, h, sent, puts)
    at = int(time.time() * 1000)
    ctx.add_init_script(f"if (!sessionStorage.getItem('wc_seeded')) {{ localStorage.setItem('wc.type.v1', {kept('NEET', '11', at)}); sessionStorage.setItem('wc_seeded', '1'); }}")
    page = ctx.new_page()
    page.goto(URL + "/entry")
    page.locator('[data-testid="entry-phone-input"]').wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    mark = len(sent)
    page.click('[data-testid="entry-continue-button"]')
    page.locator('[data-testid="home-screen"]:visible').first.wait_for(timeout=90000)
    for _ in range(30):
        if puts:
            break
        page.wait_for_timeout(500)
    page.wait_for_timeout(2500)
    after = [s for s in sent[mark:] if s[0].startswith(OURS)]
    check(f"{w}: the type reaches the account", puts and puts[0][0] == 200 and (puts[0][1] or {}).get("type", {}).get("exam") == "NEET"
          and puts[0][1]["type"]["cls"] == "11", str(puts[:1]))
    check(f"{w}: calls after sign-in carry neet.11 and the mark", after and all(b == "1" and t == "neet.11" for _, _, b, t in after),
          str([s for s in after if s[3] != "neet.11"][:3]))
    check(f"{w}: the website relay is asked with the mark too (dropped before jeelive.ai)", any(s[0].startswith("/api/jl/") for s in after))
    SHOTS.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SHOTS / f"home_neet_kept_neet_off_{w}.jpg"), type="jpeg", quality=55)
    check(f"{w}: Home is today's JEE Home while NEET is off", page.locator('[data-testid="home-screen"]:visible').count() == 1)

    # 3. back to JEE · Class 12, a newer choice (a new change, nothing deleted)
    puts.clear()
    page.evaluate(f"localStorage.setItem('wc.type.v1', {kept('JEE', '12', int(time.time() * 1000) + 1000)})")
    page.reload()
    page.locator('[data-testid="home-screen"]:visible').first.wait_for(timeout=90000)
    for _ in range(30):
        if puts:
            break
        page.wait_for_timeout(500)
    check(f"{w}: the TEST account is JEE · 12 again", puts and puts[0][0] == 200 and (puts[0][1] or {}).get("type", {}).get("exam") == "JEE"
          and puts[0][1]["type"]["cls"] == "12", str(puts[:1]))
    ctx.close()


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
