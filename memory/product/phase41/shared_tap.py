# The SHARED tap harness (root's CTO decision after iteration_50): a faithful Python port of the tester's
# /app/.emergent/scripts/checks/p40-tap-latency-header-visible.mjs, for the screenshot tool. Same steps:
# 390×844 and 340×720, test-engineering (JEE) and test-medical (NEET), 2 runs; open the Campus ring; CPU 4×;
# tabs 1→2 … →min(N,6); before each tap t0 is set in the page, then a CDP touchStart + touchEnd; the time is taken at
# the first rAF after "n / N" changes. Plus the header-visible check. Prints p95 of all taps and max of the first taps.
import json
base = SH.get("base", "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com")
HDR = ["college-story-segments", "college-story-topic", "college-story-chapter", "college-story-place", "college-story-pause", "college-story-close"]
HDR_JS = """(ids)=>{const out=[];for(const id of ids){const els=[...document.querySelectorAll(`[data-testid="${id}"]`)].filter(e=>{const b=e.getBoundingClientRect();return b.width>0&&b.height>0&&b.right>0&&b.left<innerWidth;});if(!els.length){out.push(id+':missing');continue;}const e=els[0];const b=e.getBoundingClientRect();const x=b.left+b.width/2,y=b.top+b.height/2;const anc=[];for(let n=e;n&&n!==document.body;n=n.parentElement){anc.push([n,n.style.pointerEvents]);n.style.pointerEvents='auto';}const h=document.elementFromPoint(x,y);anc.forEach(([n,v])=>n.style.pointerEvents=v);if(!h||!(e===h||e.contains(h)||(id==='college-story-segments'&&h.closest('[data-testid="college-story-segments"]'))))out.push(id+':covered');if(b.top<0||b.bottom>innerHeight)out.push(id+':offscreen');}return out;}"""
results, hdr_bad = [], []
ctx = await page.context.browser.new_context(viewport={"width": 390, "height": 844})
p = await ctx.new_page()
await p.goto(base + "/home"); await p.wait_for_timeout(4000)
for (w, h) in [(390, 844), (340, 720)]:
    for cid in ["test-engineering", "test-medical"]:
        await p.set_viewport_size({"width": w, "height": h})
        await p.evaluate("(c)=>localStorage.setItem('witcards.exam',JSON.stringify(c==='test-medical'?'NEET':'JEE'))", cid)
        for a_ in range(3):
            try:
                await p.goto(base + "/colleges/" + cid, wait_until="domcontentloaded"); break
            except Exception:
                await p.wait_for_timeout(1500)
        await p.get_by_test_id("college-rings").wait_for(timeout=60000)
        cdp = await ctx.new_cdp_session(p)
        await cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
        ring = await p.evaluate("()=>document.querySelector('[data-testid=\"college-ring-campus\"]')?'college-ring-campus':[...document.querySelectorAll('[data-testid^=\"college-ring-\"]')][0].dataset.testid")
        for run in (1, 2):
            await p.get_by_test_id(ring).click()
            place = p.locator('[data-testid="college-story-place"]').first
            await place.wait_for(timeout=30000)
            N = int((await place.inner_text()).split(" / ")[1].split(" ")[0])
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            times = []
            for i in range(2, min(N, 6) + 1):
                await p.wait_for_timeout(450)
                bad = await p.evaluate(HDR_JS, HDR)
                if bad: hdr_bad.append(f"{w} {cid} r{run} tab{i-1} {bad}")
                await p.evaluate("()=>{window.__t0=performance.now();window.__p=document.querySelector('[data-testid=\"college-story-place\"]').textContent;}")
                pr = p.evaluate("()=>new Promise(r=>{const f=()=>{const el=document.querySelector('[data-testid=\"college-story-place\"]');if(el&&el.textContent!==window.__p)requestAnimationFrame(()=>r(performance.now()-window.__t0));else requestAnimationFrame(f);};f();setTimeout(()=>r(-1),3000);})")
                import asyncio
                task = asyncio.ensure_future(pr)
                await asyncio.sleep(0)
                x, y = round(w * 0.85), round(h * 0.5)
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                times.append(round(await task))
                for _ in range(30):
                    if (await place.inner_text()).startswith(f"{i} / "): break
                    await p.wait_for_timeout(100)
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
            results.append({"w": w, "cid": cid, "run": run, "first": times[0], "rest": times[1:]})
            await p.locator('[data-testid="college-story-close"]').first.click()
            await p.get_by_test_id(ring).wait_for()
await ctx.close()
allt = [t for r in results for t in [r["first"], *r["rest"]]]
s = sorted(allt); p95 = s[max(0, -(-len(s) * 95 // 100) - 1)]
out = {"tag": SH.get("tag"), "results": results, "p95_all": p95, "max_first": max(r["first"] for r in results), "header_bad": hdr_bad}
json.dump(out, open(f"/app/memory/product/phase41/{SH.get('tag', 'shared_tap')}.json", "w"), indent=1)
print(json.dumps(out)[:1500])
