# T1 iteration 185 — ONE live run on the REAL website, TEST account B (9000004282) only. WRITES ONE ATTEMPT (start +
# submit, no answers). Start a JEE Main chapter test -> Begin -> Leave -> reopen /set/<id> -> "Resume attempt" -> same
# attempt, NO second start -> manual Submit -> result -> set page says Start attempt again. Run once only.
import asyncio, os, re
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/tmp/t1_live"
OK, BAD, errors, writes = [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

async def label(page):
    await page.wait_for_selector(tid("set-start-button"), timeout=60000)
    lab = ""
    for _ in range(20):
        lab = (await page.locator(tid("set-start-button")).inner_text()).strip()
        if lab.startswith("Resume"): break
        await asyncio.sleep(0.5)
    return lab

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        page = await (await b.new_context(viewport={"width": 390, "height": 844})).new_page()
        page.on("request", lambda r: writes.append(f"{r.method} {r.url.split('/api/')[1][:90]}") if r.method != "GET" and "/api/" in r.url else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        starts = lambda: [w for w in writes if re.search(r"/sets/[^/]+/start", w)]
        try:
            await page.goto(BASE)
            await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
            await page.fill(tid("entry-phone-input"), "9000004282"); await page.fill(tid("entry-pin-input"), "4282")
            await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
            await page.click(tid("entry-continue-button"))
            await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
            await page.goto(BASE + "/catalogue?slug=jee-main&kind=chapters")
            await page.wait_for_selector('[data-testid^="set-row-"]', timeout=60000); await asyncio.sleep(2)
            rows = page.locator('[data-testid^="set-row-"]'); rid = None
            for i in range(await rows.count()):
                lab = await rows.nth(i).get_attribute("aria-label") or ""
                if lab.endswith(". Start"): rid = await rows.nth(i).get_attribute("data-testid"); print("picked:", lab); break
            sid = rid.replace("set-row-", "")
            set_url = f"{BASE}/set/{sid}"
            await page.goto(set_url)
            check("fresh: Start attempt", await label(page) == "Start attempt")
            await page.click(tid("set-start-button"))
            await page.wait_for_selector(tid("get-ready-screen"), timeout=60000)
            attempt = page.url.split("/attempt/")[1].split("?")[0]
            print("attempt:", attempt)
            check("one start sent", len(starts()) == 1, starts())
            await page.wait_for_selector(tid("get-ready-begin") + ':not([aria-disabled="true"])', timeout=90000)
            await page.click(tid("get-ready-begin"))
            await page.wait_for_selector(tid("player-exit-button"), timeout=40000); await asyncio.sleep(2)
            await page.click(tid("player-exit-button"))
            await page.wait_for_selector(tid("player-exit-confirm"), timeout=10000)
            await page.click(tid("player-exit-confirm")); await asyncio.sleep(3)
            check("Leave goes off the player", "/attempt/" not in page.url, page.url)
            await page.goto(set_url)
            lab = await label(page)
            check("after Leave: Resume attempt", lab == "Resume attempt", lab)
            await page.screenshot(path=f"{OUT}/resume.jpg", quality=40, type="jpeg")
            await page.click(tid("set-start-button"))
            await page.wait_for_selector(tid("player-submit-top"), timeout=60000)
            check("Resume opens SAME attempt", attempt in page.url, page.url)
            check("no second start", len(starts()) == 1, starts())
            await asyncio.sleep(2)
            await page.click(tid("player-submit-top"))
            await page.wait_for_selector(tid("player-confirm-submit"), timeout=10000)
            await page.click(tid("player-confirm-submit"))
            ok = False
            for _ in range(60):
                if "/result/" in page.url: ok = True; break
                await asyncio.sleep(0.5)
            check("manual Submit -> result", ok, page.url)
            await page.goto(set_url); await page.wait_for_selector(tid("set-start-button"), timeout=60000); await asyncio.sleep(5)
            check("after Submit: Start attempt again", (await page.locator(tid("set-start-button")).inner_text()).strip() == "Start attempt")
        except Exception as e:
            check("flow ran", False, e)
            await page.screenshot(path=f"{OUT}/err.jpg", quality=40, type="jpeg")
        await b.close()
    check("no page errors", not errors, errors[:3])
    print("writes:", writes)
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
