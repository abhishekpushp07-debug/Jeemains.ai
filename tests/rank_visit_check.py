# Stories 2.0 (testing agent iteration 194, issue 3): a story's visit to the Rank tab is only a visit. TEST A
# (9000004281), read-only: every non-GET under /api/jl outside /auth is stopped (418) and listed.
# Usage: python3 tests/rank_visit_check.py [width]
# Checks: the student's own Cut off exam is read first (Cut off tile, straight from the tab bar); a story's visit
# (src=story) shows its tool and exam; tapping the Rank tab again gives back the tool from before, a clean /rank and,
# in Cut off, the student's own exam (not the story's, even though the visit's params came with the tab before);
# tapping the Rank tab while already on it after a visit does the same; Home's Dream card link (no src) still opens
# the College predictor and stays there on a second tab tap, as before.
import asyncio, os, sys, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs = [], [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def state(page):
    return await page.evaluate("""() => {
      const sel = p => [...document.querySelectorAll(`[data-testid^='${p}'][aria-selected='true']`)].filter(e => e.offsetParent !== null).map(e => e.getAttribute('data-testid'));
      return { url: location.pathname + location.search, tool: sel('rank-tool-')[0] || '', cut: sel('cut-exam-')[0] || '' };
    }""")

async def tab(page, name):
    await page.click(tid(name)); await asyncio.sleep(2.5)

async def main():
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
        page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004281"); await page.fill(tid("entry-pin-input"), "4281")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-stories"), timeout=90000); await asyncio.sleep(3)

        # The student's own: the Cut off exam they last chose, then back to the Rank predictor.
        await tab(page, "tab-rank")
        await page.click(tid("rank-tool-cutoff")); await asyncio.sleep(2.5)
        own = await state(page)
        check("the student's own Cut off exam is shown", own["cut"].startswith("cut-exam-"), own)
        story_exam = "adv" if own["cut"] != "cut-exam-adv" else "wb"
        await page.click(tid("rank-tool-rank")); await asyncio.sleep(1.5)
        base = await state(page)

        # A story's visit, then the Rank tab from Home.
        await tab(page, "tab-index")
        await page.goto(f"{BASE}/rank?tool=cutoff&exam={story_exam}&src=story&at={int(time.time() * 1000)}")
        await page.wait_for_selector(tid("rank-screen"), timeout=60000); await asyncio.sleep(3)
        v = await state(page)
        check("a story's visit shows its tool and exam", v["tool"] == "rank-tool-cutoff" and v["cut"] == f"cut-exam-{story_exam}", v)
        await tab(page, "tab-index"); await tab(page, "tab-rank")
        back = await state(page)
        check("Rank tab again: the tool from before, a clean /rank", back["tool"] == base["tool"] and back["url"] == "/rank", (base, back))
        await page.click(tid("rank-tool-cutoff")); await asyncio.sleep(2.5)
        c = await state(page)
        check("Cut off shows the student's own exam again, not the story's", c["cut"] == own["cut"], (own["cut"], c["cut"]))
        await page.click(tid("rank-tool-rank")); await asyncio.sleep(1.5)

        # A visit, then the Rank tab tapped while on it.
        await page.goto(f"{BASE}/rank?tool=cutoff&exam={story_exam}&src=story&at={int(time.time() * 1000)}")
        await page.wait_for_selector(tid("rank-screen"), timeout=60000); await asyncio.sleep(3)
        await tab(page, "tab-rank")
        again = await state(page)
        check("Rank tab tapped while on it: back to the student's own", again["tool"] == base["tool"] and again["url"] == "/rank", again)

        # Home's Dream card link (no src): as before, the College predictor, and a second tab tap keeps it.
        await page.goto(f"{BASE}/rank?tool=college&at={int(time.time() * 1000)}")
        await page.wait_for_selector(tid("rank-screen"), timeout=60000); await asyncio.sleep(3)
        d = await state(page)
        check("the Dream card link opens the College predictor", d["tool"] == "rank-tool-college", d)
        await tab(page, "tab-index"); await tab(page, "tab-rank")
        d2 = await state(page)
        check("the Dream card visit is unchanged by a tab tap (as before)", d2["tool"] == "rank-tool-college", d2)

        check("no page errors", not errs, errs[:3])
        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
