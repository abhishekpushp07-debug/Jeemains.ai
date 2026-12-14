# Phase 39b proof runner, pasted into the screenshot tool with COMBOS set. Saves shots + numbers, prints a summary.
import json, time, os, io, re, statistics
from PIL import Image as PImage
base = "https://rapid-rank--8vhe42xh.expo.preview.emergentagent.com"
OUT = "/app/memory/product/phase39b/shots"
CHECK = open("/app/memory/product/phase39b/check.js").read()
def f(v):
    v /= 255
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
os.makedirs(OUT, exist_ok=True)
res = {}
for look, w, exam, cid in COMBOS:
    tag = f"{look}_{w}_{exam}"
    ctx = await page.context.browser.new_context(viewport={"width": w, "height": 844})
    p = await ctx.new_page()
    r = {"checks": {}, "stories": [], "story_ms": []}
    try:
        await p.goto(base + "/choose")
        await p.wait_for_function("document.querySelector('#root') && document.querySelector('#root').innerText.trim().length > 20", timeout=90000)
        await p.evaluate(f"() => {{ localStorage.setItem('witcards.exam', JSON.stringify('{exam}')); localStorage.setItem('witcards.look', JSON.stringify('{look}')); }}")
        await p.goto(base + f"/colleges/{cid}")
        await p.get_by_test_id("college-rings").wait_for(timeout=60000)
        await p.wait_for_timeout(2500)
        pageBg = "rgb(10,14,30)" if look == "dark" else "rgb(244,248,252)"
        async def chk(name, b=None, photo=(), root=None):
            got = await p.evaluate(CHECK, {"root": root})
            shot = PImage.open(io.BytesIO(await p.screenshot(type="png"))).convert("RGB")
            sx = shot.width / w
            fails = []
            for it in got["items"]:
                px = []
                for (x, y) in [(it["x"] + it["w"] * f, it["y"] - 2) for f in (0.1, 0.5, 0.9)] + [(it["x"] + it["w"] * f, it["y"] + it["h"] + 2) for f in (0.1, 0.5, 0.9)] + [(it["x"] - 3, it["y"] + it["h"] / 2), (it["x"] + it["w"] + 3, it["y"] + it["h"] / 2)]:
                    X, Y = int(x * sx), int(y * sx)
                    if 0 <= X < shot.width and 0 <= Y < shot.height:
                        px.append(shot.getpixel((X, Y)))
                if not px:
                    continue
                bg = tuple(statistics.median(c[i] for c in px) for i in range(3))
                m = [float(v) for v in re.findall(r"[\d.]+", it["c"])]
                a = m[3] if len(m) > 3 else 1
                fg = tuple(m[i] * a + bg[i] * (1 - a) for i in range(3))
                L = lambda c: 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
                rr = (max(L(fg), L(bg)) + 0.05) / (min(L(fg), L(bg)) + 0.05)
                if rr < (3 if it["big"] else 4.5):
                    fails.append({"t": it["t"], "r": round(rr, 2)})
            r["checks"][name] = {"texts": len(got["items"]), "fails": fails, "cuts": got["cuts"]}
        await chk("cover")
        await p.screenshot(path=f"{OUT}/{tag}_cover.jpg", type="jpeg", quality=45)
        await p.evaluate("() => performance.clearResourceTimings()")
        t0 = time.time()
        await p.get_by_test_id("college-ring-campus").click()
        await p.get_by_test_id("college-story-photo").first.wait_for(timeout=15000)
        await p.wait_for_function("() => [...document.querySelectorAll('[data-testid=college-story-photo] img')].some(i => i.complete && i.naturalWidth > 0)", timeout=15000)
        r["open_ms"] = round((time.time() - t0) * 1000)
        await p.wait_for_timeout(600)
        await chk("photo", root="college-story-viewer")
        await p.screenshot(path=f"{OUT}/{tag}_photo.jpg", type="jpeg", quality=45)
        last = None
        for step in range(70):
            topic = await p.evaluate("() => { const t = document.querySelector('[data-testid=college-story-topic]'); return t ? t.innerText : null; }")
            place = await p.evaluate("() => { const t = document.querySelector('[data-testid=college-story-place]'); return t ? t.innerText : ''; }")
            if await p.get_by_test_id("college-story-end").count():
                await p.wait_for_timeout(700)
                await chk("end", root="college-story-viewer")
                await p.screenshot(path=f"{OUT}/{tag}_end.jpg", type="jpeg", quality=45)
                break
            if topic and topic != last:
                last = topic
                r["stories"].append(topic)
            if await p.get_by_test_id("college-story-info").count() and topic and f"{topic}" not in r["checks"]:
                await p.wait_for_timeout(500)
                await chk(topic, root="college-story-viewer")
                slug = topic.lower().replace(" & ", "_").replace(" ", "_")
                await p.screenshot(path=f"{OUT}/{tag}_story_{slug}.jpg", type="jpeg", quality=45)
            n, m = place.split(" · ")[0].split(" / ") if " / " in place else ("1", "1")
            t1 = time.time()
            await p.get_by_test_id("college-story-tap").first.click(position={"x": w - 40, "y": 600}, force=True)
            if n == m:  # the tap turns to the next story: time the cube turn until the new topic shows
                await p.wait_for_function("(old) => { const t = document.querySelector('[data-testid=college-story-topic]'); return !t || t.innerText !== old; }", arg=topic, timeout=5000)
                r["story_ms"].append(round((time.time() - t1) * 1000))
                await p.wait_for_timeout(450)
            else:
                await p.wait_for_timeout(250)
        r["image_urls"] = await p.evaluate("() => [...new Set(performance.getEntriesByType('resource').map(e => e.name).filter(n => /\\/colleges\\/img\\//.test(n)))]")
        r["image_kb"] = await p.evaluate("() => Math.round(performance.getEntriesByType('resource').filter(e => /\\/colleges\\/img\\//.test(e.name)).reduce((n, e) => n + (e.transferSize || e.encodedBodySize || 0), 0) / 1024)")
        r["image_files"] = await p.evaluate("() => performance.getEntriesByType('resource').filter(e => /\\/colleges\\/img\\//.test(e.name)).length")
    except Exception as e:
        r["err"] = str(e)[:300]
    await ctx.close()
    res[tag] = r
old = json.load(open("/app/memory/product/phase39b/proof.json")) if os.path.exists("/app/memory/product/phase39b/proof.json") else {}
old.update(res)
json.dump(old, open("/app/memory/product/phase39b/proof.json", "w"), indent=1, ensure_ascii=False)
for tag, r in res.items():
    fails = {k: v["fails"] for k, v in r["checks"].items() if v["fails"]}
    cuts = {k: v["cuts"] for k, v in r["checks"].items() if v["cuts"]}
    print(tag, "open", r.get("open_ms"), "story", r.get("story_ms"), "img", r.get("image_kb"), "KB", r.get("image_files"), "files", "stories", len(r["stories"]), "texts", sum(v["texts"] for v in r["checks"].values()), "FAILS", json.dumps(fails)[:600], "CUTS", json.dumps(cuts)[:400], r.get("err", ""))
