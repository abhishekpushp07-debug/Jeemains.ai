"""T1 iteration 211: live guest -> account move from the web preview, with the lobby ALREADY open when the move finishes
(the /rf/guest/move answer is held 7 s) -> rf-guest-moved must appear without a remount (onGuestMoved listener).
Sign-in faked in the browser (jl auth answered, /rf/access answered with a TEST grant); the move itself is the real backend.
python3 tests/t1_iter211_moved_live.py"""
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright
from pymongo import MongoClient

sys.path.insert(0, "/app/tests")
import t1_iter211_ui as ui  # noqa: E402
import witcircle_v6_p3_check as p3  # noqa: E402

DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
state = {"signed": False, "move_req": None, "move_done": None}


def run(b, w, h, paint):
    uid, token = ui.grant()
    user = {"id": uid, "name": "TEST iter211 live", "phone": "9000000211", "exam": paint}
    ctx = ui.ctx_for(b, w, h, paint)
    ctx.route("**/api/jl/auth/session*", lambda r: r.fulfill(status=200, json={"user": user if state["signed"] else None}))
    ctx.route("**/api/jl/auth/me*", lambda r: r.fulfill(status=200, json=user) if state["signed"] else r.fulfill(status=401, json={"detail": "no"}))
    ctx.route("**/api/jl/auth/refresh*", lambda r: r.fulfill(status=200, json={"ok": True}))

    def phone(route):
        state["signed"] = True
        route.fulfill(status=200, json=user)
    ctx.route("**/api/jl/auth/phone", phone)
    ctx.route("**/api/rf/access", lambda r: r.fulfill(status=200, json={"token": token, "user_id": uid, "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=30)).isoformat()})
              if state["signed"] else r.continue_())

    def move(route):
        state["move_req"] = time.time()
        resp = route.fetch()  # the real backend moves now; the phone hears it only once the lobby is open
        state["held"] = (route, resp, resp.json())
    ctx.route("**/api/rf/guest/move", move)
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    tag = f"live-move@{w}/{paint}"
    try:
        p3.lobby(page)
        g = ui.GUESTS[-1]
        DB.rf_profiles.update_one({"uid": g["user_id"]}, {"$set": {"xp": 120, "coins": 300, "freezes": 2}})
        page.goto(p3.URL + "/entry")
        page.locator('[data-testid="entry-pin-input"]').first.wait_for(timeout=60000)
        page.wait_for_timeout(1500)
        page.locator('input[type="tel"], input[placeholder="Mobile number"]').first.fill("9000000211")
        page.locator('[data-testid="entry-pin-input"] input, input[data-testid="entry-pin-input"]').first.fill("1234")
        page.click('[data-testid="entry-continue-button"]')
        page.locator('[data-testid="tab-rapid"]').first.wait_for(timeout=40000)
        page.wait_for_timeout(800)
        page.locator('[data-testid="tab-rapid"]').first.click()
        page.wait_for_timeout(1500)
        if page.locator('[data-testid="rf-daily-popup-exit"]:visible').count():
            page.click('[data-testid="rf-daily-popup-exit"]')
        page.locator('[data-testid="rapid-fire-home"]:visible').first.wait_for(timeout=20000)
        before = page.locator('[data-testid="rf-guest-moved"]:visible').count()
        lobby_at = time.time()
        ui.check(f"{tag}: lobby open before the move answered", state["move_req"] is not None and state["move_done"] is None and not before,
                 f"req={state['move_req']} done={state['move_done']} card_before={before}")
        route, resp, body = state["held"]
        print("MOVE answer", json.dumps(body)[:200])
        page.wait_for_timeout(1500)
        state["move_done"] = time.time()
        route.fulfill(response=resp, json=body)
        page.locator('[data-testid="rf-guest-moved"]:visible').first.wait_for(timeout=20000)
        what = page.locator('[data-testid="rf-guest-moved-what"]').first.inner_text()
        ui.check(f"{tag}: card appears in the open lobby (listener)", "300 coins" in what and "2 streak freezes" in what and "120 XP" in what,
                 f"what={what!r} lobby_at={lobby_at:.1f} done={state['move_done']}")
        page.screenshot(path=str(ui.OUT / f"live-moved-{w}-{paint}.jpg"), quality=40)
        rec = DB.wc_guest_moves.find_one({"_id": g["user_id"]}) or {}
        p = DB.rf_profiles.find_one({"uid": uid})
        ui.check(f"{tag}: real backend moved the browser guest", rec.get("to") == uid and rec.get("credited") is True and p["coins"] == 2400 and p.get("freezes") == 2,
                 f"rec_to={rec.get('to')} credited={rec.get('credited')} coins={p.get('coins')} freezes={p.get('freezes')}")
        ui.check(f"{tag}: no page errors", not errs, "; ".join(errs)[:200])
    except Exception as e:  # noqa: BLE001
        ui.check(f"{tag}: flow ran", False, str(e)[:300])
        page.screenshot(path=str(ui.OUT / f"live-moved-{w}-{paint}-error.jpg"), quality=40)
    finally:
        ctx.close()


with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-sandbox"])
    run(b, 390, 844, "NEET")
    b.close()
print(f"{sum(ui.res)}/{len(ui.res)} passed")
