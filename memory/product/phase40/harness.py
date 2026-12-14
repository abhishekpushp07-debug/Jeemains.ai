# Phase 40 perf harness (REQ-959, Q-392..395). Pasted into the screenshot tool with RUN = {...} set:
#   RUN = {"tag": "before_390", "w": 390, "h": 844, "cpu": 6, "net": "slow3g", "cid": "test-engineering", "taps": 20, "runs": 1,
#          "video": True, "swipes": 4, "vertical": True, "open_runs": 1, "mem_cids": []}
# Touch emulation (has_touch + is_mobile), CPU throttling via CDP, network throttling after the app shell is loaded
# (the dev bundle itself is not part of the student's path). Writes /app/memory/product/phase40/perf/<tag>.json (+ .webm).
import json, os, statistics, time
base = RUN.get("base", "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com")
OUT = "/app/memory/product/phase40/perf"
os.makedirs(OUT, exist_ok=True)
R = RUN
W, H = R["w"], R.get("h", 844)
NETS = {"slow3g": {"offline": False, "latency": 400, "downloadThroughput": 500 * 1024 / 8 * 0.8, "uploadThroughput": 500 * 1024 / 8 * 0.8},
        "fast4g": {"offline": False, "latency": 60, "downloadThroughput": 9 * 1024 * 1024 / 8 * 0.9, "uploadThroughput": 1.5 * 1024 * 1024 / 8 * 0.9}}
opts = {"viewport": {"width": W, "height": H}, "has_touch": True, "is_mobile": True, "device_scale_factor": 1}
if R.get("video"):
    opts["record_video_dir"] = OUT + "/video_tmp"
    opts["record_video_size"] = {"width": W, "height": H}
ctx = await page.context.browser.new_context(**opts)
p = await ctx.new_page()
cdp = await ctx.new_cdp_session(p)
res = {"run": {k: v for k, v in R.items()}, "tap_ms": [], "long_frames": [], "frames_over_50": 0, "open_ms": [], "vertical": [], "swipes": [], "notes": []}
HOOK = """() => {
  if (window.__h) return;
  const h = window.__h = { t0: 0, gaps: [], on: false, last: 0 };
  const mark = (e) => { h.t0 = performance.now(); };
  window.addEventListener('touchstart', mark, true); window.addEventListener('pointerdown', mark, true);
  const loop = (t) => { if (h.on && h.last) { const d = t - h.last; if (d > 50) h.gaps.push(Math.round(d)); } h.last = t; requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
}"""
# Resolves with ms from the last touch to the first frame painted after the "tab n / N" line changed.
ARM = """(sel) => { const e = document.querySelector(sel); window.__before = e ? e.textContent : null;
  // the first visible response: the first DOM change after the touch (a new tab, or the cube starting to turn), then its frame
  window.__resp = new Promise((ok) => { const mo = new MutationObserver(() => { if (!window.__h.t0 || performance.now() < window.__h.t0) return; mo.disconnect();
    requestAnimationFrame(() => ok(Math.round(performance.now() - window.__h.t0))); });
    mo.observe(document.body, { subtree: true, childList: true, attributes: true, characterData: true }); setTimeout(() => { mo.disconnect(); ok(-1); }, 8000); });
}"""
WAIT_CHANGE = """(sel) => new Promise((ok) => {
  const el = () => document.querySelector(sel);
  const before = window.__before;
  const start = performance.now();
  const check = () => {
    const e = el();
    if (e && e.textContent !== before) { requestAnimationFrame(() => ok({ ms: Math.round(performance.now() - window.__h.t0), text: e.textContent })); return; }
    if (performance.now() - start > 8000) { ok({ ms: -1, text: before }); return; }
    requestAnimationFrame(check);
  };
  requestAnimationFrame(check);
})"""
SCROLLED = """() => { let m = 0; document.querySelectorAll('*').forEach((e) => { if (e.scrollTop > m) m = e.scrollTop; }); return m; }"""
PLACE = R.get("place", "[data-testid='college-story-place']")

async def touch_drag(x0, y0, x1, y1, steps=8, ms=160):
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0}]})
    for s in range(1, steps + 1):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * s / steps, "y": y0 + (y1 - y0) * s / steps}]})
        await p.wait_for_timeout(ms / steps)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

async def heap():
    await cdp.send("HeapProfiler.collectGarbage")
    u = await cdp.send("Runtime.getHeapUsage")
    return round(u["usedSize"] / 1048576, 1)

try:
    await p.goto(base + "/choose")
    await p.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=90000)
    await p.evaluate("() => { localStorage.setItem('witcards.exam', JSON.stringify('%s')); localStorage.removeItem('witcards.colleges.stories.seen'); }" % R.get("exam", "JEE"))
    await p.goto(base + (R.get("url") or f"/colleges/{R['cid']}"))
    await p.get_by_test_id(R.get("ready", "college-rings")).wait_for(timeout=90000)
    await p.wait_for_timeout(2500)
    await p.evaluate(HOOK)
    await cdp.send("Network.enable")
    if R.get("net"): await cdp.send("Network.emulateNetworkConditions", NETS[R["net"]])
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": R.get("cpu", 1)})
    for o in range(R.get("open_runs", 1)):
        ring = p.get_by_test_id(R.get("ring", "college-ring-campus"))
        await ring.scroll_into_view_if_needed()
        box = await ring.bounding_box()
        await p.evaluate("() => { window.__h.t0 = performance.now(); }")
        await p.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        t = await p.evaluate("""() => new Promise((ok) => { const s = performance.now(); const c = () => {
          if (document.querySelector("[data-testid='college-story-photo'], [data-testid='college-story-info'], [data-testid='college-tab']")) { requestAnimationFrame(() => ok(Math.round(performance.now() - window.__h.t0))); return; }
          if (performance.now() - s > 15000) { ok(-1); return; } requestAnimationFrame(c); }; c(); })""")
        res["open_ms"].append(t)
        if R.get("open_sel"): await p.locator(R["open_sel"]).first.wait_for(timeout=20000)
        if o < R.get("open_runs", 1) - 1:
            await p.get_by_test_id("college-story-close").click(); await p.get_by_test_id("college-rings").wait_for(); await p.wait_for_timeout(1200)
    await p.wait_for_timeout(1500)
    if R.get("first_taps"):
        # the first tap after each open (photo tab 1 -> 2), R["first_delay"] ms after the first tab is drawn
        res["first_tap_ms"] = []
        for o in range(R["first_taps"]):
            await p.get_by_test_id("college-story-close").click(); await p.get_by_test_id("college-rings").wait_for(); await p.wait_for_timeout(1000)
            ring = p.get_by_test_id(R.get("ring", "college-ring-campus")); await ring.scroll_into_view_if_needed(); box = await ring.bounding_box()
            await p.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await p.locator("[data-testid='college-story-photo'], [data-testid='college-story-info']").first.wait_for(timeout=15000)
            await p.wait_for_timeout(R.get("first_delay", 300))
            await p.evaluate(ARM, PLACE)
            await p.touchscreen.tap(W * 0.82, H * 0.55)
            got = await p.evaluate(WAIT_CHANGE, PLACE)
            res["first_tap_ms"].append(got["ms"])
            await p.wait_for_timeout(400)
        s3 = sorted(res["first_tap_ms"]); res["first_p95"] = s3[min(len(s3) - 1, int(len(s3) * 0.95))]
    for run in range(R.get("runs", 1)):
        await p.evaluate("() => { window.__h.gaps = []; window.__h.on = true; }")
        for k in range(R.get("taps", 20)):
            back = R.get("pattern") == "fwdback" and k % 4 == 3
            await p.evaluate(ARM, PLACE)
            if R.get("input") == "mouse": await p.mouse.click(W * (0.15 if back else 0.82), H * 0.55)
            else: await p.touchscreen.tap(W * (0.15 if back else 0.82), H * 0.55)
            got = await p.evaluate(WAIT_CHANGE, PLACE)
            res["tap_ms"].append(got["ms"])
            res.setdefault("resp_ms", []).append(await p.evaluate("() => window.__resp"))
            prev = await p.evaluate("() => window.__before")
            res.setdefault("tap_kind", []).append("turn" if (got["text"] or "").split("·")[-1] != (prev or "").split("·")[-1] else "tab")
            await p.wait_for_timeout(R.get("gap_ms", 450))
        res["long_frames"] += await p.evaluate("() => { window.__h.on = false; return window.__h.gaps; }")
    if R.get("vertical"):
        for k in range(R.get("vertical_tabs", 6)):
            before = await p.evaluate(SCROLLED)
            await touch_drag(W * 0.5, H * 0.75, W * 0.52, H * 0.25)
            await p.wait_for_timeout(700)
            after = await p.evaluate(SCROLLED)
            place = await p.evaluate("(s) => document.querySelector(s)?.textContent ?? ''", PLACE)
            res["vertical"].append({"place": place, "scroll_px": after})
            await p.evaluate(ARM, PLACE)
            await p.touchscreen.tap(W * 0.82, H * 0.55)
            await p.evaluate(WAIT_CHANGE, PLACE)
            await p.wait_for_timeout(400)
    for k in range(R.get("swipes", 0)):
        await p.evaluate("() => { window.__h.gaps = []; window.__h.on = true; }")
        await p.evaluate(ARM, R.get("section_sel", PLACE))
        if k % 2 == 0: await touch_drag(W * 0.85, H * 0.5, W * 0.1, H * 0.52, steps=10, ms=220)
        else: await touch_drag(W * 0.1, H * 0.5, W * 0.85, H * 0.52, steps=10, ms=220)
        got = await p.evaluate(WAIT_CHANGE, PLACE)
        await p.wait_for_timeout(900)
        gaps = await p.evaluate("() => { window.__h.on = false; return window.__h.gaps; }")
        res["swipes"].append({"ms": got["ms"], "to": got["text"], "long": gaps})
        res["long_frames"] += gaps
    if R.get("mem_cids"):
        # JRN-544: 5 colleges viewed fully one after another in one session (in-app navigation, no reloads), heap after GC
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
        await cdp.send("Network.emulateNetworkConditions", NETS["fast4g"])
        go = "(u) => { window.history.pushState({}, '', u); window.dispatchEvent(new PopStateEvent('popstate', { state: {} })); }"
        res["heap_mb"] = []; res["walk"] = []
        for n_, cid in enumerate(R["mem_cids"]):
            await p.evaluate(go, f"/colleges/story/{cid}")
            await p.get_by_test_id("college-story-place").wait_for(timeout=30000)
            await p.wait_for_timeout(800)
            if n_ == 0: res["heap_mb"].append(await heap())
            steps = 0
            for _ in range(90):
                if await p.get_by_test_id("college-story-end").count(): break
                await p.keyboard.press("ArrowRight"); steps += 1
                await p.wait_for_timeout(260)
            res["walk"].append([cid, steps])
            await p.keyboard.press("Escape"); await p.wait_for_timeout(800)
        res["heap_mb"].append(await heap())
        res["heap_growth_mb"] = round(res["heap_mb"][-1] - res["heap_mb"][0], 1)
    res["frames_over_50"] = len(res["long_frames"])
except Exception as e:
    res["error"] = str(e)[:400]
    await p.screenshot(path=f"{OUT}/{R['tag']}_error.jpg", quality=40, type="jpeg")
tabs_only = [t for t, k in zip(res["tap_ms"], res.get("tap_kind", [])) if k == "tab" and t >= 0]
if tabs_only:
    s2 = sorted(tabs_only); res["tab_p50"] = s2[len(s2) // 2]; res["tab_p95"] = s2[min(len(s2) - 1, int(len(s2) * 0.95))]
rs = sorted([t for t in res.get("resp_ms", []) if t >= 0])
if rs: res["resp_p50"] = rs[len(rs) // 2]; res["resp_p95"] = rs[min(len(rs) - 1, int(len(rs) * 0.95))]
ok = [t for t in res["tap_ms"] if t >= 0]
if ok:
    s = sorted(ok)
    res["tap_p50"] = s[len(s) // 2]; res["tap_p95"] = s[min(len(s) - 1, int(len(s) * 0.95))]; res["tap_max"] = s[-1]
res["tap_missed"] = len([t for t in res["tap_ms"] if t < 0])
vid = p.video
await ctx.close()
if vid:
    path = await vid.path()
    os.replace(path, f"{OUT}/{R['tag']}.webm")
json.dump(res, open(f"{OUT}/{R['tag']}.json", "w"), indent=1)
print(json.dumps({k: res.get(k) for k in ["first_tap_ms", "first_p95", "tab_p50", "tab_p95", "resp_p50", "resp_p95", "tap_p50", "tap_p95", "tap_max", "tap_missed", "frames_over_50", "open_ms", "vertical", "swipes", "heap_mb", "heap_growth_mb", "walk", "error"]})[:1800])
