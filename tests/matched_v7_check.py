# Matched's new look from the website's whole database (plan.md, Phase 1, pockets 1-3). Made-up shifts in the website's
# own shape (sample 34 of the website's pack, and harder ones) are shaped by the server's own `shape_shift` (the same code
# the server runs) and answered INSIDE this browser only (tests/matched_fixture.py). Nothing is written anywhere.
#   python3 tests/matched_v7_check.py [390|340] [1|2|3]      (3 = pockets 1, 2 and 3; 1 = the headline only)
# Pocket 1: the website's headline on a shift's top card; a shift without one looks as it does today.
# Pocket 2: at most 4 matches a question in the website's order, each named "TWIN · 92%" (only the name without a score).
# Pocket 3: under each match a read-only list "Yeh sawaal yahan bhi hai" (section + label, oldest first, a place once).
import asyncio, json, os, sys
from playwright.async_api import async_playwright

sys.path.insert(0, "/app/tests"); sys.path.insert(0, "/app/backend")
from matched_fixture import fake_matched  # noqa: E402
import matched  # noqa: E402

WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
UPTO = int(sys.argv[2]) if len(sys.argv) > 2 else 3
BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/tmp/matched_v7"
OK, BAD, errors, writes = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + f"{WIDTH}: {name}" + (f"  [{str(info)[:300]}]" if info else ""), flush=True)


SAMPLE = json.load(open("/app/plan/website_pack_v7/samples/34_matched_whole_database_shift.json"))["response"]["data"]


def q(text, **more):
    return {"text": text, "images": [], "options": ["1 s", "2 s", "3 s", "4 s"], "correct": "B", "solution": "Worked.", **more}


def place(section, label, n):
    return {"section": section, "label": label, "set_id": f"set-{n}", "question_id": f"q-{n}", "number": n}


# Six matches: only the first four may show, in this order. Scores of every kind; the places of the first one are many,
# oldest first, with a repeat, a section that is not one of the seven, an empty label and a row that is not a place.
SIX = [
    q("Ours one", source="AITS Mock 3 · Q 9", tag="Same question", score=92.4, question_key="Ya1", rung="A", question_id="mq-aaaaaaa1",
      locations=[place("PYQ", "JEE Main 2025 · 22 Jan S1 · Q 12", 1), place("AITS", "AITS Mock 3 · Q 9", 2), place("AITS", "AITS Mock 3 · Q 9", 2),
                 place("Somewhere", "Not a section", 3), place("Wing Fire", "", 4), "AITS", place("High Chance", "High Chance Physics PHY-012", 5),
                 place("Bloodline", "Bloodline Mock 04 · Q 31", 6)]),
    q("Ours two", source="Chapter-wise · Kinematics 2 · Q 4", tag="Twin", score=64, question_key="Ya2", rung="B", question_id="mq-aaaaaaa2",
      locations=[place("Chapter-wise", "Kinematics 2 · Q 4", 7)]),
    q("Ours three", source="Wing Fire Mock 07 · Q 12", tag="Mirror", question_key="Ya3", rung="C1", question_id="mq-aaaaaaa3", locations=[]),
    q("Ours four", source="Mocks · Mock 12 · Q 31", tag="Close variant", score=140, question_key="Ya4", rung="C2", question_id="mq-aaaaaaa4",
      locations="not a list"),
    q("Ours five", source="Fifth", tag="Same topic", score=50, question_id="mq-aaaaaaa5", locations=[place("AITS", "Fifth place", 8)]),
    q("Ours six", source="Sixth", tag="Same chapter", score=40, question_id="mq-aaaaaaa6"),
]
NEW = {**SAMPLE, "_id": SAMPLE["id"], "published": True,
       "items": SAMPLE["items"] + [{"n": 3, "subject": "Mathematics", "chapter": "Limits", "jee": q("JEE Q3 limits"), "ours": SIX}]}
# A shift published the old way (AITS): no headline, no score, no places. It must look as it does today.
OLD = {"_id": "2027-01-22-s2", "published": True, "asked": 75, "updated_at": 1796300000, "paper_id": "paper-old-aits-1",
       "items": [{"n": 7, "subject": "Physics", "chapter": "Optics", "jee": q("JEE Q7 optics"),
                  "ours": [q("Ours AITS", source="AITS Day 12 · Q 7", tag="Same concept", question_id="mq-bbbbbbb1")]}]}
# A headline that is not words: the card is as today.
ODD = {**OLD, "_id": "2027-01-23-s1", "headline": {"text": "not words"}}
SHIFTS = {d["_id"]: matched.shape_shift(d) for d in (NEW, OLD, ODD)}
INDEX = {"total": sum(s["matched"] for s in SHIFTS.values()), "updated_at": 1796383232,
         "shifts": [{k: v for k, v in s.items() if k != "items"} for s in SHIFTS.values()]}


async def text(page, t):
    loc = page.locator(tid(t))
    return (await loc.inner_text()).strip() if await loc.count() else None


async def open_shift(page, sid):
    await page.goto(f"{BASE}/matched/{sid}")
    await page.wait_for_selector(tid("matched-pair-0"), timeout=90000)
    await asyncio.sleep(2)


async def card(page, k):
    c = page.locator(tid(f"matched-pair-{k}"))
    for _ in range(12):
        if await c.count():
            break
        await page.mouse.wheel(0, 900)
        await asyncio.sleep(0.5)
    await c.scroll_into_view_if_needed()
    await asyncio.sleep(0.5)
    return c


async def overflow(page, t):
    return await page.locator(tid(t)).evaluate("e => e.scrollWidth > e.clientWidth + 1")


async def pocket1(page):
    await open_shift(page, NEW["_id"])
    got = await text(page, "matched-shift-headline")
    check("P1 headline is the website's own words", got == NEW["headline"], got)
    check("P1 the count stays", (await text(page, "matched-shift-count")) == "3", await text(page, "matched-shift-count"))
    check("P1 the headline line is not cut at the side", not await overflow(page, "matched-shift-headline"))
    await page.screenshot(path=f"{OUT}/p1_new_{WIDTH}.jpeg", quality=40, type="jpeg")
    for sid in (OLD["_id"], ODD["_id"]):
        await open_shift(page, sid)
        check(f"P1 {sid}: no headline line", await page.locator(tid("matched-shift-headline")).count() == 0)
        line = await text(page, "matched-shift-count-line")
        check(f"P1 {sid}: today's count line", line and "of 75 questions" in line and "matched with ours" in line, line)


async def pocket2(page):
    await open_shift(page, NEW["_id"])
    c = await card(page, 2)
    n = await page.locator('[data-testid^="matched-pair-2-ours-"][data-testid$="-source"]').count()
    check("P2 six sent, the first four shown", n == 4, n)
    sources = [await text(page, f"matched-pair-2-ours-{j}-source") for j in range(4)]
    check("P2 in the website's order", sources == [o["source"] for o in SIX[:4]], sources)
    tags = [await text(page, f"matched-pair-2-ours-{j}-tag") for j in range(4)]
    check("P2 'name · %' (a score out of 0-100 shows the name only)", tags == ["SAME QUESTION · 92%", "TWIN · 64%", "MIRROR", "CLOSE VARIANT"], tags)
    check("P2 no tag pill cut at the side", not any([await overflow(page, f"matched-pair-2-ours-{j}-tag") for j in range(4)]))
    await c.screenshot(path=f"{OUT}/p2_card_{WIDTH}.jpeg", quality=40, type="jpeg")
    c0 = await card(page, 0)
    t0 = [await text(page, f"matched-pair-0-ours-{j}-tag") for j in range(2)]
    check("P2 the website's sample: TWIN · 100%", t0 == ["TWIN · 100%", "TWIN · 100%"], t0)
    await open_shift(page, OLD["_id"])
    check("P2 an old shift keeps today's name", (await text(page, "matched-pair-0-ours-0-tag")) == "SAME CONCEPT", await text(page, "matched-pair-0-ours-0-tag"))


async def pocket3(page):
    await open_shift(page, NEW["_id"])
    await card(page, 2)
    box = "matched-pair-2-ours-0-places"
    check("P3 the list is there", await page.locator(tid(box)).count() == 1)
    title = await text(page, f"{box}-title")
    check("P3 its title", title == "Yeh sawaal yahan bhi hai", title)
    rows = []
    for i in range(10):
        t = await text(page, f"{box}-{i}")
        if t is None:
            break
        rows.append(" ".join(t.split()))
    want = ["PYQ JEE Main 2025 · 22 Jan S1 · Q 12", "AITS AITS Mock 3 · Q 9", "High Chance High Chance Physics PHY-012", "Bloodline Bloodline Mock 04 · Q 31"]
    check("P3 section + label, oldest first, a place once, bad rows left out", rows == want, rows)
    check("P3 PYQ shows only here, as a place", rows and rows[0].startswith("PYQ"))
    check("P3 the list is read only (no button inside)", await page.locator(f'{tid(box)} [role="button"], {tid(box)} [role="link"]').count() == 0)
    url = page.url
    await page.locator(tid(f"{box}-0")).click()
    await asyncio.sleep(1)
    check("P3 tapping a place opens nothing", page.url == url, page.url)
    check("P3 no place row cut at the side", not any([await overflow(page, f"{box}-{i}-label") for i in range(len(rows))]))
    await page.locator(tid(box)).screenshot(path=f"{OUT}/p3_places_{WIDTH}.jpeg", quality=40, type="jpeg")
    one = [await text(page, f"matched-pair-2-ours-1-places-{i}") for i in range(2)]
    check("P3 second match: its one place", one[0] and "Chapter-wise" in one[0] and "Kinematics 2 · Q 4" in one[0] and one[1] is None, one)
    none = [await page.locator(tid(f"matched-pair-2-ours-{j}-places")).count() for j in (2, 3)]
    check("P3 no places (empty, or not a list): no list", none == [0, 0], none)
    await card(page, 0)
    s = " ".join(((await text(page, "matched-pair-0-ours-0-places-0")) or "").split())
    check("P3 the website's sample place", s == "Chapter-wise Kinematics 1 · Q 1", s)
    await open_shift(page, OLD["_id"])
    check("P3 an old shift has no list", await page.locator('[data-testid$="-places"]').count() == 0)


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844})
        ctx.on("request", lambda r: writes.append(f"{r.method} {r.url}") if r.method != "GET" and "/api/" in r.url and "/auth" not in r.url and "/rf/access" not in r.url and "/track" not in r.url else None)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await fake_matched(page, index=INDEX, shifts=SHIFTS)
        for n, part in ((1, pocket1), (2, pocket2), (3, pocket3)):
            if n > UPTO:
                break
            try:
                await part(page)
            except Exception as e:  # noqa: BLE001
                check(f"pocket {n} ran to the end", False, repr(e))
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written", not writes, writes[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH}, pockets 1-{UPTO})", flush=True)

asyncio.run(main())
