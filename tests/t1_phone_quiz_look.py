import asyncio
from playwright.async_api import async_playwright
BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        errs, reqs = [], []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        page.on("response", lambda r: reqs.append(f"{r.status} {r.request.method} {r.url.replace(BASE, '')[:70]}") if "/api/rf" in r.url else None)
        await page.goto(BASE + "/entry"); await page.wait_for_selector('[data-testid="entry-quiz"]', timeout=60000)
        print("quiz aria-disabled:", await page.get_attribute('[data-testid="entry-quiz"]', "aria-disabled"))
        await page.click('[data-testid="entry-quiz"]', force=True)
        for i in range(6):
            await asyncio.sleep(5)
            ids = await page.evaluate("() => [...document.querySelectorAll('[data-testid]')].filter(e=>e.offsetParent).map(e=>e.dataset.testid).filter(t=>!t.includes('-label')).slice(0,25)")
            print(i, page.url.replace(BASE, ""), ids[:25])
            if any(t in ids for t in ("rapid-fire-home", "arena-top-name")):
                break
        await page.screenshot(path="/tmp/t1_phone_quiz.jpg", quality=40, type="jpeg")
        print("errs", errs[:3]); print("rf", reqs[:10])
        await b.close()

asyncio.run(main())
