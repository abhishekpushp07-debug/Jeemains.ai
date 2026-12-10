# My Tests (plan.md, Phase 1, pocket 4): a number inside every kind chip from the website's own `kind_counts` (5 Dec 2026),
# and the "Score 200" chip with its clear name. Signed in as TEST 9000004282; GET /api/jl/my/tests is answered INSIDE this
# browser with made-up rows (fx-mt-*), and every non-GET to the website outside /api/jl/auth is stopped (418) and listed.
#   python3 tests/my_tests_counts_check.py [390|340]
# Completed: the website counts (20 tests; Chapter-wise 5 on one page, Student Choice 6 on two pages, Score 200 3, PYQ 4,
# its own mocks 2) while its first page holds 12 rows only, so a chip must open the website's own narrowed list.
# In progress: a website that sends no counts keeps today's row, counted from the rows on the phone. Saved: no chips.
import asyncio, json, os, sys, time
from urllib.parse import parse_qs, urlparse
from playwright.async_api import async_playwright

WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = f"/tmp/my_tests_counts_{WIDTH}"
OK, BAD, errors, blocked, asked = [], [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + f"{WIDTH}: {name}" + (f"  [{str(info)[:300]}]" if info else ""), flush=True)


NOW = int(time.time())


def row(n, kind, status="completed"):
    r = {"id": f"fx-mt-{kind or 'none'}-{n}", "set_id": f"fx-mt-set-{n}", "title": f"{kind or 'Plain'} test {n}", "exam": "JEE Main",
         "status": status, "started_at": NOW - 3600 * n, "submitted_at": NOW - 3600 * n + 600, "saved_answers": 5, "count": 25,
         "resumable": status == "active", "compare_eligible": False, "summary": {"score": 40, "maximum": 100, "accuracy": 60}}
    if kind:
        r["test_kind"] = kind
    return r


SITE = {"chapter": [row(i, "chapter") for i in range(5)], "choice": [row(10 + i, "choice") for i in range(6)],
        "score200": [row(20 + i, "score200") for i in range(3)], "pyq": [row(30 + i, "pyq") for i in range(4)], "mock": [row(40 + i, "mock") for i in range(2)]}
KC = {"all": 20, "chapter": 5, "choice": 6, "score200": 3, "pyq": 4, "mock": 2}
# The website's first page of all 20: 12 rows of mixed kinds, among them one without a kind (Baaki).
PAGE1 = SITE["chapter"][:3] + SITE["choice"][:4] + SITE["score200"][:1] + SITE["pyq"][:2] + SITE["mock"][:1] + [row(50, None)]
PAGE2 = SITE["chapter"][3:] + SITE["choice"][4:] + SITE["score200"][1:] + SITE["pyq"][2:] + SITE["mock"][1:]
PROGRESS = [row(60, "chapter", "active"), row(61, "choice", "active")]
COUNTS = {"completed": 20, "progress": 2, "saved": 0}


def answer(qs):
    tab, page, kind = qs.get("tab", ["completed"])[0], int(qs.get("page", ["1"])[0]), qs.get("kind", [""])[0]
    if tab == "progress":  # a website without counts: today's row
        return {"items": PROGRESS, "page": 1, "pages": 1, "total": 2, "counts": COUNTS}
    if tab == "saved":
        return {"items": [], "page": 1, "pages": 1, "total": 0, "counts": COUNTS, "kind_counts": {}}
    if kind == "choice":  # two pages of 4 and 2
        items, pages = (SITE["choice"][:4], 2) if page == 1 else (SITE["choice"][4:], 2)
    elif kind:
        items, pages = SITE.get(kind, []), 1
    else:
        items, pages = (PAGE1 if page == 1 else PAGE2), 2
    return {"items": items, "page": page, "pages": pages, "total": KC.get(kind or "all", 0), "counts": COUNTS, "kind_counts": KC}


async def chips(page):
    return await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="my-tests-kind-"]')]
      .filter(e => !e.dataset.testid.endsWith('-count')).map(e => e.dataset.testid.slice(14) + ':' + e.innerText.replace(/\\s+/g, ' ').trim())""")


async def cards(page):
    return await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="attempt-container-"]')].map(e => e.dataset.testid.slice(18))""")


async def settle(page, want=None, secs=12):
    for _ in range(secs * 4):
        await asyncio.sleep(0.25)
        if want is None or want(await cards(page)):
            return True
    return False


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844}, device_scale_factor=2)

        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            elif "/api/jl/my/tests?" in r.url:
                qs = parse_qs(urlparse(r.url).query, keep_blank_values=True)
                asked.append({k: v[0] for k, v in qs.items()})
                await route.fulfill(status=200, content_type="application/json", body=json.dumps({"data": answer(qs), "error": None, "meta": {"api_version": "1"}}))
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.goto(f"{BASE}/tests")
        await page.wait_for_selector(tid("my-tests-kinds"), timeout=60000)
        await settle(page, lambda c: len(c) == 12)

        # Completed, the website's numbers
        got = await chips(page)
        want = ["all:Sab 20", "series:AITS 0", "chapter:Chapter-wise 5", "choice:Student Choice 6", "score200:Score 200 3", "pyq:PYQ 4", "mock:Mocks 2", "other:Baaki"]
        check("every chip has the website's number, in the website's order (Baaki without one)", got == want, got)
        check("the Score 200 chip has its clear name", "score200:Score 200 3" in got)
        check("the website's own mocks are not called Offline Misfire", not any("Offline Misfire" in c for c in got), got)
        check("the first page shows its 12 rows", len(await cards(page)) == 12, len(await cards(page)))
        check("first ask carries no kind", asked and "kind" not in asked[-1], asked[-1:])
        await page.screenshot(path=f"{OUT}/completed.jpeg", type="jpeg", quality=40)

        # Chapter-wise 5: the website's own five, though only three were on the first page
        n = len(asked)
        await page.locator(tid("my-tests-kind-chapter")).click()
        ok = await settle(page, lambda c: sorted(c) == sorted(r["id"] for r in SITE["chapter"]))
        check("Chapter-wise 5 opens those 5 (the website narrows the list)", ok, await cards(page))
        check("asked the website for kind=chapter", any(a.get("kind") == "chapter" for a in asked[n:]), asked[n:])
        got = await chips(page)
        check("the numbers stay while a chip is chosen; the chosen chip first", got[:2] == ["all:Sab 20", "chapter:Chapter-wise 5"] and "choice:Student Choice 6" in got, got)
        check("no 'Aur tests dikhao' for one page", await page.locator(tid("my-tests-more")).count() == 0)
        await page.screenshot(path=f"{OUT}/chapter.jpeg", type="jpeg", quality=40)

        # Score 200
        await page.locator(tid("my-tests-kind-score200")).click()
        ok = await settle(page, lambda c: sorted(c) == sorted(r["id"] for r in SITE["score200"]))
        check("Score 200 3 opens those 3", ok, await cards(page))

        # Student Choice 6 on two pages: the second page is asked for the same kind
        await page.locator(tid("my-tests-kind-choice")).click()
        ok = await settle(page, lambda c: sorted(c) == sorted(r["id"] for r in SITE["choice"][:4]))
        check("Student Choice: its first page of 4", ok, await cards(page))
        n = len(asked)
        await page.locator(tid("my-tests-more")).click()
        ok = await settle(page, lambda c: sorted(c) == sorted(r["id"] for r in SITE["choice"]))
        check("'Aur tests dikhao' brings the other 2 of the same kind", ok, await cards(page))
        check("page 2 asked with kind=choice", any(a.get("kind") == "choice" and a.get("page") == "2" for a in asked[n:]), asked[n:])

        # Baaki: the website does not count it, the phone narrows its own rows as today
        n = len(asked)
        await page.locator(tid("my-tests-kind-other")).click()
        ok = await settle(page, lambda c: c == ["fx-mt-none-50"])
        check("Baaki shows the row without a kind", ok, await cards(page))
        check("Baaki asks no kind of the website", all("kind" not in a for a in asked[n:]), asked[n:])

        # Sab again
        await page.locator(tid("my-tests-kind-all")).click()
        ok = await settle(page, lambda c: len(c) == 12)
        check("Sab shows the first page again", ok, len(await cards(page)))

        # In progress: no counts from the website, today's row from the rows on the phone
        await page.locator(tid("my-tests-tab-progress")).click()
        await settle(page, lambda c: len(c) == 2)
        got = await chips(page)
        check("a website without counts: today's row, counted on the phone", got == ["all:Sab 2", "series:AITS 0", "chapter:Chapter-wise 1", "choice:Student Choice 1"], got)  # AITS always (10 Dec)

        # Saved: no chips
        await page.locator(tid("my-tests-tab-saved")).click()
        await asyncio.sleep(3)
        check("Saved has no chips", await page.locator(tid("my-tests-kinds")).count() == 0)

        # Back to Completed at the narrow width: nothing in the chips cut
        await page.locator(tid("my-tests-tab-completed")).click()
        await settle(page, lambda c: len(c) == 12)
        cut = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="my-tests-kind-"] div')]
          .filter(e => e.children.length === 0 && e.scrollWidth > e.clientWidth + 1).map(e => e.innerText)""")
        check("no chip text cut", not cut, cut)
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})", flush=True)

asyncio.run(main())
