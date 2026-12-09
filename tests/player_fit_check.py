# Pockets B + C (9 Dec 2026): the test player's "Previous" key and options two to a row.
# Read only: the QA learner's real Mock 1 (AITS) shown as if still open, changed in the browser only (status active,
# a deadline ahead, no answers); its pictures come from the website by GET; every other non-GET is stopped (418).
#   record: python3 tests/player_fit_check.py record <tag> <width> <height>   -> /tmp/fit_<tag>_<w>x<h>.json
#   check:  python3 tests/player_fit_check.py check <before> <after> <width> <height> [B|BC]
#   gate:   python3 tests/player_fit_check.py gate <width> <height>      (in tests/regress_all.sh)
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/tests")
from shine_helpers import PHONE, PIN

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
AID = "1beba008-0be8-5b0d-bce8-fc62fe9b922e"
tid = lambda t: f'[data-testid="{t}"]'

MEASURE = """() => {
  const q = id => document.querySelector(`[data-testid="${id}"]`);
  const b = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.x*2)/2, Math.round(r.y*2)/2, Math.round(r.width*2)/2, Math.round(r.height*2)/2]; };
  const stem = q('player-piece-stem');
  let s = stem; while (s && !/auto|scroll/.test(getComputedStyle(s).overflowY)) s = s.parentElement;
  const head = q('player-subject-position')?.parentElement?.parentElement;
  const tags = q('player-marking')?.parentElement;
  const pics = [...document.querySelectorAll('[data-testid^="player-piece-"]')].filter(e => /player-piece-\\d+$/.test(e.dataset.testid)).map(e => [e.dataset.testid, b(e)]);
  const cards = Object.fromEntries(['A','B','C','D'].map(k => [k, b(q('player-option-' + k))]).filter(x => x[1]));
  const prev = q('player-prev-button');
  return { pos: q('player-subject-position')?.textContent, scroll: s ? [s.scrollHeight, s.clientHeight] : null,
           head: b(head), tags: b(tags), prev: b(prev), prevText: prev?.innerText.trim(), prevLabel: prev?.getAttribute('aria-label'),
           star: b(q('player-star-button')), zoom: b(q('player-zoom-button')), pics, cards,
           rows: document.querySelectorAll('[data-testid^="player-option-row-"]').length, vw: innerWidth,
           tagw: tags ? [...tags.children].map(c => Math.round(c.getBoundingClientRect().width * 2) / 2) : [],
           hscroll: document.documentElement.scrollWidth > innerWidth + 1 };
}"""

async def record(tag, W, H):
    out, errs, blocked = [], [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(r.url.split("/api/jl/")[1][:60]); return await route.fulfill(status=418, body="{}")
            if r.url.split("?")[0].endswith("/attempts/" + AID):
                res = await route.fetch(); body = await res.json(); d = body["data"]
                d.update(status="active", deadline=time.time() + 3 * 3600, submitted_at=None, summary=None, answers={}, ready_until=None,
                         server_now=time.time(), visited=[], receipt=None, solution=None)
                return await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
            await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("pageerror", lambda x: errs.append(str(x)[:200]))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), PHONE)
        await page.fill(tid("entry-pin-input"), PIN)
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=90000)
        await page.goto(BASE + "/attempt/" + AID)
        await page.wait_for_selector(tid("player-piece-stem"), timeout=90000)
        await asyncio.sleep(2)
        last = int(os.environ.get("N", "75"))  # N=3: a quick look at the first questions only
        for n in range(1, last + 1):
            if n > 1:
                nxt = tid("player-next-button") if await page.locator(tid("player-next-button")).count() else tid("player-next-subject")
                await page.click(nxt)
                await page.wait_for_function("n => (document.querySelector('[data-testid=\"player-subject-position\"]')?.textContent || '').startsWith('Q ' + n + ' ')", arg=n, timeout=20000)
                await asyncio.sleep(0.5)
            out.append(await page.evaluate(MEASURE))
            if n in (2, 15, 55, 61):
                await page.screenshot(path=f"/tmp/fit_{tag}_{W}_q{n}.jpeg", quality=40, type="jpeg")
        if last < 75:
            await b.close(); json.dump({"qs": out, "errs": errs}, open(f"/tmp/fit_{tag}_{W}x{H}.json", "w")); print(tag, "quick", len(out)); return
        # The key beside the star goes back one question.
        await page.click(tid("player-prev-button"))
        await page.wait_for_function("() => (document.querySelector('[data-testid=\"player-subject-position\"]')?.textContent || '').startsWith('Q 74 ')", timeout=20000)
        back = await page.locator(tid("player-subject-position")).inner_text()
        # Picking an option still selects it (the save itself is stopped here: read only). Q71-75 are numerical: back to
        # the last question with options first.
        for _ in range(8):
            if await page.locator(tid("player-option-A")).count():
                break
            await page.click(tid("player-prev-button")); await asyncio.sleep(0.6)
        await page.click(tid("player-option-A")); await asyncio.sleep(0.4)
        picked = await page.locator(tid("player-option-A")).get_attribute("aria-selected")
        await b.close()
    json.dump({"qs": out, "errs": errs, "back": back, "picked": picked, "blocked": sorted(set(blocked))}, open(f"/tmp/fit_{tag}_{W}x{H}.json", "w"))
    print(tag, W, H, "recorded", len(out), "errors", errs[:2], "blocked kinds", sorted(set(x.split("/")[-1] for x in blocked)))

def same_pics(a, b):
    """Pictures appear as they load: the ones on screen both times keep their size, and none went missing."""
    pa, pb = {t: r[2:] for t, r in a["pics"]}, {t: r[2:] for t, r in b["pics"]}
    return len(pb) >= len(pa) and all(pa[t] == pb[t] for t in pa.keys() & pb.keys())

def check(before, after, W, H, parts="BC"):
    A0 = json.load(open(f"/tmp/fit_{before}_{W}x{H}.json")); A1 = json.load(open(f"/tmp/fit_{after}_{W}x{H}.json"))
    q0, q1 = A0["qs"], A1["qs"]
    res = []
    def ok(name, cond, info=""):
        res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {str(info)[:400]}"))
    ok("all 75 questions measured both times", len(q0) == len(q1) == 75, (len(q0), len(q1)))
    ok("no page errors", not A1["errs"], A1["errs"])
    ok("read only: no submit was even tried", not any("submit" in k for k in A0["blocked"] + A1["blocked"]), A1["blocked"])
    # B: the key beside the star.
    first = q1[0]
    ok("B: the key reads Previous", all(x["prevText"] == "Previous" for x in q1), {x["prevText"] for x in q1})
    ok("B: screen readers hear Previous question", all(x["prevLabel"] == "Previous question" for x in q1), {x["prevLabel"] for x in q1})
    ok("B: as tall as the star, on its row, left of it, no overlap", all(x["prev"][3] == 44 and x["prev"][1] == x["star"][1] and x["prev"][0] + x["prev"][2] < x["star"][0] for x in q1), first["prev"])
    ok("B: the header keeps its height and its tags row", all(a["head"][3] == b["head"][3] and a["tags"][3] == b["tags"][3] for a, b in zip(q0, q1)),
       [(a["pos"], a["head"][3], b["head"][3], a["tags"][3], b["tags"][3]) for a, b in zip(q0, q1) if a["head"][3] != b["head"][3] or a["tags"][3] != b["tags"][3]][:4])
    ok("B: zoom stays inside the screen", all(x["zoom"][0] + x["zoom"][2] <= W for x in q1), first["zoom"])
    ok("B: Previous goes back one question (75 -> 74)", A1["back"].startswith("Q 74 "), A1["back"])
    if "C" not in parts:  # pocket B alone: everything else must look exactly as before
        ok("B alone: options, pictures and scrolling exactly as before", all(a["cards"] == b["cards"] and a["scroll"] == b["scroll"] and same_pics(a, b) for a, b in zip(q0, q1)),
           [a["pos"] for a, b in zip(q0, q1) if a["cards"] != b["cards"] or a["scroll"] != b["scroll"] or not same_pics(a, b)][:4])
        print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed at {W}x{H}")
        sys.exit(0 if all(res) else 1)
    # C: options two to a row.
    ok("C: every question and option picture keeps its size", all(same_pics(a, b) for a, b in zip(q0, q1)), [a["pos"] for a, b in zip(q0, q1) if not same_pics(a, b)][:5])
    grid = [x for x in q1 if x["rows"]]
    ok("C: some questions go two to a row", len(grid) >= 10, len(grid))
    ok("C: two a row reads A B / C D", all(x["cards"]["A"][1] == x["cards"]["B"][1] and x["cards"]["A"][0] < x["cards"]["B"][0] and x["cards"]["C"][1] > x["cards"]["A"][1]
                                          and x["cards"]["C"][0] == x["cards"]["A"][0] and x["cards"]["D"][1] == x["cards"]["C"][1] for x in grid), [x["pos"] for x in grid][:3])
    ok("C: both cards of a row equally wide and tall", all(abs(x["cards"]["A"][2] - x["cards"]["B"][2]) <= 1 and x["cards"]["A"][3] == x["cards"]["B"][3] and x["cards"]["C"][3] == x["cards"]["D"][3] for x in grid))
    ok("C: every option card inside the screen, no sideways scroll", all(all(c[0] >= 0 and c[0] + c[2] <= W for c in x["cards"].values()) and not x["hscroll"] for x in q1))
    ok("C: questions not two a row look as before", all(a["cards"] == b["cards"] and a["scroll"] == b["scroll"] for a, b in zip(q0, q1) if not b["rows"]),
       [a["pos"] for a, b in zip(q0, q1) if not b["rows"] and (a["cards"] != b["cards"] or a["scroll"] != b["scroll"])][:4])
    ok("C: no question became longer", all(b["scroll"][0] <= a["scroll"][0] for a, b in zip(q0, q1)), [(a["pos"], a["scroll"], b["scroll"]) for a, b in zip(q0, q1) if b["scroll"][0] > a["scroll"][0]][:4])
    fit0 = sum(x["scroll"][0] <= x["scroll"][1] for x in q0); fit1 = sum(x["scroll"][0] <= x["scroll"][1] for x in q1)
    print(f"INFO fits without scrolling at {W}x{H}: before {fit0}/75, after {fit1}/75")
    ok("C: more questions fit without scrolling", fit1 > fit0 or fit0 == 75, (fit0, fit1))
    ok("C: picking an option still selects it", A1["picked"] == "true", A1["picked"])
    print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed at {W}x{H}")
    sys.exit(0 if all(res) else 1)

def gate(W, H):
    """The regression gate's form (no before/after): record now, then check what must always hold."""
    asyncio.run(record("gate", W, H))
    A = json.load(open(f"/tmp/fit_gate_{W}x{H}.json")); qs = A["qs"]
    res = []
    def ok(name, cond, info=""):
        res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {str(info)[:400]}"))
    ok("all 75 questions shown", len(qs) == 75, len(qs))
    ok("no page errors", not A["errs"], A["errs"])
    ok("read only: no submit was even tried", not any("submit" in k for k in A["blocked"]), A["blocked"])
    ok("B: the key reads Previous, screen readers hear Previous question", all(x["prevText"] == "Previous" and x["prevLabel"] == "Previous question" for x in qs))
    ok("B: as tall as the star, on its row, left of it", all(x["prev"][3] == 44 and x["prev"][1] == x["star"][1] and x["prev"][0] + x["prev"][2] < x["star"][0] for x in qs), qs[0]["prev"])
    if W >= 390:
        ok("B: the tags keep one line (as before the key had its name)", all(x["tags"][3] == 22 for x in qs), sorted({x["tags"][3] for x in qs}))
    ok("B: Previous goes back one question (75 -> 74)", A["back"].startswith("Q 74 "), A["back"])
    grid = [x for x in qs if x["rows"]]
    ok("C: questions with short options go two to a row", len(grid) >= 10, len(grid))
    ok("C: two a row reads A B / C D", all(x["cards"]["A"][1] == x["cards"]["B"][1] and x["cards"]["A"][0] < x["cards"]["B"][0] and x["cards"]["C"][1] > x["cards"]["A"][1]
                                          and x["cards"]["C"][0] == x["cards"]["A"][0] and x["cards"]["D"][1] == x["cards"]["C"][1] for x in grid))
    ok("C: every option card inside the screen, no sideways scroll", all(all(c[0] >= 0 and c[0] + c[2] <= W for c in x["cards"].values()) and not x["hscroll"] for x in qs))
    fit = sum(x["scroll"][0] <= x["scroll"][1] for x in qs)
    floor = {(390, 844): 68, (340, 720): 31}.get((W, H), 0)  # measured on 9 Dec 2026 (before options two a row: 64 and 15)
    ok(f"C: at least {floor} of 75 fit without scrolling", fit >= floor, fit)
    ok("C: picking an option still selects it", A["picked"] == "true", A["picked"])
    print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed at {W}x{H}")
    sys.exit(0 if all(res) else 1)

if sys.argv[1] == "gate":
    gate(int(sys.argv[2]), int(sys.argv[3]))
elif sys.argv[1] == "record":
    asyncio.run(record(sys.argv[2], int(sys.argv[3]), int(sys.argv[4])))
else:
    check(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6] if len(sys.argv) > 6 else "BC")
