"""T1 (Dec 2026) part 2 of the "no AI word" scan: Rank tools + exams, Rapid Fire lobby, result Analysis, and the result's
step-by-step solutions with the ai-solutions answer faked IN THE BROWSER (error 500 first, then ready/pending/held).
Read-only: every non-GET outside /auth and rf/access is stopped (418). Usage: python3 /app/tests/t1_no_ai_word_scan2.py"""
import asyncio, json, re, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright
import t1_no_ai_word_scan as k

ATTEMPT = "f90195d0-c8f1-4c05-97a1-657c84265c5c"
QS = []
MODE = {"ai": "error"}


async def ai_route(route):
    if MODE["ai"] == "error":
        return await route.fulfill(status=500, content_type="application/json", body='{"data":null,"error":{"code":"boom","message":"x"}}')
    items = []
    for i, q in enumerate(QS):
        it = {"question_id": q, "state": "ready", "label": "AI generated", "model": "gpt-6-astra", "flag": None,
              "solution": {"concept": "Concept line", "steps": [{"title": "1. Step", "explanation": "Do this"}], "final_answer": "A", "key_agrees": i % 2 == 0}}
        if i % 3 == 1:
            it = {"question_id": q, "state": "pending"}
        if i % 3 == 2:
            it = {"question_id": q, "state": "held", "flag": "quality"}
        items.append(it)
    body = {"data": {"items": items, "ready": len(items), "total": len(items), "disclosure": "AI generated. AI can make mistakes."}, "error": None, "meta": {"api_version": "1"}}
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))


async def grab(resp):
    if f"/attempts/{ATTEMPT}/results" in resp.url and not QS:
        try:
            d = await resp.json()
            d = d.get("data", d)
            QS.extend([q["id"] for q in (d.get("questions") or [])])
        except Exception:
            pass


async def solutions(page, name):
    await k.go(page, f"/result/{ATTEMPT}", name + " analysis", ("SIRF AAPKE DATA SE",) if name == "ready" else ())
    el = await page.query_selector('[data-testid="result-tab-solutions"]')
    await el.click(force=True)
    await page.wait_for_timeout(6000)
    exp = ("Couldn’t load step-by-step solutions",) if name == "error" else ("Step-by-step solution", "This step-by-step solution can have mistakes; the supplied key and your score never change.")
    await k.scan(page, f"solutions {name} q1", exp)
    card = page.locator('[data-testid^="ai-solution"]').first
    if await card.count():
        await card.scroll_into_view_if_needed()
        await page.wait_for_timeout(800)
        await page.screenshot(path=f"{k.SHOTS}/ai_card_{name}.jpg", quality=40, full_page=False)
    for n in (2, 3):
        q = await page.query_selector(f'[data-testid="solution-question-{n}"]')
        if q:
            await q.click(force=True)
            await page.wait_for_timeout(1500)
            await k.scan(page, f"solutions {name} q{n}")
    if name == "ready":
        icon = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid^=\"ai-solution\"]')).map(e => e.getAttribute('data-testid')).slice(0,5)")
        print("ai-solution ids:", icon)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        page.on("pageerror", lambda e: k.ERRORS.append(f"pageerror {page.url}: {str(e)[:200]}"))
        page.on("response", grab)
        await page.route("**/api/**", k.guard)
        await page.route("**/ai-solutions*", ai_route)
        await page.goto(k.BASE + "/", wait_until="domcontentloaded")
        await page.wait_for_selector('[data-testid="wc-exam-jee"]', timeout=60000)
        await page.click('[data-testid="wc-exam-jee"]', force=True)
        await page.wait_for_timeout(1200)
        await page.locator('[data-testid^="wc-class-"]').first.click(force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True)
        await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=60000)
        el = await page.query_selector('[data-testid="entry-rank"]')
        if el:
            await el.click(force=True)
            await page.wait_for_timeout(4000)
            await k.scan(page, "guest entry-rank")
            await page.goto(k.BASE + "/entry", wait_until="domcontentloaded")
            await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=60000)
        await page.fill('[data-testid="entry-phone-input"]', k.PHONE)
        await page.fill('[data-testid="entry-pin-input"]', k.PIN)
        await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
        await page.click('[data-testid="entry-continue-button"]')
        await page.wait_for_timeout(8000)
        import os
        if os.environ.get("ONLY_RESULT"):
            await solutions(page, "error"); MODE["ai"] = "ready"; await solutions(page, "ready"); await b.close(); return
        await k.go(page, "/rank", "rank")
        for tool in ("rank", "cutoff", "target", "college", "compare", "dream"):
            t = await page.query_selector(f'[data-testid="rank-tool-{tool}"]')
            if t:
                await t.click(force=True)
                await page.wait_for_timeout(2500)
                await k.scan(page, f"rank tool {tool}")
                if tool == "college":
                    for ex in ("jee", "bitsat", "comedk", "adv", "wb"):
                        s = await page.query_selector(f'[data-testid="rank-exam-{ex}"]')
                        if s:
                            await s.click(force=True)
                            await page.wait_for_timeout(3500)
                            await k.scan(page, f"rank college {ex}")
        await k.go(page, "/rapid", "rapid lobby")
        await solutions(page, "error")
        MODE["ai"] = "ready"
        print("question ids captured:", len(QS))
        await solutions(page, "ready")
        await b.close()
    print("\n=== EXPECTED TEXT ===")
    for kk, v in k.EXPECT.items():
        print(("OK   " if v else "MISS ") + kk)
    print("\n=== AI HITS ===", len(k.HITS))
    for h in k.HITS:
        print(h)
    print("\n=== STOPPED WRITES ===", sorted(set(k.STOPPED)))
    print("\n=== ERRORS ===")
    for e in k.ERRORS[:20]:
        print(e)


asyncio.run(main())
