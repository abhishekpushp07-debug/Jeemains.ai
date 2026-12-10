# T1 iter 199: the student's own Rank tool + exam (Cut off / COMEDK) survive a story's Rank visit (Target marks / BITSAT).
import asyncio, sys, json
sys.argv = ["x", "probe", sys.argv[1] if len(sys.argv) > 1 else "340", sys.argv[2] if len(sys.argv) > 2 else "720"]
exec(open("/app/tests/t1_stories_iter199.py").read().split("async def main():")[0])

async def exam_state(page):
    return await page.evaluate("""() => [...document.querySelectorAll('[role="tab"],[role="radio"],[role="button"],[aria-selected],[aria-checked]')].filter(e=>e.offsetParent && /^(JEE Main|BITSAT|COMEDK|JEE Adv|WBJEE)$/.test(e.textContent.trim())).map(e=>e.textContent.trim()+'='+(e.getAttribute('aria-selected')||e.getAttribute('aria-checked')||'?'))""")

async def dump(page):
    return await page.evaluate("() => JSON.stringify(Object.fromEntries(Object.keys(localStorage).filter(k=>/^rank\./.test(k)).map(k=>[k,localStorage.getItem(k)])))")

async def run():
    async with async_playwright() as p:
        b, page = await setup(p)
        await page.click(tid("tab-rank")); await asyncio.sleep(3)
        await page.click(tid("rank-tool-cutoff")); await asyncio.sleep(1.5)
        try:
            await page.get_by_text("COMEDK", exact=True).last.click(timeout=5000); await asyncio.sleep(2)
        except Exception as e: print("  exam click:", str(e)[:100])
        t0, e0, s0 = await selected_tool(page), await exam_state(page), await dump(page)
        print("  own:", t0, e0, "\n  store keys:", list(json.loads(s0).keys()))
        await page.screenshot(path=f"{OUT}/rank_own_{W}.jpeg", quality=40)
        await page.click(tid("tab-index")); await page.wait_for_selector(tid("home-screen")); await asyncio.sleep(1)
        await page.click(tid("story-ring-bitsat")); await page.wait_for_selector(tid("story-viewer")); await wait_live(page, "bitsat")
        print("  bitsat 2nd:", await page.locator(tid("story-action-2")).inner_text())
        await page.click(tid("story-action-2")); await asyncio.sleep(3)
        t1, e1 = await selected_tool(page), await exam_state(page)
        print("  visit:", t1, e1)
        await page.click(tid("tab-index")); await asyncio.sleep(1.2); await page.click(tid("tab-rank")); await asyncio.sleep(2.5)
        t2, e2, s2 = await selected_tool(page), await exam_state(page), await dump(page)
        print("  back:", t2, e2)
        check("own tool back after visit", t2 == t0, (t0, t1, t2))
        check("own exam back after visit", e2 == e0, (e0, e1, e2))
        a0, a2 = json.loads(s0), json.loads(s2)
        diff = {k: (a0.get(k), a2.get(k)) for k in set(a0) | set(a2) if a0.get(k) != a2.get(k)}
        check("saved Rank storage unchanged by visit (rank.* keys)", not diff, diff)
        # and the same after a reload (what is kept)
        await page.reload(); await page.wait_for_selector(tid("rank-tool-cutoff"), timeout=60000); await asyncio.sleep(3)
        print("  after reload:", await selected_tool(page), await exam_state(page))
        await b.close()
    print("blocked:", blocked, "errs:", errs[:3], "RESULT", len(OK), "pass", BAD)
asyncio.run(run())
