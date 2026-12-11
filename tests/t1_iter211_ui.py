"""T1 iteration 210 UI: NEET figure cards with professional pictures (letters line up, credit, max 250 high, options
reachable) at 390/340 in NEET and JEE paint; the one-time lobby card rf-guest-moved (signed-in student faked in the
browser: website /auth/me and /rf/access answered with a TEST grant); guest nudge text.  python3 tests/t1_iter210_ui.py"""
import hashlib
import json
import os
import secrets
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
from pymongo import MongoClient

sys.path.insert(0, "/app/tests")
import witcircle_v6_p3_check as p3  # noqa: E402

load_dotenv("/app/backend/.env")
OUT = Path("/app/test_reports/shots211")
OUT.mkdir(parents=True, exist_ok=True)
ART = json.load(open("/app/frontend/src/components/bioArt.json"))
FIGS = json.load(open("/tmp/figs.json"))
res = []
GUESTS = []


def check(name, ok, detail=""):
    res.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def ctx_for(browser, w, h, paint):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, locale="en-IN")
    kept = json.dumps(json.dumps(json.dumps({"exam": paint, "cls": "12", "at": int(time.time() * 1000)})))
    ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { localStorage.setItem('wc.paint.v1', '" + paint + "'); "
                        f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('wc_seeded', '1'); }}")
    import random, httpx
    def mk_guest(route):
        if route.request.method != "POST":
            return route.continue_()
        ip = f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"
        hd = {k: v for k, v in route.request.headers.items() if k.lower().startswith("x-wc") or k.lower() == "content-type"}
        r = httpx.post("http://localhost:8001/api/rf/guest", content=route.request.post_data or "{}", timeout=30,
                       headers={**hd, "X-Forwarded-For": f"{ip}, 2.2.2.2, 3.3.3.3"})
        GUESTS.append(r.json())
        route.fulfill(status=r.status_code, json=r.json())
    ctx.route("**/api/rf/guest", mk_guest)
    ctx.route("**/api/rf/wc/type*", lambda route: route.fulfill(status=200, json={"type": {"exam": paint, "cls": "12"}, "kept": "this"}))
    return ctx


def figure(browser, w, h, paint, kind, target):
    ctx = ctx_for(browser, w, h, paint)
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    card = next(c for c in FIGS[kind] if c["diagram"]["target"] == target)

    def sessions(route):
        if route.request.method != "POST":
            return route.continue_()
        r = route.fetch()
        body = r.json()
        if body.get("cards"):
            body["cards"][0] = {**body["cards"][0], **card}
            if body.get("card_ids"):
                body["card_ids"][0] = card["id"]
        route.fulfill(response=r, json=body)
    page.route("**/api/rf/sessions", sessions)
    tag = f"{kind}-{target}@{w}/{paint}"
    try:
        p3.lobby(page)
        page.click('[data-testid="rf-start-button"]')
        p3.tid(page, "rf-scope-tabs").wait_for(timeout=20000)
        tabs = page.locator('[data-testid="rf-scope-tab-zoology"]:visible, [data-testid="rf-scope-tab-physics"]:visible').first
        tabs.click()
        page.wait_for_timeout(800)
        page.locator('[data-testid^="rf-scope-chapter-"]:visible').first.click()
        page.wait_for_timeout(500)
        page.locator('[data-testid="rf-scope-done"]:visible, [data-testid="rf-scope-play"]:visible').first.click()
        d = page.locator('[data-testid="rf-card-diagram"]:visible').first
        d.wait_for(timeout=30000)
        page.wait_for_timeout(1500)
        spec = ART[kind]
        bx, by, bw, bh = spec["box"]
        pic = page.locator('[data-testid="rf-card-diagram-picture"]').first.bounding_box()
        loaded = page.evaluate("""() => { const el = document.querySelector('[data-testid="rf-card-diagram-picture"]');
            const img = el && el.querySelector('img'); return img ? [img.complete, img.naturalWidth] : ['bg', getComputedStyle(el.firstChild || el).backgroundImage.slice(0, 40)]; }""")
        check(f"{tag}: picture loaded", pic and pic["height"] > 100, f"pic={pic} img={loaded}")
        cap = 172 if h < 760 else 205
        check(f"{tag}: picture <={cap} high and inside screen", pic["height"] <= cap + 0.5 and pic["x"] >= 0 and pic["x"] + pic["width"] <= w + 0.5, str(pic))
        off = []
        for letter, lab in spec["labels"].items():
            el = page.locator(f'[data-testid="rf-card-diagram-label-{letter.lower()}"]').first
            bb = el.bounding_box()
            ex = pic["x"] + (lab["at"][0] - bx) / bw * pic["width"]
            ey = pic["y"] + (lab["at"][1] - by) / bh * pic["height"]
            cx, cy = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
            inside = pic["x"] - 1 <= cx <= pic["x"] + pic["width"] + 1 and pic["y"] - 1 <= cy <= pic["y"] + pic["height"] + 1
            if abs(cx - ex) > 4 or abs(cy - ey) > 5 or not inside:
                off.append((letter, round(cx - ex, 1), round(cy - ey, 1), inside))
        check(f"{tag}: six letters on their spots", not off, str(off))
        radii = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="rf-card-diagram-label-"]')].filter(t => !t.getAttribute('data-testid').includes('-big-')).map(t => { const c = t.parentElement.querySelectorAll('circle'); const b = c[c.length-1].getBoundingClientRect(); return Math.round(b.width / 2 * 10) / 10; })""")
        check(f"{tag}: letter circles >= 9px radius", radii and min(radii) >= 8.9, str(radii))
        fills = page.eval_on_selector_all('[data-testid^="rf-card-diagram-label-"]', "els => els.map(e => [e.textContent, e.getAttribute('fill')])")
        circ = page.evaluate("""(t) => { const el = document.querySelector('[data-testid="rf-card-diagram-label-' + t + '"]');
            const g = el && el.parentElement; return g ? [...g.querySelectorAll('circle')].map(c => c.getAttribute('fill')) : null; }""", target.lower())
        check(f"{tag}: asked letter amber", circ and "#B45309" in [c.upper() if c else c for c in circ] and dict(fills).get(target) in ("#FFFFFF", "#ffffff"), f"circles={circ} fills={fills}")
        credit = page.locator('[data-testid="rf-card-diagram-credit"]').first.inner_text()
        tgt = page.locator('[data-testid="rf-card-diagram-target"]').first.inner_text()
        check(f"{tag}: note+credit one line", spec["credit"] in credit and spec["note"] in credit and " · " in credit and target in tgt and not page.locator('[data-testid="rf-card-diagram-note"]').count(), f"credit={credit!r} target={tgt!r}")
        opts = page.locator('[data-testid^="rf-option-"]:visible')
        n = opts.count()
        last = opts.nth(n - 1).bounding_box() if n else None
        check(f"{tag}: options visible ({n})", n >= 2 and last and last["y"] + last["height"] <= h + 1 and last["x"] + last["width"] <= w + 0.5, f"last={last}")
        page.screenshot(path=str(OUT / f"fig-{kind}-{w}-{paint}.jpg"), quality=40)
        bar0 = page.locator('[data-testid="rf-skip-button"]:visible, [data-testid="rf-skip"]:visible').first
        sb0 = bar0.bounding_box() if bar0.count() else None
        ids0 = page.eval_on_selector_all('[data-testid^="rf-option-"]', "els => els.map(e => e.getAttribute('data-testid'))")
        main = [i for i in ids0 if i.count("-") == 2]
        boxes = [page.locator(f'[data-testid="{i}"]').first.bounding_box() for i in main]
        limit = sb0["y"] if sb0 else h
        fully = sum(1 for b_ in boxes if b_ and b_["y"] + b_["height"] <= limit + 1)
        over = round(max(b_["y"] + b_["height"] for b_ in boxes) - limit, 1) if boxes else None
        check(f"{tag}: all {len(main)} options fully visible without scroll ({fully})", fully == len(main) and len(main) == 4, f"overlap_px={over} bar_top={limit} opts={main}")
        # tap the picture -> big modal with letters on their spots, tap closes
        page.click('[data-testid="rf-card-diagram-open"]')
        big = page.locator('[data-testid="rf-card-diagram-big"]').first
        big.wait_for(timeout=5000)
        page.wait_for_timeout(700)
        bp = page.locator('[data-testid="rf-card-diagram-big-picture"]').first.bounding_box()
        boff = []
        for letter, lab in spec["labels"].items():
            bb = page.locator(f'[data-testid="rf-card-diagram-big-label-{letter.lower()}"]').first.bounding_box()
            ex = bp["x"] + (lab["at"][0] - bx) / bw * bp["width"]; ey = bp["y"] + (lab["at"][1] - by) / bh * bp["height"]
            cx, cy = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
            if abs(cx - ex) > 5 or abs(cy - ey) > 6:
                boff.append((letter, round(cx - ex, 1), round(cy - ey, 1)))
        check(f"{tag}: big view letters on spots, inside screen", not boff and bp["x"] >= 0 and bp["x"] + bp["width"] <= w + 0.5 and bp["height"] > pic["height"], f"off={boff} big={bp}")
        page.screenshot(path=str(OUT / f"fig-{kind}-{w}-{paint}-big.jpg"), quality=40)
        page.mouse.click(w / 2, 20)
        page.wait_for_timeout(800)
        check(f"{tag}: big view closes on tap", not page.locator('[data-testid="rf-card-diagram-big"]:visible').count())
        ids = page.eval_on_selector_all('[data-testid^="rf-option-"]', "els => els.map(e => e.getAttribute('data-testid'))")
        lastopt = page.locator(f'[data-testid="{[i for i in ids if i.count("-") == 2][-1]}"]').first
        lastopt.scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        lb = lastopt.bounding_box()
        bar = page.locator('[data-testid="rf-skip-button"]:visible, [data-testid="rf-skip"]:visible').first
        sb = bar.bounding_box() if bar.count() else None
        check(f"{tag}: last option reachable by scroll, above the Skip bar", lb and (sb is None or lb["y"] + lb["height"] <= sb["y"] + 1), f"ids={ids[:8]} last={lb} skip={sb}")
        page.screenshot(path=str(OUT / f"fig-{kind}-{w}-{paint}-scrolled.jpg"), quality=40)
        check(f"{tag}: no page errors", not errs, "; ".join(errs)[:200])
    except Exception as e:  # noqa: BLE001
        check(f"{tag}: flow ran", False, str(e)[:300])
        page.screenshot(path=str(OUT / f"fig-{kind}-{w}-{paint}-error.jpg"), quality=40)
    finally:
        ctx.close()


def grant():
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    uid, token = f"TEST-iter210ui-{secrets.token_hex(4)}", secrets.token_urlsafe(24)
    db.rf_access.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "uid": uid, "sid": "",
                             "expires_at": datetime.now(timezone.utc) + timedelta(minutes=30)})
    db.rf_profiles.update_one({"uid": uid}, {"$set": {"name": "TEST iter210 UI", "coins": 2100, "xp": 550}}, upsert=True)
    return uid, token


def moved_card(browser, w, h, paint):
    uid, token = grant()
    user = {"id": uid, "name": "TEST iter210 UI", "phone": "9000000210", "exam": "NEET"}
    gives = {"xp": 550, "coins": 2000, "coins_kept_with_guest": 1500, "diamonds": {"red": 20, "blue": 2}, "items": ["theme_gold"], "freezes": 3}
    ctx = ctx_for(browser, w, h, paint)
    ctx.add_init_script("if (!sessionStorage.getItem('wc_moved')) { localStorage.setItem('jl_user', " + json.dumps(json.dumps(json.dumps(user))) + "); "
                        "localStorage.setItem('wc_guest_moved', " + json.dumps(json.dumps(json.dumps(gives))) + "); sessionStorage.setItem('wc_moved', '1'); }")
    ctx.route("**/api/jl/auth/me*", lambda route: route.fulfill(status=200, json=user))
    ctx.route("**/api/jl/auth/session*", lambda route: route.fulfill(status=200, json={"user": user}))
    ctx.route("**/api/jl/auth/refresh*", lambda route: route.fulfill(status=200, json={"ok": True}))
    ctx.route("**/api/rf/access", lambda route: route.fulfill(status=200, json={"token": token, "user_id": uid, "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=30)).isoformat()}))
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    tag = f"guest-moved@{w}/{paint}"
    def lobby2():
        page.goto(p3.URL + "/")
        page.locator('[data-testid="tab-rapid"]').first.wait_for(timeout=90000)
        page.wait_for_timeout(2000)
        page.locator('[data-testid="tab-rapid"]').first.click()
        page.wait_for_timeout(3000)
        if page.locator('[data-testid="rf-daily-popup-exit"]:visible').count():
            page.click('[data-testid="rf-daily-popup-exit"]')
            page.wait_for_timeout(1000)
    try:
        lobby2()
        c = page.locator('[data-testid="rf-guest-moved"]:visible').first
        c.wait_for(timeout=15000)
        bb = c.bounding_box()
        title = page.locator('[data-testid="rf-guest-moved-title"]').first.inner_text()
        what = page.locator('[data-testid="rf-guest-moved-what"]').first.inner_text()
        whole = c.inner_text()
        check(f"{tag}: card shows", "Guest ka khel aapke account mein aa gaya" in title and "2,000 coins" in what and "22 diamonds" in what and "1 store item" in what and "1 store items" not in what and "3 streak freezes" in what,
              f"title={title!r} what={what!r}")
        check(f"{tag}: cap note shows", "3,500" in whole and "2,000" in whole, whole.replace("\n", " | ")[:200])
        cl = page.locator('[data-testid="rf-guest-moved-close"]').first.bounding_box()
        check(f"{tag}: inside screen, close 44px", bb["x"] >= 0 and bb["x"] + bb["width"] <= w + 0.5 and cl["width"] >= 43.5 and cl["height"] >= 43.5, f"card={bb} close={cl}")
        page.screenshot(path=str(OUT / f"moved-{w}-{paint}.jpg"), quality=40)
        page.click('[data-testid="rf-guest-moved-close"]')
        page.wait_for_timeout(800)
        left = page.evaluate("() => localStorage.getItem('wc_guest_moved')")
        check(f"{tag}: closes and forgets", not page.locator('[data-testid="rf-guest-moved"]:visible').count() and left is None, f"left={left}")
        lobby2()
        check(f"{tag}: one-time (not back after reload)", not page.locator('[data-testid="rf-guest-moved"]:visible').count())
        check(f"{tag}: no page errors", not errs, "; ".join(errs)[:200])
    except Exception as e:  # noqa: BLE001
        check(f"{tag}: flow ran", False, str(e)[:300])
        page.screenshot(path=str(OUT / f"moved-{w}-{paint}-error.jpg"), quality=40)
    finally:
        ctx.close()


def nudge(browser, w, h):
    ctx = ctx_for(browser, w, h, "NEET")
    page = ctx.new_page()
    try:
        p3.lobby(page)
        n = page.locator('[data-testid="rf-guest-nudge-note"]').first
        n.scroll_into_view_if_needed()
        txt = n.inner_text()
        check(f"guest nudge @{w}", "account" in txt.lower(), txt)
    except Exception as e:  # noqa: BLE001
        check(f"guest nudge @{w}: flow ran", False, str(e)[:200])
    finally:
        ctx.close()


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"])
        if only in ("all", "moved"):
            moved_card(b, 390, 844, "NEET")
            moved_card(b, 340, 720, "JEE")
        if only in ("all", "fig"):
            if len(sys.argv) > 2:
                figure(b, 340, 720, "NEET", "heart", "C")
            else:
                for kind, t in (("heart", "C"), ("nephron", "D"), ("flower", "A")):
                    figure(b, 390, 844, "NEET", kind, t)
                    figure(b, 340, 720, "NEET", kind, t)
                figure(b, 390, 844, "JEE", "heart", "E")
                figure(b, 340, 720, "JEE", "flower", "F")
        b.close()
    print(f"{sum(res)}/{len(res)} passed")
