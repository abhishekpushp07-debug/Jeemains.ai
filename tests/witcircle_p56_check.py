"""Witcircle parts 5 and 6, NEET's Rank, Home, My Tests and Stories, in the app (web preview) at 390 x 844 and 340 x 720.

    python3 tests/witcircle_p56_check.py

The preview's own server (never production) has NEET on for this run only (wc_switch_log: "by: qa-preview
witcircle_p56_check"), set back as it was at the end (set, never deleted). The TEST account signs in; everything else it
would write is answered inside the browser, and its type is answered there too (nothing about the account changes).

N. Painted NEET: Home is NEET's (Quiz, Rank, the honest tests card; no JEE PYQs, BITSAT or All India Series), Stories
   show only Friends, Rank says its official numbers are coming (no JoSAA), My Tests says NEET's tests are coming, the
   Quiz tile opens the Quiz.
J. JEE as always: JEE's Home with its stories, Rank's JoSAA tools, My Tests' own screen."""
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import dotenv_values
from playwright.sync_api import sync_playwright
from pymongo import MongoClient

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
BENV = dotenv_values("/app/backend/.env")
DB = MongoClient(BENV["MONGO_URL"])[BENV["DB_NAME"]]
BY = "qa-preview witcircle_p56_check"
CREDS = Path("/app/memory/test_credentials.md").read_text()
PHONE, PIN = next((p, n) for p, n in re.findall(r"phone `?(90000042\d\d)`?[^\n]*?PIN `?(\d{4})`?", CREDS)
                  if "review" not in re.findall(r"^## (.+)$", CREDS[: CREDS.index(p)], re.M)[-1].lower())
PASS = ("/api/jl/auth/", "/api/rf/access")
SHOTS = Path("/app/plan/witcircle/part6")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def switch_neet(on):
    DB.wc_settings.update_one({"_id": "switches"}, {"$set": {"neet": on}}, upsert=True)
    DB.wc_switch_log.insert_one({"changes": {"neet": on}, "at": datetime.now(timezone.utc), "by": BY})


def context(browser, w, h, neet):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")

    def wc_switches(route):  # exactly the switches this check asks for: NEET (the server's NEET is on for the run), nothing else
        resp = route.fetch()
        data = resp.json()
        data["witcircle"] = {"safe": False, "neet": bool(neet), "choose": False, "confirm": False, "brand": False}
        route.fulfill(response=resp, json=data)

    def guard(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS") or any(p in req.url for p in PASS):
            return route.continue_()
        route.fulfill(status=200, content_type="application/json",
                      body='{"data": {}, "error": null, "meta": {"api_version": "1"}}' if "/api/jl/" in req.url else "{}")
    ctx.route("**/api/**", guard)
    ctx.route("**/api/app/switches*", wc_switches)  # after the guard: the last route added answers first
    ctx.route("**/api/rf/wc/type*", lambda route: route.fulfill(status=200, json={"type": json.loads(route.request.post_data) if route.request.method == "PUT" else None}))
    if neet:
        kept = json.dumps(json.dumps(json.dumps({"exam": "NEET", "cls": "12", "at": int(time.time() * 1000)})))
        ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { localStorage.setItem('wc.paint.v1', 'NEET'); "
                            f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('wc_seeded', '1'); }}")
    return ctx


def sign_in(page):
    page.goto(URL + "/entry")
    tid(page, "entry-screen").wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    tid(page, "home-screen").wait_for(timeout=90000)
    page.wait_for_timeout(3000)


def open_tab(page, name, path):
    tab = page.locator(f'[data-testid="tab-{name}"]')
    if tab.count():
        tab.first.click()
    else:
        page.goto(URL + path)
    page.wait_for_timeout(3500)


def rings(page):
    return page.locator('[data-testid^="story-ring-"]').evaluate_all(
        "els => [...new Set(els.map(e => e.dataset.testid).filter(t => !t.endsWith('-new')))]")


def run(browser, w, h):
    shot = lambda page, name: page.screenshot(path=str(SHOTS / f"{name}_{w}.jpg"), type="jpeg", quality=55)  # noqa: E731
    # N
    ctx = context(browser, w, h, neet=True)
    page = ctx.new_page()
    sign_in(page)
    text = tid(page, "home-screen").inner_text()
    check(f"{w} N: NEET's Home (Quiz, Rank, the tests card)", all(tid(page, t).count() for t in ("home-neet-quiz", "home-neet-rank", "home-neet-tests-soon")), text[:200])
    check(f"{w} N: nothing JEE on Home", not re.search(r"JEE PYQs|BITSAT|ALL INDIA SERIES|JoSAA", text, re.I), text[:300])
    got = rings(page)
    check(f"{w} N: Stories: only Friends", got == ["story-ring-friends"], got)
    shot(page, "home_neet")
    tid(page, "home-neet-rank").click()
    tid(page, "neet-rank-nta_result_2026").wait_for(timeout=30000)  # the tables arrive just after the screen
    tables = [tid(page, f"neet-rank-{t}") for t in ("nta_result_2026", "nta_qualified_by_category_2026")]
    check(f"{w} N: Rank shows NTA's two official tables, matched with their source", all(t.count() == 1 for t in tables)
          and page.get_by_text("JoSAA").count() == 0 and page.locator('[data-testid="neet-rank-soon"]').count() == 0)
    check(f"{w} N: every number shows its page in the source", page.locator('[data-testid^="neet-rank-nta_"][data-testid*="-page-"]').count() == 13
          and tid(page, "neet-rank-nta_qualified_by_category_2026-page-6").inner_text() == "p. 3")
    src = tid(page, "neet-rank-nta_result_2026-source")
    check(f"{w} N: the source line names the NTA press note and fits", "NTA press note" in src.inner_text() and (src.bounding_box() or {}).get("width", 9e9) <= w)
    shot(page, "rank_neet")
    open_tab(page, "tests", "/tests")
    check(f"{w} N: My Tests says NEET's tests are coming", tid(page, "neet-tests-soon").count() == 1)
    shot(page, "tests_neet")
    open_tab(page, "index", "/")
    tid(page, "home-neet-quiz").click()
    try:
        page.locator('[data-testid="arena-tab-home"], [data-testid="rapid-fire-home"]').first.wait_for(timeout=45000)
        check(f"{w} N: the Quiz tile opens the Quiz", True)
    except Exception as e:  # noqa: BLE001
        check(f"{w} N: the Quiz tile opens the Quiz", False, str(e).splitlines()[0][:120])
    ctx.close()
    # J
    ctx = context(browser, w, h, neet=False)
    page = ctx.new_page()
    sign_in(page)
    check(f"{w} J: JEE's Home (no NEET tiles)", tid(page, "home-neet-quiz").count() == 0 and page.get_by_text("ALL INDIA SERIES", exact=False).count() > 0)
    got = rings(page)
    check(f"{w} J: JEE's stories as always", "story-ring-friends" in got and len(got) > 1, got)
    open_tab(page, "rank", "/rank")
    check(f"{w} J: Rank's JoSAA tools", page.get_by_text("JoSAA", exact=False).count() > 0 and page.locator('[data-testid="neet-rank-soon"]').count() == 0)
    open_tab(page, "tests", "/tests")
    check(f"{w} J: My Tests' own screen", page.locator('[data-testid="neet-tests-soon"]').count() == 0)
    ctx.close()


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    assert PHONE.startswith("90000042")
    before = (DB.wc_settings.find_one({"_id": "switches"}) or {}).get("neet", False)
    switch_neet(True)
    time.sleep(32)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for w, h in ((390, 844), (340, 720)):
                try:
                    run(browser, w, h)
                except Exception as e:  # noqa: BLE001
                    check(f"{w}: ran without exception", False, f"{type(e).__name__}: {str(e).splitlines()[0][:160]}")
            browser.close()
    finally:
        switch_neet(before)
    bad = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(bad)}/{len(results)} passed; failed: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
