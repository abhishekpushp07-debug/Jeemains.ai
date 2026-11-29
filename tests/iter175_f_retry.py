import asyncio, os, re, sys
from playwright.async_api import async_playwright

BASE = os.environ.get("EXPO_PUBLIC_BACKEND_URL", "https://revise-offline--6pwtbzuy.preview.emergentagent.com")
sys.path.insert(0, "/app/tests")
import shine_helpers
shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"

async def guard(route):
    req = route.request
    if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
        await route.fallback(); return
    await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844})
        await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)
        page = await ctx.new_page()
        await page.goto(BASE + "/")
        await shine_helpers.sign_in(page, board=False, width=390)
        await page.goto(BASE + "/high-chance/physics")
        await page.wait_for_selector('[data-testid="hc-hero-title"]', timeout=12000)
        await page.click('[data-testid="hc-way-pick"]', force=True)
        await page.wait_for_timeout(600)
        # Try role=checkbox or use first unique question testIDs
        role_cards = await page.query_selector_all('[role="checkbox"][data-testid^="choice-q-"]')
        print(f"role=checkbox choice-q-*: {len(role_cards)}")
        if not role_cards:
            # Try get unique testIDs starting with choice-q- that are top-level
            testids = await page.evaluate("""() => {
              const nodes = Array.from(document.querySelectorAll('[data-testid^="choice-q-"]'));
              return nodes.map(n => ({id: n.getAttribute('data-testid'), role: n.getAttribute('role'), tag: n.tagName}));
            }""")
            print("sample testids:", testids[:6])
            # pick unique ids
            seen = []
            for t in testids:
                if t["id"] not in seen:
                    seen.append(t["id"])
            print(f"unique choice-q-*: {len(seen)}")
            if len(seen) >= 2:
                for tid in seen[:2]:
                    await page.click(f'[data-testid="{tid}"]', force=True)
                    await page.wait_for_timeout(250)
        else:
            await role_cards[0].click(force=True)
            await page.wait_for_timeout(250)
            await role_cards[1].click(force=True)
            await page.wait_for_timeout(300)
        bar = await page.text_content('[data-testid="hc-bar-count"]') or ""
        print(f"hc-bar-count='{bar.strip()}'")
        try:
            await page.click('[data-testid="hc-bar-go"]', force=True)
            await page.wait_for_selector('[data-testid="hc-makeup"]', timeout=5000)
            mk = await page.text_content('[data-testid="hc-makeup"]') or ""
            print(f"hc-makeup: {' '.join(mk.split())[:150]}")
            back = await page.query_selector('[data-testid="hc-sheet-back"]')
            if back:
                await back.click(force=True)
                print("hc-sheet-back clicked (no mock-make)")
        except Exception as e:
            print(f"bar-go: {e}")
        await browser.close()

asyncio.run(main())
