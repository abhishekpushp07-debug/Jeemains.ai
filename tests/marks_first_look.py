"""A result's marks first, then the Mission card as a pop-up (frontend/src/mission/MarksFirst.tsx, ShareGate.tsx,
app/result/[id].tsx), in the app's web preview. TEST account A only (never the owner's).

    python3 /app/tests/marks_first_look.py [width]        # 390 by default

Its finished chapter test "08 Redox Reactions" is opened with the phone's own mark of a fresh submission put on by hand
(what app/attempt/[id].tsx does on submit: src/mission/gate.ts lockResult). Every write to the website and to /api/rf
(but the sign-in and the pass) is stopped in the browser; WhatsApp and the share sheet are stand-ins in the browser.
For "still being made" and "released later" the browser answers the result's request itself. Nothing is written anywhere."""
import asyncio
import json
import re
import sys
import time

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"
W = next((int(a) for a in sys.argv[1:] if a.isdigit()), 390)
S = {"play": "real", "calls": 0, "hold": 0, "real": None}
RES, ERRORS = [], []
tid = lambda t: f'[data-testid="{t}"]'  # noqa: E731
STUBS = """
window.__opened = [];
window.open = (u) => { window.__opened.push(String(u)); return {}; };
"""


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:400] if info != "" and not ok else ""), flush=True)


async def text(page, t):
    loc = page.locator(tid(t))
    return re.sub(r"\s*\n\s*", " | ", (await loc.first.inner_text()).strip()) if await loc.count() else ""


async def shown(page, t, timeout=15000):
    try:
        await page.wait_for_selector(tid(t), state="visible", timeout=timeout); return True
    except Exception:  # noqa: BLE001
        return False


async def gone(page, t, timeout=8000):
    try:
        await page.wait_for_selector(tid(t), state="detached", timeout=timeout); return True
    except Exception:  # noqa: BLE001
        return False


async def setup(ctx):
    async def guard(route):
        req = route.request
        if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
    await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)

    async def results(route):
        if route.request.method != "GET":
            await route.fallback(); return
        S["calls"] += 1
        meta = {"error": None, "meta": {"api_version": "1"}}
        if S["play"] == "grading" and S["calls"] <= S["hold"]:
            await route.fulfill(status=202, content_type="application/json", body=json.dumps({"data": {"grading_status": "pending", "retry_after_ms": 1000, "receipt": "testreceipt"}, **meta}))
            return
        if S["play"] == "sealed":
            await route.fulfill(status=200, content_type="application/json", body=json.dumps({"data": {"status": "embargoed", "release_at": int(time.time()) + 7200, "title": "All India day", "exam": "JEE Main"}, **meta}))
            return
        try:
            r = await route.fetch()
        except Exception:  # noqa: BLE001  (the page moved on)
            return
        if r.status == 200:
            doc = await r.json()
            S["real"] = doc["data"] if isinstance(doc.get("data"), dict) and "summary" in doc["data"] else doc
        await route.fulfill(response=r)
    await ctx.route(re.compile(r".*/api/jl/attempts/" + AID + r"/results(\?.*)?$"), results)
    await ctx.add_init_script(STUBS)


async def lock(page, on=True):
    """What a fresh submission leaves on the phone (gate.ts lockResult), or its removal."""
    await page.evaluate("([id, on]) => on ? localStorage.setItem('share_gate.' + id, 'true') : localStorage.removeItem('share_gate.' + id)", [AID, on])


async def locked(page):
    return await page.evaluate("id => localStorage.getItem('share_gate.' + id)", AID)


async def fresh(page, play="real", hold=0):
    """The result as it opens straight after a submission."""
    S.update(play=play, calls=0, hold=hold)
    await lock(page)
    await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")


async def analysis(page, timeout=30000):
    return await shown(page, "result-analysis-panel", timeout) and await shown(page, "a2-bottom-bar", timeout)


async def fits(page, name):
    wide = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    check(f"{name}: nothing runs off the side at {W}", wide <= 0, wide)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        await setup(ctx)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False, width=W)

        # --- A. a result that is not fresh (no mark on the phone): exactly as before
        await lock(page, False)
        await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
        check("old result: opens straight on the Analysis", await analysis(page, 60000))
        check("old result: no marks screen, no pop-up", await page.locator(tid("result-marks")).count() == 0 and await page.locator(tid("share-gate")).count() == 0)
        s = (S["real"] or {}).get("summary") or {}
        check("the result's own numbers were read", isinstance(s.get("score"), (int, float)) and isinstance(s.get("maximum"), (int, float)), s)

        # --- B. fresh: marks first; the pop-up comes by itself in about five seconds; "Abhi nahi"
        await fresh(page)
        check("fresh: the marks come first", await shown(page, "result-marks", 60000))
        t0 = time.time()
        check("marks: no Analysis yet, no pop-up yet", await page.locator(tid("result-analysis-panel")).count() == 0 and await page.locator(tid("share-gate")).count() == 0)
        check("marks: the score out of the paper's marks", await text(page, "result-marks-score") == f"{s['score']} / {s['maximum']}", await text(page, "result-marks-score"))
        check("marks: sahi, galat, chhode", [await text(page, f"result-marks-{k}-value") for k in ("correct", "incorrect", "skipped")] == [str(s.get(k, 0)) for k in ("correct", "incorrect", "skipped")],
              [await text(page, f"result-marks-{k}-value") for k in ("correct", "incorrect", "skipped")])
        check("marks: the words Sahi, Galat, Chhode", [await text(page, f"result-marks-{k}-label") for k in ("correct", "incorrect", "skipped")] == ["Sahi", "Galat", "Chhode"])
        line = await text(page, "result-marks-line")
        check("marks: accuracy and the marking rule", (s.get("accuracy") is None or f"Accuracy {s['accuracy']}%" in line) and "+4 / -1 / 0" in line, line)
        subjects = s.get("subjects") or {}
        rows = [(n, await text(page, f"result-marks-subject-{n.lower()}")) for n in subjects]
        check("marks: every subject's marks and sahi count", bool(rows) and all(f"{subjects[n]['score']} marks · {subjects[n]['correct']}/{subjects[n]['count']} sahi" in t for n, t in rows), rows)
        check("marks: 'View Analysis' is there twice (the bar at the top, the button at the bottom)", "View Analysis" in await text(page, "result-marks-timer") and await text(page, "result-marks-view") == "View Analysis")
        check("marks: no spinner", await page.locator('[role="progressbar"]').count() == 0)
        await fits(page, "marks")
        await page.screenshot(path=f"/tmp/shots/marks_first_{W}.jpg", type="jpeg", quality=40)
        await page.wait_for_timeout(max(0, int(3600 - (time.time() - t0) * 1000)))
        check("marks: the pop-up has not come before four seconds", await page.locator(tid("share-gate")).count() == 0, round(time.time() - t0, 1))
        came = await shown(page, "share-gate", 6000)
        took = time.time() - t0
        check("marks: the pop-up comes by itself in about five seconds", came and 4.3 <= took <= 7.5, round(took, 1))
        await page.wait_for_timeout(900)  # it slides up
        check("pop-up: the Mission card, a share button above and below it, another app, 'Abhi nahi'",
              all([await page.locator(tid(t)).count() == 1 for t in ("mission-card", "share-gate-share", "share-gate-share-bottom", "share-gate-more", "share-gate-later")]))
        check("pop-up: its words", "Share karke Analysis dekho" in await text(page, "share-gate-share") and await text(page, "share-gate-later") == "Abhi nahi, Analysis dikhao"
              and "Doosre app se share karo" in await text(page, "share-gate-more") and "Aapka result taiyaar hai" in await text(page, "share-gate-title"))
        check("pop-up: the old words are gone ('Share to view results', 'ek share door')", not re.search(r"Share to view results|ek share door", await page.inner_text("body")))
        check("pop-up: the marks are still behind it", await page.locator(tid("result-marks-score")).count() == 1)
        box = await page.locator(tid("share-gate")).bounding_box()
        check("pop-up: nearly the whole screen, a strip of the marks above it", box and 40 <= box["y"] <= 90 and box["height"] >= 844 - 100, box)
        check("pop-up: still the mark of a fresh result on the phone", await locked(page) == "true")
        await fits(page, "pop-up")
        await page.screenshot(path=f"/tmp/shots/marks_popup_{W}.jpg", type="jpeg", quality=40)
        await page.click(tid("share-gate-later"))
        check("'Abhi nahi': the Analysis opens", await analysis(page))
        check("'Abhi nahi': the pop-up and the marks screen are gone", await page.locator(tid("share-gate")).count() == 0 and await page.locator(tid("result-marks")).count() == 0)
        check("'Abhi nahi': the phone's mark is gone", await locked(page) is None, await locked(page))
        await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
        check("once only: the same result again opens straight on the Analysis", await analysis(page, 60000) and await page.locator(tid("result-marks")).count() == 0)
        await page.wait_for_timeout(6000)
        check("once only: no pop-up comes later either", await page.locator(tid("share-gate")).count() == 0)

        # --- C. the big button, then the phone's back (Escape in a browser)
        await fresh(page)
        await shown(page, "result-marks-view", 60000)
        t0 = time.time()
        await page.click(tid("result-marks-view"))
        check("'View Analysis' button: the pop-up at once, not after five seconds", await shown(page, "share-gate", 3000) and time.time() - t0 < 3.5, round(time.time() - t0, 1))
        await page.wait_for_timeout(700)
        await page.keyboard.press("Escape")
        check("the phone's back on the pop-up: the Analysis opens", await analysis(page) and await page.locator(tid("share-gate")).count() == 0)
        check("the phone's back: the mark is gone", await locked(page) is None)

        # --- D. the bar at the top, then a tap outside the pop-up
        await fresh(page)
        await shown(page, "result-marks-timer", 60000)
        await page.click(tid("result-marks-timer"))
        check("the bar at the top: the pop-up", await shown(page, "share-gate", 3000))
        await page.wait_for_timeout(700)
        await page.mouse.click(W / 2, 22)
        check("a tap outside the pop-up: the Analysis opens", await analysis(page) and await page.locator(tid("share-gate")).count() == 0)
        check("a tap outside: the mark is gone", await locked(page) is None)

        # --- E. the red button: WhatsApp (a stand-in window), back, thank-you, Analysis
        await fresh(page)
        await shown(page, "result-marks-view", 60000)
        await page.click(tid("result-marks-view"))
        await shown(page, "share-gate-share", 3000)
        await page.wait_for_timeout(700)
        await page.click(tid("share-gate-share"))
        await page.wait_for_timeout(700)
        await page.keyboard.press("Escape")  # back while the share is on its way: waited for, nothing is cut
        check("share: WhatsApp was opened once with the message", len(await page.evaluate("() => window.__opened.filter(u => u.includes('api.whatsapp.com/send?text='))")) == 1, await page.evaluate("() => window.__opened"))
        check("share: back during the share does not close the pop-up", await page.locator(tid("share-gate")).count() == 1)
        check("share: the line under the button", "Analysis yahin khul jaayega" in await text(page, "share-gate-note"), await text(page, "share-gate-note"))
        check("share: back in the app, a thank-you", await shown(page, "share-gate-thanks", 6000) and "Shukriya! Analysis khul raha hai" in await text(page, "share-gate-thanks"))
        check("share: then the Analysis opens", await analysis(page) and await page.locator(tid("share-gate")).count() == 0)
        check("share: the mark is gone", await locked(page) is None)

        # --- F. another app, and the share sheet closed without sending
        await fresh(page)
        await shown(page, "result-marks-view", 60000)
        await page.evaluate("() => { navigator.share = () => Promise.reject(Object.assign(new Error('closed'), { name: 'AbortError' })); }")
        await page.click(tid("result-marks-view"))
        await shown(page, "share-gate-more", 3000)
        await page.wait_for_timeout(700)
        await page.click(tid("share-gate-more"))
        check("share sheet closed without sending: the Analysis opens all the same", await analysis(page) and await page.locator(tid("share-gate")).count() == 0)
        check("share sheet closed: no thank-you was shown, the mark is gone", await locked(page) is None)

        # --- G. another app, sent
        await fresh(page)
        await shown(page, "result-marks-view", 60000)
        await page.evaluate("() => { window.__sent = 0; navigator.share = () => { window.__sent += 1; return Promise.resolve(); }; }")
        await page.click(tid("result-marks-view"))
        await shown(page, "share-gate-more", 3000)
        await page.wait_for_timeout(700)
        await page.click(tid("share-gate-more"))
        check("another app, sent: a thank-you", await shown(page, "share-gate-thanks-bottom", 5000) or await analysis(page, 4000))
        check("another app, sent: the Analysis opens", await analysis(page) and await page.evaluate("() => window.__sent") == 1 and await locked(page) is None)

        # --- H. leaving without an answer: the same result starts from its marks again
        await fresh(page)
        await shown(page, "result-marks", 60000)
        await page.click(tid("result-back-button"))
        await page.wait_for_function("() => !location.pathname.startsWith('/result/')", timeout=15000)
        check("back from the marks (no answer): the result is left", "/result/" not in page.url, page.url)
        check("back from the marks: the mark stays on the phone", await locked(page) == "true")
        S.update(play="real", calls=0)
        await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
        check("opened again: the marks again", await shown(page, "result-marks", 60000))
        check("opened again: the pop-up again", await shown(page, "share-gate", 9000))
        await page.goto(BASE + "/tests", wait_until="domcontentloaded")  # the app closed while the pop-up was up
        await shown(page, "my-tests-screen", 60000)
        check("the app closed on the pop-up (no answer): the mark stays", await locked(page) == "true")

        # --- I. the result is still being made: the page's own card; the marks when they come
        await fresh(page, "grading", 2)
        check("still being made: the page's own card", await shown(page, "result-grading", 60000))
        await page.wait_for_timeout(1200)
        check("still being made: no marks screen, no pop-up", await page.locator(tid("result-marks")).count() == 0 and await page.locator(tid("share-gate")).count() == 0)
        check("still being made: the mark stays", await locked(page) == "true")
        check("made: the marks come by themselves", await shown(page, "result-marks", 30000), S["calls"])
        check("made: then the pop-up", await shown(page, "share-gate", 9000))
        await page.wait_for_timeout(700)
        await page.click(tid("share-gate-later"))
        check("made: 'Abhi nahi' opens the Analysis", await analysis(page) and await locked(page) is None)

        # --- J. released later (an All India day): the page's own card, nothing more
        await fresh(page, "sealed")
        check("released later: the page's own card", await shown(page, "result-embargoed", 60000))
        await page.wait_for_timeout(6500)
        check("released later: no marks screen and no pop-up, also after five seconds", await page.locator(tid("result-marks")).count() == 0 and await page.locator(tid("share-gate")).count() == 0)
        check("released later: the mark stays for the day the marks come", await locked(page) == "true")
        S.update(play="real", calls=0)
        await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
        check("the day it is released: the marks first", await shown(page, "result-marks", 60000))
        await page.click(tid("result-marks-view"))
        await shown(page, "share-gate-later", 3000)
        await page.wait_for_timeout(700)
        await page.click(tid("share-gate-later"))
        check("the day it is released: the Analysis after the pop-up; the phone is left as it was found", await analysis(page) and await locked(page) is None)

        check("nothing threw on any screen", not ERRORS, ERRORS[:3])
        await ctx.unroute_all(behavior="ignoreErrors")
        await b.close()
    print(f"\n{sum(RES)} / {len(RES)} passed at {W}")
    sys.exit(0 if all(RES) else 1)


asyncio.run(main())
