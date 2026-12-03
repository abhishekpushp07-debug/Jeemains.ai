# Dec 2026 — "Resume attempt" on the test page, on the REAL website, TEST account 9000004282 ONLY.
# WRITES ONE REAL ATTEMPT on that TEST account (start, one answer, submit): run once per change.
# Start -> get-ready -> Begin -> answer 1 -> Saved -> Leave -> the same test page says "Resume attempt" -> tap ->
# the SAME attempt opens with NO new start sent, the answer is kept -> manual Submit -> result.
import asyncio, os, re
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/resume_live"
OK, BAD, writes, errors = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        ctx.on("request", lambda r: writes.append(f"{r.method} {r.url.split('/api/')[1][:90]}") if r.method != "GET" and "/api/" in r.url else None)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        starts = lambda: [w for w in writes if re.search(r"/sets/[^/]+/start", w)]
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
            pick = None
            for i in range(await rows.count()):
                lab = await rows.nth(i).get_attribute("aria-label") or ""
                if lab.endswith(". Start"):
                    pick = rows.nth(i); print("picked:", lab); break
            check("catalogue lists a chapter test with Start", pick is not None)
            await pick.click()
            await page.wait_for_selector(tid("set-start-button"), timeout=30000)
            set_url = page.url
            await asyncio.sleep(3)
            check("fresh test page says Start attempt", (await page.locator(tid("set-start-button")).inner_text()).strip().startswith("Start"))
            await page.click(tid("set-start-button"))
            await page.wait_for_selector(tid("get-ready-screen"), timeout=40000)
            attempt_url = page.url.split("?")[0]
            await page.wait_for_selector(tid("get-ready-begin") + ':not([aria-disabled="true"])', timeout=60000)
            await page.click(tid("get-ready-begin"))
            await page.wait_for_selector('[data-testid^="player-option-"], [data-testid="player-integer-input"]', timeout=30000)
            if await page.locator(tid("player-option-A")).count():
                await page.click(tid("player-option-A"))
            else:
                await page.fill(tid("player-integer-input"), "1")
            saved = False
            for _ in range(40):
                if (await page.locator(tid("player-save-label")).inner_text()).strip().lower().startswith("saved"): saved = True; break
                await asyncio.sleep(0.5)
            check("answer saves", saved)
            await page.click(tid("player-exit-button"))
            await page.wait_for_selector(tid("player-exit-confirm"), timeout=10000)
            await page.click(tid("player-exit-confirm"))
            await asyncio.sleep(3)
            check("Leave goes off the player", "/attempt/" not in page.url, page.url)
            # The way a student comes back: the chapter list row (it already said Resume), then the test page.
            await page.goto(set_url)
            await page.wait_for_selector(tid("set-start-button"), timeout=30000)
            lab = ""
            for _ in range(20):
                lab = (await page.locator(tid("set-start-button")).inner_text()).strip()
                if lab.startswith("Resume"): break
                await asyncio.sleep(0.5)
            check("test page now says Resume attempt", lab == "Resume attempt", lab)
            await page.screenshot(path=f"{OUT}/1_resume.png", quality=40, type="jpeg")
            before = len(starts())
            await page.click(tid("set-start-button"))
            await page.wait_for_selector(tid("player-timer"), timeout=40000)
            check("Resume opens the SAME attempt", page.url.split("?")[0] == attempt_url, (page.url, attempt_url))
            check("no new start sent on Resume", len(starts()) == before, starts())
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
            # After submit the same test page offers Start again (nothing open any more).
            await page.goto(set_url)
            await page.wait_for_selector(tid("set-start-button"), timeout=30000)
            await asyncio.sleep(4)
            check("after submit the test page says Start attempt again", (await page.locator(tid("set-start-button")).inner_text()).strip() == "Start attempt")
        except Exception as e:
            check("flow ran without exception", False, e)
            await page.screenshot(path=f"{OUT}/err.png", quality=40, type="jpeg")
        await b.close()
    check("no page errors", not errors, errors[:3])
    print("writes:", writes)
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
