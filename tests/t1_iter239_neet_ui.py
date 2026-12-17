"""T1 iteration 239 UI: NEET 5 college tools at 390x844 / 340x720 (state picker, state-rank box gap, compare rows,
J&K label), JEE Cut off + Target + Compare regression. Read-only (no writes).  python3 tests/t1_iter239_neet_ui.py [probe|neet|jee]"""
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv("/app/frontend/.env")
URL = os.environ["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
OUT = Path("/app/test_reports/shots239")
OUT.mkdir(parents=True, exist_ok=True)
res = []


def check(name, ok, detail=""):
    res.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def tid(page, t):
    return page.locator(f'[data-testid="{t}"]:visible').first


def ctx_for(browser, w, h, paint):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, locale="en-IN")
    kept = json.dumps(json.dumps(json.dumps({"exam": paint, "cls": "12", "at": int(time.time() * 1000)})))
    ctx.add_init_script("if (!sessionStorage.getItem('wc_seeded')) { localStorage.setItem('wc.paint.v1', '" + paint + "'); "
                        f"localStorage.setItem('wc.type.v1', {kept}); sessionStorage.setItem('wc_seeded', '1'); }}")
    return ctx


def shot(page, name):
    page.screenshot(path=str(OUT / f"{name}.jpeg"), quality=40, type="jpeg", full_page=False)


def open_rank(page):
    page.goto(URL + "/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(5000)
    phone = page.locator("input[placeholder='Mobile number']")
    if phone.count():
        phone.first.fill("7004186276")
        tid(page, "entry-pin-input").fill("5524")
        page.get_by_text("Sign in", exact=True).last.click()
        page.wait_for_timeout(7000)
    page.goto(URL + "/rank", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(6000)


def tool(page, key):
    tid(page, f"rank-tool-{key}").click()
    page.wait_for_timeout(1200)


def pick_state(page, prefix, name):
    if tid(page, f"{prefix}-state").inner_text().strip() == name:
        return
    tid(page, f"{prefix}-state").click()
    page.wait_for_timeout(600)
    sheet = tid(page, f"{prefix}-state-sheet")
    sheet.locator("input").first.fill(name)
    page.wait_for_timeout(500)
    sheet.get_by_text(name, exact=True).first.click()
    page.wait_for_timeout(600)


def pick_college(page, sheet_id, query, title):
    sheet = tid(page, sheet_id)
    sheet.locator("input").first.fill(query)
    page.wait_for_timeout(600)
    sheet.get_by_text(title, exact=True).first.click()
    page.wait_for_timeout(600)


def overflow(page, testid):
    return page.evaluate("""(t) => { const els = [...document.querySelectorAll(`[data-testid="${t}"]`)].filter(e => e.offsetParent);
      const e = els[0]; if (!e) return null; const r = e.getBoundingClientRect();
      const texts = [...e.querySelectorAll('div[dir], div')].filter(d => d.childElementCount === 0 && d.textContent.trim());
      return { w: r.width, h: r.height, x: r.x, right: r.right, vw: innerWidth,
        clipped: texts.some(d => d.scrollWidth > d.clientWidth + 1 || d.scrollHeight > d.clientHeight + 1),
        text: e.innerText.slice(0, 120) }; }""", testid)


def probe(b):
    ctx = ctx_for(b, 390, 844, "NEET"); page = ctx.new_page()
    open_rank(page); shot(page, "probe")
    ids = page.evaluate("() => [...document.querySelectorAll('[data-testid]')].map(e => e.dataset.testid).filter(t => t.startsWith('rank')).slice(0, 40)")
    print(ids)
    ctx.close()


def neet(b, w, h):
    tag = f"{w}x{h}"
    ctx = ctx_for(b, w, h, "NEET"); page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    try:
        open_rank(page)
        # College World predict: 560 GEN UP
        tool(page, "college")
        tid(page, "xc-marks").locator("input").first.fill("560") if tid(page, "xc-marks").locator("input").count() else tid(page, "xc-marks").fill("560")
        pick_state(page, "xc", "Uttar Pradesh")
        def gap():
            return page.evaluate("""() => { const v = e => [...document.querySelectorAll(`[data-testid="${e}"]`)].find(x => x.offsetParent);
              const a = v('xc-rank'), b = v('xc-cat-GEN'); if (!a || !b) return null;
              return Math.round(b.getBoundingClientRect().top - a.getBoundingClientRect().bottom); }""")
        g = {"UP": gap()}
        for s_ in ("Delhi", "Tamil Nadu", "Kerala", "Uttar Pradesh"):
            pick_state(page, "xc", s_); g[s_] = gap()
            if s_ == "Tamil Nadu": shot(page, f"{tag}_xc_tn_box")
        print("   gap marks-row -> category:", g)
        check(f"{tag} xc: no extra gap for Delhi/UP vs TN box", g["Delhi"] == g["UP"] == g["Uttar Pradesh"] and g["Tamil Nadu"] > g["Delhi"], str(g))
        has_box = tid(page, "xc-state-rank").count() > 0
        check(f"{tag} xc: UP home state has no state rank box", not has_box)
        shot(page, f"{tag}_xc_form_up")
        tid(page, "xc-show").click()
        tid(page, "xc-card").wait_for(timeout=30000)
        page.wait_for_timeout(1500)
        n = page.locator('[data-testid^="xc-seat-"]:visible').count()
        check(f"{tag} xc: predict 560 GEN UP shows seats", n > 0, f"{n} cards")
        txt = page.locator('[data-testid="xc-seat-0"]').first.inner_text()[:200]
        print("   first card:", txt.replace("\n", " | "))
        shot(page, f"{tag}_xc_result")
        cities = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="xc-seat-"]')].map(e => e.innerText.replace(/\\n/g,' | ').slice(0,160))""")
        import re as _re
        kc = [c.split(" | ")[2] for c in cities if len(c.split(" | ")) > 2]
        badw = [c for c in kc if _re.search(r"· (Hospital|College|Research|UP|U\.P\.|\d{6}|Uttar Pradesh|Karnataka|Maharashtra)\b", c)]
        print("   cities seen:", sorted(set(kc))[:60])
        check(f"{tag} xc: no bad city text in cards", not badw, str(badw[:3]))

        # Cut off: S N Agra, UP
        tool(page, "cutoff")
        pick_state(page, "xcut", "Uttar Pradesh")
        tid(page, "xcut-pick").click(); page.wait_for_timeout(600)
        pick_college(page, "xcut-pick-sheet", "S N Medical", "S N Medical College, Agra")
        tid(page, "xcut-list").wait_for(timeout=30000); page.wait_for_timeout(1200)
        t = tid(page, "xcut-list").inner_text()
        check(f"{tag} cutoff S N Agra UP: state quota 12,213", "12,213" in t, t.replace("\n", " | ")[:300])
        shot(page, f"{tag}_cutoff_sn")
        # gap: Delhi (no box) vs Karnataka/Tamil Nadu
        for st_name in ("Delhi", "Tamil Nadu", "Karnataka"):
            pick_state(page, "xcut", st_name)
            box = page.locator('[data-testid="xcut-state-rank"]:visible').count()
            print(f"   {tag} xcut state {st_name}: state-rank box visible={box}")
            if st_name == "Tamil Nadu":
                check(f"{tag} xcut: Tamil Nadu shows state-rank box", box > 0)
                shot(page, f"{tag}_cutoff_tn_box")
        pick_state(page, "xcut", "Delhi")
        t = tid(page, "xcut-list").inner_text() if tid(page, "xcut-list").count() else ""

        # Target marks
        tool(page, "target")
        pick_state(page, "xtm", "Uttar Pradesh")
        tid(page, "xtm-college").click(); page.wait_for_timeout(600)
        pick_college(page, "xtm-college-sheet", "S N Medical", "S N Medical College, Agra")
        tid(page, "xtm-list").wait_for(timeout=30000); page.wait_for_timeout(1000)
        need = tid(page, "xtm-row-0-need").inner_text()
        check(f"{tag} target S N Agra: marks need shown", need.strip().endswith("+"), need)

        # Compare: S N Agra, KGMU, AIIMS New Delhi with UP GEN
        tool(page, "compare")
        pick_state(page, "xcmp", "Uttar Pradesh")
        for q, ttl in (("S N Medical", "S N Medical College, Agra"), ("King George", "King George Medical University, Lucknow"), ("AIIMS, New", "AIIMS, New Delhi")):
            tid(page, "xcmp-add").click(); page.wait_for_timeout(600)
            pick_college(page, "xcmp-sheet", q, ttl)
            close = page.locator('[data-testid="xcmp-sheet"]:visible')
            if close.count():
                page.keyboard.press("Escape"); page.wait_for_timeout(500)
        tid(page, "xcmp-table").wait_for(timeout=30000); page.wait_for_timeout(1200)
        rows = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="xcmp-row-"]')].filter(e => e.offsetParent).map(e => e.dataset.testid)""")
        check(f"{tag} compare NEET rows path/first/final/y25/branches", all(f"xcmp-row-{k}" in rows for k in ("path", "first", "final", "branches")), str(rows))
        cells = {k: [page.locator(f'[data-testid="xcmp-{k}-{i}"]').first.inner_text().replace("\n", " / ") if page.locator(f'[data-testid="xcmp-{k}-{i}"]').count() else "—" for i in range(3)] for k in ("path", "first", "final", "y25")}
        for k, v in cells.items():
            print(f"   {tag} compare {k}: {v}")
        check(f"{tag} compare: final differs across colleges", len(set(cells["final"])) == 3)
        clip = overflow(page, "xcmp-table")
        check(f"{tag} compare table fits screen", clip and clip["right"] <= w + 1, str(clip))
        tid(page, "xcmp-table").scroll_into_view_if_needed(); shot(page, f"{tag}_compare")

        # Dream: add S N Agra
        tool(page, "dream")
        tid(page, "xdr-add").click(); page.wait_for_timeout(600)
        pick_college(page, "xdr-college-sheet", "S N Medical", "S N Medical College, Agra")
        page.keyboard.press("Escape"); page.wait_for_timeout(1500)
        check(f"{tag} dream: card added", tid(page, "xdr-card-0").count() > 0)
        page.wait_for_timeout(1500)
        dt = tid(page, "xdr-card-0").inner_text().replace("\n", " | ")[:300]
        print("   dream card:", dt)
        check(f"{tag} dream: card shows marks gap/need", "+" in dt or "marks" in dt.lower(), dt[:120])
        tid(page, "xdr-card-0").scroll_into_view_if_needed()
        shot(page, f"{tag}_dream")

        # J&K label at home state chooser
        tool(page, "cutoff")
        pick_state(page, "xcut", "Jammu and Kashmir")
        o = overflow(page, "xcut-state")
        check(f"{tag} state chooser shows 'Jammu and Kashmir' in full", o and "Jammu and Kashmir" in o["text"] and not o["clipped"], str(o))
        tid(page, "xcut-state").scroll_into_view_if_needed(); shot(page, f"{tag}_jk")
        check(f"{tag} no page errors", not errs, str(errs[:2]))
    except Exception as e:
        check(f"{tag} NEET flow crashed", False, str(e)[:300]); shot(page, f"{tag}_crash")
    ctx.close()


def jee(b):
    ctx = ctx_for(b, 390, 844, "JEE"); page = ctx.new_page()
    try:
        open_rank(page)
        tool(page, "compare")
        page.wait_for_timeout(800)
        if tid(page, "cmp-mode-x").count():
            tid(page, "cmp-mode-x").click(); page.wait_for_timeout(800)
        tid(page, "xcmp-exam-adv").click(); page.wait_for_timeout(1500)
        opts = []
        for i in range(2):
            tid(page, "xcmp-add").click(); page.wait_for_timeout(700)
            ids = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="xcmp-sheet-"]')].filter(e => e.offsetParent && /^xcmp-sheet-\\d+$/.test(e.dataset.testid)).map(e => e.dataset.testid)""")
            page.locator(f'[data-testid="{ids[i]}"]').first.click(); page.wait_for_timeout(600)
            page.keyboard.press("Escape"); page.wait_for_timeout(600)
        tid(page, "xcmp-table").wait_for(timeout=30000); page.wait_for_timeout(800)
        rows = page.evaluate("""() => [...document.querySelectorAll('[data-testid^="xcmp-row-"]')].filter(e => e.offsetParent).map(e => e.dataset.testid)""")
        check("JEE Adv compare keeps toughest/cs/easiest rows", all(f"xcmp-row-{k}" in rows for k in ("toughest", "cs", "easiest")), str(rows))
        shot(page, "jee_compare_adv")
        def first_opt(sheet):
            ids = page.evaluate("""(s) => [...document.querySelectorAll(`[data-testid^="${s}-"]`)].filter(e => e.offsetParent && new RegExp(`^${s}-\\\\d+$`).test(e.dataset.testid)).map(e => e.dataset.testid)""", sheet)
            page.locator(f'[data-testid="{ids[0]}"]').first.click(); page.wait_for_timeout(800)
            return ids[0]
        tool(page, "cutoff"); page.wait_for_timeout(800)
        tid(page, "cut-exam-jee").click(); page.wait_for_timeout(800)
        tid(page, "cut-pick").click(); page.wait_for_timeout(1000)
        print("   cut picked", first_opt("cut-pick-sheet"))
        if page.locator('[data-testid="cut-pick-sheet"]:visible').count():
            page.keyboard.press("Escape"); page.wait_for_timeout(500)
        tid(page, "cut-list").wait_for(timeout=30000); page.wait_for_timeout(800)
        check("JEE Main Cut off list loads", "rows" in tid(page, "cut-list").inner_text().lower() or tid(page, "cut-list").inner_text().strip() != "",
              tid(page, "cut-list").inner_text()[:150].replace("\n", " | "))
        shot(page, "jee_cutoff")
        tool(page, "target"); page.wait_for_timeout(800)
        tid(page, "tm-exam-jee").click(); page.wait_for_timeout(800)
        tid(page, "tm-college").click(); page.wait_for_timeout(1000)
        print("   tm picked", first_opt("tm-college-sheet"))
        if page.locator('[data-testid="tm-college-sheet"]:visible').count():
            page.keyboard.press("Escape"); page.wait_for_timeout(500)
        tid(page, "tm-list").wait_for(timeout=30000); page.wait_for_timeout(800)
        check("JEE Main Target marks list loads", "+" in tid(page, "tm-list").inner_text(), tid(page, "tm-list").inner_text()[:150].replace("\n", " | "))
        ids = page.evaluate("() => [...document.querySelectorAll('[data-testid]')].filter(e => e.offsetParent).map(e => e.dataset.testid).filter(t => /cut|cof/.test(t)).slice(0, 25)")
        print("   jee cutoff ids:", ids)
        tool(page, "target"); page.wait_for_timeout(800)
        ids = page.evaluate("() => [...document.querySelectorAll('[data-testid]')].filter(e => e.offsetParent).map(e => e.dataset.testid).filter(t => /tm|target/.test(t)).slice(0, 25)")
        print("   jee target ids:", ids)
        shot(page, "jee_target")
    except Exception as e:
        check("JEE flow crashed", False, str(e)[:300]); shot(page, "jee_crash")
    ctx.close()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "neet"
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        if what == "probe":
            probe(b)
        if what in ("neet", "all"):
            neet(b, 390, 844); neet(b, 340, 720)
        if what in ("jee", "all"):
            jee(b)
        b.close()
    print(f"RESULT {sum(res)}/{len(res)} passed")
