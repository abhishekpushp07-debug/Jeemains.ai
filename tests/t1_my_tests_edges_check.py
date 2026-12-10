# T1 edge cases for My Tests kind chips (pocket 4). Signed in as TEST 9000004282; GET /api/jl/my/tests answered INSIDE the
# browser; every non-GET to /api/jl outside /auth is stopped (418) and listed. An Offline Misfire is made on the phone only.
#   python3 tests/t1_my_tests_edges_check.py [390|340]
import asyncio, json, os, sys, time
from urllib.parse import parse_qs, urlparse
from playwright.async_api import async_playwright

WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390
BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/tmp/t1_my_tests_edges"
OK, BAD, errors, blocked, asked, other_writes = [], [], [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'
NOW = int(time.time())


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + f"{WIDTH}: {name}" + (f"  [{str(info)[:300]}]" if info else ""), flush=True)


def row(n, kind, status="completed"):
    r = {"id": f"fx-t1-{kind or 'none'}-{n}", "set_id": f"fx-t1-set-{n}", "title": f"{kind or 'Plain'} test {n}", "exam": "JEE Main",
         "status": status, "started_at": NOW - 3600 * n - 7200, "submitted_at": NOW - 3600 * n - 6600, "saved_answers": 5, "count": 25,
         "resumable": status == "active", "compare_eligible": False, "summary": {"score": 40, "maximum": 100, "accuracy": 60}}
    if kind:
        r["test_kind"] = kind
    return r


SITE = {"chapter": [row(i, "chapter") for i in range(5)], "score200": [row(20 + i, "score200") for i in range(3)],
        "mock": [row(40 + i, "mock") for i in range(2)], "high_chance": [row(45, "high_chance")], "matched": [row(46 + i, "matched") for i in range(2)]}
KC = {"all": 14, "chapter": 5, "score200": 3, "mock": 2, "high_chance": 1, "matched": 2, "pyq": "x", "choice": -1, "bogus": 9}
PAGE1 = SITE["chapter"][:3] + SITE["score200"][:1] + SITE["mock"][:1] + SITE["high_chance"] + SITE["matched"][:1] + [row(50, None), row(51, "weird_kind")]
PAGE2 = SITE["chapter"][3:] + SITE["score200"][1:] + SITE["mock"][1:] + SITE["matched"][1:]
PROGRESS = {"chapter": [row(60, "chapter", "active")], "choice": [row(61, "choice", "active")]}
COUNTS = {"completed": 14, "progress": 2, "saved": 0}


def answer(qs):
    g = lambda k, d="": qs.get(k, [d])[0]
    tab, page, kind, q = g("tab", "completed"), int(g("page", "1")), g("kind"), g("q").lower()
    if tab == "saved":
        return {"items": [], "page": 1, "pages": 1, "total": 0, "counts": COUNTS, "kind_counts": {"all": 0}}
    if tab == "progress":
        items = PROGRESS.get(kind) if kind else PROGRESS["chapter"] + PROGRESS["choice"]
        return {"items": items or [], "page": 1, "pages": 1, "total": len(items or []), "counts": COUNTS, "kind_counts": {"all": 2, "chapter": 1, "choice": 1}}
    if kind:
        items, pages = SITE.get(kind, []), 1
    else:
        items, pages = (PAGE1 if page == 1 else PAGE2), 2
    items = [r for r in items if q in r["title"].lower()]
    return {"items": items, "page": page, "pages": pages if not q else 1, "total": len(items), "counts": COUNTS, "kind_counts": KC}


async def chips(page):
    return await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="my-tests-kind-"]')]
      .filter(e => !e.dataset.testid.endsWith('-count')).map(e => e.dataset.testid.slice(14) + ':' + e.innerText.replace(/\\s+/g, ' ').trim())""")


async def cards(page):
    return await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="attempt-container-"],[data-testid^="mock-container-"]')].map(e => e.dataset.testid.replace(/^(attempt|mock)-container-/, ''))""")


async def settle(page, want, secs=12):
    for _ in range(secs * 4):
        await asyncio.sleep(0.25)
        if want(await cards(page)):
            return True
    return False


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": WIDTH, "height": 844})

        async def jl(route):
            r = route.request
            if r.method not in ("GET", "HEAD", "OPTIONS") and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}"); await route.fulfill(status=418, body="{}")
            elif "/api/jl/my/tests?" in r.url:
                qs = parse_qs(urlparse(r.url).query, keep_blank_values=True)
                asked.append({k: v[0] for k, v in qs.items()})
                await route.fulfill(status=200, content_type="application/json", body=json.dumps({"data": answer(qs), "error": None, "meta": {"api_version": "1"}}))
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        ctx.on("request", lambda r: other_writes.append(f"{r.method} {r.url}") if r.method not in ("GET", "HEAD", "OPTIONS") and "/api/" in r.url and "/api/jl/" not in r.url and "/track" not in r.url else None)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)

        # An Offline Misfire made on this phone (reads the TEST account's Misfire with GETs; kept only in the browser)
        made = False
        try:
            await page.goto(BASE + "/misfire/mock/new", wait_until="domcontentloaded")
            await page.wait_for_selector(tid("mock-new-count"), timeout=60000)
            await page.click(tid("mock-subject-chemistry")); await page.wait_for_timeout(300)
            await page.click(tid("mock-count-more"))
            await page.click(tid("mock-new-bar-go"))
            await page.wait_for_selector(tid("mock-ready-screen"), timeout=60000)
            made = True
        except Exception as e:  # noqa: BLE001
            print("mock not made:", repr(e)[:200])
        check("an Offline Misfire was made on the phone", made)

        await page.goto(f"{BASE}/tests")
        await page.wait_for_selector(tid("my-tests-kinds"), timeout=60000)
        await settle(page, lambda c: len([x for x in c if x.startswith("fx-")]) == 9)
        got = await chips(page)
        want = ["all:Sab 14", "series:AITS 0", "chapter:Chapter-wise 5", "choice:Student Choice 0", "score200:Score 200 3", "pyq:PYQ 0",
                "high-chance:High chance 1", "matched:Matched 2", "mock:Mocks 2", "other:Baaki", "weird-kind:Weird kind"]
        check("completed chip order; bad/unknown counts -> 0 or dropped; uncounted kinds without a number", got == want, got)

        n = len(asked)
        await page.locator(tid("my-tests-kind-pyq")).click()
        await asyncio.sleep(2)
        check("PYQ 0: empty state, no kind= asked", await page.locator(tid("my-tests-empty")).count() == 1 and all("kind" not in a for a in asked[n:]), asked[n:])

        await page.locator(tid("my-tests-kind-chapter")).click()
        ok = await settle(page, lambda c: sorted(c) == sorted(r["id"] for r in SITE["chapter"]))
        got = await chips(page)
        check("Chapter-wise: website's 5 rows", ok, await cards(page))
        check("Baaki + unknown-kind chips stay while the narrowed list is open", "other:Baaki" in got and "weird-kind:Weird kind" in got, got)

        # search + chip together
        n = len(asked)
        await page.fill(tid("my-tests-search"), "test 1")
        ok = await settle(page, lambda c: c == ["fx-t1-chapter-1"])
        check("search + Chapter-wise: only 'chapter test 1'", ok, await cards(page))
        for _ in range(24):  # the narrowed ask follows the website's first answer for the new search
            if any(a.get("kind") == "chapter" and a.get("q") == "test 1" for a in asked[n:]):
                break
            await asyncio.sleep(0.25)
        check("search + chip ask carries q and kind=chapter", any(a.get("kind") == "chapter" and a.get("q") == "test 1" for a in asked[n:]), asked[n:])
        check("chapter chip still chosen/first after search", (await chips(page))[1:2] == ["chapter:Chapter-wise 5"], await chips(page))
        await page.click(tid("my-tests-clear-search"))
        await settle(page, lambda c: len(c) == 5)

        # exam tab + chip together
        n = len(asked)
        ex = page.locator('[data-testid^="my-tests-exam-"]:not([data-testid="my-tests-exam-filters"])').filter(has_text="JEE Main")
        if await ex.count():
            await ex.first.click()
            ok = await settle(page, lambda c: sorted(c) == sorted(r["id"] for r in SITE["chapter"]))
            check("exam tab + chip: ask has exam and kind=chapter", ok and any(a.get("kind") == "chapter" and a.get("exam") for a in asked[n:]), asked[n:])
            await page.locator('[data-testid^="my-tests-exam-"]:not([data-testid="my-tests-exam-filters"])').filter(has_text="All exams").first.click()
            await asyncio.sleep(1.5)
        else:
            check("exam tab JEE Main present", False)

        # tab switch keeps the chosen kind; In progress with counts + an Offline Misfire
        n = len(asked)
        await page.locator(tid("my-tests-tab-progress")).click()
        await settle(page, lambda c: c == ["fx-t1-chapter-60"])
        got = await chips(page)
        check("chosen kind kept across tab switch (progress asks kind=chapter)", any(a.get("tab") == "progress" and a.get("kind") == "chapter" for a in asked[n:]), asked[n:])
        want = ["all:Sab 3", "chapter:Chapter-wise 1", "series:AITS 0", "choice:Student Choice 1", "score200:Score 200 0", "pyq:PYQ 0", "offline:Offline Misfire 1"] if made else None
        check("progress chips with an Offline Misfire on the phone (Sab counts it)", want is None or got == want, got)
        await page.screenshot(path=f"{OUT}/progress_{WIDTH}.jpeg", type="jpeg", quality=40)
        if made:
            n = len(asked)
            await page.locator(tid("my-tests-kind-offline")).click()
            ok = await settle(page, lambda c: len(c) == 1 and not c[0].startswith("fx-"))
            check("Offline Misfire chip shows only the phone's mock, no kind= asked", ok and all("kind" not in a for a in asked[n:]), (await cards(page), asked[n:]))

        # leave and come back: memo keeps tab + kind
        await page.click(tid("tab-index"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await asyncio.sleep(1)
        await page.click(tid("tab-tests"))
        await page.wait_for_selector(tid("my-tests-kinds"), timeout=60000)
        await asyncio.sleep(3)
        check("after leaving and returning: chosen chip restored first", (await chips(page))[1:2] in (["offline:Offline Misfire 1"], ["chapter:Chapter-wise 1"]), await chips(page))

        # completed, Sab, Aur tests dikhao without kind
        await page.locator(tid("my-tests-tab-completed")).click()
        await page.locator(tid("my-tests-kind-all")).click()
        await settle(page, lambda c: len([x for x in c if x.startswith("fx-")]) == 9)
        n = len(asked)
        await page.locator(tid("my-tests-more")).click()
        ok = await settle(page, lambda c: len([x for x in c if x.startswith("fx-")]) == 15)
        check("Sab: 'Aur tests dikhao' page 2 without kind", ok and any(a.get("page") == "2" and "kind" not in a for a in asked[n:]), asked[n:])
        cut = await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="my-tests-kind-"] div')]
          .filter(e => e.children.length === 0 && e.scrollWidth > e.clientWidth + 1).map(e => e.innerText)""")
        check("no chip text cut", not cut, cut)
        await page.evaluate("window.scrollTo(0,0)")
        await page.screenshot(path=f"{OUT}/completed_{WIDTH}.jpeg", type="jpeg", quality=40)
        await b.close()
    check("no page errors", not errors, errors[:3])
    check("nothing written to the website", not blocked, blocked[:5])
    print("non-GET to the app's own server (info):", other_writes[:5])
    print(f"\n{len(OK)} passed, {len(BAD)} failed  (width {WIDTH})", flush=True)

asyncio.run(main())
