#!/usr/bin/env python3
"""Takes the pictures for the partner book (Rank and Rapid Fire) from JEELIVE's WEB PREVIEW.

    cd /app/handoff/partner_book && TEST_PHONE=... TEST_PIN=... python3 take_shots.py [g] [t] [s]

  g  a GUEST at 390 x 844: the way in, the lobby, Solo Sprint to its result, a Practice Rival match to its result, the
     All India pop-up (never played: it would put a guest on the real board), Trophy, Store, Gang, Vault, cups, squads
  t  the TEST account (memory/test_credentials.md, TEST account A) at 390 x 844: Home's Stories, every Rank tool, and the Gang tab signed in
  s  the small phone, 340 x 720: the same main screens, guest and TEST account
  k  only the Rank pictures again (with ONLY_RANK=1), or only the Stories pictures (with ONLY_STORIES=1), at 390 and 340

Only TEST and guest accounts: the owner's QA learner is never used. Every request to the jeelive.ai website that is not a
read is answered in the browser and never sent, except signing in. Rapid Fire games are played only by the guest."""
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent / "shots"
ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
PHONE, PIN = os.environ["TEST_PHONE"], os.environ["TEST_PIN"]
assert PHONE.startswith("90000042"), "TEST accounts only"
taken, skipped, stopped = [], [], []


def context(browser, w, h):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")

    def guard(route):
        r = route.request
        if r.method in ("GET", "HEAD", "OPTIONS") or "/api/jl/auth/" in r.url:
            return route.continue_()
        stopped.append(f"{r.method} {r.url.split('/api/', 1)[-1][:70]}")
        route.fulfill(status=200, content_type="application/json", body='{"data": {}, "error": null, "meta": {"api_version": "1"}}')
    ctx.route("**/api/jl/**", guard)
    ctx.route("**/api/app/stories/tap", lambda route: route.fulfill(status=204))  # a test visit never counts on the owner's page
    page = ctx.new_page()
    page.set_default_timeout(40000)
    return page


def kit(page, suffix=""):
    def el(t):
        return page.locator(f'[data-testid="{t}"]:visible').first

    def vis(t):
        loc = page.locator(f'[data-testid="{t}"]')
        return loc.count() > 0 and loc.first.is_visible()

    def shot(name, settle=1200):
        page.wait_for_timeout(settle)
        page.screenshot(path=str(OUT / f"{name}{suffix}.jpg"), type="jpeg", quality=82, full_page=False)
        taken.append(name + suffix)

    def top(t, at=90):
        el(t).wait_for()
        page.evaluate("""([id, at]) => { const e = [...document.querySelectorAll(`[data-testid="${id}"]`)].find(x => x.offsetParent); if (!e) return;
            let sc = e.parentElement; while (sc && !(sc.scrollHeight > sc.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
            if (sc) sc.scrollTop += e.getBoundingClientRect().top - at; }""", [t, at])
        page.wait_for_timeout(600)

    def step(name, fn):
        try:
            fn()
        except Exception as e:  # noqa: BLE001 - a picture that fails is written down and the walk goes on
            skipped.append(f"{name}{suffix}: {type(e).__name__} {str(e).splitlines()[0][:150]}")
    return el, vis, shot, top, step


def guest(browser, w=390, h=844, small=False):
    page = context(browser, w, h)
    sfx = "_340" if small else ""
    el, vis, shot, top, step = kit(page, sfx)

    def popup_away():
        if vis("rf-daily-popup-exit"):
            el("rf-daily-popup-exit").click()
            page.wait_for_timeout(1200)

    def lobby(keep_popup=False):
        page.goto(URL + "/entry")
        el("entry-quiz").wait_for(timeout=90000)
        page.wait_for_timeout(1500)
        el("entry-quiz").click()
        el("rapid-fire-home").wait_for(timeout=60000)
        page.wait_for_timeout(2500)
        if not keep_popup:
            popup_away()

    def entry():
        page.goto(URL + "/entry")
        el("entry-quiz").wait_for(timeout=90000)
        shot("g01_entry", 2500)

    def lobby_shots():
        lobby(keep_popup=True)
        if vis("rf-daily-popup-exit"):
            shot("g05_daily_popup", 1500)
            popup_away()
        shot("g02_lobby", 1800)
        if not small:
            top("rf-knockout", 150)
            shot("g03_lobby_middle")
            top("rf-vault-strip", 260)
            shot("g04_lobby_bottom")

    def sprint():
        lobby()
        el("rf-start-button").click()
        page.wait_for_timeout(1500)
        if vis("rf-scope-select-all"):
            shot("g06_chapter_picker", 900)
            el("rf-scope-select-all").click()
            page.wait_for_timeout(700)
            for t in ("rf-scope-play", "rf-scope-done"):
                if vis(t):
                    el(t).click()
                    break
        el("rf-session-screen").wait_for()
        page.locator('[data-testid^="rf-option-"]:visible').first.wait_for()
        shot("g07_sprint_card", 1500)
        played, revealed = 0, False
        for _ in range(160):
            if vis("rf-summary"):
                break
            nb = page.locator('[data-testid="rf-next-button"]:visible')
            if nb.count() and nb.first.is_enabled():
                if not revealed and not small:
                    shot("g08_sprint_answered", 700)
                    revealed = True
                try:
                    nb.first.click(timeout=2000)
                except Exception:  # noqa: BLE001
                    pass
                page.wait_for_timeout(250)
                continue
            opt = page.locator('[data-testid^="rf-option-"]:not([data-testid^="rf-option-text"]):visible')
            if opt.count():
                try:
                    opt.nth(played % max(1, opt.count())).click(timeout=2500)
                    played += 1
                except Exception:  # noqa: BLE001
                    pass
            page.wait_for_timeout(450)
        el("rf-summary").wait_for()
        shot("g09_sprint_result", 2500)

    def rival():
        lobby()
        el("rf-duel-ai").click()
        page.wait_for_timeout(1500)
        if vis("rf-scope-select-all"):
            el("rf-scope-select-all").click()
            page.wait_for_timeout(700)
            for t in ("rf-scope-play", "rf-scope-done"):
                if vis(t):
                    el(t).click()
                    break
        el("duel-screen").wait_for()
        shot("g10_match_entry", 3500)
        seen_live = False
        for _ in range(320):
            if vis("duel-result"):
                break
            opt = page.locator('[data-testid^="duel-option-"]:not([data-testid^="duel-option-text"]):visible')
            if opt.count():
                if not seen_live:
                    shot("g11_match_live", 400)
                    seen_live = True
                try:
                    opt.first.click(timeout=2000)
                except Exception:  # noqa: BLE001
                    pass
            page.wait_for_timeout(500)
        el("duel-result").wait_for()
        shot("g12_match_result", 3000)

    def tab(name, key):
        def go():
            lobby()
            el(f"arena-tab-{key}").click()
            shot(name, 3000)
        return go

    def inside(name, opener, wait, before=None):
        """A screen reached by tapping inside the app (a page load of its route would start over at sign-in)."""
        def go():
            lobby()
            if before:
                el(before).click()
                page.wait_for_timeout(2500)
            top(opener, 200)
            el(opener).click()
            el(wait).wait_for(timeout=60000)
            shot(name, 3000)
        return go

    def weak():
        lobby()
        el("rf-weak-cards").click()
        shot("g20_revision_cards", 1800)

    plan = [("g01", entry), ("g02", lobby_shots), ("g07", sprint), ("g13", tab("g13_trophy", "trophy")), ("g14", tab("g14_store", "store"))]
    if not small:
        plan += [("g10", rival), ("g15", tab("g15_gang_guest", "gang")), ("g16", inside("g16_vault", "rf-vault-strip", "vault-screen")),
                 ("g17", inside("g17_cups", "rf-knockout", "cup-hub")), ("g18", inside("g18_cup_night", "cup-hub-night", "night-screen", before="rf-knockout")),
                 ("g19", inside("g19_squads", "shop-squads", "squads-screen", before="arena-tab-store")), ("g20", weak)]
    if os.environ.get("ONLY"):
        plan = [(n, f) for n, f in plan if n in os.environ["ONLY"].split(",")]
    for name, fn in plan:
        step(name, fn)
    page.context.close()


def signed_in(browser, w=390, h=844, small=False):
    page = context(browser, w, h)
    sfx = "_340" if small else ""
    el, vis, shot, top, step = kit(page, sfx)
    page.goto(URL + "/entry")
    el("entry-phone-input").wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    el("home-screen").wait_for(timeout=90000)
    at = iter(range(1, 999))

    def rank(tool):
        page.goto(f"{URL}/rank?tool={tool}&at={int(time.time() * 1000)}{next(at)}")
        el("rank-screen").wait_for(timeout=90000)
        page.wait_for_timeout(2500)

    def rank_world():
        rank("rank")
        if vis("rp-input-collapsed"):
            el("rp-input-collapsed").click()
        el("rp-marks-input").wait_for()
        page.fill('[data-testid="rp-marks-input"]', "187")
        shot("k01_rank_world_form", 800)
        el("rp-show").click()
        el("rp-card").wait_for()
        top("rp-card", 70)
        shot("k02_rank_world_result", 2500)
        if not small:
            top("rp-card", -560)
            shot("k03_rank_world_more", 1200)

    def college():
        rank("college")
        if vis("rank-input-collapsed"):
            el("rank-input-collapsed").click()
        el("rank-marks-input").wait_for()
        page.fill('[data-testid="rank-marks-input"]', "187")
        el("rank-show").click()
        el("rank-input-collapsed").wait_for()
        top("rank-input-collapsed", 60)
        shot("k05_college_world", 3000)

    def tool(name, key):
        def go():
            rank(key)
            shot(name, 2500)
        return go

    def gang():
        page.goto(URL + "/rapid")
        el("rapid-fire-home").wait_for(timeout=60000)
        page.wait_for_timeout(2500)
        if vis("rf-daily-popup-exit"):
            el("rf-daily-popup-exit").click()
            page.wait_for_timeout(1200)
        el("arena-tab-gang").click()
        shot("t01_gang_signed_in", 3000)

    def soon():
        ring = el("story-ring-comedk")
        ring.scroll_into_view_if_needed()
        ring.click()
        el("story-soon-pill").wait_for(timeout=30000)
        shot("s06_story_soon", 2500)
        page.keyboard.press("Escape")
        el("home-stories").wait_for(timeout=30000)

    def stories():
        page.evaluate("() => localStorage.setItem('jl_optout', '1')")  # analytics off: nothing about this visit is counted
        el("home-stories").wait_for(timeout=60000)
        shot("s01_home_stories", 3500)
        el("story-ring-friends").click()
        el("story-slide").wait_for(timeout=30000)
        shot("s02_story_slide", 1800)
        if small:
            page.keyboard.press("Escape")
            el("home-stories").wait_for(timeout=30000)
            soon()
            return
        page.mouse.move(w / 2, h * 0.45)
        page.mouse.down()
        try:
            shot("s03_story_held", 900)
        finally:
            page.mouse.up()
        for _ in range(6):
            if page.locator('[data-testid^="story-jewel-"]:visible').count():
                break
            page.keyboard.press("ArrowRight")
            page.wait_for_timeout(900)
        shot("s04_story_rank_slide", 1500)
        page.mouse.move(w * 0.85, h * 0.5)
        page.mouse.down()
        page.mouse.move(w * 0.5, h * 0.5, steps=14)
        try:
            shot("s05_story_cube", 250)
        finally:
            page.mouse.up()
        page.wait_for_timeout(800)
        page.keyboard.press("Escape")
        el("home-stories").wait_for(timeout=30000)
        soon()
        page.evaluate("() => { const r = document.querySelector('[data-testid=\"home-stories\"]'); if (r) r.scrollLeft = 0; }")
        shot("s07_home_seen", 1500)

    if os.environ.get("ONLY_STORIES"):
        step("s01", stories)
        page.context.close()
        return
    plan = [("s01", stories), ("k01", rank_world), ("k05", college)]
    if os.environ.get("ONLY_RANK"):
        for name, fn in plan:
            step(name, fn)
        page.context.close()
        return
    if not small:
        plan += [("k04", tool("k04_cut_off", "cutoff")), ("k06", tool("k06_target_marks", "target")), ("k07", tool("k07_compare", "compare")),
                 ("k08", tool("k08_dream_college", "dream")), ("t01", gang)]
    for name, fn in plan:
        step(name, fn)
    page.context.close()


def main():
    which = set(sys.argv[1:]) or {"g", "t", "s"}
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for letter, fn in (("g", lambda: guest(browser)), ("t", lambda: signed_in(browser)),
                           ("s", lambda: (guest(browser, 340, 720, True), signed_in(browser, 340, 720, True))),
                           ("k", lambda: (signed_in(browser), signed_in(browser, 340, 720, True)))):
            if letter in which:
                try:
                    fn()
                except Exception as e:  # noqa: BLE001
                    skipped.append(f"walk {letter}: {type(e).__name__} {str(e).splitlines()[0][:200]}")
        browser.close()
    print("taken:", taken)
    print("skipped:", skipped)
    print("stopped in the browser (never sent):", sorted(set(stopped)))


if __name__ == "__main__":
    main()
