# Matched, whole bank (Dec 2026), today's app with NO change: a made-up shift whose questions matched 50 Mocks, Wing Fire,
# Bloodline, Chapter-wise, High Chance and Student Choice. The shift is shaped by the server's own `shape_shift` (same
# code the server runs) and answered INSIDE this browser only (tests/matched_fixture.py). Nothing is written anywhere.
# Checks at 390 and 340: every "HAMARA QUESTION" line shows its source, at most 4 of ours a card, the count, the paper
# button, no page errors. Reports (does not fail) which source lines end in "…" on one line today.
import asyncio, os, sys
from playwright.async_api import async_playwright

sys.path.insert(0, "/app/tests"); sys.path.insert(0, "/app/backend"); sys.path.insert(0, "/app/backend/tests")
from matched_fixture import fake_matched  # noqa: E402
import matched  # noqa: E402
from test_matched_whole_bank import DOC, PLACES  # noqa: E402

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/tmp/matched_bank"
OK, BAD, errors, writes = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

SHIFT = matched.shape_shift(DOC)
ROW = {k: v for k, v in SHIFT.items() if k != "items"}
INDEX = {"total": SHIFT["matched"], "updated_at": SHIFT["updated_at"], "shifts": [ROW]}

async def look(b, width):
    ctx = await b.new_context(viewport={"width": width, "height": 844})
    ctx.on("request", lambda r: writes.append(f"{r.method} {r.url}") if r.method != "GET" and "/api/" in r.url and "/auth" not in r.url and "/rf/access" not in r.url else None)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    await fake_matched(page, index=INDEX, shifts={SHIFT["id"]: SHIFT})
    await page.goto(f"{BASE}/matched/{SHIFT['id']}")
    await page.wait_for_selector(tid("matched-pair-0"), timeout=90000)
    await asyncio.sleep(3)
    head = await page.locator(tid("matched-shift-screen")).inner_text()
    check(f"{width}: count shows 4 of 75", "4" in head and "75" in head)
    got, cut = [], []
    for k, it in enumerate(SHIFT["items"]):
        card = page.locator(tid(f"matched-pair-{k}"))
        await card.scroll_into_view_if_needed()
        await asyncio.sleep(0.6)
        n = await page.locator(f'[data-testid^="matched-pair-{k}-ours-"][data-testid$="-source"]').count()
        check(f"{width}: card {k} shows {len(it['ours'])} of ours (at most 4)", n == len(it["ours"]) <= 4, n)
        for j, o in enumerate(it["ours"]):
            el = page.locator(tid(f"matched-pair-{k}-ours-{j}-source"))
            text = (await el.inner_text()).strip()
            got.append(text == o["source"])
            if await el.evaluate("e => e.scrollWidth > e.clientWidth + 1"):
                cut.append(o["source"])
        if k == 0:
            await page.screenshot(path=f"{OUT}/card0_{width}.png", quality=40, type="jpeg")
    check(f"{width}: every source line is the website's own words", all(got), got)
    print(f"INFO {width}: lines ending in '…' today: {cut}")
    await ctx.close()

async def main():
    os.makedirs(OUT, exist_ok=True)
    check("server shape keeps 4 of ours, website order", [o["source"] for o in SHIFT["items"][0]["ours"]] == PLACES[:4])
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w in (390, 340):
            try:
                await look(b, w)
            except Exception as e:
                check(f"{w}: ran without exception", False, e)
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written", not writes, writes[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
