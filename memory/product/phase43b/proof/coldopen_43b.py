"""Phase 43b pocket f (Q-422, Q-423, JRN-589): cold open of a pilot college, numbers only (no screenshots).
For IIT Bombay and AIIMS New Delhi, 3 runs each, every run in a fresh browser context (empty cache):
  open /colleges (unthrottled, the app itself is not what is timed), then 4x CPU slowdown + Fast 3G (DevTools preset:
  562.5 ms latency, 1.44 Mbps down, 675 kbps up), tap the college's Top-rail card, and time until its cover is
  rendered (the cover's Dream button visible). Then offline reopen: back, internet off, tap again: the cover must show.
Also the cover payload (GET /api/colleges/<id>?cover=1, gzip) for all 5 pilot colleges.
    /root/.qa/bin/python /app/memory/product/phase43b/proof/coldopen_43b.py [BASE | --web DIR]   (default http://localhost:3000, the dev server)"""
import asyncio, gzip, json, sys, time, urllib.request
from pathlib import Path
from playwright.async_api import async_playwright

sys.path.insert(0, "/app/backend")
if sys.argv[1:2] == ["--web"]:  # a production web export (npx expo export -p web --output-dir DIR), served like qa.py --web
    from features.colleges.qa import serve
    BASE = serve(sys.argv[2])
else:
    BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
API = "http://localhost:8001/api/colleges/"
PILOT = ["iit-bombay", "nit-trichy", "vellore-institute-of-technology-vellore", "aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn"]
TIMED = [("iit-bombay", "JEE"), ("aiims-delhi-new-delhi", "NEET")]
FAST3G = {"offline": False, "latency": 562.5, "downloadThroughput": 1.44 * 1024 * 1024 / 8, "uploadThroughput": 675 * 1024 / 8}


async def one(browser, cid, exam):
    ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = await ctx.new_page()
    await page.add_init_script(f"localStorage.setItem('witcards.exam', JSON.stringify('{exam}'))")
    await page.goto(BASE + "/colleges", wait_until="load", timeout=180000)
    card = page.get_by_test_id(f"colleges-top-{cid}")
    await card.wait_for(state="visible", timeout=180000)
    await card.scroll_into_view_if_needed()
    await page.wait_for_timeout(1500)  # the home settles (images) before the slow profile starts
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    await cdp.send("Network.emulateNetworkConditions", FAST3G)
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    t0 = time.perf_counter()
    await card.click()
    await page.get_by_test_id("college-dream").wait_for(state="visible", timeout=60000)
    ms = round((time.perf_counter() - t0) * 1000)
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
    await cdp.send("Network.emulateNetworkConditions", {**FAST3G, "latency": 0, "downloadThroughput": -1, "uploadThroughput": -1})
    await page.wait_for_timeout(800)
    await page.go_back()
    await card.wait_for(state="visible", timeout=30000)
    await ctx.set_offline(True)
    await card.click()
    try:
        await page.get_by_test_id("college-dream").wait_for(state="visible", timeout=15000)
        offline = True
    except Exception:
        offline = False
    await ctx.close()
    return ms, offline


async def main():
    out = {"cover_gzip_kb": {}, "cold_open_ms": {}, "offline_reopen": {}}
    for cid in PILOT:
        body = json.loads(urllib.request.urlopen(API + cid + "?cover=1", timeout=60).read())
        out["cover_gzip_kb"][cid] = round(len(gzip.compress(json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode())) / 1024, 2)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for cid, exam in TIMED:
            for _ in range(3):
                ms, off = await one(browser, cid, exam)
                out["cold_open_ms"].setdefault(cid, []).append(ms)
                out["offline_reopen"].setdefault(cid, []).append(off)
        await browser.close()
    out["base"] = BASE
    out["max_cold_open_ms"] = max(max(v) for v in out["cold_open_ms"].values())
    out["max_cover_gzip_kb"] = max(out["cover_gzip_kb"].values())
    (Path(__file__).parent / ("coldopen_43b_export.json" if sys.argv[1:2] == ["--web"] else "coldopen_43b.json")).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


asyncio.run(main())
