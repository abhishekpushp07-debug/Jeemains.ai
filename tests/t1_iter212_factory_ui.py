"""T1 iteration 212 UI: V8 sourced cards (pilot-1) in a NEET Solo Sprint at 390x844 and 340x720 - picture cards
(lettered NCERT figure, LABEL X, credit, options 2x2 fit, tap opens large), source line + reveal only after answering,
review-missed shows source + reveal; a JEE round has no source lines. REQUIRES pilot-1 approved temporarily (the
runner approves and ALWAYS restores approved=false).   python3 tests/t1_iter212_factory_ui.py [noapprove]"""
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, "/app/tests")
import witcircle_v6_p3_check as p3  # noqa: E402
from t1_iter211_ui import ctx_for  # noqa: E402  (seeds the exam, guests via localhost with a forwarded IP)
from pymongo import MongoClient  # noqa: E402
from dotenv import dotenv_values  # noqa: E402

E = dotenv_values("/app/backend/.env")
DB = MongoClient(E["MONGO_URL"])[E["DB_NAME"]]
OUT = Path("/app/test_reports/shots212")
OUT.mkdir(parents=True, exist_ok=True)
res = []


def check(name, ok, detail=""):
    res.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def vis(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').count() > 0


def bb(page, t):
    loc = page.locator(f'[data-testid="{t}"]:visible').first
    return loc.bounding_box() if loc.count() else None


def run_round(browser, w, h, tab, chapter, max_cards=12):
    tag = f"{chapter[:12]}@{w}x{h}"
    ctx = ctx_for(browser, w, h, "NEET")
    page = ctx.new_page()
    errs, got = [], {}
    page.on("pageerror", lambda e: errs.append(str(e)[:200]))

    def on_resp(r):
        if r.url.endswith("/api/rf/sessions") and r.request.method == "POST":
            try:
                got["body"] = r.json()
                got["req"] = r.request.post_data
            except Exception:
                pass
    page.on("response", on_resp)
    try:
        p3.lobby(page)
        page.click('[data-testid="rf-start-button"]')
        p3.tid(page, "rf-scope-tabs").wait_for(timeout=20000)
        page.click(f'[data-testid="rf-scope-tab-{tab}"]')
        page.wait_for_timeout(1000)
        slug = chapter.lower().replace(" ", "-")
        page.locator(f'[data-testid="rf-scope-chapter-{slug}"]:visible').first.click()
        page.wait_for_timeout(600)
        page.locator('[data-testid="rf-scope-done"]:visible').first.click()
        page.wait_for_timeout(800)
        if not vis(page, "rf-option-0") and vis(page, "rf-scope-done"):
            page.locator('[data-testid="rf-scope-done"]:visible').first.click()
        p3.tid(page, "rf-option-0").wait_for(timeout=40000)
        cards = got["body"]["cards"]
        print(tag, "request:", got.get("req"), "cards:", len(cards))
        check(f"{tag}: all dealt cards are sourced wcf-", all(c["id"].startswith("wcf-") for c in cards), str([c["id"][:8] for c in cards][:5]))
        check(f"{tag}: dealt chapter is {chapter}", all(c["chapter"] == chapter for c in cards))
        seen_pic = seen_reveal = False
        for i, c in enumerate(cards[:max_cards]):
            page.wait_for_timeout(600)
            cnt = page.locator('[data-testid="rf-card-counter"]:visible').first.inner_text()
            if not cnt.startswith(f"Card {i + 1} ") and not cnt.startswith(f"{i + 1} "):
                print(f"  NOTE {tag} #{i}: counter says {cnt}", flush=True)
            d = c.get("diagram") or {}
            pic = d.get("kind") == "picture"
            check(f"{tag} #{i}: no feedback/reveal before answering", not vis(page, "rf-feedback-reveal") and not vis(page, "rf-feedback-source"))
            if pic:
                page.wait_for_timeout(1500)
                p3.tid(page, "rf-card-diagram-image").wait_for(timeout=15000)
                img = bb(page, "rf-card-diagram-image")
                loaded = page.evaluate("""() => { const el = document.querySelector('[data-testid="rf-card-diagram-image"]');
                    const im = el && el.querySelector('img'); return im ? [im.complete, im.naturalWidth] : null; }""")
                target = d.get("target")
                letters = vis(page, "rf-card-diagram-letters") if d["picture"].get("marks") else True
                check(f"{tag} #{i}: picture shown {d['picture']['id'][-10:]} target={target}", img and img["height"] > 40 and letters, f"img={img} loaded={loaded}")
                if target:
                    check(f"{tag} #{i}: LABEL header", (page.locator('[data-testid="rf-card-diagram-target"]:visible').first.inner_text().strip() == f"LABEL {target}"))
                    check(f"{tag} #{i}: letter circle {target}", vis(page, f"rf-card-diagram-letter-{target.lower()}") or page.locator(f'[data-testid="rf-card-diagram-letter-{target.lower()}"]').count() > 0)
                check(f"{tag} #{i}: credit line", vis(page, "rf-card-diagram-credit"))
                o = [bb(page, f"rf-option-{k}") for k in range(4)]
                inside = all(b and b["y"] + b["height"] <= h + 0.5 and b["x"] >= 0 and b["x"] + b["width"] <= w + 0.5 for b in o)
                nb = bb(page, "rf-next-button")
                check(f"{tag} #{i}: 4 options fit on screen", inside, f"bottoms={[round(b['y'] + b['height']) for b in o if b]} next={nb and round(nb['y'] + nb['height'])}")
                if target:
                    check(f"{tag} #{i}: options 2x2", abs(o[0]["y"] - o[1]["y"]) < 2 and o[2]["y"] > o[0]["y"] + 10, f"{[(round(b['x']), round(b['y'])) for b in o]}")
                if not seen_pic:
                    page.screenshot(path=str(OUT / f"pic_{w}_{chapter[:6]}.jpeg"), quality=40, type="jpeg")
                    page.click('[data-testid="rf-card-diagram-open"]')
                    page.wait_for_timeout(1200)
                    big = vis(page, "rf-card-diagram-big")
                    bigbb = bb(page, "rf-card-diagram-big-image")
                    check(f"{tag}: tap opens large picture", big, str(bigbb))
                    page.screenshot(path=str(OUT / f"big_{w}_{chapter[:6]}.jpeg"), quality=40, type="jpeg")
                    page.locator('[data-testid="rf-card-diagram-big"]').first.click(position={"x": 10, "y": 10})
                    page.wait_for_timeout(900)
                    check(f"{tag}: tap closes large picture", not vis(page, "rf-card-diagram-big"))
                seen_pic = True
            wrong = (c["answer"] + 1) % 4  # wrong answers stay 2.4 s before the auto-advance (correct: 1 s)
            page.locator(f'[data-testid="rf-option-{wrong}"]:visible').first.click()
            page.wait_for_timeout(500)
            src = page.locator('[data-testid="rf-feedback-source"]:visible')
            txt = src.first.inner_text() if src.count() else ""
            check(f"{tag} #{i}: Source line after answering", txt.startswith("Source:") and c["source"]["credit"] in txt, txt[:80])
            if c.get("reveal"):
                p3.tid(page, "rf-feedback-reveal-image").wait_for(timeout=1700)
                rb = bb(page, "rf-feedback-reveal-image")
                check(f"{tag} #{i}: reveal picture after answering", rb and rb["height"] > 40, str(rb))
                if not seen_reveal:
                    page.screenshot(path=str(OUT / f"reveal_{w}_{chapter[:6]}.jpeg"), quality=40, type="jpeg")
                seen_reveal = True
            sw = page.evaluate("() => [document.documentElement.scrollWidth, document.body.scrollWidth]")
            if max(sw) > w + 1:
                check(f"{tag} #{i}: no horizontal overflow", False, str(sw))
            if i == max_cards - 1:
                break
            for _ in range(20):
                if page.locator('[data-testid="rf-card-counter"]:visible').first.inner_text().split(" of ")[0].split(" / ")[0].replace("Card ", "") == str(i + 2):
                    break
                page.wait_for_timeout(250)
        # finish the rest quickly with skips
        for _ in range(len(cards) * 3):
            if vis(page, "rf-summary"):
                break
            sk = page.locator('[data-testid="rf-skip-button"]:visible')
            if sk.count() and sk.first.is_enabled():
                sk.first.click()
            page.wait_for_timeout(700)
        p3.tid(page, "rf-summary").wait_for(timeout=30000)
        page.wait_for_timeout(1500)
        page.click('[data-testid="rf-review-missed"]')
        page.wait_for_timeout(1500)
        missed = cards[0]
        s = page.locator(f'[data-testid="rf-review-{missed["id"]}-source"]')
        check(f"{tag}: review shows source line", s.count() > 0 and missed["source"]["credit"] in s.first.inner_text())
        rv = [c for c in cards[:max_cards] if c.get("reveal")]
        if rv:
            r = page.locator(f'[data-testid="rf-review-{rv[0]["id"]}-reveal-image"]')
            check(f"{tag}: review shows reveal picture", r.count() > 0)
            r.first.scroll_into_view_if_needed()
            page.wait_for_timeout(800)
            page.screenshot(path=str(OUT / f"review_{w}_{chapter[:6]}.jpeg"), quality=40, type="jpeg")
        check(f"{tag}: no page errors", not errs, str(errs[:3]))
    except Exception as e:
        check(f"{tag}: run", False, repr(e)[:300])
        page.screenshot(path=str(OUT / f"err_{w}_{chapter[:6]}.jpeg"), quality=40, type="jpeg")
    finally:
        ctx.close()


def jee_round(browser, w, h):
    tag = f"JEE@{w}"
    ctx = ctx_for(browser, w, h, "JEE")
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    try:
        p3.lobby(page)
        page.click('[data-testid="rf-start-button"]')
        p3.tid(page, "rf-scope-tabs").wait_for(timeout=20000)
        page.locator('[data-testid^="rf-scope-chapter-"]:visible').first.click()
        page.wait_for_timeout(500)
        page.locator('[data-testid="rf-scope-done"]:visible').first.click()
        p3.tid(page, "rf-option-0").wait_for(timeout=40000)
        page.click('[data-testid="rf-option-0"]')
        page.wait_for_timeout(350)  # a right answer moves on after 1 s: look before that
        check(f"{tag}: feedback shown", vis(page, "rf-feedback"))
        check(f"{tag}: no source/reveal on JEE card", not vis(page, "rf-feedback-source") and not vis(page, "rf-feedback-reveal"))
        ex = page.locator('[data-testid="rf-session-exam"]:visible').first.inner_text()
        check(f"{tag}: JEE round label", "JEE" in ex, ex)
        page.screenshot(path=str(OUT / f"jee_{w}.jpeg"), quality=40, type="jpeg")
        check(f"{tag}: no page errors", not errs, str(errs[:3]))
    except Exception as e:
        check(f"{tag}: run", False, repr(e)[:300])
    finally:
        ctx.close()


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGTERM, lambda *a: (_ for _ in ()).throw(KeyboardInterrupt()))
    approve = "noapprove" not in sys.argv
    try:
        if approve:
            DB.wc_factory_batches.update_one({"_id": "pilot-1"}, {"$set": {"approved": True}})
            print("pilot-1 approved temporarily; waiting 35 s", flush=True)
            time.sleep(35)
        with sync_playwright() as p:
            b = p.chromium.launch()
            run_round(b, 390, 844, "botany", "Morphology of Flowering Plants")
            run_round(b, 340, 720, "botany", "Morphology of Flowering Plants")
            run_round(b, 390, 844, "zoology", "Breathing and Exchange of Gases", 10)
            run_round(b, 340, 720, "zoology", "Breathing and Exchange of Gases", 10)
            jee_round(b, 390, 844)
            b.close()
    finally:
        if approve:
            DB.wc_factory_batches.update_one({"_id": "pilot-1"}, {"$set": {"approved": False}})
            print("pilot-1 restored approved=False", DB.wc_factory_batches.find_one({"_id": "pilot-1"})["approved"], flush=True)
    print(f"RESULT {sum(ok for _, ok in res)}/{len(res)} passed")
    for n, ok in res:
        if not ok:
            print("  FAILED:", n)
    sys.exit(1 if any(not ok for _, ok in res) else 0)  # a failed check fails the suite
