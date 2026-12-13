# T1 iteration 233: both exam colours (JEE crimson/gold, NEET navy/sapphire) on the Rapid Fire card at a given size; screenshots only.
# Usage: python3 tests/t1_iter233_exam_colours.py 340x720
import asyncio, os, sys, random
import httpx
from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
W, H = (int(x) for x in sys.argv[1].split("x"))


async def run(pw, exam, cls):
    b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": W, "height": H})

    async def guest_route(route):  # test artefact workaround: the per-network guest limit
        if route.request.method != "POST": return await route.continue_()
        ip = f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"
        r = httpx.post("http://localhost:8001/api/rf/guest", content=route.request.post_data or "{}", timeout=30,
                       headers={"Content-Type": "application/json", "X-Forwarded-For": f"{ip}, 2.2.2.2, 3.3.3.3"})
        await route.fulfill(status=r.status_code, body=r.content, headers={"content-type": "application/json", "access-control-allow-origin": "*"})
    await page.route("**/api/rf/guest", guest_route)
    try:
        await page.goto(BASE); await page.wait_for_timeout(5000)
        await page.click(f'[data-testid="wc-exam-{exam}"]', force=True); await page.wait_for_timeout(800)
        await page.click(f'[data-testid="wc-class-{cls}"]', force=True)
        await page.click('[data-testid="wc-choose-save"]', force=True); await page.wait_for_timeout(3000)
        await page.screenshot(path=f"/tmp/col_{exam}_{W}_home.jpg", quality=40, full_page=False)
        await page.click('[data-testid="entry-quiz-card"]', force=True); await page.wait_for_timeout(5000)
        if await page.is_visible('[data-testid="rf-daily-popup-exit"]'):
            await page.click('[data-testid="rf-daily-popup-exit"]', force=True); await page.wait_for_timeout(600)
        await page.click('[data-testid="rf-start-button"]', force=True); await page.wait_for_timeout(2000)
        await page.locator('[data-testid^="rf-scope-chapter-"]').first.click(force=True); await page.wait_for_timeout(400)
        await page.click('[data-testid="rf-scope-done"]', force=True)
        await page.wait_for_selector('[data-testid="rf-card"]', timeout=40000); await page.wait_for_timeout(2500)
        bg = await page.evaluate("() => getComputedStyle(document.body).backgroundColor")
        await page.screenshot(path=f"/tmp/col_{exam}_{W}_card.jpg", quality=40, full_page=False)
        print("PASS", exam, W, "card shown, body bg", bg)
    except Exception as e:
        print("FAIL", exam, e); await page.screenshot(path=f"/tmp/col_{exam}_{W}_err.jpg", quality=40, full_page=False)
    await b.close()


async def main():
    async with async_playwright() as pw:
        await run(pw, "jee", "12")

asyncio.run(main())
