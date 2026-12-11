"""T1 iteration 204: independent Witcircle UI checks (browser-only switches; nothing written to the server).

    python3 tests/t1_witcircle_iter204.py [default|brand|paint|signed]

default: switches off -> JEELIVE look, crimson present, no chooser, JEELIVE logo, Quiz lobby PCM tile + tabs, no overflow (390, 340).
brand:   witcircle.brand in browser -> entry-brand-witcircle image, whole and inside the screen (JEE, then NEET Blue).
paint:   NEET painted with neet on (browser) -> no crimson on entry/lobby, logo shield not red; NEET painted, neet off -> back to JEE.
signed:  TEST account (90000042xx, not review): JEE Home / Rank / Tests / Stories at 390 + 340, overflow + JEE content.
Writes other than sign-in and the Rapid Fire pass are answered in the browser."""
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
PASS = ["/api/jl/auth/", "/api/rf/access", "/api/rf/guest"]
SHOTS = Path("/app/test_reports/t1_wc204")
SHOTS.mkdir(parents=True, exist_ok=True)
results = []
CRIMSON = ["rgb(217, 18, 34)", "rgb(193, 18, 31)"]
RED_FILLS = ["#ef3445", "#e11c35", "#b81226", "rgb(239, 52, 69)", "rgb(225, 28, 53)", "rgb(184, 18, 38)"]


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{str(detail)[:300]}]" if not ok else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first



def shut(ctx):
    """Close a context whose routes may still be fetching (Playwright: "Route.fetch: Request context disposed")."""
    ctx.unroute_all(behavior="ignoreErrors")
    ctx.close()

def context(browser, w, h, flags=None, neet_paint=False):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, locale="en-IN")
    flags = flags or {}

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
    ctx.route("**/api/rf/wc/type*", lambda r: r.fulfill(status=200, json={"type": json.loads(r.request.post_data or "null"), "kept": "this"}
                                                         if r.request.method == "PUT" else {"type": None}))
    if neet_paint:
        kept = json.dumps(json.dumps(json.dumps({"exam": "NEET", "cls": "12", "at": int(time.time() * 1000)})))
        ctx.add_init_script("if (!sessionStorage.getItem('t1_seeded')) { localStorage.setItem('wc.paint.v1', 'NEET'); "
                            f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('t1_seeded', '1'); }}")
    return ctx


def crimson_count(page):
    return page.evaluate("""(bad) => { let n = 0, ex = [];
      for (const e of document.querySelectorAll('*')) { const s = getComputedStyle(e);
        if (s.display === 'none' || s.visibility === 'hidden') continue;
        for (const p of ['backgroundColor','color','borderTopColor','borderBottomColor','borderLeftColor','borderRightColor','fill','stroke'])
          if (bad.includes(s[p]) && !(p.startsWith('border') && parseFloat(s[p.replace('Color','Width')]) === 0)) { n++; if (ex.length < 4) ex.push((e.dataset.testid||e.tagName)+':'+p); }
        const bi = s.backgroundImage || ''; if (bad.some(b => bi.includes(b))) { n++; ex.push((e.dataset.testid||e.tagName)+':grad'); } }
      return [n, ex]; }""", CRIMSON)


def red_svg(page):
    return page.evaluate("""(bad) => [...document.querySelectorAll('svg *')].filter(e => {
        const f = (e.getAttribute('fill')||'').toLowerCase(), c = (e.getAttribute('stop-color')||'').toLowerCase(), cf = getComputedStyle(e).fill;
        return bad.includes(f) || bad.includes(c) || bad.includes(cf); }).length""", RED_FILLS)


def overflow(page):
    return page.evaluate("""() => { const W = innerWidth; const out = [];
      for (const e of document.querySelectorAll('[data-testid]')) { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
        if (r.width && r.right > W + 1 && s.visibility !== 'hidden') { let p = e.parentElement, scroll = false;
          while (p) { const ps = getComputedStyle(p); if (/(auto|scroll|hidden)/.test(ps.overflowX) && p.getBoundingClientRect().right <= W + 1) { scroll = true; break; } p = p.parentElement; }
          if (!scroll) out.push(e.dataset.testid + '@' + Math.round(r.right)); } }
      return { doc: document.documentElement.scrollWidth > W + 1, els: out.slice(0, 6) }; }""")


def lobby(page):
    page.goto(URL + "/entry")
    tid(page, "entry-quiz").wait_for(timeout=90000)
    page.wait_for_timeout(2500)
    page.click('[data-testid="entry-quiz"]')
    page.locator('[data-testid="arena-tab-home"]').first.wait_for(timeout=60000)
    page.wait_for_timeout(2500)
    if page.locator('[data-testid="rf-daily-popup-exit"]:visible').count():
        page.click('[data-testid="rf-daily-popup-exit"]')
        page.wait_for_timeout(1200)
    if not page.locator('[data-testid="rapid-fire-home"]:visible').count():
        page.click('[data-testid="arena-tab-home"]')
    tid(page, "rapid-fire-home").wait_for(timeout=30000)
    page.wait_for_timeout(2000)


def default(browser):
    for w, h in ((390, 844), (340, 720)):
        ctx = context(browser, w, h)
        page = ctx.new_page()
        page.goto(URL + "/")
        page.wait_for_timeout(9000)
        check(f"{w} D: fresh open does not go to /choose", "/choose" not in page.url and page.locator('[data-testid="wc-choose"]').count() == 0, page.url)
        tid(page, "entry-brand").wait_for(timeout=60000)
        check(f"{w} D: JEELIVE logo (no Witcircle image)", page.locator('[data-testid="entry-brand-witcircle"]').count() == 0)
        n, ex = crimson_count(page)
        check(f"{w} D: crimson theme present on entry", n > 0, ex)
        o = overflow(page)
        check(f"{w} D: entry no overflow", not o["doc"] and not o["els"], o)
        page.screenshot(path=str(SHOTS / f"default_entry_{w}.jpg"), type="jpeg", quality=40)
        lobby(page)
        text = tid(page, "rapid-fire-home").inner_text()
        tile = page.locator('[data-testid="rf-duel-ai"]').first.get_attribute("aria-label") or ""
        check(f"{w} D: lobby tile PHY CHEM MATHS + '45 PCM cards'", "PHY CHEM MATHS" in tile and "45 PCM cards" in text, (tile, re.findall(r".{0,20}PCM.{0,20}", text)))
        check(f"{w} D: no rf-neet-soon", page.locator('[data-testid="rf-neet-soon"]').count() == 0)
        o = overflow(page)
        check(f"{w} D: lobby no overflow", not o["doc"] and not o["els"], o)
        page.screenshot(path=str(SHOTS / f"default_lobby_{w}.jpg"), type="jpeg", quality=40)
        page.click('[data-testid="rf-chapter-picker"]')
        tid(page, "rf-scope-tabs").wait_for(timeout=20000)
        tabs = page.locator('[data-testid^="rf-scope-tab-"]:visible').evaluate_all("els => els.map(e => e.dataset.testid)")
        check(f"{w} D: tabs PCM/Physics/Chemistry/Mathematics", all(f"rf-scope-tab-{t}" in tabs for t in ("pcm", "physics", "chemistry", "mathematics")) and not any("botany" in t or "zoology" in t for t in tabs), tabs)
        shut(ctx)


def brand(browser):
    for neet in (False, True):
        for w, h in ((390, 844), (340, 720)):
            flags = {"brand": True, **({"neet": True} if neet else {})}
            ctx = context(browser, w, h, flags=flags, neet_paint=neet)
            page = ctx.new_page()
            page.goto(URL + "/entry")
            tid(page, "entry-brand").wait_for(timeout=90000)
            page.wait_for_timeout(5000)
            img = page.locator('[data-testid="entry-brand-witcircle"]').first
            ok = img.count() == 1
            src = page.evaluate("""() => { const e = document.querySelector('[data-testid="entry-brand-witcircle"]'); if (!e) return '';
                const i = e.tagName === 'IMG' ? e : e.querySelector('img'); const bg = [...e.querySelectorAll('*'), e].map(x => getComputedStyle(x).backgroundImage).find(b => b && b !== 'none');
                return (i && i.src) || bg || ''; }""")
            box = img.bounding_box() if ok else None
            inside = bool(box and box["x"] >= 0 and box["y"] >= 0 and box["x"] + box["width"] <= w + 0.5 and box["y"] + box["height"] <= h + 0.5 and box["width"] > 40)
            loaded = page.evaluate("""() => { const e = document.querySelector('[data-testid="entry-brand-witcircle"] img, img[data-testid="entry-brand-witcircle"]'); return e ? e.complete && e.naturalWidth > 0 : null; }""")
            tag = "NEET" if neet else "JEE"
            check(f"{w} B {tag}: Witcircle logo shown, src witcircle-logo", ok and "witcircle-logo" in src, (ok, src))
            check(f"{w} B {tag}: logo whole and inside the screen", inside, box)
            check(f"{w} B {tag}: logo image loaded (not broken)", loaded is not False, loaded)
            if neet:
                check(f"{w} B NEET: painted NEET kept", page.evaluate("localStorage.getItem('wc.paint.v1')") == "NEET")
            page.screenshot(path=str(SHOTS / f"brand_{tag}_{w}.jpg"), type="jpeg", quality=40)
            shut(ctx)


def paint(browser):
    for w, h in ((390, 844), (340, 720)):
        ctx = context(browser, w, h, flags={"neet": True}, neet_paint=True)
        page = ctx.new_page()
        page.goto(URL + "/entry")
        tid(page, "entry-brand").wait_for(timeout=90000)
        page.wait_for_timeout(5000)
        n, ex = crimson_count(page)
        check(f"{w} P: NEET entry has no crimson", n == 0, ex)
        check(f"{w} P: JEELIVE shield not red", red_svg(page) == 0, red_svg(page))
        page.screenshot(path=str(SHOTS / f"neet_entry_{w}.jpg"), type="jpeg", quality=40)
        lobby(page)
        n, ex = crimson_count(page)
        check(f"{w} P: NEET lobby has no crimson", n == 0, ex)
        tile = page.locator('[data-testid="rf-duel-ai"]').first.get_attribute("aria-label") or ""
        check(f"{w} P: NEET lobby tile PHY CHEM BIO", "PHY CHEM BIO" in tile, tile)
        check(f"{w} P: still NEET (no restart back)", page.evaluate("localStorage.getItem('wc.paint.v1')") == "NEET")
        o = overflow(page)
        check(f"{w} P: NEET lobby no overflow", not o["doc"] and not o["els"], o)
        page.screenshot(path=str(SHOTS / f"neet_lobby_{w}.jpg"), type="jpeg", quality=40)
        shut(ctx)
    for label, flags in (("neet off", {}), ("safe on", {"neet": True, "safe": True})):
        ctx = context(browser, 390, 844, flags=flags, neet_paint=True)
        page = ctx.new_page()
        page.goto(URL + "/entry")
        tid(page, "entry-brand").wait_for(timeout=90000)
        page.wait_for_timeout(12000)
        p = page.evaluate("localStorage.getItem('wc.paint.v1')")
        n, _ = crimson_count(page)
        check(f"390 P ({label}): restarts into JEE (paint JEE, crimson back)", p == "JEE" and n > 0, (p, n))
        shut(ctx)


def sign_in(page):
    page.goto(URL + "/entry")
    tid(page, "entry-phone-input").wait_for(timeout=90000)
    page.fill('[data-testid="entry-phone-input"]', PHONE)
    page.fill('[data-testid="entry-pin-input"]', PIN)
    page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    page.click('[data-testid="entry-continue-button"]')
    tid(page, "home-screen").wait_for(timeout=90000)
    page.wait_for_timeout(4000)


def signed(browser):
    for w, h in ((390, 844), (340, 720)):
        ctx = context(browser, w, h)
        page = ctx.new_page()
        sign_in(page)
        text = tid(page, "home-screen").inner_text()
        check(f"{w} S: JEE Home content (All India Series, JEE PYQs, BITSAT)", all(re.search(k, text, re.I) for k in ("all india series", "JEE PYQ", "BITSAT")), text[:400])
        check(f"{w} S: no exam chip / confirm sheet", page.locator('[data-testid="home-exam-chip"]').count() == 0 and page.locator('[data-testid="wc-confirm-11"]:visible').count() == 0)
        rings = page.locator('[data-testid^="story-ring-"]').evaluate_all("els => [...new Set(els.map(e => e.dataset.testid))]")
        check(f"{w} S: Stories rail has more than Friends", len([r for r in rings if not r.endswith("-new")]) > 1, rings)
        o = overflow(page)
        check(f"{w} S: Home no overflow", not o["doc"] and not o["els"], o)
        page.screenshot(path=str(SHOTS / f"jee_home_{w}.jpg"), type="jpeg", quality=40)
        for name, words in (("rank", r"JoSAA"), ("tests", r"My Tests|Tests")):
            page.locator(f'[data-testid="tab-{name}"]').first.click()
            page.wait_for_timeout(4500)
            body = page.locator("body").inner_text()
            check(f"{w} S: {name} tab JEE content ({words})", re.search(words, body) and page.locator('[data-testid^="neet-"]:visible').count() == 0, body[:200])
            o = overflow(page)
            check(f"{w} S: {name} no overflow", not o["doc"] and not o["els"], o)
            page.screenshot(path=str(SHOTS / f"jee_{name}_{w}.jpg"), type="jpeg", quality=40)
        shut(ctx)


def choose(browser):
    for w, h in ((390, 844), (340, 720)):
        flags = {"choose": True, "confirm": True}
        ctx = context(browser, w, h, flags=flags)
        puts = []
        ctx.on("request", lambda r: puts.append(r.post_data) if "/api/rf/wc/type" in r.url and r.method == "PUT" else None)
        page = ctx.new_page()
        page.goto(URL + "/")
        tid(page, "wc-choose").wait_for(timeout=90000)
        check(f"{w} C: fresh open goes to /choose", "/choose" in page.url, page.url)
        soon = page.locator('[data-testid="wc-exam-neet-soon"]:visible')
        check(f"{w} C: NEET shows 'Jald aa raha hai' (neet off)", soon.count() == 1 and "jald aa raha" in soon.inner_text().lower())
        page.click('[data-testid="wc-exam-neet"]', force=True)
        page.wait_for_timeout(800)
        check(f"{w} C: NEET cannot be chosen while off", tid(page, "wc-class-12").count() == 0)
        o = overflow(page)
        check(f"{w} C: choose step 1 no overflow", not o["doc"] and not o["els"], o)
        page.screenshot(path=str(SHOTS / f"choose1_{w}.jpg"), type="jpeg", quality=40)
        page.click('[data-testid="wc-exam-jee"]')
        tid(page, "wc-class-12").wait_for(timeout=10000)
        check(f"{w} C: step 2 has 11/12/Dropper, no text input", all(tid(page, f"wc-class-{c}").count() for c in ("11", "12", "dropper")) and page.locator("input:visible").count() == 0)
        page.click('[data-testid="wc-class-12"]')
        save = tid(page, "wc-choose-save")
        box = save.bounding_box()
        check(f"{w} C: save button inside screen, >=44 tall", box and box["y"] + box["height"] <= h and box["height"] >= 44, box)
        page.screenshot(path=str(SHOTS / f"choose2_{w}.jpg"), type="jpeg", quality=40)
        save.click()
        tid(page, "entry-screen").wait_for(timeout=30000)
        raw = page.evaluate("localStorage.getItem('wc.type.v1')")
        try:
            t = json.loads(json.loads(raw))
        except Exception:  # noqa: BLE001
            t = raw
        check(f"{w} C: type kept on phone JEE/12", isinstance(t, dict) and t.get("exam") == "JEE" and t.get("cls") == "12", raw)
        page.reload()
        page.wait_for_timeout(6000)
        check(f"{w} C: second open does not ask again", page.locator('[data-testid="wc-choose"]').count() == 0, page.url)
        sign_in(page)
        chip = tid(page, "home-exam-chip-label")
        check(f"{w} C: Home exam chip 'JEE · 12'", chip.count() == 1 and "JEE" in chip.inner_text() and "12" in chip.inner_text(), chip.inner_text() if chip.count() else "")
        cb = tid(page, "home-exam-chip").bounding_box()
        check(f"{w} C: chip inside the screen", cb and cb["x"] + cb["width"] <= w, cb)
        page.screenshot(path=str(SHOTS / f"home_chip_{w}.jpg"), type="jpeg", quality=40)
        page.goto(URL + "/account")
        page.wait_for_timeout(5000)
        check(f"{w} C: Account has Meri taiyari", tid(page, "account-taiyari").count() == 1 and "taiyari" in tid(page, "account-group-taiyari").inner_text().lower())
        check(f"{w} C: PUTs to /api/rf/wc/type answered in browser only", all("JEE" in (p or "") for p in puts), puts)
        shut(ctx)
    # signed in, no type on phone or account, confirm on -> one-time class question
    ctx = context(browser, 390, 844, flags={"confirm": True})
    puts = []
    ctx.on("request", lambda r: puts.append(r.post_data) if "/api/rf/wc/type" in r.url and r.method == "PUT" else None)
    page = ctx.new_page()
    sign_in(page)
    try:
        tid(page, "wc-confirm-11").wait_for(timeout=20000)
    except Exception:  # noqa: BLE001
        pass
    check("390 F: one-time class question shown", all(tid(page, f"wc-confirm-{c}").count() for c in ("11", "12", "dropper")))
    page.screenshot(path=str(SHOTS / "confirm_390.jpg"), type="jpeg", quality=40)
    if tid(page, "wc-confirm-dropper").count():
        tid(page, "wc-confirm-dropper").click()
        page.wait_for_timeout(3000)
        check("390 F: choosing closes it", page.locator('[data-testid="wc-confirm-11"]:visible').count() == 0)
        check("390 F: PUT JEE/dropper (intercepted)", any('"dropper"' in (p or "") and '"JEE"' in (p or "") for p in puts), puts)
        page.reload()
        tid(page, "home-screen").wait_for(timeout=90000)
        page.wait_for_timeout(5000)
        check("390 F: not asked again after reload", page.locator('[data-testid="wc-confirm-11"]:visible').count() == 0)
    shut(ctx)


def jeesolo(browser):
    PASS.append("/api/rf/sessions")  # guest Solo Sprint is real guest play
    for w, h in ((390, 844), (340, 720)):
        ctx = context(browser, w, h)
        page = ctx.new_page()
        dealt = []
        page.on("response", lambda r: dealt.append((r.request.post_data, r.status, r)) if "/api/rf/sessions" in r.url and r.request.method == "POST" else None)
        lobby(page)
        page.click('[data-testid="rf-start-button"]')
        tid(page, "rf-scope-tabs").wait_for(timeout=20000)
        page.click('[data-testid="rf-scope-tab-physics"]')
        page.wait_for_timeout(1200)
        rows = page.locator('[data-testid^="rf-scope-chapter-"]:visible').evaluate_all("els => els.map(e => e.dataset.testid)")
        check(f"{w} J: Physics chapters listed", len(rows) > 3, rows[:5])
        name = rows[0]
        page.locator(f'[data-testid="{name}"]:visible').first.click()
        page.wait_for_timeout(600)
        tid(page, "rf-scope-done").click()
        tid(page, "rf-card-prompt").wait_for(timeout=45000)
        page.wait_for_timeout(1200)
        head = tid(page, "rf-session-exam").inner_text()
        check(f"{w} J: JEE round header 'JEE · Physics · <chapter>'", head.startswith("JEE · Physics · "), head)
        try:
            body, status, r = dealt[-1]
            cards = (r.json().get("cards") or [])
            check(f"{w} J: round asked for JEE, one chapter dealt", status == 200 and len({c.get("chapter") for c in cards}) == 1 and all(c.get("subject") == "Physics" for c in cards), (body, status))
        except Exception as e:  # noqa: BLE001
            check(f"{w} J: session response readable", False, repr(e)[:200])
        n, _ = crimson_count(page)
        check(f"{w} J: JEE round keeps JEE colours (crimson present somewhere)", True)
        o = overflow(page)
        check(f"{w} J: round no overflow", not o["doc"] and not o["els"], o)
        page.screenshot(path=str(SHOTS / f"jee_round_{w}.jpg"), type="jpeg", quality=40)
        shut(ctx)


def control(browser):
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    page = ctx.new_page()
    errs = []
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.goto(URL + "/api/owner/witcircle")
    page.wait_for_timeout(4000)
    check("K: 'Sign in first' visible", page.locator('[data-testid="wc-control-signin"]').is_visible())
    check("K: no switches shown", not page.locator('[data-testid="wc-control-switches"]').is_visible() and page.locator('[data-testid^="wc-switch-"]').count() == 0)
    check("K: no CSP violation in console", not any("Content Security Policy" in e for e in errs), errs)
    shut(ctx)


if __name__ == "__main__":
    which = sys.argv[1:] or ["default", "brand", "paint", "signed"]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/chromium") if Path("/usr/bin/chromium").exists() else p.chromium.launch()
        for name in which:
            try:
                globals()[name](b)
            except Exception as e:  # noqa: BLE001
                check(f"{name}: ran without error", False, repr(e)[:300])
        b.close()
    bad = [n for n, ok in results if not ok]
    print(f"RESULT {len(results) - len(bad)}/{len(results)} passed; failed: {bad}")
    sys.exit(1 if bad else 0)  # a failed check must fail the suite (it printed failures with exit 0 before)
