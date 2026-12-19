"""T1 (Dec 2026): owner: do not name jeelive.ai / neetlive.ai as the maker/source of content; say "Content created by
IITians" (JEE) / "AIIMSonians" (NEET). Scans visible text of reachable screens for jeelive.ai / neetlive.ai and checks the
new lines. Read-only: TEST account 9000004282, every non-GET outside /auth and rf/access stopped (418) (t1_no_ai_word_scan.guard).
Usage: python3 /app/tests/t1_no_site_name_scan.py [jee|neet|all]"""
import asyncio, os, re, sys
sys.path.insert(0, "/app/tests")
from playwright.async_api import async_playwright
import t1_no_ai_word_scan as k
import t1_makers_word_check as m

MODE = sys.argv[1] if len(sys.argv) > 1 else "all"
SITE = re.compile(r"(jeelive|neetlive)\.ai", re.I)
RES, HITS = [], []
SHOTS = "/app/test_reports/t1_nosite"
os.makedirs(SHOTS, exist_ok=True)


def check(name, ok, info=""):
    RES.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""))


async def scan(page, exam, name):
    await page.wait_for_timeout(2500)
    t = await page.evaluate("() => document.body.innerText")
    labels = await page.evaluate("() => Array.from(document.querySelectorAll('[aria-label],[placeholder]')).map(e => (e.getAttribute('aria-label')||'')+' '+(e.getAttribute('placeholder')||'')).join(' | ')")
    red = await page.query_selector('text=/Render Error|Uncaught Error/')
    n = 0
    for src, txt in (("text", t), ("label", labels)):
        for mm in SITE.finditer(txt):
            ctx = txt[max(0, mm.start() - 70): mm.end() + 50].replace("\n", " ⏎ ")
            word = mm.group(0)
            kind = "BRAND" if word in ("JEELIVE.AI", "NEETLIVE.AI") else ("SHARE-FOOTER" if "share karo" in ctx.lower() else "SUSPECT")
            if "/privacy" in page.url:
                kind = "PRIVACY(allowed)"
            HITS.append((exam, name, page.url.replace(k.BASE, ""), src, kind, ctx))
            n += 1
    print(f"[{exam}:{name}] url={page.url.replace(k.BASE, '')} chars={len(t)} site-hits={n} red={bool(red)}")
    if red:
        k.ERRORS.append(f"RED {exam} {name}")
    await page.screenshot(path=f"{SHOTS}/{exam.lower()}_{re.sub(r'[^a-z0-9]+', '_', name.lower())}.jpg", quality=40, full_page=False)
    return t


async def go(page, exam, path, name=None):
    try:
        await page.goto(k.BASE + path, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(4000)
        return await scan(page, exam, name or path)
    except Exception as e:
        k.ERRORS.append(f"{exam} {path}: {e}")
        print("ERR", path, e)
        return ""


async def txt(page, tid):
    el = await page.query_selector(f'[data-testid="{tid}"]')
    return (await el.inner_text()) if el else "<missing>"


async def run(b, exam):
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    page = await ctx.new_page()
    page.on("pageerror", lambda e: k.ERRORS.append(f"pageerror {page.url}: {str(e)[:200]}"))
    await page.route("**/api/**", k.guard)
    await page.goto(k.BASE + "/", wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_timeout(6000)
    await page.click(f'[data-testid="wc-exam-{exam.lower()}"]', force=True)
    await page.wait_for_timeout(1500)
    await page.click('[data-testid="wc-class-12"]', force=True)
    await page.wait_for_timeout(500)
    await page.click('[data-testid="wc-choose-save"]', force=True)
    await page.wait_for_timeout(8000)
    print(exam, "chose class 12; url:", page.url, "paint:", await page.evaluate("() => localStorage.getItem('wc.paint.v1')"))
    # sign-up description (no submit)
    await page.goto(k.BASE + "/entry?mode=signup", wait_until="domcontentloaded", timeout=60000)
    await page.wait_for_selector('[data-testid="entry-description"]', timeout=60000)
    if "Create a PIN" not in await txt(page, "entry-description"):
        el = await page.query_selector('[data-testid="entry-tab-signup"]')
        if el:
            await el.click(force=True)
            await page.wait_for_timeout(800)
    d = await txt(page, "entry-description")
    check(f"{exam} sign-up description 'Create a PIN for your account...'", d.startswith("Create a PIN for your account."), d)
    await scan(page, exam, "entry signup")
    await m.sign_in(page)
    home = await scan(page, exam, "home")
    if exam == "NEET":
        check("NEET home card line 'AIIMSonians inhe bana rahe hain, jaldi aa rahe hain'", "AIIMSonians inhe bana rahe hain, jaldi aa rahe hain" in home)
        check("NEET home no neetlive.ai", not SITE.search(home))
        tests = await go(page, exam, "/tests", "tests tab")
        soon = await txt(page, "neet-tests-soon")
        check("NEET tests soon line", "PYQs, mock tests aur All India series AIIMSonians bana rahe hain, jaldi aa rahe hain" in tests, soon.replace("\n", " | ")[:200])
        check("NEET tests no neetlive.ai", not SITE.search(tests))
    mission = await go(page, exam, "/mission", "mission")
    maker = "AIIMSonians" if exam == "NEET" else "IITians"
    if "/mission" in page.url:
        card = await txt(page, "mission-card")
        check(f"{exam} mission signature 'Content created by {maker}'", f"Content created by {maker}" in card, card.replace("\n", " | ")[:300])
        check(f"{exam} mission no 'Creator, JEELIVE.AI'", "Creator, JEELIVE" not in mission and "Creator," not in mission)
        other = "IITians" if exam == "NEET" else "AIIMSonians"
        check(f"{exam} mission no '{other}'", other not in mission)
    else:
        check(f"{exam} mission reachable", False, page.url)
    acc = await go(page, exam, "/account", "account")
    check(f"{exam} account eyebrow 'Your profile'", "your profile" in (await txt(page, "account-header")).lower(), (await txt(page, "account-header")).replace("\n", " | "))
    check(f"{exam} account no 'JEELIVE profile'", not re.search(r"JEELIVE profile|JEELIVE account", acc, re.I))
    paths = ["/rank", "/rapid", "/live", "/performance", "/series-analysis", "/catalogue", "/pyq", "/score200", "/score200/bloodline",
             "/score200/wingfire", "/high-chance/physics", "/high-chance/chemistry", "/high-chance/mathematics", "/high-chance/chapterwise",
             "/high-chance/mine", "/choice", "/choice/shuffle", "/choice/pick", "/misfire", "/misfire/mock/new", "/matched", "/offline",
             "/series-leaderboard", "/series-share", "/privacy"]
    if exam == "JEE":
        paths.insert(0, "/tests")
    for p in paths:
        await go(page, exam, p)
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
    print("\n=== SITE HITS ===", len(HITS))
    for h in HITS:
        print(h)
    print("STOPPED:", sorted(set(k.STOPPED)))
    print("ERRORS:", k.ERRORS[:15])


if __name__ == "__main__":
    asyncio.run(main())
