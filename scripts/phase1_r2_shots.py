"""Phase 1 Revision 2 checker + owner screenshots → memory/product/phase1/shots/r2/.
Home (JEE/NEET × dark/light × 390/340), the bar close-up (both themes), Battles and Me (both themes); fit check (Q-6, Q-12)
on every screen at 390×844 and 340×720 in both themes; old-app isolation check (Q-8).
Usage: /tmp/tools/bin/python scripts/phase1_r2_shots.py [dist_dir]"""
import asyncio
import json
import sys

sys.argv = sys.argv[:2]
from playwright.async_api import async_playwright  # noqa: E402

import phase1_shots as base  # noqa: E402

OUT = base.OUT / "r2"
SCREENS = [  # (name, path, testID to wait for)
    ("rank", "/rank", "rank-title"), ("quiz", "/quiz", "quiz-title"), ("battles", "/battles", "battles-open-quiz"),
    ("mission", "/mission", "mission-title"), ("me", "/me", "me-title"), ("physics", "/subject/physics", "subject-physics-title"),
    ("colleges", "/colleges", "colleges-title"),
]


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    httpd = base.serve()
    requests: list[str] = []
    report = {"fit": {}, "text_old_name": [], "shots": []}

    async def shot(page, name, clip=None):
        f = OUT / f"{name}.png"
        await page.screenshot(path=str(f), clip=clip)
        report["shots"].append(str(f))

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=base.CHROME, args=["--no-sandbox"])
        for scheme in ("dark", "light"):
            for (w, h) in ((390, 844), (340, 720)):
                for exam in ("JEE", "NEET"):
                    ctx, page = await base.open_page(browser, scheme, w, h, exam=exam, requests=requests)
                    await page.goto(base.BASE + "/")
                    await base.settle(page, "home-tile-colleges-line")
                    await shot(page, f"home_{scheme}_{w}_{exam.lower()}")
                    report["fit"][f"home_{scheme}_{w}_{exam}"] = await page.evaluate(base.FIT_JS)
                    if w == 390 and exam == "JEE":
                        await shot(page, f"bar_{scheme}", clip={"x": 0, "y": h - 120, "width": w, "height": 120})
                    if base.OLD in (await page.evaluate("document.body.innerText")).lower():
                        report["text_old_name"].append(f"home_{scheme}_{w}_{exam}")
                    if exam == "NEET":
                        await page.goto(base.BASE + "/subject/biology")
                        await base.settle(page, "subject-biology-title")
                        report["fit"][f"biology_{scheme}_{w}"] = await page.evaluate(base.FIT_JS)
                    for name, path, tid in SCREENS:
                        if exam == "NEET" and name not in ("colleges",):
                            continue
                        await page.goto(base.BASE + path)
                        await base.settle(page, tid)
                        report["fit"][f"{name}_{scheme}_{w}_{exam}"] = await page.evaluate(base.FIT_JS)
                        if base.OLD in (await page.evaluate("document.body.innerText")).lower():
                            report["text_old_name"].append(f"{name}_{scheme}_{w}")
                        if w == 390 and exam == "JEE" and name in ("battles", "me"):
                            await shot(page, f"{name}_{scheme}_390")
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
            print("FIT", k, v[:5])


if __name__ == "__main__":
    asyncio.run(main())
