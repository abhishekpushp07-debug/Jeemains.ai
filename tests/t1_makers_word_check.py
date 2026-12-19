"""T1 (Dec 2026): 'Astra' -> MAKERS (IITians for JEE, AIIMSonians for NEET) on Mission, /live, 'How it works'.
Read-only: signs TEST account 9000004282 in; every non-GET outside /auth and rf/access is stopped (418) (t1_no_ai_word_scan.guard).
Usage: python3 /app/tests/t1_makers_word_check.py [jee|neet|all]"""
import asyncio, os, re, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright
import t1_no_ai_word_scan as k

MODE = sys.argv[1] if len(sys.argv) > 1 else "all"
RES, SHOTS = [], "/app/test_reports/t1_makers"
os.makedirs(SHOTS, exist_ok=True)


def check(name, ok, info=""):
    RES.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""))


async def body(page):
    return await page.evaluate("() => document.body.innerText")


async def shot(page, n):
    await page.screenshot(path=f"{SHOTS}/{n}.jpg", quality=40, full_page=False)


async def choose(page, exam):
    await page.goto(k.BASE + "/", wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_timeout(6000)
    el = await page.query_selector(f'[data-testid="wc-exam-{exam.lower()}"]')
    if not el:
        ids = await page.evaluate("() => Array.from(document.querySelectorAll('[data-testid]')).map(e => e.getAttribute('data-testid')).slice(0,30)")
        print("no choose screen; ids:", ids, page.url)
        return
    await el.click(force=True)
    await page.wait_for_timeout(1500)
    await page.locator('[data-testid^="wc-class-"]').first.click(force=True)
    await page.wait_for_timeout(500)
    await page.click('[data-testid="wc-choose-save"]', force=True)
    await page.wait_for_timeout(9000)
    print(exam, "after choose url:", page.url, "paint:", await page.evaluate("() => localStorage.getItem('wc.paint.v1')"))


async def sign_in(page):
    await page.goto(k.BASE + "/entry", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=60000)
    await page.fill('[data-testid="entry-phone-input"]', k.PHONE)
    await page.fill('[data-testid="entry-pin-input"]', k.PIN)
    await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
    await page.click('[data-testid="entry-continue-button"]')
    await page.wait_for_timeout(9000)
    print("after sign-in url:", page.url, "paint:", await page.evaluate("() => localStorage.getItem('wc.paint.v1')"))


async def run(b, exam):
    maker = "AIIMSonians" if exam == "NEET" else "IITians"
    other = "IITians" if exam == "NEET" else "AIIMSonians"
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    page = await ctx.new_page()
    page.on("pageerror", lambda e: k.ERRORS.append(f"pageerror {page.url}: {str(e)[:200]}"))
    await page.route("**/api/**", k.guard)
    await choose(page, exam)
    await sign_in(page)
    p = exam.lower()
    # Mission tab
    await page.goto(k.BASE + "/mission", wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_timeout(7000)
    t = await body(page)
    print(f"[{exam}] mission url:", page.url)
    await shot(page, f"{p}_mission")
    reached = "/mission" in page.url
    check(f"{exam} mission reachable", reached, page.url)
    if reached:
        check(f"{exam} mission ribbon '100% MADE BY {maker.upper()}'", f"100% MADE BY {maker.upper()}" in t)
        disc = await page.locator('[data-testid="mission-disclaimer"]').inner_text() if await page.query_selector('[data-testid="mission-disclaimer"]') else ""
        check(f"{exam} mission disclaimer '100% made by {maker}'", f"100% made by {maker}" in disc, disc[:160])
        check(f"{exam} mission no 'Astra'", not re.search(r"astra", t, re.I))
        check(f"{exam} mission no '{other}'", other not in t and other.upper() not in t)
        # ribbon geometry: text box vs card box (clipping)
        g = await page.evaluate("""() => {
          const el = Array.from(document.querySelectorAll('div')).find(d => d.childElementCount===0 && /100% MADE BY/.test(d.textContent));
          if (!el) return null; const r = el.getBoundingClientRect();
          let card = el.parentElement; while (card && getComputedStyle(card).overflow !== 'hidden') card = card.parentElement;
          const c = card ? card.getBoundingClientRect() : null;
          return {text: el.textContent, sw: el.scrollWidth, cw: el.clientWidth, r: [r.left, r.top, r.right, r.bottom], card: c ? [c.left, c.top, c.right, c.bottom] : null,
                  tf: getComputedStyle(el.parentElement).transform};
        }""")
        print(f"[{exam}] ribbon geometry:", g)
        rib = page.locator('text=/100% MADE BY/').first
        if await rib.count():
            await rib.scroll_into_view_if_needed()
            await page.wait_for_timeout(800)
            await shot(page, f"{p}_mission_ribbon")
    # /live
    await page.goto(k.BASE + "/live", wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_timeout(7000)
    t = await body(page)
    print(f"[{exam}] live url:", page.url)
    await shot(page, f"{p}_live")
    reached = "/live" in page.url
    check(f"{exam} /live reachable", reached, page.url)
    if reached:
        cred = await page.locator('[data-testid="series-astra-credit"]').inner_text() if await page.query_selector('[data-testid="series-astra-credit"]') else "<missing>"
        check(f"{exam} /live credit 'Created by {maker}'", f"Created by {maker}" in cred, cred.strip())
        check(f"{exam} /live no 'Astra'", not re.search(r"astra", t, re.I))
        btn = await page.query_selector('[data-testid="series-tab-about"]')
        check(f"{exam} How it works button present", bool(btn))
        if btn:
            await btn.click(force=True)
            await page.wait_for_timeout(2500)
            ex = await page.locator('[data-testid="series-explainer"]').inner_text() if await page.query_selector('[data-testid="series-explainer"]') else await body(page)
            await shot(page, f"{p}_how_it_works")
            check(f"{exam} How it works 'Created by {maker}'", f"PYQ analysed test series · Created by {maker}" in ex or f"Created by {maker}" in ex)
            check(f"{exam} How it works disclaimer “Created by {maker}”", f"“Created by {maker}”" in ex)
            check(f"{exam} How it works no 'Astra'", not re.search(r"astra", ex, re.I))
            check(f"{exam} How it works no '{other}'", other not in ex)
            print(f"[{exam}] explainer text:", ex.replace("\n", " | ")[:900])
            c = await page.query_selector('[data-testid="series-explainer-close"]')
            if c:
                await c.click(force=True)
                await page.wait_for_timeout(1500)
                check(f"{exam} How it works closes", not await page.is_visible('[data-testid="series-explainer"]'))
    # Home: any 'Astra'
    await page.goto(k.BASE + "/", wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_timeout(6000)
    t = await body(page)
    await shot(page, f"{p}_home")
    check(f"{exam} home no 'Astra'", not re.search(r"astra", t, re.I), page.url)
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for exam in (["JEE", "NEET"] if MODE == "all" else [MODE.upper()]):
            try:
                await run(b, exam)
            except Exception as e:
                k.ERRORS.append(f"{exam}: {e}")
                print("ERR", exam, e)
        await b.close()
    print("\n=== RESULTS ===", sum(1 for _, ok in RES if ok), "/", len(RES))
    for n, ok in RES:
        print(("PASS " if ok else "FAIL ") + n)
    print("STOPPED:", sorted(set(k.STOPPED)))
    print("ERRORS:", k.ERRORS[:10])


if __name__ == "__main__":
    asyncio.run(main())
