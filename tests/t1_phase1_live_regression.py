# T1 (Dec 2026) Phase 1 regression on the REAL website, TEST account 9000004282 ONLY. WRITES ONE REAL ATTEMPT: run once.
# Chapter-wise JEE Main test: Start -> get-ready -> Begin -> answer 1 -> Saved -> timer counts down -> Leave -> Resume -> Submit -> result.
import asyncio, os, re, time
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/t1_live_reg"
OK, BAD, writes, errors = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def clock(page):
    t = await page.locator(tid("player-timer")).inner_text()
    s = 0
    for x in [int(x) for x in re.findall(r"\d+", t)]: s = s * 60 + x
    return s

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        def on_req(r):
            if r.method != "GET" and "/api/" in r.url: writes.append(f"{r.method} {r.url.split('/api/')[1][:90]}")
        ctx.on("request", on_req)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            await page.goto(BASE)
            await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
            await page.fill(tid("entry-phone-input"), "9000004282")
            await page.fill(tid("entry-pin-input"), "4282")
            await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
            await page.click(tid("entry-continue-button"))
            await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
            check("signed in as TEST B", True)
            await page.goto(BASE + "/catalogue?slug=jee-main&kind=chapters")
            await page.wait_for_selector('[data-testid^="set-row-"]', timeout=60000)
            await asyncio.sleep(2)
            rows = page.locator('[data-testid^="set-row-"]')
            n = await rows.count()
            pick = None
            for i in range(n):
                lab = await rows.nth(i).get_attribute("aria-label") or ""
                if lab.endswith(". Start"):
                    pick = rows.nth(i); print("picked:", lab); break
            check("catalogue lists a chapter test with Start", pick is not None, n)
            await pick.click()
            await page.wait_for_selector(tid("set-start-button"), timeout=30000)
            set_url = page.url
            print("set url:", set_url)
            await page.screenshot(path=f"{OUT}/1_set.png", quality=40, type="jpeg")
            await page.click(tid("set-start-button"))
            await page.wait_for_selector(tid("get-ready-screen"), timeout=40000)
            check("get-ready screen after Start", True, page.url)
            attempt_url = page.url
            await page.wait_for_selector(tid("get-ready-begin") + ':not([aria-disabled="true"])', timeout=60000)
            await page.click(tid("get-ready-begin"))
            await page.wait_for_selector(tid("player-timer"), timeout=30000)
            await page.wait_for_selector('[data-testid^="player-option-"], [data-testid="player-integer-input"]', timeout=30000)
            check("player opens after Begin", True)
            t1 = await clock(page)
            if await page.locator(tid("player-option-A")).count():
                await page.click(tid("player-option-A"))
            else:
                await page.fill(tid("player-integer-input"), "1")
            saved = False
            for _ in range(40):
                lbl = (await page.locator(tid("player-save-label")).inner_text()).strip()
                if lbl.lower().startswith("saved"): saved = True; break
                await asyncio.sleep(0.5)
            check("answer saves (label 'Saved')", saved, lbl)
            await asyncio.sleep(3)
            t2 = await clock(page)
            check("timer counts down", t2 < t1, (t1, t2))
            check("no Time's up / conflict on a live paper", not await page.locator(tid("player-time-up")).count() and not await page.locator(tid("player-conflict")).count())
            await page.screenshot(path=f"{OUT}/2_player.png", quality=40, type="jpeg")
            await page.click(tid("player-exit-button"))
            await page.wait_for_selector(tid("player-exit-confirm"), timeout=10000)
            await page.click(tid("player-exit-confirm"))
            await asyncio.sleep(3)
            check("Leave goes off the player", "/attempt/" not in page.url, page.url)
            await page.goto(set_url)
            await page.wait_for_selector(tid("set-start-button"), timeout=30000)
            await asyncio.sleep(2)
            lab = await page.locator(tid("set-start-button")).inner_text()
            check("set page offers Resume", "Resume" in lab, lab)
            await page.click(tid("set-start-button"))
            await page.wait_for_selector(tid("player-timer"), timeout=40000)
            check("Resume returns to the SAME attempt", page.url.split("?")[0] == attempt_url.split("?")[0], (page.url, attempt_url))
            await asyncio.sleep(2)
            sel = await page.locator(tid("player-count-answered")).inner_text() if await page.locator(tid("player-count-answered")).count() else ""
            check("resumed attempt keeps the answer", sel.startswith("1"), sel)
            await page.click(tid("player-submit-top"))
            await page.wait_for_selector(tid("player-confirm-submit"), timeout=10000)
            await page.click(tid("player-confirm-submit"))
            ok = False
            for _ in range(60):
                if "/result/" in page.url: ok = True; break
                await asyncio.sleep(0.5)
            check("manual Submit -> result page", ok, page.url)
            await page.wait_for_selector(f'{tid("result-summary")}, {tid("result-grading")}, {tid("result-score")}', timeout=40000)
            check("result page renders", True)
            await asyncio.sleep(2)
            await page.screenshot(path=f"{OUT}/3_result.png", quality=40, type="jpeg")
        except Exception as e:
            check("flow ran without exception", False, e)
            await page.screenshot(path=f"{OUT}/err.png", quality=40, type="jpeg")
        await b.close()
    check("no page errors", not errors, errors[:3])
    print("writes:", writes)
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
