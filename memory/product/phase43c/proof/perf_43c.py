"""Phase 43c speed gate (Q-426..430, JRN-598..600), numbers only (no screenshots, no videos).
On a PRODUCTION web export (npx expo export -p web), served locally like qa.py --web; low-end Android profile: 4x CPU,
Fast 3G (DevTools preset 562.5 ms / 1.44 Mbps / 675 kbps), 360x740, touch.
- Q-426 tap + Q-428 swipe: the SHARED Phase 40 harness (memory/product/phase40/harness.py, the p40-tap-latency meter),
  run unchanged except: output dir, no screenshot on error, the fast3g preset added. 30 taps on IIT Bombay (JEE) + 20 on
  AIIMS New Delhi (NEET) = 50, every 4th tap back; 4 section swipes each.
- Q-429 memory: the harness's 5-college walk (the 5 pilots, in-app navigation, heap after GC), 3 runs.
- Q-427 cold open: Colleges home Top-rail card tap -> cover rendered, fresh context each run, 3 runs x 5 pilots.
- Q-428 scroll: fast flings down Colleges home to its end, frames over 50 ms (rAF gaps), 3 runs.
- Q-430 bundle: Home's first-load JS (every script the browser fetches until Home is drawn), bytes + gzip, vs baseline.
- REQ-1088: every picture request's variant (thumb / mid / full) vs the screen.
    /root/.qa/bin/python /app/memory/product/phase43c/proof/perf_43c.py EXPORT_DIR [--only tap,open,scroll,mem,bundle]"""
import asyncio, gzip, json, re, sys, time
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/backend")
from features.colleges.qa import serve  # noqa: E402

EXPORT = sys.argv[1]
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else {"tap", "open", "scroll", "mem", "bundle"}
HERE = Path(__file__).parent
OUT = HERE / "perf"
OUT.mkdir(exist_ok=True)
BASE = serve(EXPORT)
W, H = 360, 740
FAST3G = {"offline": False, "latency": 562.5, "downloadThroughput": 1.44 * 1024 * 1024 / 8, "uploadThroughput": 675 * 1024 / 8}
if "--no-net" in sys.argv:  # diagnosis only: CPU 4x without the network profile (where does the time go?)
    FAST3G = {"offline": False, "latency": 0, "downloadThroughput": -1, "uploadThroughput": -1}
PILOT = [("iit-bombay", "JEE"), ("nit-trichy", "JEE"), ("vellore-institute-of-technology-vellore", "JEE"), ("aiims-delhi-new-delhi", "NEET"),
         ("madras-medical-college-and-government-general-hospital-chenn", "NEET")]
SRC = Path("/app/memory/product/phase40/harness.py").read_text()
SRC = SRC.replace('OUT = "/app/memory/product/phase40/perf"', f'OUT = "{OUT}"')
SRC = SRC.replace('    await p.screenshot(path=f"{OUT}/{R[\'tag\']}_error.jpg", quality=40, type="jpeg")\n', "")
SRC = SRC.replace("NETS = {", "NETS = {\"fast3g\": " + repr(FAST3G) + ", ", 1)
assert "p.screenshot(" not in SRC
NS: dict = {}
exec("async def harness(page, RUN):\n" + "\n".join("    " + l for l in SRC.splitlines()), NS)
res: dict = {"base": BASE, "export": EXPORT, "profile": {"cpu": 4, "net": "fast3g", "w": W, "h": H}}
pics: list = []


def p95(xs):
    s = sorted(x for x in xs if x is not None and x >= 0)
    return s[min(len(s) - 1, int(len(s) * 0.95))] if s else None


async def run_harness(browser, tag, **kw):
    page = await browser.new_page()
    RUN = {"tag": tag, "w": W, "h": H, "cpu": 4, "net": "fast3g", "base": BASE, "runs": 1, "open_runs": 1, "video": False, "swipes": 0, "vertical": False, **kw}
    await NS["harness"](page, RUN)
    await page.close()
    return json.loads((OUT / f"{tag}.json").read_text())


async def cold_open(browser, cid, exam):
    ctx = await browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = await ctx.new_page()
    page.on("request", lambda r: pics.append((W, 2, r.url)) if "/api/colleges/img/" in r.url else None)
    await page.add_init_script(f"localStorage.setItem('witcards.exam', JSON.stringify('{exam}'))")
    await page.goto(BASE + "/colleges", wait_until="load", timeout=180000)
    card = page.get_by_test_id(f"colleges-top-{cid}")
    await card.wait_for(state="visible", timeout=180000)
    await card.scroll_into_view_if_needed()
    await page.wait_for_timeout(1500)
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    await cdp.send("Network.emulateNetworkConditions", FAST3G)
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    # timed inside the page, like the shared harness: from the touch to the first frame painted with the cover's Dream
    # button (the browser automation's own waits are not part of the student's time)
    await page.evaluate("""() => { window.__open = new Promise((ok) => { let t0 = 0;
      window.addEventListener('touchstart', () => { t0 = performance.now(); }, { capture: true, once: true });
      const mo = new MutationObserver(() => { if (t0 && document.querySelector("[data-testid='college-dream']")) { mo.disconnect();
        requestAnimationFrame(() => ok(Math.round(performance.now() - t0))); } });
      mo.observe(document.body, { subtree: true, childList: true, attributes: true }); }); }""")
    box = await card.bounding_box()
    await page.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    ms = await page.evaluate("() => window.__open")
    await ctx.close()
    return ms


GAPS = """() => { const h = window.__g = { gaps: [], last: 0, on: true };
  const loop = (t) => { if (h.on && h.last) { const d = t - h.last; if (d > 50) h.gaps.push(Math.round(d)); } h.last = t; requestAnimationFrame(loop); };
  requestAnimationFrame(loop); }"""


async def scroll(browser):
    ctx = await browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = await ctx.new_page()
    await page.add_init_script("localStorage.setItem('witcards.exam', JSON.stringify('JEE'))")
    await page.goto(BASE + "/colleges", wait_until="load", timeout=180000)
    await page.get_by_test_id("colleges-top-iit-bombay").wait_for(state="visible", timeout=180000)
    await page.wait_for_timeout(2500)
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    await cdp.send("Network.emulateNetworkConditions", FAST3G)
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    await page.evaluate(GAPS)
    flings, last = [], -1
    for k in range(40):  # fast flings (280 px in 80 ms) until the list stops moving
        await page.evaluate("() => { window.__g.gaps = []; }")
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": W / 2, "y": H * 0.8}]})
        for s in range(1, 5):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": W / 2, "y": H * 0.8 - 70 * s}]})
            await page.wait_for_timeout(20)
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        await page.wait_for_timeout(600)
        flings.append(len(await page.evaluate("() => window.__g.gaps")))
        y = await page.evaluate("() => { let m = 0; document.querySelectorAll('*').forEach((e) => { if (e.scrollTop > m) m = e.scrollTop; }); return m; }")
        if y == last:
            break
        last = y
    await ctx.close()
    return {"flings": len(flings), "over50_per_fling": flings, "scrolled_px": last}


async def bundle(browser):
    ctx = await browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = await ctx.new_page()
    js = []
    page.on("response", lambda r: js.append(r.url) if r.url.endswith(".js") else None)
    await page.goto(BASE + "/home", wait_until="load", timeout=180000)
    await page.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=120000)
    await page.wait_for_timeout(4000)
    await ctx.close()
    files = [Path(EXPORT) / re.sub(r"^https?://[^/]+/", "", u).split("?")[0] for u in dict.fromkeys(js)]
    raw = sum(f.stat().st_size for f in files if f.exists())
    gz = sum(len(gzip.compress(f.read_bytes(), 9)) for f in files if f.exists())
    return {"files": [f.name for f in files], "bytes": raw, "gzip": gz}


async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        if "bundle" in ONLY:
            res["home_first_load"] = await bundle(browser)
        if "tap" in ONLY:
            # 30 + 20 taps, every 4th one back (the harness's "fwdback"), so the taps stay on story tabs and never land on the
            # last section's Contact links (a tap there opens the official site in a new window: by design, not a tab tap)
            a = await run_harness(browser, "tap_iitb", cid="iit-bombay", exam="JEE", taps=30, swipes=4, pattern="fwdback")
            b = await run_harness(browser, "tap_aiims", cid="aiims-delhi-new-delhi", exam="NEET", taps=20, swipes=4, pattern="fwdback")
            res["tap"] = {"taps": len(a["tap_ms"]) + len(b["tap_ms"]), "missed": a.get("tap_missed", 0) + b.get("tap_missed", 0),
                          "p50": sorted(a["tap_ms"] + b["tap_ms"])[len(a["tap_ms"] + b["tap_ms"]) // 2], "p95": p95(a["tap_ms"] + b["tap_ms"]),
                          "tab_only_p95": p95([t for t, k in zip(a["tap_ms"] + b["tap_ms"], a.get("tap_kind", []) + b.get("tap_kind", [])) if k == "tab"]),
                          "swipes": [len(s["long"]) for s in a["swipes"] + b["swipes"]], "swipe_ms": [s["ms"] for s in a["swipes"] + b["swipes"]],
                          "errors": [x.get("error") for x in (a, b) if x.get("error")]}
        if "open" in ONLY:
            res["cold_open_ms"] = {cid: [await cold_open(browser, cid, ex) for _ in range(3)] for cid, ex in (PILOT[:1] if "--one" in sys.argv else PILOT)}
            res["cold_open_max"] = max(max(v) for v in res["cold_open_ms"].values())
        if "scroll" in ONLY:
            res["scroll"] = [await scroll(browser) for _ in range(3)]
            res["scroll_p95_over50"] = p95([x for s in res["scroll"] for x in s["over50_per_fling"]])
        if "mem" in ONLY:
            runs = [await run_harness(browser, f"mem_{i}", cid="iit-bombay", exam="JEE", taps=0, cpu=4, mem_cids=[c for c, _ in PILOT]) for i in range(3)]
            res["heap"] = [{"mb": r.get("heap_mb"), "growth": r.get("heap_growth_mb"), "walk": r.get("walk"), "error": r.get("error")} for r in runs]
            res["heap_growth_max"] = max((r.get("heap_growth_mb") or 0) for r in runs)
        await browser.close()
    kinds = {}
    for w, dpr, u in pics:
        k = "full" if "-full." in u else "mid" if "-mid." in u else "thumb" if "-thumb." in u else "other"
        kinds[k] = kinds.get(k, 0) + 1
    res["picture_variants_cold_open"] = kinds
    name = "perf_43c" + ("_" + "_".join(sorted(ONLY)) if "--only" in sys.argv else "") + ("_nonet" if "--no-net" in sys.argv else "") + ".json"
    (HERE / name).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("base",)})[:3000])


asyncio.run(main())
