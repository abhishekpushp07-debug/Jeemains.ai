"""Phase 1 Revision 3 checker + owner screenshots → memory/product/phase1/shots/r3/.
- Home full length (JEE/NEET × dark/light × 390/340): a tall render showing the whole scroll, plus phone-size top and
  scrolled-to-bottom shots
- close-ups: the bar, one tile, the 2×2 grid (both themes)
- fit check (Q-6) at the top and at the bottom of Home and on the other screens; old-app isolation check (Q-8)
- Q-15: long tasks while scrolling Home top → bottom → top, 3 trials
Usage: /tmp/tools2/bin/python scripts/phase1_r3_shots.py [dist_dir]"""
import asyncio
import json
import sys

sys.argv = sys.argv[:2]
from playwright.async_api import async_playwright  # noqa: E402

import phase1_shots as base  # noqa: E402
from phase1_r2_shots import SCREENS  # noqa: E402

OUT = base.OUT / "r3"
SCROLL_JS = "(y) => { const s = [...document.querySelectorAll('div')].find(d => /(auto|scroll)/.test(getComputedStyle(d).overflowY) && d.scrollHeight > d.clientHeight + 10 && d.offsetParent !== null); if (!s) return [0, 0]; s.scrollTop = (y === 'end' ? s.scrollHeight : y); s.dispatchEvent(new Event('scroll')); return [s.scrollHeight, s.clientHeight]; }"
LT = "window.__lt=[];new PerformanceObserver(l=>{for(const e of l.getEntries()) if(e.duration>50) window.__lt.push(Math.round(e.duration))}).observe({type:'longtask'});"


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    httpd = base.serve()
    requests: list[str] = []
    report = {"fit": {}, "text_old_name": [], "shots": [], "scroll_long_tasks": []}

    async def shot(page, name, **kw):
        f = OUT / f"{name}.png"
        await page.screenshot(path=str(f), **kw)
        report["shots"].append(str(f))

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=base.CHROME, args=["--no-sandbox"])
        for scheme in ("dark", "light"):
            for (w, h) in ((390, 844), (340, 720)):
                for exam in ("JEE", "NEET"):
                    tag = f"{scheme}_{w}_{exam.lower()}"
                    ctx, page = await base.open_page(browser, scheme, w, h, exam=exam, requests=requests)
                    await page.goto(base.BASE + "/")
                    await base.settle(page, "home-tile-colleges-line")
                    report["fit"][f"home_top_{tag}"] = await page.evaluate(base.FIT_JS)
                    await shot(page, f"home_{tag}_top")
                    if w == 390 and exam == "JEE":
                        await shot(page, f"bar_{scheme}", clip={"x": 0, "y": h - 140, "width": w, "height": 140})
                        box = await page.get_by_test_id("home-tile-physics").bounding_box()
                        await shot(page, f"tile_{scheme}", clip={"x": box["x"] - 14, "y": box["y"] - 14, "width": box["width"] + 28, "height": box["height"] + 28})
                        g = await page.get_by_test_id("home-explore-grid").bounding_box()
                        await shot(page, f"grid_{scheme}", clip={"x": 0, "y": g["y"] - 16, "width": w, "height": g["height"] + 32})
                    sh, ch = await page.evaluate(SCROLL_JS, "end")
                    await page.wait_for_timeout(1400)
                    report["fit"][f"home_bottom_{tag}"] = await page.evaluate(base.FIT_JS)
                    await shot(page, f"home_{tag}_bottom")
                    if base.OLD in (await page.evaluate("document.body.innerText")).lower():
                        report["text_old_name"].append(tag)
                    # full length: the same Home, tall enough to show the whole scroll at once
                    await page.set_viewport_size({"width": w, "height": h + (sh - ch)})
                    await page.evaluate(SCROLL_JS, 0)
                    await page.wait_for_timeout(1400)
                    await shot(page, f"home_{tag}_full")
                    await page.set_viewport_size({"width": w, "height": h})
                    if exam == "JEE":
                        for name, path, tid in SCREENS:
                            await page.goto(base.BASE + path)
                            await base.settle(page, tid)
                            report["fit"][f"{name}_{scheme}_{w}"] = await page.evaluate(base.FIT_JS)
                            if w == 390 and name == "battles":
                                await shot(page, f"battles_{scheme}_390")
                    await ctx.close()
        # Q-15: scroll long tasks (dark, 390, JEE)
        for _ in range(3):
            ctx, page = await base.open_page(browser, "dark", 390, 844, exam="JEE")
            await page.goto(base.BASE + "/")
            await base.settle(page, "home-tile-colleges-line")
            await page.wait_for_timeout(2500)
            await page.evaluate(LT)
            await page.mouse.move(195, 420)
            for _ in range(12):
                await page.mouse.wheel(0, 120); await page.wait_for_timeout(60)
            await page.wait_for_timeout(700)
            for _ in range(12):
                await page.mouse.wheel(0, -120); await page.wait_for_timeout(60)
            await page.wait_for_timeout(700)
            report["scroll_long_tasks"].append(await page.evaluate("window.__lt"))
            await ctx.close()
        await browser.close()
    httpd.shutdown()
    report["requests_old_host"] = [u for u in requests if base.OLD in u.lower()]
    report["request_hosts"] = sorted({u.split("/")[2] for u in requests if "://" in u})
    report["fit_issue_count"] = sum(len(v) for v in report["fit"].values())
    (OUT / "check_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k not in ("fit", "shots")}, indent=2), len(report["shots"]), "shots")
    for k, v in report["fit"].items():
        if v:
            print("FIT", k, v[:4])


if __name__ == "__main__":
    asyncio.run(main())
