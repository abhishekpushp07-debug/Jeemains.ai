# T1 iteration 221 (copy of 220, non-Figtree chars = 1000, CELL_CHROME 48 -> textW 81 at 340 solo, 106 at 390): static sweep of all served NEET Biology figure cards: replay useOptionGrid (Figtree-800 advance table +4%, CELL_CHROME 42) at 340 solo (textW 87)
# and measure each option word in the real font (Figtree-600, canvas) to list words that would break mid-word in the 2x2 grid.
import asyncio, os, sys, json, requests
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
TEXTW = float(sys.argv[1]) if len(sys.argv) > 1 else 87.0
import re
SRC = open("/app/frontend/src/rapid/Diagram.tsx").read()
WIDTH = [int(x) for x in re.search(r"const WIDTH = \[(.*?)\];", SRC, re.S).group(1).replace("\n", "").split(",")]
def ww(w, size): return sum(WIDTH[ord(ch) - 32] if 32 <= ord(ch) <= 126 else 1000 for ch in w) / 1000 * size * 1.04
cards, p, pages = [], 1, 1
while p <= pages:
    for sub in ("Biology",):
        j = requests.get(f"{BASE}/api/rf/cards", params={"exam": "NEET", "subject": sub, "page": p, "limit": 200}, timeout=60, headers={"X-WC-Build": "1", "X-WC-Type": "neet"}).json(); pages = j["pages"]
        cards += [c for c in (j.get("cards") or j.get("items") or []) if c.get("diagram")]
    p += 1
def two(c):
    d = c["diagram"]; o = c.get("options") or []
    return d.get("kind") != "picture" or bool(d.get("target")) or (bool(o) and all(len(str(x)) <= 20 for x in o))
plan = []
for c in cards:
    if not two(c): continue
    words = [w for o in c["options"] for w in str(o).split()]
    if not all(ww(w, 12) <= TEXTW for w in words): continue
    fs = 14 if all(ww(w, 14) <= TEXTW for w in words) else 12
    plan.append({"id": c["id"], "ch": c.get("chapter"), "fs": fs, "words": sorted(set(words), key=len)[-6:]})
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": 340, "height": 720})
        await page.goto(BASE); await page.wait_for_timeout(6000)
        res = await page.evaluate("""async (plan) => { await document.fonts.ready; const ctx = document.createElement('canvas').getContext('2d');
          const loaded = [...document.fonts].filter(f => f.family.includes('Figtree-600') && f.status === 'loaded').length;
          const out = []; for (const c of plan) { ctx.font = `600 ${c.fs}px Figtree-600`; for (const w of c.words) { const m = ctx.measureText(w).width; if (m > %s + 0.01) out.push([c.id, c.ch, c.fs, w, Math.round(m * 10) / 10]); } } return { loaded, out }; }""" % TEXTW, plan)
        await b.close()
    print("figure cards", len(cards), "| 2x2 grid planned at textW", TEXTW, ":", len(plan), "| fs14", sum(1 for x in plan if x["fs"] == 14), "| Figtree-600 faces loaded", res["loaded"])
    bad = res["out"]; ids = sorted({x[0] for x in bad})
    print("grid cards with a word wider than the cell (mid-word break):", len(ids))
    agg = {}
    for i, ch, fs, w, m in bad: agg.setdefault((w, fs, m), set()).add(i)
    for (w, fs, m), s in sorted(agg.items(), key=lambda x: -len(x[1]))[:25]: print(f"  {w!r} @{fs}px = {m}px on {len(s)} cards e.g. {sorted(s)[:2]}")
asyncio.run(main())
