"""T1 Pocket 5: the shift paper's Rank Card in Analysis — all cases (TEST account A only; Dream writes faked in the browser).
python3 /app/tests/t1_shift_rankcard_pocket5.py [case ...]   (no args = all cases)"""
import asyncio, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A, never the owner's
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"
MISFIRE = "5fbe62ef-6090-4d04-9e08-75e6ceb853f9"
WHOLE, PART, NTA = "jee-main-pyq-2026-04-06-s1", "jee-main-pyq-2026-04-08-s2", "jee-main-pyq-2026-04-06-s2"
YOU = {"rank": 123, "name": "TEST", "named": True, "handle": "u1", "score": 172, "attempted": 70, "accuracy": 0.8, "time": 9000, "is_you": True}
BOARD = {"state": "ready", "n": 4560, "rows": [], "around": [], "found": [], "you": YOU}
RES, ERRORS, WRITES = [], [], []
STATE = "/tmp/t1_p5_state.json"

SHARE_STUB = """() => {
  window.__shared = []; window.__opened = [];
  const o = window.open; window.open = (u, ...a) => { window.__opened.push(String(u)); return null; };
}"""


def check(name, ok, info=""):
    RES.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info)[:500] if info != "" else ""), flush=True)


def inner(j):
    return j["data"] if isinstance(j, dict) and isinstance(j.get("data"), dict) else j


async def new_ctx(b, width=390, height=844, state=True):
    ctx = await b.new_context(viewport={"width": width, "height": height}, storage_state=STATE if state else None)

    async def dream(route):
        if route.request.method == "GET":
            await route.fallback(); return
        WRITES.append("FAKED " + route.request.method + " " + route.request.url.split("/api/")[1][:80])
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def jl_writes(route):
        req = route.request
        if req.method != "GET" and "/auth" not in req.url:
            WRITES.append("SEEN " + req.method + " " + req.url.split("/api/")[1][:80])
        await route.fallback()
    await ctx.route(re.compile(r".*/api/jl/.*"), jl_writes)
    return ctx


async def setup(ctx, set_id, count, maximum, board, paper=None, est_fail=False):
    async def result(route):
        r = await route.fetch()
        j = await r.json()
        d = inner(j)
        if isinstance(d, dict) and d.get("summary") and set_id:
            d.update({"test_kind": "shift", "set_id": set_id, "count": count})
            d["summary"].update({"maximum": maximum, "score": 172})
        await route.fulfill(response=r, body=json.dumps(j))
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/results.*"), result)

    async def lb(route):
        if board is None:
            await route.fallback(); return
        if board == 500:
            await route.fulfill(status=500, content_type="application/json", body='{"data":null,"error":{"code":"http_500","message":"x"}}'); return
        await route.fulfill(status=200, content_type="application/json", body=json.dumps(board))
    await ctx.route(re.compile(rf".*/api/jl/attempts/{AID}/leaderboard.*"), lb)
    if paper is not None:
        async def pp(route):
            await route.fulfill(status=paper[0], content_type="application/json", body=paper[1])
        await ctx.route(re.compile(r".*/api/shift/paper/.*"), pp)
    if est_fail:
        async def ef(route):
            await route.fulfill(status=500, content_type="application/json", body='{"detail":"boom"}')
        await ctx.route(re.compile(r".*/api/rank/estimate.*"), ef)


async def open_result(ctx, aid=AID, wait=7000):
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    papers = []
    page.on("response", lambda r: papers.append((r.url.split("/api/")[1], r.status)) if "/api/shift/paper/" in r.url or "/api/rank/estimate" in r.url else None)
    await page.add_init_script("window.__x=1")
    await page.goto(f"{BASE}/result/{aid}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=60000)
    await page.wait_for_timeout(wait)
    return page, papers


async def card_text(page):
    card = page.locator('[data-testid="shift-rank-card"]')
    n = await card.count()
    return n, ((await card.first.inner_text()) if n else "")


async def tid(page, t):
    loc = page.locator(f'[data-testid="{t}"]')
    return (await loc.first.inner_text()).strip() if await loc.count() else None


CUT_JS = """() => {
  const card = document.querySelector('[data-testid="shift-rank-card"]'); if (!card) return ['no card'];
  const out = [];
  for (const el of card.querySelectorAll('div')) {
    if (!el.childNodes.length || [...el.childNodes].some(c => c.nodeType === 1)) continue;
    const t = el.textContent.trim(); if (!t) continue;
    const cs = getComputedStyle(el);
    if ((el.scrollWidth > el.clientWidth + 1 && cs.overflow !== 'visible') || (el.scrollHeight > el.clientHeight + 2 && cs.overflow !== 'visible'))
      out.push(t.slice(0, 40) + ' [' + el.scrollWidth + '>' + el.clientWidth + ',' + el.scrollHeight + '>' + el.clientHeight + ']');
    const r = el.getBoundingClientRect(), c = card.getBoundingClientRect();
    if (r.right > c.right + 1 || r.left < c.left - 1) out.push('outside: ' + t.slice(0, 30));
  }
  return out;
}"""

CONTRAST_JS = """() => {
  const lum = s => { const m = s.match(/\\d+(\\.\\d+)?/g).map(Number); const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
  const notes = document.querySelector('[data-testid="shift-rank-notes"]'); if (!notes) return null;
  const t = [...notes.querySelectorAll('div')].find(d => d.textContent.trim() && ![...d.childNodes].some(c => c.nodeType === 1));
  let bg = 'rgba(0, 0, 0, 0)', el = notes;
  while (el && (bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent')) { bg = getComputedStyle(el).backgroundColor; el = el.parentElement; }
  const a = lum(getComputedStyle(t).color), b = lum(bg);
  return { color: getComputedStyle(t).color, bg, ratio: Math.round(((Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)) * 100) / 100 };
}"""


async def sizes(page, ids):
    out = {}
    for t in ids:
        loc = page.locator(f'[data-testid="{t}"]')
        if await loc.count():
            bb = await loc.first.bounding_box()
            out[t] = (round(bb["width"]), round(bb["height"])) if bb else None
    return out


async def c_whole(b, width=390, height=844):
    ctx = await new_ctx(b, width, height)
    await setup(ctx, WHOLE, 75, 300, BOARD)
    page, papers = await open_result(ctx)
    n, t = await card_text(page)
    tag = f"whole {width}"
    check(f"{tag}: card shown", n == 1, papers)
    check(f"{tag}: big #123", await tid(page, "shift-rank-big") == "#123", await tid(page, "shift-rank-big"))
    check(f"{tag}: line TOP 2.7% · 4,560 STUDENTS", (await tid(page, "shift-rank-line") or "").upper().find("TOP 2.7% · 4,560 STUDENTS") >= 0, await tid(page, "shift-rank-line"))
    check(f"{tag}: score 172 / 300", "172 / 300" in (await tid(page, "shift-rank-score") or ""), await tid(page, "shift-rank-score"))
    check(f"{tag}: MEMORY BASED badge + foot", "MEMORY BASED" in t and "JEE MAIN · SHIFT 2" in t and "20 Jan 2027 · 3 – 6 PM" in t.replace("\u00a0", " "), t[:400])
    check(f"{tag}: expected block (real estimate)", await tid(page, "shift-rank-expected") is not None and await tid(page, "shift-rank-pct") and await tid(page, "shift-rank-crl"),
          (await tid(page, "shift-rank-pct"), await tid(page, "shift-rank-crl"), [p for p in papers if "estimate" in p[0]]))
    check(f"{tag}: no text cut / outside in card", True if not (cut := await page.evaluate(CUT_JS)) else False, cut)
    sz = await sizes(page, ["shift-rank-share", "shift-rank-colleges"])
    check(f"{tag}: buttons >= 44px tall", all(v and v[1] >= 44 for v in sz.values()) and len(sz) == 2, sz)
    con = await page.evaluate(CONTRAST_JS)
    check(f"{tag}: notes contrast >= 4.5", con and con["ratio"] >= 4.5, con)
    # order: card above the Dream meter
    pos = await page.evaluate("""() => ['shift-rank-card','result-dream'].map(t => { const e = document.querySelector(`[data-testid="${t}"]`); return e ? Math.round(e.getBoundingClientRect().top + window.scrollY) : null; })""")
    check(f"{tag}: Dream meter still there, card above it", pos[1] is not None and pos[0] is not None and pos[0] < pos[1], pos)
    await page.locator('[data-testid="shift-rank-card"]').scroll_into_view_if_needed()
    await page.wait_for_timeout(600)
    await page.screenshot(path=f"/tmp/t1p5_whole_{width}.jpg", quality=40)
    if width == 390:
        # WhatsApp share (web): navigator.share with a file, and the wa.me fallback
        await page.evaluate("""() => { window.__shared = []; window.__opened = [];
          navigator.canShare = () => true; navigator.share = d => { window.__shared.push(d.text || ''); return Promise.resolve(); };
          window.open = (u) => { window.__opened.push(String(u)); return null; }; }""")
        await page.click('[data-testid="shift-rank-share"]', force=True)
        await page.wait_for_timeout(4000)
        sh = await page.evaluate("() => ({s: window.__shared, o: window.__opened, url: location.href})")
        cap = (sh["s"] or [""])[0] or " ".join(sh["o"])
        from urllib.parse import unquote
        cap = unquote(cap)
        check("share (navigator.share path): caption Rank Card, #123, JEE Main 20 Jan 2027 · Shift 2", "Rank Card" in cap and "#123" in cap and "JEE Main 20 Jan 2027 · Shift 2" in cap, sh)
        await page.evaluate("""() => { window.__shared = []; window.__opened = []; navigator.canShare = undefined; }""")
        await page.click('[data-testid="shift-rank-share"]', force=True)
        await page.wait_for_timeout(3000)
        sh2 = await page.evaluate("() => ({s: window.__shared, o: window.__opened, url: location.href})")
        cap2 = unquote(" ".join(sh2["o"]) + " " + sh2["url"])
        check("share (no file share -> WhatsApp link): caption has Rank Card + #123", "Rank Card" in cap2 and "#123" in cap2, str(sh2)[:400])
        if "/result/" not in page.url:
            await page.goto(f"{BASE}/result/{AID}"); await page.wait_for_selector('[data-testid="shift-rank-colleges"]', timeout=60000)
        await page.click('[data-testid="shift-rank-colleges"]', force=True)
        await page.wait_for_timeout(4000)
        ok = "/rank" in page.url and await page.locator('[data-testid="rank-exam-jee"]').count() > 0
        check("College predictor -> Rank tab with College predictor open", ok, page.url)
        await page.screenshot(path="/tmp/t1p5_college.jpg", quality=40)
    await ctx.close()


async def c_part(b):
    ctx = await new_ctx(b)
    await setup(ctx, PART, 62, 248, BOARD)
    page, papers = await open_result(ctx)
    n, t = await card_text(page)
    check("part: rank shown", await tid(page, "shift-rank-big") == "#123", t[:200])
    check("part: PART PAPER 62 / 75 sawaal", "62 / 75 sawaal" in (await tid(page, "shift-rank-paper") or "") and "PART PAPER" in t.upper(), await tid(page, "shift-rank-paper"))
    check("part: no expected block, no College predictor, no estimate call", await tid(page, "shift-rank-expected") is None and await tid(page, "shift-rank-colleges") is None
          and not any("estimate" in p[0] for p in papers), papers)
    check("part: score 172 / 248", "172 / 248" in (await tid(page, "shift-rank-score") or ""), await tid(page, "shift-rank-score"))
    await page.locator('[data-testid="shift-rank-card"]').scroll_into_view_if_needed()
    await page.screenshot(path="/tmp/t1p5_part.jpg", quality=40)
    await ctx.close()


async def c_simple(b, label, set_id, board, expect, paper=None, est_fail=False, width=390, height=844):
    ctx = await new_ctx(b, width, height)
    await setup(ctx, set_id, 75, 300, board, paper, est_fail)
    page, papers = await open_result(ctx)
    n, t = await card_text(page)
    big, line = await tid(page, "shift-rank-big"), await tid(page, "shift-rank-line")
    ok, info = expect(n, t, big, line, page, papers)
    if callable(ok):
        ok = await ok()
    check(label, ok, info)
    if label.startswith("NTA") or label.startswith("sealed"):
        cut = await page.evaluate(CUT_JS)
        check(label + " (no cut)", n and not cut, cut)
        await page.locator('[data-testid="shift-rank-card"]').scroll_into_view_if_needed()
        await page.screenshot(path=f"/tmp/t1p5_{label.split(':')[0].replace(' ', '_')}.jpg", quality=40)
    await ctx.close()


def not_ready(note):
    return lambda n, t, big, line, page, papers: (n == 1 and big == "172 / 300" and "#" not in t and (line or "") == note.upper(), (big, line, t[:200]))


async def c_plain(b):
    ctx = await new_ctx(b)
    page, papers = await open_result(ctx)
    n, _ = await card_text(page)
    check("ordinary chapter result: no Rank Card, /api/shift/paper 404", n == 0 and any(p[1] == 404 for p in papers if "shift/paper" in p[0]), papers)
    await page.screenshot(path="/tmp/t1p5_plain.jpg", quality=40)
    await ctx.close()


async def c_misfire(b):
    ctx = await new_ctx(b)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(str(e)[:200]))
    await page.goto(f"{BASE}/result/{MISFIRE}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="result-analysis-panel"]', timeout=60000)
    await page.wait_for_timeout(6000)
    check("Misfire result: Samajh gaya block, no shift card", await page.locator('[data-testid="result-misfire-understood"]').count() > 0
          and await page.locator('[data-testid="shift-rank-card"]').count() == 0, await tid(page, "result-misfire-understood-count"))
    await page.goto(f"{BASE}/", wait_until="domcontentloaded")
    try:
        await page.wait_for_selector('[data-testid="home-tile-choice"]', timeout=45000); check("Home loads", True)
    except Exception as e:  # noqa: BLE001
        check("Home loads", False, repr(e)[:200])
    await page.goto(f"{BASE}/shift", wait_until="domcontentloaded")
    try:
        await page.wait_for_selector('[data-testid="shift-screen"]', timeout=45000); await page.wait_for_timeout(2500)
        check("/shift loads", True, (await page.locator('[data-testid="shift-screen"]').inner_text())[:160].replace("\n", " | "))
    except Exception as e:  # noqa: BLE001
        check("/shift loads", False, repr(e)[:200])
    await ctx.close()


async def main():
    only = set(sys.argv[1:])
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await new_ctx(b, state=False)
        page = await ctx.new_page()
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False)
        await ctx.storage_state(path=STATE)
        await ctx.close()
        cases = {
            "whole": lambda: c_whole(b),
            "whole340": lambda: c_whole(b, 340, 740),
            "part": lambda: c_part(b),
            "nta": lambda: c_simple(b, "NTA official: badge NTA OFFICIAL, Shift 1 21 Jan", NTA, BOARD,
                                    lambda n, t, big, line, p, pp: (n == 1 and "NTA OFFICIAL" in t and "21 Jan 2027" in t and "SHIFT 1" in t, t[:300])),
            "nta340": lambda: c_simple(b, "NTA340: badge NTA OFFICIAL", NTA, BOARD, lambda n, t, big, line, p, pp: (n == 1 and "NTA OFFICIAL" in t, t[:200]), width=340, height=740),
            "sealed": lambda: c_simple(b, "sealed: score + RANK_NOTE caps", WHOLE, {"state": "sealed", "n": 0, "rows": [], "around": [], "found": []}, not_ready("Rank sabka time khatam hone par aayega")),
            "preparing": lambda: c_simple(b, "preparing: score + note", WHOLE, {"state": "preparing", "n": 0, "rows": [], "around": [], "found": []}, not_ready("Class ka data ban raha hai…")),
            "lb500": lambda: c_simple(b, "leaderboard 500: score + fallback line, no #", WHOLE, 500,
                                      lambda n, t, big, line, p, pp: (n == 1 and big == "172 / 300" and "#" not in t, (big, line))),
            "younull": lambda: c_simple(b, "ready but you null: not ranked", WHOLE, {**BOARD, "you": None},
                                        lambda n, t, big, line, p, pp: (n == 1 and big == "172 / 300" and "#" not in t, (big, line))),
            "rankgtn": lambda: c_simple(b, "you.rank > n: not ranked", WHOLE, {**BOARD, "n": 100},
                                        lambda n, t, big, line, p, pp: (n == 1 and big == "172 / 300" and "#" not in t, (big, line))),
            "rankstr": lambda: c_simple(b, "you.rank string/0: not ranked", WHOLE, {**BOARD, "you": {**YOU, "rank": 0}},
                                        lambda n, t, big, line, p, pp: (n == 1 and "#0" not in t, (big, line))),
            "plain": lambda: c_plain(b),
            "paper500": lambda: c_simple(b, "/api/shift/paper 500: no card", WHOLE, BOARD, lambda n, t, big, line, p, pp: (n == 0, pp), paper=(500, '{"detail":"x"}')),
            "garbage": lambda: c_simple(b, "/api/shift/paper garbage: no card", WHOLE, BOARD, lambda n, t, big, line, p, pp: (n == 0, pp), paper=(200, 'not json <html>')),
            "badshape": lambda: c_simple(b, "/api/shift/paper wrong shape: no card", WHOLE, BOARD, lambda n, t, big, line, p, pp: (n == 0, pp),
                                         paper=(200, json.dumps({"shift": "x", "day": 5, "n": "2", "count": 0, "maximum": -1}))),
            "estfail": lambda: c_simple(b, "estimate 500: card without expected block", WHOLE, BOARD,
                                        lambda n, t, big, line, p, pp: (n == 1 and big == "#123" and "EXPECTED JEE MAIN" not in t and "College predictor" not in t, (t[:200], pp)), est_fail=True),
            "misfire": lambda: c_misfire(b),
        }
        for k, f in cases.items():
            if only and k not in only:
                continue
            try:
                await f()
            except Exception as e:  # noqa: BLE001
                check(f"case {k} ran", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    print("writes:", sorted(set(WRITES)))
    print(f"\n{sum(RES)}/{len(RES)} passed")


if __name__ == "__main__":
    asyncio.run(main())
