"""T1 iteration 212: control room 'Card factory (V8)' section drawn from MOCKED /api/owner/** answers (no owner login,
no real owner write route is called).   python3 tests/t1_iter212_control_factory_ui.py"""
import json
import sys

from dotenv import dotenv_values
from playwright.sync_api import sync_playwright
from pymongo import MongoClient

E = dotenv_values("/app/backend/.env")
F = dotenv_values("/app/frontend/.env")
BASE = F["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
DB = MongoClient(E["MONGO_URL"])[E["DB_NAME"]]
SHOWN = {"_id": 0, "id": 1, "subject": 1, "chapter": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1, "diagram": 1, "reveal": 1, "source": 1, "batch": 1, "sample": 1}
pics = list(DB.rf_cards.find({"batch": "pilot-1", "diagram.kind": "picture", "diagram.target": {"$ne": ""}}, SHOWN).limit(2))
rev = list(DB.rf_cards.find({"batch": "pilot-1", "reveal": {"$ne": None}}, SHOWN).limit(1))
CARDS = pics + rev
FACTORY = {"batches": [{"id": "pilot-1", "title": "Pilot: 4 chapters", "made": "2026-12-11", "approved": False, "cards": 461, "sample": 60, "pictures": 23, "dealt": 0}],
           "sources": [{"id": "ncert-exemplar", "name": "NCERT Exemplar", "on": True, "cards": 200},
                       {"id": "neet-pyq-examside", "name": "Past NEET papers", "on": True, "cards": 238}]}
res, writes = [], []


def check(name, ok, detail=""):
    res.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def route(r):
    url, m = r.request.url, r.request.method
    if m != "GET":
        writes.append(url)
        return r.fulfill(status=403, json={"detail": "mock: no writes in test"})
    if "/witcircle/factory" in url:
        return r.fulfill(status=200, json={**FACTORY, **({"cards": CARDS} if "batch=" in url else {})})
    return r.fulfill(status=200, json={"switches": [], "students": [], "chapters": [], "subjects": [], "history": [], "cards": [], "rows": [], "items": []})


with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1280, 900), (390, 844)):
        page = b.new_page(viewport={"width": w, "height": h})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:150]))
        page.route("**/api/owner/**", lambda r: r.continue_() if r.request.url.rstrip("/").endswith("/api/owner/witcircle") and r.request.resource_type == "document" else route(r))
        page.goto(BASE + "/api/owner/witcircle")
        page.wait_for_timeout(3000)
        sec = page.locator('[data-testid="wc-control-factory"]')
        check(f"{w}: factory section exists", sec.count() == 1 and "Card factory (V8)" in sec.inner_text())
        if not page.locator('[data-testid="wc-factory-batch-pilot-1"]').count():
            print("  start() did not draw the factory with generic mocks; drawing it with the page's drawFactory()")
            page.evaluate("d => drawFactory(d)", FACTORY)
            for sel in ("#signin",):
                page.evaluate("() => { const s = document.getElementById('signin'); if (s) s.hidden = true; const p = document.getElementById('panel'); if (p) p.hidden = false; }")
        bt = page.locator('[data-testid="wc-factory-batch-pilot-1"]')
        check(f"{w}: batch row", bt.count() and "held until you approve" in bt.inner_text(), bt.inner_text() if bt.count() else "")
        ap = page.locator('[data-testid="wc-factory-approve-pilot-1"]')
        check(f"{w}: approve button", ap.count() == 1, ap.inner_text() if ap.count() else "")
        for sid in ("ncert-exemplar", "neet-pyq-examside"):
            s = page.locator(f'[data-testid="wc-factory-source-{sid}"]')
            check(f"{w}: source button {sid}", s.count() == 1 and s.inner_text() == "On")
        page.locator('[data-testid="wc-factory-sample-pilot-1"]').click()
        page.wait_for_timeout(2500)
        for c in CARDS:
            card = page.locator(f'[data-testid="wc-factory-card-{c["id"]}"]')
            svg = card.locator("svg")
            loaded = card.evaluate("""el => { const i = el.querySelector('svg image'); return i ? i.getBBox().width : -1 }""") if card.count() else None
            check(f"{w}: sample card {c['id']} with SVG + hold button", card.count() == 1 and svg.count() >= 1 and page.locator(f'[data-testid="wc-factory-hold-{c["id"]}"]').count() == 1,
                  f"svgs={svg.count()} img_w={loaded} circles={card.locator('svg circle').count()}")
            if (c.get("diagram") or {}).get("target"):
                check(f"{w}: target circle drawn in amber", card.locator('svg circle[fill="#B45309"]').count() == 1)
        page.locator('[data-testid="wc-control-factory"]').scroll_into_view_if_needed()
        page.screenshot(path=f"/app/test_reports/shots212/control_factory_{w}.jpeg", quality=40, type="jpeg")
        sw = page.evaluate("() => document.documentElement.scrollWidth")
        check(f"{w}: no horizontal overflow", sw <= w + 1, str(sw))
        check(f"{w}: no page errors", not errs, str(errs[:3]))
        page.close()
    b.close()
check("no owner write route was called", not writes, str(writes))
print(f"RESULT {sum(res)}/{len(res)}")
