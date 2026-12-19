"""T1 (Dec 2026): scans every screen for the standalone word "AI" (owner: remove AI everywhere). Read-only:
signs in TEST account 9000004282 (or T1_PHONE/T1_PIN), every non-GET outside /auth is stopped (418) and listed.
Usage: python3 /app/tests/t1_no_ai_word_scan.py [guest|user|all]"""
import asyncio, json, os, re, sys
from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
PHONE, PIN = os.environ.get("T1_PHONE", "9000004282"), os.environ.get("T1_PIN", "4282")
MODE = sys.argv[1] if len(sys.argv) > 1 else "all"
ALLOW = re.compile(r"(JEELIVE|NEETLIVE)\.AI|AI & Data Science|\bAIR\b", re.I)
WORD = re.compile(r"\bAI\b")
HITS, STOPPED, ERRORS, EXPECT = [], [], [], {}
SHOTS = "/app/test_reports/t1_noai"
os.makedirs(SHOTS, exist_ok=True)


async def scan(page, name, expect=()):
    await page.wait_for_timeout(2500)
    text = await page.evaluate("() => document.body.innerText")
    labels = await page.evaluate("() => Array.from(document.querySelectorAll('[aria-label],[placeholder],[title]')).map(e => (e.getAttribute('aria-label')||'')+' '+(e.getAttribute('placeholder')||'')+' '+(e.getAttribute('title')||'')).join(' | ')")
    for src, t in (("text", text), ("label", labels)):
        for m in WORD.finditer(t):
            ctx = t[max(0, m.start() - 60): m.end() + 60].replace("\n", " ")
            if not ALLOW.search(t[max(0, m.start() - 10): m.end() + 10]):
                HITS.append((name, src, ctx))
    for e in expect:
        EXPECT[f"{name}: {e}"] = e in text
    red = await page.query_selector('text="Uncaught Error"') or await page.query_selector('text=/Render Error/')
    print(f"[{name}] url={page.url} chars={len(text)} AI-hits={sum(1 for h in HITS if h[0]==name)} red={bool(red)}")
    await page.screenshot(path=f"{SHOTS}/{re.sub(r'[^a-z0-9]+','_',name.lower())}.jpg", quality=40, full_page=False)
    return text


async def guard(route):
    req = route.request
    if req.method != "GET" and "/auth" not in req.url and "rf/access" not in req.url and "/api/" in req.url:
        STOPPED.append(f"{req.method} {req.url.split('/api/')[-1][:80]}")
        return await route.fulfill(status=418, body="{}")
    await route.continue_()


async def go(page, path, name, expect=()):
    try:
        await page.goto(BASE + path, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3500)
        return await scan(page, name, expect)
    except Exception as e:
        ERRORS.append(f"{name}: {e}")
        print("ERR", name, e)
        return ""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        page.on("pageerror", lambda e: ERRORS.append(f"pageerror {page.url}: {str(e)[:200]}"))
        await page.route("**/api/**", guard)
        await go(page, "/", "guest choose")
        if await page.query_selector('[data-testid="wc-exam-jee"]'):
            await page.click('[data-testid="wc-exam-jee"]', force=True)
            await page.wait_for_timeout(1500)
            await scan(page, "guest choose class")
            await page.locator('[data-testid^="wc-class-"]').first.click(force=True)
            await page.wait_for_timeout(500)
            await page.click('[data-testid="wc-choose-save"]', force=True)
            await page.wait_for_timeout(4000)
        if MODE in ("guest", "all"):
            await scan(page, "guest entry")
            ids = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid]')).map(e => e.getAttribute('data-testid'))")
            print("entry ids:", [i for i in ids if 'guest' in i or 'rapid' in i or 'rank' in i or 'skip' in i][:10])
            await go(page, "/rapid", "guest rapid")
            await go(page, "/rank", "guest rank")
            await go(page, "/mission", "guest mission")
        if MODE in ("user", "all"):
            await page.goto(BASE + "/entry", wait_until="domcontentloaded")
            await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=60000)
            await page.fill('[data-testid="entry-phone-input"]', PHONE)
            await page.fill('[data-testid="entry-pin-input"]', PIN)
            await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
            await page.click('[data-testid="entry-continue-button"]')
            await page.wait_for_timeout(8000)
            print("after sign-in url:", page.url)
            await scan(page, "home", ("100% FREE",))
            # share card on Home: open the share sheet if its button exists
            for tid in ("home-share-button", "home-share-card", "share-app-button"):
                el = await page.query_selector(f'[data-testid="{tid}"]')
                if el:
                    await el.click(force=True)
                    await scan(page, f"home share ({tid})", ("Built after deeply analysing 4,000+ PYQs", "That is our target."))
                    await page.keyboard.press("Escape")
                    break
            live = await go(page, "/live", "live series", ("100% FREE", "Score 200+", "Created by Astra"))
            el = await page.query_selector('[data-testid="series-tab-about"]')
            if el:
                await el.click(force=True)
                await scan(page, "live how-it-works", ("Score 200+", "PYQ analysed test series", "Created by Astra"))
            await go(page, "/mission", "mission", ("Maine ise khud", "100% MADE BY ASTRA", "Abhishek Pushp ne ise khud", "100% made by Astra"))
            mytests = await go(page, "/tests", "my tests")
            for path in ("/rank", "/rapid", "/account", "/series-analysis", "/performance", "/catalogue", "/pyq", "/score200",
                         "/series-leaderboard", "/series-share", "/privacy", "/misfire", "/offline", "/high-chance", "/choose", "/matched"):
                await go(page, path, path)
            # a result: take an attempt id from the My Tests links/test ids
            await go(page, "/tests", "my tests again")
            ids = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid]')).map(e => e.getAttribute('data-testid')).filter(t => /[0-9a-f]{8}-[0-9a-f]{4}/.test(t))")
            print("My Tests ids sample:", ids[:8])
            attempt = None
            for t in ids:
                m = re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", t)
                if m and ("result" in t or "card" in t or "row" in t or "test" in t):
                    attempt = m.group(0); break
            if attempt:
                await go(page, f"/result/{attempt}", "result analysis", ())
                el = await page.query_selector('[data-testid="result-tab-solutions"]')
                if el:
                    await el.click(force=True)
                    await page.wait_for_timeout(6000)
                    await scan(page, "result solutions")
            else:
                print("no attempt id found on My Tests")
        await b.close()
    print("\n=== EXPECTED TEXT ===")
    for k, v in EXPECT.items():
        print(("OK   " if v else "MISS ") + k)
    print("\n=== AI HITS ===", len(HITS))
    for h in HITS:
        print(h)
    print("\n=== STOPPED WRITES ===", STOPPED)
    print("\n=== ERRORS ===")
    for e in ERRORS[:20]:
        print(e)


if __name__ == "__main__":
    asyncio.run(main())
