# Pocket D (9 Dec 2026): the sign-in Quiz key as one frosted glass card. No tap is made here (the guest doors have
# their own suites); this reads the signed-out sign-in screen only.
#   record: python3 tests/quiz_glass_check.py record <tag> <width> <height>  -> /tmp/quiz_<tag>_<w>x<h>.json
#   check:  python3 tests/quiz_glass_check.py check <before> <after> <width> <height>
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
IDS = ["entry-quiz", "entry-quiz-card", "entry-quiz-dock", "entry-quiz-gem", "entry-quiz-label", "entry-quiz-tab", "entry-quiz-line", "entry-quiz-motto",
       "entry-tab-login", "entry-phone-input", "entry-pin-input", "entry-continue-button"]
MEASURE = """ids => {
  const q = id => document.querySelector(`[data-testid="${id}"]`);
  const b = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
  const card = q('entry-quiz-card'), key = q('entry-quiz');
  const cs = card ? getComputedStyle(card) : null, ks = key ? getComputedStyle(key) : null;
  return { boxes: Object.fromEntries(ids.map(i => [i, b(q(i))])),
           card: cs ? { radius: cs.borderTopLeftRadius, rim: cs.borderTopColor, rimWidth: cs.borderTopWidth, overflow: cs.overflow,
                        layers: card.querySelectorAll(':scope > div').length } : null,
           keyShadow: ks ? ks.boxShadow : null, keyRadius: ks ? ks.borderTopLeftRadius : null,
           words: key ? key.innerText : "", label: key ? key.getAttribute('aria-label') : "",
           sideways: document.documentElement.scrollWidth > innerWidth };
}"""

async def record(tag, W, H):
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": H})
        page = await ctx.new_page()
        page.on("pageerror", lambda x: errs.append(str(x)[:200]))
        await page.goto(BASE + "/entry")
        await page.wait_for_selector('[data-testid="entry-quiz"]', timeout=90000)
        await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=60000)
        await asyncio.sleep(3)
        m = await page.evaluate(MEASURE, IDS)
        m["errs"] = errs
        await page.screenshot(path=f"/tmp/quiz_{tag}_{W}x{H}.jpeg", quality=45, type="jpeg")
        await b.close()
    json.dump(m, open(f"/tmp/quiz_{tag}_{W}x{H}.json", "w"))
    print(tag, W, H, "recorded", {k: v for k, v in m["boxes"].items() if k in ("entry-quiz", "entry-phone-input", "entry-continue-button")}, "errors", errs[:2])

def check(before, after, W, H):
    a0 = json.load(open(f"/tmp/quiz_{before}_{W}x{H}.json")); a1 = json.load(open(f"/tmp/quiz_{after}_{W}x{H}.json"))
    B0, B1 = a0["boxes"], a1["boxes"]
    res = []
    def ok(name, cond, info=""):
        res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {str(info)[:300]}"))
    inside = lambda o, i: o and i and i[0] >= o[0] - 0.5 and i[1] >= o[1] - 0.5 and i[0] + i[2] <= o[0] + o[2] + 0.5 and i[1] + i[3] <= o[1] + o[3] + 0.5
    ok("no page errors", not a1["errs"], a1["errs"])
    ok("the glass card is there, in the Quiz key", B1["entry-quiz-card"] and inside(B1["entry-quiz"], B1["entry-quiz-card"]), (B1["entry-quiz"], B1["entry-quiz-card"]))
    ok("dock, diamond, QUIZ and the teal tab sit inside the card", all(inside(B1["entry-quiz-card"], B1[t]) for t in ("entry-quiz-dock", "entry-quiz-gem", "entry-quiz-label", "entry-quiz-tab")),
       {t: B1[t] for t in ("entry-quiz-card", "entry-quiz-dock", "entry-quiz-tab")})
    ok("diamond on the dock, dock above the teal tab", inside(B1["entry-quiz-dock"], B1["entry-quiz-gem"]) and B1["entry-quiz-dock"][1] + B1["entry-quiz-dock"][3] <= B1["entry-quiz-tab"][1])
    c = a1["card"] or {}
    ok("rounded glass with a white rim, clipped", c.get("radius") == "32px" and c.get("rim") in ("rgb(255, 255, 255)", "rgba(255, 255, 255, 1)") and c.get("overflow") == "hidden", c)
    ok("its two light layers are drawn (base and gloss)", c.get("layers", 0) >= 3, c)
    ok("a soft shadow under the key", a1["keyShadow"] not in (None, "", "none") and a1["keyRadius"] == "32px", (a1["keyShadow"], a1["keyRadius"]))
    ok("same words as before", a1["words"].split() == a0["words"].split(), (a0["words"], a1["words"]))
    ok("same screen-reader name as before", a1["label"] == a0["label"], a1["label"])
    ok("everything inside the screen's width, no sideways scroll", all(v is None or (v[0] >= 0 and v[0] + v[2] <= W) for v in B1.values()) and not a1["sideways"])
    ok("Quiz stays above the sign-in tabs and form", B1["entry-quiz"][1] + B1["entry-quiz"][3] <= B1["entry-tab-login"][1] and B1["entry-tab-login"][1] < B1["entry-phone-input"][1])
    ok("teal tab as wide as it was or wider (reads the same)", B1["entry-quiz-tab"][2] >= B0["entry-quiz-tab"][2] - 40, (B0["entry-quiz-tab"], B1["entry-quiz-tab"]))
    shift = B1["entry-phone-input"][1] - B0["entry-phone-input"][1]
    print(f"INFO the sign-in form moved down by {shift}px at {W}x{H}; Continue at y={B1['entry-continue-button'][1]} (before {B0['entry-continue-button'][1]})")
    ok("the form moved down by at most 60px", shift <= 60, shift)
    ok("Continue still on the first screen if it was before", B0["entry-continue-button"][1] + B0["entry-continue-button"][3] > H or B1["entry-continue-button"][1] + B1["entry-continue-button"][3] <= H,
       (B0["entry-continue-button"], B1["entry-continue-button"]))
    print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed at {W}x{H}")
    sys.exit(0 if all(res) else 1)

def gate(W, H):
    """The regression gate's form: record now and check what must always hold (form positions measured 9 Dec 2026)."""
    asyncio.run(record("gate", W, H))
    a = json.load(open(f"/tmp/quiz_gate_{W}x{H}.json")); B = a["boxes"]
    res = []
    def ok(name, cond, info=""):
        res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {str(info)[:300]}"))
    inside = lambda o, i: o and i and i[0] >= o[0] - 0.5 and i[1] >= o[1] - 0.5 and i[0] + i[2] <= o[0] + o[2] + 0.5 and i[1] + i[3] <= o[1] + o[3] + 0.5
    ok("no page errors", not a["errs"], a["errs"])
    ok("the glass card holds the dock, diamond, QUIZ and the teal tab", inside(B["entry-quiz"], B["entry-quiz-card"]) and all(inside(B["entry-quiz-card"], B[t]) for t in ("entry-quiz-dock", "entry-quiz-gem", "entry-quiz-label", "entry-quiz-tab")))
    c = a["card"] or {}
    ok("rounded glass with a white rim, clipped, two light layers", c.get("radius") == "32px" and c.get("rim") in ("rgb(255, 255, 255)", "rgba(255, 255, 255, 1)") and c.get("overflow") == "hidden" and c.get("layers", 0) >= 3, c)
    ok("the words", "QUIZ" in a["words"] and "NO PEN, ONLY BRAIN." in a["words"] and "Challenge yourself" in a["words"], a["words"])
    ok("inside the screen's width, no sideways scroll", all(v is None or (v[0] >= 0 and v[0] + v[2] <= W) for v in B.values()) and not a["sideways"])
    ok("Quiz above the sign-in tabs and form", B["entry-quiz"][1] + B["entry-quiz"][3] <= B["entry-tab-login"][1] < B["entry-phone-input"][1])
    try:
        b0 = json.load(open(f"/tmp/quiz_before_{W}x{H}.json"))["boxes"]["entry-phone-input"][1]
    except Exception:
        b0 = None
    if b0 is not None:
        ok("the form at most 60px lower than before the card (9 Dec)", B["entry-phone-input"][1] - b0 <= 60, (b0, B["entry-phone-input"][1]))
    print(f"\n{sum(res)} passed, {len(res) - sum(res)} failed at {W}x{H}")
    sys.exit(0 if all(res) else 1)

if sys.argv[1] == "gate":
    gate(int(sys.argv[2]), int(sys.argv[3]))
elif sys.argv[1] == "record":
    asyncio.run(record(sys.argv[2], int(sys.argv[3]), int(sys.argv[4])))
else:
    check(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
