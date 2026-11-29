# Chapter-wise list reads the website's own class_level first (Phase 1, pocket 1, 30 Nov 2026).
#   python3 /app/tests/class_level_ui_check.py [360]
# TEST account A only (never the owner's QA learner). Nothing is written: every non-GET to /api/jl except the sign-in is
# stopped and counted (there must be none); no paper is opened. Run 1 shows the lists as the website gives them today
# (no class_level: the same tabs and headings as before). Run 2 rewrites the Physics answer IN THE BROWSER so a few rows
# carry class_level (12, "Class 11", null), and checks those rows move and the rest stay. BITSAT rows given class_level
# still get no tabs (BITSAT is not in the class list). Pictures in /tmp/class_level_runs.
import asyncio
import json
import re
import sys
from pathlib import Path

from dotenv import dotenv_values
from playwright.async_api import async_playwright

sys.path.insert(0, "/app/backend")
import class_levels  # noqa: E402

BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
PHONE, PIN = "9000004281", "4281"
OUT = Path("/tmp/class_level_runs"); OUT.mkdir(exist_ok=True)
checks, stopped, live = [], [], {}
RULES = ("Rendered more hooks", "Rendered fewer hooks", "order of Hooks", "Cannot update a component", "Maximum update depth", "Each child in a list")
STATE = """() => { const plain = (x) => (x || '').replace(/[\\u{F0000}-\\u{FFFFD}]/gu, '').trim().replace(/\\s*\\n\\s*/g, ' ');
  const q = (id) => document.querySelector(`[data-testid="${id}"]`), list = q('catalogue-list');
  return { bar: !!q('catalogue-class-tabs'), tabs: ['all', '11', '12'].map((k) => plain(q('catalogue-class-' + k)?.innerText)),
    order: [...document.querySelectorAll('[data-testid^="set-title-"], [data-testid^="catalogue-head-"]')].map((el) => plain(el.innerText)),
    end: !list || list.scrollTop + list.clientHeight >= list.scrollHeight - 2 }; }"""
MOVE = {}  # title -> class_level given by the browser in run 2


def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail != "" else ""))


async def whole(page):
    seen = []
    await page.wait_for_function("""() => !document.querySelector('[data-testid="catalogue-loading"]') && document.querySelector('[data-testid^="set-title-"]')""", timeout=45000)
    await page.evaluate("""() => { const el = document.querySelector('[data-testid="catalogue-list"]'); if (el) el.scrollTop = 0; }""")
    for _ in range(60):
        await page.wait_for_timeout(220)
        s = await page.evaluate(STATE)
        seen += [x for x in s["order"] if x not in seen]
        if s["end"]:
            break
        await page.evaluate("""() => { const el = document.querySelector('[data-testid="catalogue-list"]'); el.scrollTop += el.clientHeight * 0.7; }""")
    await page.evaluate("""() => { const el = document.querySelector('[data-testid="catalogue-list"]'); if (el) el.scrollTop = 0; }""")
    return s, seen


async def guards(page, rewrite):
    async def website(route):
        req = route.request
        path = req.url.split("/api/jl/", 1)[1].split("?")[0]
        if req.method != "GET" and path not in ("auth/phone", "auth/refresh"):
            stopped.append(f"{req.method} {path}")
            await route.abort()
            return
        if req.method == "GET" and "/catalogue" in path and "kind=chapters" in req.url and rewrite:
            answer = await route.fetch()
            body = await answer.json()
            exam = path.split("/")[1]
            for row in (body.get("data") or {}).get("items", []):
                if exam == "bitsat":
                    row["class_level"] = 11
                elif row.get("title") in MOVE:
                    row["class_level"] = MOVE[row["title"]]
                else:
                    row["class_level"] = None
            await route.fulfill(response=answer, json=body)
            return
        await route.continue_()
    await page.route(re.compile(r".*/api/jl/.*"), website)


async def sign_in(page):
    await page.goto(BASE + "/entry", wait_until="domcontentloaded", timeout=90000)
    await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=60000)
    await page.fill('[data-testid="entry-phone-input"]', PHONE)
    await page.fill('[data-testid="entry-pin-input"]', PIN)
    await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
    await page.click('[data-testid="entry-continue-button"]')
    await page.wait_for_selector('[data-testid="home-tile-choice"]', timeout=45000)


def by_app(subject):
    rows = live[subject]
    return {lv: [t for t in rows if class_levels.level_of("jee-main", subject, t) == lv] for lv in (11, 12, None)}


def heads(groups):
    out = []
    for lv, name in ((11, "CLASS 11"), (12, "CLASS 12"), (None, "OTHER")):
        if groups[lv]:
            n = len(groups[lv])
            out += [f"{name} · {n} CHAPTER{'S' if n != 1 else ''}", *groups[lv]]
    return out


async def run(pw, rewrite):
    browser = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = await (await browser.new_context(viewport={"width": W, "height": 844})).new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and any(r in m.text for r in RULES) else None)
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:200]))
    await guards(page, rewrite)
    await sign_in(page)
    tag = "R2" if rewrite else "R1"
    await page.goto(BASE + "/catalogue?slug=jee-main&kind=chapters", wait_until="domcontentloaded", timeout=90000)
    await page.wait_for_selector('[data-testid="catalogue-jee-main-chapters"]', timeout=60000)
    for subject in ("Physics", "Chemistry", "Mathematics"):
        if subject != "Physics":
            await page.click(f'[data-testid="catalogue-subject-{subject.lower()}"]')
            await page.wait_for_timeout(400)
        s, seen = await whole(page)
        titles = [x for x in seen if not re.match(r"^(CLASS 1[12]|OTHER) · ", x)]
        if not rewrite:
            live[subject] = titles
            want = by_app(subject)
            check(f"{tag} {subject}: today's list is grouped exactly as before (app list)", seen == heads(want), seen[:2])
            check(f"{tag} {subject}: tab counts as before", s["bar"] and s["tabs"] == [f"All {len(titles)}", f"Class 11 {len(want[11])}", f"Class 12 {len(want[12])}"], s["tabs"])
        else:
            want = by_app(subject)
            if subject == "Physics":
                for t, lv in MOVE.items():
                    for k in (11, 12, None):
                        if t in want[k]:
                            want[k].remove(t)
                    want[11 if str(lv).endswith("11") else 12].append(t)
                order = {t: i for i, t in enumerate(live[subject])}
                for k in want:
                    want[k].sort(key=order.get)
            check(f"{tag} {subject}: rows the website names move, the rest (null) keep the app's class", seen == heads(want), [x for x in seen if x.startswith("CLASS")])
            check(f"{tag} {subject}: tab counts follow", s["tabs"] == [f"All {len(titles)}", f"Class 11 {len(want[11])}", f"Class 12 {len(want[12])}"], s["tabs"])
            if subject == "Physics":
                await page.click('[data-testid="catalogue-class-12"]')
                _, only12 = await whole(page)
                check(f"{tag} Physics Class 12 tab: holds the two rows the website calls 12", all(t in only12 for t, lv in MOVE.items() if lv == 12) and only12 == want[12], len(only12))
                await page.screenshot(path=str(OUT / f"{tag}_physics_class12_{W}.jpeg"), type="jpeg", quality=45)
                await page.click('[data-testid="catalogue-class-11"]')
                _, only11 = await whole(page)
                check(f"{tag} Physics Class 11 tab: holds the row the website calls \"Class 11\"", all(t in only11 for t, lv in MOVE.items() if lv != 12) and only11 == want[11], len(only11))
                await page.click('[data-testid="catalogue-class-all"]')
        await page.screenshot(path=str(OUT / f"{tag}_{subject}_{W}.jpeg"), type="jpeg", quality=45)
        if not rewrite and subject == "Physics":
            c11, c12 = by_app("Physics")[11], by_app("Physics")[12]
            MOVE.update({c11[0]: 12, c11[1]: 12, c12[0]: "Class 11"})
    if rewrite:
        await page.goto(BASE + "/catalogue?slug=bitsat&kind=chapters", wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_selector('[data-testid="catalogue-bitsat-chapters"]', timeout=60000)
        await page.wait_for_function("""() => document.querySelector('[data-testid^="set-title-"]')""", timeout=45000)
        await page.wait_for_timeout(600)
        s = await page.evaluate(STATE)
        check("R2 BITSAT rows with class_level 11: no class tabs, no headings (BITSAT is not in the class list)", not s["bar"] and not any(x.startswith("CLASS") for x in s["order"]), s["order"][:2])
    check(f"{tag} no React rule broken", errors == [], errors[:3])
    await browser.close()


async def main():
    async with async_playwright() as pw:
        await run(pw, False)
        await run(pw, True)
    check("Z1 nothing was written to the website (no write was even tried)", stopped == [], stopped)
    print(f"{sum(checks)} of {len(checks)} checks passed; pictures in {OUT}")
    sys.exit(0 if all(checks) else 1)


asyncio.run(main())
