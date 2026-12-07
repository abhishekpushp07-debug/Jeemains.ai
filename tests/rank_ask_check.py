# Stories 2.0, pocket 2 (plan/plan.md §4): the Rank tab opens on any tool and exam from a link
# (/rank?tool=<tool>&exam=<jee|bitsat|comedk|adv|wb>&at=<n>), the student's saved details untouched, and opened without a
# link it is exactly as before. TEST A (9000004281); every non-GET under /api/jl outside /auth is stopped (418) and listed.
# Usage: python3 tests/rank_ask_check.py [width]
import asyncio, os, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
OUT = "/tmp/rank_ask"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def selected(page, t):
    loc = page.locator(tid(t))
    try:
        await loc.first.wait_for(state="attached", timeout=20000)
    except Exception:
        return None
    return await loc.first.get_attribute("aria-selected") == "true"

async def tool_on(page):
    return await page.eval_on_selector_all("[data-testid^='rank-tool-'][aria-selected='true']", "els => els.map(e => e.getAttribute('data-testid').slice(10))")

async def go(page, q):
    await page.goto(f"{BASE}/rank{q}")
    await page.wait_for_selector(tid("rank-screen"), timeout=90000)
    await asyncio.sleep(2.5)

# tool, exam, the switch that must be on, an element of that exam's panel (or None)
CASES = [
    ("cutoff", "bitsat", "cut-exam-bitsat", "cut-form"),
    ("cutoff", "wb", "cut-exam-wb", None),
    ("target", "comedk", "tm-exam-comedk", None),
    ("target", "adv", "tm-exam-adv", None),
    ("rank", "comedk", "rp-exam-comedk", "rp-marks-input"),
    ("rank", "adv", "rp-exam-adv", None),
    ("college", "bitsat", "rank-exam-bitsat", None),
    ("college", "wb", "rank-exam-wb", None),
    ("college", "jee", "rank-exam-jee", None),
]

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": W, "height": 844})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281")
        await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=90000)

        # Before: the Rank tab opened without a link; the student saves JEE marks in the Rank predictor.
        await go(page, "")
        base_tool = await tool_on(page)
        check("before: opened plainly, the Rank predictor is in front", base_tool == ["rank"], base_tool)
        check("before: on JEE Main", await selected(page, "rp-exam-jee"))
        await page.fill(tid("rp-marks-input"), "187")
        await page.click(tid("rp-show"))
        await page.wait_for_selector(tid("rp-input-collapsed"), timeout=30000)
        check("before: the student's marks are saved (card shown)", "187" in await page.locator(tid("rp-input-collapsed")).inner_text())

        for n, (tool, exam, switch, panel) in enumerate(CASES):
            await go(page, f"?tool={tool}&exam={exam}&at={n + 1}")
            on = await tool_on(page)
            check(f"{tool}&{exam}: the {tool} tool is in front", on == [tool], on)
            check(f"{tool}&{exam}: on {exam}", await selected(page, switch), switch)
            if panel:
                check(f"{tool}&{exam}: its form shows", await page.locator(tid(panel)).count() >= 1, panel)
            if n in (0, 4):
                await page.screenshot(path=f"{OUT}/{tool}_{exam}_{W}.jpeg", quality=40)
        for tool in ("compare", "dream"):
            await go(page, f"?tool={tool}&at=9{tool}")
            on = await tool_on(page)
            check(f"{tool}: the {tool} tool is in front", on == [tool], on)

        # After: opened plainly again, everything as before; the saved marks are still there.
        await go(page, "")
        check("after: opened plainly, the Rank predictor is in front again", await tool_on(page) == ["rank"], await tool_on(page))
        check("after: on JEE Main, as saved", await selected(page, "rp-exam-jee"))
        txt = await page.locator(tid("rp-marks-input")).input_value() if await page.locator(tid("rp-marks-input")).count() else ""
        check("after: the saved marks are untouched", txt == "187", txt)
        await go(page, "?tool=cutoff")
        check("after: Cut off opened without an exam keeps its own saved exam (no link wrote it)", not await selected(page, "cut-exam-bitsat"))

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
