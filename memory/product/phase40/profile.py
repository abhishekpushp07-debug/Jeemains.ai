# Phase 40 profiler: CPU profile of N taps in the college viewer (touch, CPU 6x). Prints the top self-time functions.
import json, collections
base = "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com"
W, H = 390, 844
ctx = await page.context.browser.new_context(viewport={"width": W, "height": H}, has_touch=True, is_mobile=True)
p = await ctx.new_page()
cdp = await ctx.new_cdp_session(p)
await p.goto(base + PROF.get("url", "/colleges/story/test-engineering?s=campus_life"))
await p.get_by_test_id("college-story-tap").wait_for(timeout=90000)
await p.wait_for_timeout(2500)
await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 6})
await cdp.send("Profiler.enable")
await cdp.send("Profiler.setSamplingInterval", {"interval": 200})
await cdp.send("Profiler.start")
if PROF.get("idle_ms"): await p.wait_for_timeout(PROF["idle_ms"])
for k in range(PROF.get("taps", 6)):
    await p.touchscreen.tap(W * (0.15 if k % 2 else 0.82), H * 0.55)
    await p.wait_for_timeout(700)
prof = (await cdp.send("Profiler.stop"))["profile"]
nodes = {n["id"]: n for n in prof["nodes"]}
dt = collections.Counter()
times = prof.get("timeDeltas", [])
for sid, d in zip(prof["samples"], times):
    n = nodes[sid]; cf = n["callFrame"]
    key = f'{cf["functionName"] or "(anon)"} @{cf["url"].split("/")[-1].split("?")[0][:40]}:{cf["lineNumber"]}'
    dt[key] += d
# per module: map entry.bundle lines to Metro module paths (dev bundles end each module with its path)
if PROF.get("modules"):
    url = next((n["callFrame"]["url"] for n in prof["nodes"] if "entry.bundle" in n["callFrame"]["url"]), None)
    txt = await p.evaluate("async (u) => (await fetch(u)).text()", url)
    import re as _re, bisect
    ends, names = [], []
    for ln, line in enumerate(txt.split("\n")):
        m = _re.search(r'^\},\s*(\d+),\s*\[[^\]]*\],\s*"([^"]+)"\);', line)
        if m: ends.append(ln); names.append(m.group(2))
    per = collections.Counter()
    for sid, d in zip(prof["samples"], times):
        cf = nodes[sid]["callFrame"]
        if "entry.bundle" not in cf["url"]: continue
        k = bisect.bisect_left(ends, cf["lineNumber"])
        mod = names[k] if k < len(names) else "?"
        mod = _re.sub(r"^node_modules/", "", mod)
        mod = "/".join(mod.split("/")[:3]) if not mod.startswith("src") else mod
        per[mod] += d
    print("modules found", len(names))
    for k, v in per.most_common(PROF.get("top", 30)):
        print(round(v / 1000, 1), k)
tot = sum(dt.values())
print("total ms", round(tot / 1000))
for k, v in dt.most_common(PROF.get("top", 30)):
    print(round(v / 1000, 1), k)
await ctx.close()
