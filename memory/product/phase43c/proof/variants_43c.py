"""Phase 43c REQ-1088: which picture variant each screen asks for (numbers only). 360 px wide phone at DPR 2 (720 px)
and a 390 px phone at DPR 3 (1170 px): the cover + 8 story taps on IIT Bombay; every /api/colleges/img request counted."""
import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, "/app/backend")
from features.colleges.qa import serve  # noqa: E402
BASE = serve(sys.argv[1])


async def main():
    out = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w, h, dpr in ((360, 740, 2), (390, 844, 3)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=True, has_touch=True)
            p = await ctx.new_page()
            got = []
            p.on("request", lambda r: got.append(r.url) if "/api/colleges/img/" in r.url else None)
            await p.add_init_script("localStorage.setItem('witcards.exam', JSON.stringify('JEE'))")
            await p.goto(BASE + "/colleges/iit-bombay"); await p.get_by_test_id("college-dream").wait_for(); await p.wait_for_timeout(2500)
            await p.goto(BASE + "/colleges/story/iit-bombay"); await p.get_by_test_id("college-story-place").wait_for()
            for _ in range(8):
                await p.touchscreen.tap(w * 0.8, h * 0.45); await p.wait_for_timeout(700)
            k = {}
            for u in got:
                v = "full" if "-full." in u else "mid" if "-mid." in u else "thumb" if "-thumb." in u else "other"
                k[v] = k.get(v, 0) + 1
            out[f"{w}x{h}@{dpr}"] = {"screen_px": w * dpr, "requests": k}
            await ctx.close()
        await b.close()
    Path(__file__).with_name("variants_43c.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))

asyncio.run(main())
