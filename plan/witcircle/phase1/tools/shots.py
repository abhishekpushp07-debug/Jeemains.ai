#!/usr/bin/env python3
"""Phase 1, pockets G, H, I: pictures of today's app, the yardstick every later pocket is compared with.
From the web preview; TEST and guest accounts only (the owner's QA learner is never used).

    cd /app/plan/witcircle/phase1 && TEST_PHONE=... TEST_PIN=... python3 tools/shots.py [g] [h] [i]

  g  the TEST account at 390 x 844: every route a student can open, long screens also scrolled
  h  the same at 340 x 720
  i  a guest's way at 390 and 340: the sign-in screen, the Quiz door to the arena lobby, the browser arena's door

Nothing is written anywhere. Every request that is not a read is answered inside the browser and never sent (the
website, this server's Rapid Fire, Stories taps), except signing in, the Rapid Fire pass and a guest's own "Guest N"
(the arena cannot be seen without them). Writes the pictures to shots/<390|340|guest>/ and the list to
G_pictures_390.md, H_pictures_340.md, I_guest_way.md."""
import json
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "shots"
ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
PHONE, PIN = os.environ.get("TEST_PHONE", ""), os.environ.get("TEST_PIN", "")
PASS = ("/api/jl/auth/", "/api/rf/access", "/api/rf/guest", "/api/rf/web/session")
ENVELOPE = '{"data": {}, "error": null, "meta": {"api_version": "1"}}'
STORIES = ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]
TOOLS = ["rank", "cutoff", "target", "college", "compare", "dream"]
SCREEN = {"/": "home-screen", "/rank": "rank-screen", "/rapid": "arena-screen", "/tests": "my-tests-screen", "/mission": "mission-screen"}
log = {"taken": [], "skipped": [], "stopped": []}


def routes(found):
    r = [("home", "/"), ("quiz_lobby", "/rapid"), ("my_tests", "/tests"), ("mission", "/mission")]
    r += [(f"rank_{t}", f"/rank?tool={t}") for t in TOOLS]
    r += [("account", "/account"), ("change_pin", "/change-pin"), ("delete_account", "/delete-account"), ("privacy", "/privacy"),
          ("forgot_pin", "/forgot-pin"), ("performance", "/performance"),
          ("exam_jee_main", "/exam/jee-main"), ("exam_bitsat", "/exam/bitsat"), ("exam_comedk", "/exam/comedk"),
          ("catalogue_jee_main", "/catalogue?slug=jee-main"), ("pyq", "/pyq"), ("live", "/live"), ("shift", "/shift"), ("test_pass", "/test-pass"),
          ("series_leaderboard", "/series-leaderboard"), ("series_analysis", "/series-analysis"), ("series_share", "/series-share"),
          ("choice", "/choice"), ("choice_pick", "/choice/pick"), ("choice_questions", "/choice/questions"), ("choice_shuffle", "/choice/shuffle"),
          ("choice_tests", "/choice/tests"), ("high_chance_physics", "/high-chance/physics"), ("high_chance_chapterwise", "/high-chance/chapterwise"),
          ("high_chance_chapterwise_make", "/high-chance/chapterwise-make"), ("high_chance_mine", "/high-chance/mine"),
          ("score200", "/score200"), ("score200_bloodline", "/score200/bloodline"), ("score200_wingfire", "/score200/wingfire"),
          ("matched", "/matched"), ("misfire", "/misfire"), ("misfire_mock_new", "/misfire/mock/new"), ("misfire_solve", "/misfire/solve"),
          ("offline", "/offline"), ("offline_rapid", "/offline/rapid"), ("offline_results", "/offline/results"), ("offline_misfire", "/offline/misfire"),
          ("offline_misfire_new", "/offline/misfire/new"),
          ("rapid_session", "/rapid/session"), ("rapid_daily", "/rapid/daily"), ("rapid_daily_styles", "/rapid/daily-styles"), ("rapid_duel", "/rapid/duel"),
          ("rapid_challenge", "/rapid/challenge"), ("rapid_cup", "/rapid/cup"), ("rapid_cup_night", "/rapid/cup/night"), ("rapid_squads", "/rapid/squads"),
          ("rapid_vault", "/rapid/vault"), ("rapid_gang_new", "/rapid/gang/new"), ("not_found", "/no-such-page")]
    r += [(f"story_{s}", f"/stories/{s}") for s in STORIES]
    r += [(f"{kind}_{i}", f"/{kind}/{x}") for kind in ("result", "attempt", "set", "matched") for i, x in enumerate(found.get(kind, [])[:1])]
    return r


def guard(ctx):
    def stop(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS") or any(p in req.url for p in PASS):
            return route.continue_()
        log["stopped"].append(f"{req.method} {req.url.split('/api/', 1)[-1][:80]}")
        route.fulfill(status=200, content_type="application/json", body=ENVELOPE if "/api/jl/" in req.url else "{}")
    ctx.route("**/api/**", stop)


def finder(found):
    """Ids the website gives the TEST account itself (its own results, papers): read from the answers the app gets."""
    def walk(v):
        if isinstance(v, dict):
            if "resumable" in v and isinstance(v.get("id"), str):
                found.setdefault("attempt" if v["resumable"] else "result", []).append(v["id"])
            if isinstance(v.get("set_id"), str):
                found.setdefault("set", []).append(v["set_id"])
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)

    def on(resp):
        if "/api/jl/my/" in resp.url and resp.status == 200:
            try:
                walk(resp.json())
            except Exception:  # noqa: BLE001 - not JSON: nothing to read
                pass
        if "/api/app/matched" in resp.url and resp.status == 200:
            try:
                body = resp.json()
                for k in ("shifts", "items"):
                    for s in body.get(k) or []:
                        if isinstance(s, dict) and isinstance(s.get("id"), str):
                            found.setdefault("matched", []).append(s["id"])
            except Exception:  # noqa: BLE001
                pass
    return on


def shoot(page, folder, name, more=True):
    page.wait_for_timeout(3500)
    folder.mkdir(parents=True, exist_ok=True)
    files = []
    for i in range(3 if more else 1):
        f = folder / f"{len(list(folder.glob('*.jpg'))) + 1:03d}_{name}{'' if i == 0 else f'_more{i}'}.jpg"
        page.screenshot(path=str(f), type="jpeg", quality=55, full_page=False)
        files.append(f.relative_to(HERE).as_posix())
        moved = page.evaluate("""() => { let best = null, room = 0;
            for (const e of document.querySelectorAll('div')) { const r = e.scrollHeight - e.clientHeight;
              if (r > room && e.offsetParent && /auto|scroll/.test(getComputedStyle(e).overflowY)) { best = e; room = r; } }
            if (!best || room < best.clientHeight * 0.25) return false;
            const before = best.scrollTop; best.scrollTop += best.clientHeight * 0.85; return best.scrollTop > before; }""")
        if not moved:
            break
        page.wait_for_timeout(1200)
    return files


def open_route(page, path):
    page.goto(URL + path + ("&" if "?" in path else "?") + f"at={int(time.time() * 1000)}" if path.startswith("/rank") else URL + path)
    want = SCREEN.get(path.split("?")[0])
    if want:
        page.locator(f'[data-testid="{want}"]:visible').first.wait_for(timeout=90000)
    else:
        page.wait_for_function("() => (document.getElementById('root')?.innerText || '').trim().length > 0", timeout=90000)


def student(browser, w, h, key):
    assert PHONE.startswith("90000042") and len(PIN) == 4, "TEST accounts only"
    folder = OUT / key
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
    guard(ctx)
    found = {}
    page = ctx.new_page()
    page.on("response", finder(found))
    page.set_default_timeout(45000)
    page.goto(URL + "/entry")
    page.locator('[data-testid="entry-phone-input"]').wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    page.locator('[data-testid="home-screen"]:visible').first.wait_for(timeout=90000)
    page.goto(URL + "/tests")
    page.locator('[data-testid="my-tests-screen"]:visible').first.wait_for(timeout=90000)
    page.wait_for_timeout(4000)
    rows = []
    for old in folder.glob("*.jpg"):  # this walk's own pictures from an earlier run: replaced, so the numbers stay in order
        old.unlink()
    for name, path in routes(found):
        try:
            open_route(page, path)
            rows.append((name, path, shoot(page, folder, name, more=not name.startswith("story_")), ""))
            log["taken"].append(f"{key}/{name}")
            if name == "quiz_lobby" and page.locator('[data-testid="rf-daily-popup-exit"]:visible').count():
                page.click('[data-testid="rf-daily-popup-exit"]')  # the All India Rapid pop-up's EXIT: the lobby itself
                rows.append(("quiz_lobby_closed", path + " (pop-up closed)", shoot(page, folder, "quiz_lobby_closed"), ""))
                log["taken"].append(f"{key}/quiz_lobby_closed")
        except Exception as e:  # noqa: BLE001 - a picture that fails is written down and the walk goes on
            why = f"{type(e).__name__}: {str(e).splitlines()[0][:140]}"
            rows.append((name, path, [], why))
            log["skipped"].append(f"{key}/{name}: {why}")
    ctx.close()
    return rows


def guest_way(browser):
    rows = []
    for old in (OUT / "guest").glob("*.jpg"):
        old.unlink()
    for w, h in ((390, 844), (340, 720)):
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="en-IN")
        guard(ctx)
        page = ctx.new_page()
        page.set_default_timeout(45000)
        folder = OUT / "guest"
        for name, fn in ((f"{w}_sign_in", lambda: page.goto(URL + "/entry") or page.locator('[data-testid="entry-screen"]').wait_for(timeout=90000)),
                         (f"{w}_quiz_lobby", lambda: page.click('[data-testid="entry-quiz"]') or page.locator('[data-testid="arena-screen"]:visible').first.wait_for(timeout=90000)),
                         (f"{w}_quiz_lobby_closed", lambda: page.click('[data-testid="rf-daily-popup-exit"]', timeout=15000)),
                         (f"{w}_browser_arena", lambda: page.goto(URL + "/api/arena") or page.wait_for_function(
                             "() => (document.getElementById('root')?.innerText || '').trim().length > 0", timeout=90000))):
            try:
                fn()
                rows.append((name, page.url.replace(URL, ""), shoot(page, folder, name, more="lobby" in name), ""))
            except Exception as e:  # noqa: BLE001
                rows.append((name, "", [], f"{type(e).__name__}: {str(e).splitlines()[0][:140]}"))
        ctx.close()
    return rows


def write(file, title, intro, rows):
    lines = [f"# {title}", "", intro, "", f"{sum(1 for r in rows if r[2])} of {len(rows)} taken.", "", "| Name | Route | Pictures |", "| --- | --- | --- |"]
    for name, path, files, why in rows:
        lines.append(f"| {name} | `{path}` | " + (" ".join(f"[{Path(f).stem.split('_', 1)[0]}]({f})" for f in files) if files else f"not taken: {why}") + " |")
    (HERE / file).write_text("\n".join(lines) + "\n")


def main():
    which = set(sys.argv[1:]) or {"g", "h", "i"}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        stamp = time.strftime("%d %b %Y")
        note = ("TEST account, signed in, web preview. Every route a student can open; a long screen has up to two more pictures scrolled down. "
                "Writes were answered in the browser (nothing sent). Screens that need a live match or another player (a match room, watching, a "
                "player's page, a gang's page, a cup's page) are pictured by the regression's own checks (pocket J).")
        if "g" in which:
            write("G_pictures_390.md", f"G. Pictures at 390 x 844 ({stamp})", note, student(browser, 390, 844, "390"))
        if "h" in which:
            write("H_pictures_340.md", f"H. Pictures at 340 x 720 ({stamp})", note, student(browser, 340, 720, "340"))
        if "i" in which:
            write("I_guest_way.md", f"I. A guest's way ({stamp})", "No account: the sign-in screen, the Quiz door to the arena lobby, and the "
                  "browser arena's door (jeelive.ai's Rapid Fire, `/api/arena`), at 390 x 844 and 340 x 720.", guest_way(browser))
        browser.close()
    (OUT / "log.json").write_text(json.dumps({k: v[:400] for k, v in log.items()}, indent=1) + "\n")
    print(f"taken {len(log['taken'])}, skipped {len(log['skipped'])}, writes stopped in the browser {len(log['stopped'])}")
    for s in log["skipped"]:
        print("SKIP", s)


if __name__ == "__main__":
    main()
