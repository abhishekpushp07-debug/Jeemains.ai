# T1 checks for Matched pocket 5 (plan.md section 7): the JEE question under ours on every phone, a shift with pictures,
# sign-up from the sheet, the Home card. Matched is PLAYED in the browser (the sample shifts stay hidden in Mongo); every
# non-GET /api/rf/dream** is answered by the browser. TEST accounts only (A 9000004281, new 9000004290).
#   python3 /app/tests/t1_matched_pocket5.py start|a1|a2|a3|submit|b|c|d|reg
import asyncio
import json
import re
import sys
from pathlib import Path

from dotenv import dotenv_values
from playwright.async_api import async_playwright

sys.path.insert(0, "/app/tests")
sys.path.insert(0, "/app/backend")
sys.path.insert(0, "/app/backend/tests")
import shine_helpers  # noqa: E402
from matched_fixture import _png  # noqa: E402
import matched_sample as ms  # noqa: E402
from matched import shape_shift  # noqa: E402

import os  # noqa: E402
shine_helpers.PHONE, shine_helpers.PIN = ("9000004282", "4282") if os.environ.get("T1_ACCOUNT") == "B" else ("9000004281", "4281")  # TEST accounts, never the owner
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
PAPER, PSHIFT, PQ = ms.PAPER, ms.PAPER_SHIFT, ms.PAPER_QUESTIONS
STATE = Path("/tmp/t1_matched_p5.json")
PIC = "https://upload.wikimedia.org/t1-matched/pic.png"
RES, ERRORS, WRITES, MATCHED_CALLS = [], [], [], []


def shifts(pictures=False):
    out = {}
    for sid, items in ms.SHIFTS.items():
        items = json.loads(json.dumps(items))
        if pictures and sid == PSHIFT:
            items[0]["jee"]["images"] = [{"url": PIC + "?jee", "w": 400, "h": 200}]
            items[0]["ours"][0]["images"] = [{"url": PIC + "?ours", "w": 400, "h": 200}]
        doc = {"_id": sid, "published": True, "asked": 75, "updated_at": 1800000000, "items": items, **({"paper_id": PAPER} if sid == PSHIFT else {})}
        out[sid] = shape_shift(doc)
    return out


def index(sh, with_paper=True):
    rows = []
    for s in sorted(sh.values(), key=lambda s: s["id"], reverse=True):
        row = {k: v for k, v in s.items() if k != "items"}
        if not with_paper:
            row.update(paper_id="", paper_questions=0)
        rows.append(row)
    return {"total": sum(s["matched"] for s in rows), "updated_at": 1800000000, "shifts": rows}


def check(name, ok, info=""):
    RES.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:300] if info != "" else ""), flush=True)


def tid(t):
    return f'[data-testid="{t}"]'


async def visible(page, t, timeout=8000):
    try:
        await page.wait_for_selector(tid(t), state="visible", timeout=timeout)
        return True
    except Exception:
        return False


async def setup(ctx, with_paper=True, pictures=False, switch=None, kind_matched=False, one_shift=False):
    sh = shifts(pictures)
    if one_shift:
        sh = {PSHIFT: sh[PSHIFT]}
    idx = index(sh, with_paper)

    async def writes(route):
        r = route.request
        if r.method not in ("GET", "HEAD", "OPTIONS"):
            WRITES.append(r.method + " " + r.url.split("?")[0].replace(BASE, ""))
        await route.fallback()
    await ctx.route(re.compile(r".*/api/jl/.*"), writes)

    async def dream(route):  # the Dream meter never takes a test paper
        if route.request.method == "GET":
            await route.fallback()
            return
        WRITES.append("FAKED " + route.request.method + " " + route.request.url.split("?")[0].replace(BASE, ""))
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def lists(route):
        path = route.request.url.split("?")[0].split("/api/matched", 1)[1]
        MATCHED_CALLS.append(path or "/")
        body = None
        if path in ("", "/"):
            body = idx
        elif path.startswith("/paper/"):
            pid = path.rsplit("/", 1)[1]
            body = next((s for s in sh.values() if s["paper_id"] == pid), None)
        else:
            body = sh.get(path.strip("/"))
        if body is None:
            await route.fulfill(status=404, content_type="application/json", body='{"detail":"Not here."}')
        else:
            await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
    await ctx.route(re.compile(r".*/api/matched(/.*)?(\?.*)?$"), lists)

    async def picture(route):
        await route.fulfill(status=200, content_type="image/png", body=_png(400, 200, (200, 120, 60)))
    await ctx.route(PIC + "**", picture)

    if switch is not None:
        async def switches(route):
            try:
                body = await (await route.fetch()).json()
            except Exception:
                body = {"pictures": 0}
            body["matched"] = switch
            await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
        await ctx.route("**/api/app/switches", switches)

    if kind_matched:
        async def attempt(route):
            resp = await route.fetch()
            body = await resp.json()
            tgt = body.get("data") if isinstance(body.get("data"), dict) else body
            tgt["test_kind"] = "matched"
            await route.fulfill(response=resp, body=json.dumps(body))
        await ctx.route(re.compile(r".*/api/jl/attempts/[^/?]+(\?.*)?$"), attempt)


async def new_page(b, **kw):
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    await setup(ctx, **kw)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    return ctx, page


async def sign_in(page):
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, board=False, width=390)


def qmap(data):
    d = data.get("data", data) if isinstance(data, dict) else {}
    qs = d.get("questions") or (d.get("attempt") or {}).get("questions") or []
    return [(q.get("id"), q.get("number"), q.get("subject")) for q in qs]


async def walk(page, n, open_kind="player"):
    """Goes through the first n questions of the player: (position, has matched-with, its JEE words)."""
    seen = []
    if await visible(page, "get-ready-begin", 8000):  # the 60-second get-ready screen first
        for _ in range(50):
            if await page.locator(tid("player-question-text")).count():
                break
            if await page.locator(tid("get-ready-begin") + ':not([aria-disabled="true"])').count():
                await page.locator(tid("get-ready-begin")).first.click()
            await page.wait_for_timeout(2500)
        print("  begin:", await page.locator(tid("get-ready-load-text")).all_inner_texts(), flush=True)
    for i in range(n):
        await page.wait_for_timeout(1800)
        has = await page.locator(tid("matched-with")).count()
        words = (await page.locator(tid("matched-with")).first.inner_text())[:90].replace("\n", " | ") if has else ""
        qtext = (await page.locator(tid("player-question-text")).first.inner_text())[:50].replace("\n", " ") if await page.locator(tid("player-question-text")).count() else ""
        seen.append((i + 1, bool(has), words, qtext))
        print("  Q", i + 1, "matched-with" if has else "-", words, "||", qtext, flush=True)
        nxt = page.locator(tid("player-next-button"))
        if not await nxt.count():
            break
        await nxt.first.click()
    return seen


async def part_start(b):
    ctx, page = await new_page(b)
    starts = []
    page.on("response", lambda r: starts.append(r) if r.request.method == "POST" and r.url.endswith(f"/sets/{PAPER}/start") else None)
    await sign_in(page)
    check("A0 signed in TEST A", True)
    await page.goto(BASE + f"/set/{PAPER}", wait_until="domcontentloaded")
    ok = await visible(page, "set-start-button", 40000)
    label = await page.locator(tid("set-start-button")).first.inner_text() if ok else ""
    check("A0 set page start button", ok, label)
    await page.locator(tid("set-start-button")).first.click()
    ok = await visible(page, "player-screen", 60000)
    check("A0 player opened", ok, page.url)
    att = page.url.split("/attempt/")[1].split("?")[0] if "/attempt/" in page.url else ""
    body = {}
    if starts:
        try:
            body = await starts[0].json()
        except Exception:
            pass
    STATE.write_text(json.dumps({"attempt": att, "questions": qmap(body), "keys": list((body.get("data") or body).keys()) if isinstance(body, dict) else []}))
    print(STATE.read_text()[:600])
    await ctx.close()


async def part_a1(b):
    """Fresh phone, never opened Matched; the public list names the paper."""
    st = json.loads(STATE.read_text())
    ctx, page = await new_page(b)
    await sign_in(page)
    MATCHED_CALLS.clear()
    await page.goto(BASE + f"/attempt/{st['attempt']}", wait_until="domcontentloaded")
    check("A1 player open", await visible(page, "player-screen", 60000))
    seen = await walk(page, 10)
    hits = [s for s in seen if s[1]]
    check("A1 matched-with on questions of the list", len(hits) >= 1 and "JEE MAIN 2027 MEIN AAYA" in hits[0][2], hits[:2])
    check("A1 some question without matched-with", any(not s[1] for s in seen), [s[0] for s in seen if not s[1]])
    check("A1 index read once + paper read", MATCHED_CALLS.count("/") == 1 and f"/paper/{PAPER}" in MATCHED_CALLS, MATCHED_CALLS)
    check("A1 /matched never opened", not any("/matched" in u for u in [page.url]))
    stored = await page.evaluate("() => Object.entries(localStorage).filter(([k]) => k.includes('matched.papers')).map(([k,v]) => k + '=' + v)")
    check("A1 paper remembered in matched.papers", any(PAPER in s for s in stored), stored)
    await page.screenshot(path="/tmp/shots/p5_a1.jpg", type="jpeg", quality=30)
    await ctx.close()


async def part_a2(b):
    """Fresh phone; the list names no paper, the attempt says test_kind matched."""
    st = json.loads(STATE.read_text())
    ctx, page = await new_page(b, with_paper=False, kind_matched=True)
    await sign_in(page)
    MATCHED_CALLS.clear()
    await page.goto(BASE + f"/attempt/{st['attempt']}", wait_until="domcontentloaded")
    check("A2 player open", await visible(page, "player-screen", 60000))
    seen = await walk(page, 3)
    check("A2 matched-with via test_kind", any(s[1] for s in seen), seen[:1])
    check("A2 paper asked by /api/matched/paper", f"/paper/{PAPER}" in MATCHED_CALLS, MATCHED_CALLS)
    if await page.locator(tid("matched-with")).count():
        await page.locator(tid("matched-with")).first.scroll_into_view_if_needed()
        box = await page.locator(tid("matched-with")).first.bounding_box()
        print("  matched-with box", box, "doc overflow", await page.evaluate("() => document.documentElement.scrollWidth - innerWidth"))
        await page.screenshot(path="/tmp/shots/p5_a2.jpg", type="jpeg", quality=30)
    await ctx.close()


async def part_a3(b):
    """Fresh phone; neither applies."""
    st = json.loads(STATE.read_text())
    ctx, page = await new_page(b, with_paper=False)
    await sign_in(page)
    MATCHED_CALLS.clear()
    await page.goto(BASE + f"/attempt/{st['attempt']}", wait_until="domcontentloaded")
    check("A3 player open", await visible(page, "player-screen", 60000))
    seen = await walk(page, 4)
    check("A3 no matched-with", not any(s[1] for s in seen))
    check("A3 no /api/matched/paper request", not any(c.startswith("/paper/") for c in MATCHED_CALLS), MATCHED_CALLS)
    await ctx.close()


async def part_submit(b):
    st = json.loads(STATE.read_text())
    ctx, page = await new_page(b)
    await sign_in(page)
    MATCHED_CALLS.clear()
    await page.goto(BASE + f"/attempt/{st['attempt']}", wait_until="domcontentloaded")
    check("S player open", await visible(page, "player-screen", 60000))
    await page.locator(tid("player-submit-top")).first.click()
    ok = await visible(page, "player-confirm-submit", 15000)
    check("S submit sheet", ok)
    await page.locator(tid("player-confirm-submit")).first.click()
    await page.wait_for_url(re.compile(r".*/result/.*"), timeout=60000)
    rid = page.url.split("/result/")[1].split("?")[0]
    st["result"] = rid
    STATE.write_text(json.dumps(st))
    check("S result opened", True, page.url)
    await page.evaluate("id => { for (const k of Object.keys(localStorage)) if (k.includes('share_gate')) localStorage.removeItem(k); }", rid)
    await page.goto(BASE + f"/result/{rid}", wait_until="domcontentloaded")
    for _ in range(10):
        if await page.locator(tid("result-tab-solutions")).count():
            break
        await page.wait_for_timeout(5000)
        if await page.locator(tid("share-gate")).count():
            await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('share_gate')) localStorage.removeItem(k); }")
            await page.reload(wait_until="domcontentloaded")
    check("S solutions tab present", await page.locator(tid("result-tab-solutions")).count() > 0)
    await page.locator(tid("result-tab-solutions")).first.click()
    found = []
    for n in range(1, 11):
        b_ = page.locator(tid(f"solution-question-{n}"))
        if not await b_.count():
            break
        await b_.first.click()
        await page.wait_for_timeout(2000)
        has = await page.locator(tid("matched-with")).count()
        words = (await page.locator(tid("matched-with")).first.inner_text())[:400].replace("\n", " | ") if has else ""
        found.append((n, bool(has), words))
        print("  S Q", n, "matched-with" if has else "-", words[:200], flush=True)
    hits = [f for f in found if f[1]]
    check("S solutions show matched-with", len(hits) >= 1, hits[:1])
    check("S solutions show the JEE answer/solution", any(re.search(r"(?i)answer|solution|hal|sahi", f[2]) for f in hits), [f[2][-200:] for f in hits[:1]])
    check("S some solution without matched-with", any(not f[1] for f in found), [f[0] for f in found if not f[1]])
    await page.screenshot(path="/tmp/shots/p5_s.jpg", type="jpeg", quality=30)
    await ctx.close()


async def pictures_check(page, tag):
    await page.goto(BASE + f"/matched/{PSHIFT}", wait_until="domcontentloaded")
    check(f"B {tag} shift screen", await visible(page, "matched-shift-screen", 40000))
    await page.wait_for_timeout(3000)
    for w in (390, 340):
        await page.set_viewport_size({"width": w, "height": 844})
        await page.wait_for_timeout(1500)
        imgs = await page.evaluate("u => Array.from(document.images).filter(i => i.src.startsWith(u)).map(i => [i.src.split('?')[1], i.naturalWidth, Math.round(i.getBoundingClientRect().width), Math.round(i.getBoundingClientRect().right)])", PIC)
        bg = await page.evaluate("u => Array.from(document.querySelectorAll('*')).filter(e => (getComputedStyle(e).backgroundImage||'').includes(u)).length", PIC)
        over = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
        check(f"B {tag} {w}px pictures render", len(imgs) >= 2 and all(i[1] > 0 and i[3] <= w for i in imgs), f"{imgs} bg={bg}")
        check(f"B {tag} {w}px no overflow", over <= 0, over)
        await page.screenshot(path=f"/tmp/shots/p5_b_{tag}_{w}.jpg", type="jpeg", quality=30)


async def part_b(b):
    ctx, page = await new_page(b, pictures=True)
    await page.goto(BASE + "/entry", wait_until="domcontentloaded")
    await page.wait_for_timeout(3000)
    await pictures_check(page, "signedout")
    await ctx.close()
    ctx, page = await new_page(b, pictures=True)
    await sign_in(page)
    await pictures_check(page, "signedin")
    check("B no page errors", not ERRORS, ERRORS)
    await ctx.close()


async def part_c(b):
    ctx, page = await new_page(b)
    await page.goto(BASE + f"/matched/{PSHIFT}", wait_until="domcontentloaded")
    check("C shift screen signed out", await visible(page, "matched-attempt", 40000))
    await page.locator(tid("matched-attempt")).first.click()
    check("C signup sheet", await visible(page, "matched-signup-sheet", 10000))
    await page.locator(tid("matched-signup-yes")).first.click()
    await page.wait_for_url(re.compile(r".*/entry.*"), timeout=15000)
    title = await page.locator(tid("entry-title")).first.inner_text() if await visible(page, "entry-title", 15000) else ""
    check("C entry in sign-up mode", "Start your next chapter." in title, f"{title} | {page.url}")
    has_confirm = await visible(page, "entry-confirm-pin-input", 5000)
    check("C confirm PIN field shown", has_confirm)
    await page.fill(tid("entry-phone-input"), "9000004290")
    await page.fill(tid("entry-pin-input"), "4290")
    if has_confirm:
        await page.fill(tid("entry-confirm-pin-input"), "4290")
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.locator(tid("entry-continue-button")).first.click()
    await page.wait_for_timeout(8000)
    body = (await page.locator("#root").inner_text())[:300].replace("\n", " | ")
    print("  after continue:", page.url, body)
    if "/entry" in page.url:
        err = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid*=error]')).map(e => e.textContent).join(' / ')")
        print("  entry error:", err)
        await page.screenshot(path="/tmp/shots/p5_c_entry.jpg", type="jpeg", quality=30)
    for _ in range(3):
        if f"/matched/{PSHIFT}" in page.url:
            break
        name = page.locator(tid("aits-name-input"))
        if await name.count():
            await name.first.fill("TEST Matched QA")
            await page.locator(tid("aits-name-save")).first.click()
        await page.wait_for_timeout(5000)
    check("C back on the shift after sign-up", f"/matched/{PSHIFT}" in page.url, page.url)
    if await visible(page, "matched-attempt", 20000):
        await page.locator(tid("matched-attempt")).first.click()
        try:
            await page.wait_for_url(re.compile(rf".*/set/{PAPER}.*"), timeout=20000)
        except Exception:
            pass
        check("C matched-attempt opens the paper page", f"/set/{PAPER}" in page.url and await visible(page, "set-detail-screen", 30000), page.url)
    await page.screenshot(path="/tmp/shots/p5_c.jpg", type="jpeg", quality=30)
    await ctx.close()


async def part_d(b):
    for on in (True, False):
        ctx, page = await new_page(b, switch=on, one_shift=True)
        await sign_in(page)
        await page.wait_for_timeout(5000)
        n = await page.locator(tid("home-matched")).count()
        txt = (await page.locator(tid("home-matched")).first.inner_text())[:200].replace("\n", " | ") if n else ""
        if on:
            check("D switch on: home-matched card with the shift", n > 0 and ("22 Jan" in txt or "6" in txt), txt)
        else:
            check("D switch off: no home-matched", n == 0, txt)
        await page.screenshot(path=f"/tmp/shots/p5_d_{on}.jpg", type="jpeg", quality=30)
        await ctx.close()


async def part_reg(b):
    ctx, page = await new_page(b)
    tests = []

    async def grab(r):
        if "/api/jl/my/tests" in r.url and r.request.method == "GET":
            try:
                tests.append(await r.json())
            except Exception:
                pass
    page.on("response", grab)
    await sign_in(page)
    await page.get_by_text("MY TESTS", exact=True).first.click()
    await page.wait_for_timeout(8000)
    ids = re.findall(r'"(?:attempt_id|id)":\s*"([0-9a-f-]{36})"', json.dumps(tests))
    st = json.loads(STATE.read_text())
    other = [i for i in dict.fromkeys(ids) if i not in (st["attempt"], PAPER)]
    print("  my tests ids:", other[:6], flush=True)
    done = 0
    for att in other[:25]:
        await page.goto(BASE + f"/result/{att}", wait_until="domcontentloaded")
        await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('share_gate')) localStorage.removeItem(k); }")
        await page.wait_for_timeout(6000)
        if not await page.locator(tid("result-tab-solutions")).count():
            continue
        if "MISFIRE" in (await page.locator(tid("result-header")).first.inner_text()).upper():
            continue
        MATCHED_CALLS.clear()
        await page.locator(tid("result-tab-solutions")).first.click()
        await page.wait_for_timeout(4000)
        for n in (1, 2):
            if await page.locator(tid(f"solution-question-{n}")).count():
                await page.locator(tid(f"solution-question-{n}")).first.click()
                await page.wait_for_timeout(1500)
        title = (await page.locator(tid("result-header")).first.inner_text())[:60].replace("\n", " ")
        check(f"R ordinary solutions no matched-with ({title})", await page.locator(tid("matched-with")).count() == 0 and not any(c.startswith("/paper/") for c in MATCHED_CALLS), MATCHED_CALLS)
        done += 1
        if done >= 3:
            break
    await page.goto(BASE + "/matched", wait_until="domcontentloaded")
    await page.wait_for_timeout(5000)
    body = (await page.locator("#root").inner_text())[:300].replace("\n", " | ")
    check("R /matched list shows shifts", "Jan" in body, body)
    await page.goto(BASE + f"/matched/{PSHIFT}", wait_until="domcontentloaded")
    check("R shift page", await visible(page, "matched-shift-list", 30000))
    await page.goto(BASE + "/shift", wait_until="domcontentloaded")
    await page.wait_for_timeout(6000)
    check("R /shift screen renders", len(await page.locator("#root").inner_text()) > 50, (await page.locator("#root").inner_text())[:120].replace("\n", " | "))
    check("R no page errors", not ERRORS, ERRORS)
    await ctx.close()


async def main(part):
    Path("/tmp/shots").mkdir(exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        try:
            await {"start": part_start, "a1": part_a1, "a2": part_a2, "a3": part_a3, "submit": part_submit, "b": part_b, "c": part_c, "d": part_d, "reg": part_reg}[part](b)
        except Exception as e:
            check(f"{part} ran to the end", False, repr(e)[:300])
        await b.close()
    print("WRITES:", WRITES[:40])
    print("ERRORS:", ERRORS[:5])
    print("RESULT", sum(ok for _, ok in RES), "/", len(RES))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "a1"))
