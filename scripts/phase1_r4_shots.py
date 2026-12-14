"""Phase 1 Revision 4 checker + owner screenshots → memory/product/phase1/shots/r4/.
- bar close-up, story-row close-up, Home top (390 / 340), Me (text colours) in both themes
- Phoenix: 8 frames 0.35 s apart (two of them 0.7 s apart are saved as PNGs) + a GIF
- contrast audit (REQ-113): for every visible text element, the text colour against the background measured behind it
  on the screenshot (the 30 % of pixels in its box farthest from the text colour); also flags pure black / white text
- fit check (Q-6), Q-16 idle long tasks over 10 s, Q-15 scroll long tasks
Usage: /tmp/tools2/bin/python scripts/phase1_r4_shots.py [dist_dir]"""
import asyncio
import io
import json
import sys

sys.argv = sys.argv[:2]
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

import phase1_shots as base  # noqa: E402

OUT = base.OUT / "r4"
TEXTS_JS = """() => [...document.querySelectorAll('#root *')].filter(el => el.childElementCount === 0 && el.textContent.trim()
  && getComputedStyle(el).visibility !== 'hidden' && el.getBoundingClientRect().width > 0
  && (() => { let n = el; while (n) { if (parseFloat(getComputedStyle(n).opacity) === 0) return false; n = n.parentElement; } return true; })())
  .map(el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { t: el.textContent.trim().slice(0, 40), c: cs.color, fs: parseFloat(cs.fontSize), fam: cs.fontFamily, fw: parseInt(cs.fontWeight) || 400, x: r.x, y: r.y, w: r.width, h: r.height }; })"""
LT = "window.__lt=[];new PerformanceObserver(l=>{for(const e of l.getEntries()) if(e.duration>50) window.__lt.push(Math.round(e.duration))}).observe({type:'longtask'});"


def lum(rgb):
    c = np.asarray(rgb, dtype=float) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def ratio(a, b):
    la, lb = sorted([float(lum(a)), float(lum(b))], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def audit(png: bytes, texts, vw, vh):
    im = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)
    k = im.shape[1] / vw
    rows = []
    for t in texts:
        if t["y"] < 0 or t["y"] + t["h"] > vh or t["x"] < 0 or t["x"] + t["w"] > vw:
            continue
        rgb = [int(v) for v in t["c"].replace("rgba(", "").replace("rgb(", "").replace(")", "").split(",")[:3]]
        box = im[int(t["y"] * k): int((t["y"] + t["h"]) * k), int(t["x"] * k): int((t["x"] + t["w"]) * k)].reshape(-1, 3)
        if len(box) < 20:
            continue
        dist = np.abs(box - np.array(rgb)).sum(1)
        far = box[dist >= np.percentile(dist, 70)]
        # conservative: the background pixel at the 85th percentile of the worst direction (closest to the text's luminance)
        lt = float(lum(rgb)); lf = lum(far)
        order = np.argsort(np.abs(lf - lt))
        bg = far[order[int(len(order) * 0.15)]]
        rows.append({"text": t["t"], "color": rgb, "bg": [int(v) for v in bg], "ratio": round(ratio(rgb, bg), 2), "large": t["fs"] >= 24 or (t["fs"] >= 18.66 and (t["fw"] >= 700 or "700" in t["fam"])), "fs": t["fs"],
                     "pure": rgb in ([0, 0, 0], [255, 255, 255])})
    return rows


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    httpd = base.serve()
    report = {"contrast_min": {}, "contrast_fail": [], "pure_bw_text": [], "fit": {}, "idle_long_tasks": [], "scroll_long_tasks": [], "shots": []}

    async def shot(page, name, **kw):
        f = OUT / f"{name}.png"
        await page.screenshot(path=str(f), **kw)
        report["shots"].append(str(f))

    async def check(page, key, w, h):
        png = await page.screenshot()
        rows = audit(png, await page.evaluate(TEXTS_JS), w, h)
        if rows:
            report["contrast_min"][key] = min(rows, key=lambda r: r["ratio"])
        report["contrast_fail"] += [dict(r, at=key) for r in rows if r["ratio"] < (3.0 if r["large"] else 4.5)]
        for kind in ("large", "small"):
            sel = [r for r in rows if r["large"] == (kind == "large")]
            if sel:
                report.setdefault("contrast_min_" + kind, {})[key] = min(sel, key=lambda r: r["ratio"])
        report["pure_bw_text"] += [dict(r, at=key) for r in rows if r["pure"]]
        report["fit"][key] = await page.evaluate(base.FIT_JS)

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=base.CHROME, args=["--no-sandbox"])
        for scheme in ("dark", "light"):
            for (w, h) in ((390, 844), (340, 720)):
                ctx, page = await base.open_page(browser, scheme, w, h, exam="JEE")
                await page.goto(base.BASE + "/")
                await base.settle(page, "home-tile-colleges-line")
                await shot(page, f"home_{scheme}_{w}_top")
                await check(page, f"home_top_{scheme}_{w}", w, h)
                if w == 390:
                    await shot(page, f"bar_{scheme}", clip={"x": 0, "y": h - 150, "width": w, "height": 150})
                    s = await page.get_by_test_id("home-stories-row").bounding_box()
                    await shot(page, f"stories_{scheme}", clip={"x": 0, "y": s["y"] - 12, "width": w, "height": s["height"] + 24})
                    k = await page.get_by_test_id("phoenix-key").bounding_box()
                    clip = {"x": k["x"] - 16, "y": k["y"] - 16, "width": k["width"] + 32, "height": k["height"] + 32}
                    frames = []
                    for i in range(8):
                        frames.append(Image.open(io.BytesIO(await page.screenshot(clip=clip))).convert("RGB"))
                        if i in (0, 2):
                            frames[-1].save(OUT / f"phoenix_{scheme}_frame_{'a' if i == 0 else 'b_plus0.7s'}.png")
                        await page.wait_for_timeout(350)
                    frames[0].save(OUT / f"phoenix_{scheme}.gif", save_all=True, append_images=frames[1:], duration=350, loop=0)
                    diff = np.abs(np.asarray(frames[0], int) - np.asarray(frames[2], int)).mean()
                    report[f"phoenix_{scheme}_frame_diff"] = round(float(diff), 2)
                    # idle motion long tasks over 10 s (Q-16)
                    await page.evaluate(LT)
                    await page.wait_for_timeout(10000)
                    report["idle_long_tasks"].append({scheme: await page.evaluate("window.__lt")})
                await page.evaluate("(() => { const s = document.querySelector('[data-testid=home-scroll]'); s.scrollTop = s.scrollHeight; })()")
                await page.wait_for_timeout(1300)
                await check(page, f"home_bottom_{scheme}_{w}", w, h)
                for path, tid, name in (("/me", "me-title", "me"), ("/battles", "battles-open-quiz", "battles"), ("/subject/physics", "subject-physics-title", "physics"), ("/rank?tool=world", "rank-title", "rank")):
                    await page.goto(base.BASE + path)
                    await base.settle(page, tid)
                    await check(page, f"{name}_{scheme}_{w}", w, h)
                    if w == 390 and name == "me":
                        await shot(page, f"text_me_{scheme}")
                await ctx.close()
        for _ in range(3):  # Q-15
            ctx, page = await base.open_page(browser, "dark", 390, 844, exam="JEE")
            await page.goto(base.BASE + "/")
            await base.settle(page, "home-tile-colleges-line")
            await page.wait_for_timeout(2500)
            await page.evaluate(LT)
            await page.mouse.move(195, 420)
            for d in (120,) * 12 + (-120,) * 12:
                await page.mouse.wheel(0, d); await page.wait_for_timeout(60)
            await page.wait_for_timeout(700)
            report["scroll_long_tasks"].append(await page.evaluate("window.__lt"))
            await ctx.close()
        await browser.close()
    httpd.shutdown()
    report["fit_issue_count"] = sum(len(v) for v in report["fit"].values())
    (OUT / "check_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k not in ("fit", "shots", "contrast_min")}, indent=1)[:3000])
    print("min contrast per screen:", {k: v["ratio"] for k, v in report["contrast_min"].items()})


if __name__ == "__main__":
    asyncio.run(main())
