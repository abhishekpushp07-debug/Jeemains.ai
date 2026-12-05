# T1 edge cases for Matched pockets 1-3 (headline, max 4 matches + score names, read-only places), at 390 and 340.
# Shifts are shaped by the server's own matched.shape_shift and answered INSIDE the browser (matched_fixture). Nothing written.
#   python3 tests/t1_matched_edges_check.py [390|340]
import asyncio, os, sys
from playwright.async_api import async_playwright

sys.path.insert(0, "/app/tests"); sys.path.insert(0, "/app/backend")
from matched_fixture import fake_matched  # noqa: E402
import matched  # noqa: E402

WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/tmp/t1_matched_edges"
OK, BAD, errors, writes = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + f"{WIDTH}: {name}" + (f"  [{str(info)[:300]}]" if info else ""), flush=True)


def q(text, **more):
    return {"text": text, "options": ["a", "b", "c", "d"], **more}


LONG_HEAD = ("Is shift ke 75 mein se 18 sawaal hamare poore database se match hue: AITS, PYQ, High Chance, Chapter-wise, "
             "Bloodline aur Wing Fire sabhi jagah se, Supercalifragilisticexpialidociouslylongword")
LONG_LABEL = "AITS Mock 12 · Q 5 · " + "Electrostatics_and_Capacitance_Very_Long_Chapter_Name_Without_Spaces_X"
DOCS = {
    "2027-01-26-s1": {"headline": LONG_HEAD, "asked": 75, "items": [
        {"n": 3, "subject": "Physics", "chapter": "K", "jee": q("JEE one-match question"),
         "ours": [q("Our only match", tag="Twin", score=64, source="AITS Mock 2 · Q 9",
                    locations=[{"section": "AITS", "label": LONG_LABEL}, {"section": "Wing Fire", "label": "Wing Fire Day 4 · Q 2"},
                               {"section": "High Chance", "label": "High Chance · Kinematics · Q 1"}, {"section": "Chapter-wise", "label": "Ch 03 · Q 7"},
                               {"section": "Bloodline", "label": "Bloodline 9 · Q 1"}, {"section": "Mocks", "label": "Mock 2 · Q 4"},
                               {"section": "PYQ", "label": "JEE Main 2025 · 22 Jan S1 · Q 3"}]
                    + [{"section": "PYQ", "label": f"JEE Main 2026 · Q {i}"} for i in range(30)])]}]},
    "2027-01-26-s2": {"asked": 75, "items": [
        {"n": 1, "subject": "Mathematics", "chapter": "M", "jee": q("JEE six matches"),
         "ours": [q(f"Ours {j}", tag=t, score=s) for j, (t, s) in enumerate([("Same question", 100), ("Twin", 92.4), ("Mirror", 150), ("", None), ("Same concept", "88"), ("Extra", 50)])]},
        {"n": 2, "subject": "Physics", "chapter": "P", "jee": q("JEE with no valid ours"), "ours": [{"text": "", "images": []}]},
        {"n": 3, "subject": "Chemistry", "chapter": "C", "jee": q("JEE with places not a list"), "ours": [q("Ours places dict", tag="Twin", score=0, locations={"section": "AITS", "label": "x"})]}]},
    "2027-01-27-s1": {"headline": 42, "asked": 60, "items": []},
}
SHIFTS = {k: matched.shape_shift({"_id": k, **v}) for k, v in DOCS.items()}
INDEX = {"total": sum(s["matched"] for s in SHIFTS.values()), "updated_at": 1800000000, "mocks": [],
         "shifts": [{k: v for k, v in s.items() if k != "items"} for s in sorted(SHIFTS.values(), key=lambda s: s["id"], reverse=True)]}


async def text(page, t):
    loc = page.locator(tid(t))
    return (await loc.inner_text()).strip() if await loc.count() else None


async def cut(page, t):
    loc = page.locator(tid(t))
    return await loc.count() > 0 and await loc.first.evaluate("e => { const r = e.getBoundingClientRect(); return e.scrollWidth > e.clientWidth + 1 || r.right > window.innerWidth + 0.5 }")


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844})
        ctx.on("request", lambda r: writes.append(f"{r.method} {r.url}") if r.method != "GET" and "/api/" in r.url and "/auth" not in r.url and "/rf/access" not in r.url and "/track" not in r.url else None)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await fake_matched(page, index=INDEX, shifts=SHIFTS)

        # A: long headline, one match, long labels, 20 places max
        await page.goto(f"{BASE}/matched/2027-01-26-s1")
        await page.wait_for_selector(tid("matched-pair-0"), timeout=90000)
        await asyncio.sleep(1.5)
        h = await text(page, "matched-shift-headline")
        check("A headline exactly the website's text (server-cut to 160)", h == LONG_HEAD[:160].strip(), h)
        check("A long headline not cut at the side", not await cut(page, "matched-shift-headline"))
        check("A one match only", await page.locator(tid("matched-pair-0-ours-0-tag")).count() == 1 and await page.locator(tid("matched-pair-0-ours-1-tag")).count() == 0)
        check("A tag 'TWIN · 64%'", await text(page, "matched-pair-0-ours-0-tag") == "TWIN · 64%", await text(page, "matched-pair-0-ours-0-tag"))
        box = "matched-pair-0-ours-0-places"
        n = await page.locator(f'[data-testid^="{box}-"][data-testid$="-label"]').count()
        check("A at most 20 places", n == 20, n)
        check("A first place label = long label (server cuts at 80)", await text(page, f"{box}-0-label") == LONG_LABEL[:80], await text(page, f"{box}-0-label"))
        bad = [i for i in range(n) if await cut(page, f"{box}-{i}-label") or await cut(page, f"{box}-{i}")]
        check("A no place row/label cut (long unbroken label too)", not bad, bad)
        await page.locator(tid(f"{box}-0")).scroll_into_view_if_needed()
        await page.screenshot(path=f"{OUT}/A_places_{WIDTH}.jpeg", type="jpeg", quality=40)
        url = page.url
        reqs = []
        page.on("request", lambda r: reqs.append(r.url) if "/api/" in r.url else None)
        await page.locator(tid(f"{box}-2")).click()
        await page.locator(tid(f"{box}-0-label")).click()
        await asyncio.sleep(1.5)
        check("A tapping a place opens nothing (same URL, no API call)", page.url == url and not reqs, (page.url, reqs[:3]))
        await page.evaluate("window.scrollTo(0,0)")
        await page.screenshot(path=f"{OUT}/A_top_{WIDTH}.jpeg", type="jpeg", quality=40)

        # B: 6 sent -> 4 in order; score names; item w/o valid ours dropped; dict locations -> no list
        await page.goto(f"{BASE}/matched/2027-01-26-s2")
        await page.wait_for_selector(tid("matched-pair-0"), timeout=90000)
        await asyncio.sleep(1.5)
        tags = [await text(page, f"matched-pair-0-ours-{j}-tag") for j in range(6)]
        check("B 4 matches of 6, website order + names", tags == ["SAME QUESTION · 100%", "TWIN · 92%", "MIRROR", "MATCHED", None, None], tags)
        check("B no headline line; count line 'of 75 questions … matched with ours'", await page.locator(tid("matched-shift-headline")).count() == 0
              and (await text(page, "matched-shift-count-line") or "").startswith("of 75 questions"), await text(page, "matched-shift-count-line"))
        check("B the JEE question without a valid match is not shown (2 cards)", await page.locator(tid("matched-pair-2")).count() == 0 and await page.locator(tid("matched-pair-1")).count() == 1)
        check("B score 0 shows 'TWIN · 0%'", await text(page, "matched-pair-1-ours-0-tag") == "TWIN · 0%", await text(page, "matched-pair-1-ours-0-tag"))
        check("B non-list locations -> no places list", await page.locator(tid("matched-pair-1-ours-0-places")).count() == 0)
        check("B no tag pill cut", not any([await cut(page, f"matched-pair-0-ours-{j}-tag") for j in range(4)]))
        await page.screenshot(path=f"{OUT}/B_{WIDTH}.jpeg", type="jpeg", quality=40)

        # C: a shift with 0 matched questions and a non-string headline
        await page.goto(f"{BASE}/matched/2027-01-27-s1")
        await asyncio.sleep(8)
        body = (await page.locator("body").inner_text())[:600]
        check("C 0-match shift: no headline line", await page.locator(tid("matched-shift-headline")).count() == 0)
        check("C 0-match shift: page renders something sensible (no crash/blank)", len(body.strip()) > 20 and not errors, body.replace("\n", " | ")[:300])
        await page.screenshot(path=f"{OUT}/C_{WIDTH}.jpeg", type="jpeg", quality=40)

        # Index still renders with these shifts
        await page.goto(f"{BASE}/matched")
        await asyncio.sleep(8)
        await page.screenshot(path=f"{OUT}/index_{WIDTH}.jpeg", type="jpeg", quality=40)
        check("Index renders", "2027" in (await page.locator("body").inner_text()) or await page.locator('[data-testid^="matched-shift-"]').count() > 0)
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written", not writes, writes[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})", flush=True)

asyncio.run(main())
