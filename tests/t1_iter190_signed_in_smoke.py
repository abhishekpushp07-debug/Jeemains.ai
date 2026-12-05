# T1 iteration 190 (shared-cache names, no REDIS_URL): read-only signed-in smoke incl. Matched + backend statuses: TEST 9000004282, every non-GET to /api/jl outside /auth is stopped (418) and listed.
import asyncio, os
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/t1_190_smoke"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, api = [], [], [], {}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

PAGES = [  # (name, path, selector that must show)
    ("Score 200 hub", "/score200", tid("s200-screen")),
    ("Score 200 Bloodline", "/score200/bloodline", tid("s200-hero")),
    ("Score 200 WingFire", "/score200/wingfire", tid("s200-hero")),
    ("BITSAT exam page", "/exam/bitsat", "text=BITSAT"),
    ("BITSAT chapter list", "/catalogue?slug=bitsat&kind=chapters", '[data-testid^="set-row-"]'),
    ("Student Choice", "/choice", tid("choice-screen")),
    ("High Chance physics", "/high-chance/physics", tid("hc-subject-screen")),
    ("My Tests tab", "/tests", tid("my-tests-screen")),
    ("Misfire page", "/misfire", tid("misfire-screen")),
    ("JEE Main exam page", "/exam/jee-main", "text=JEE Main"),
    ("Matched", "/matched", tid("matched-header")),
    ("Result analysis (tags)", "/result/f90195d0-c8f1-4c05-97a1-657c84265c5c", tid("result-correct")),
]

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await ctx.route("**/api/jl/**", jl)
        ctx.on("response", lambda r: api.setdefault(r.url.split("/api/",1)[1].split("?")[0][:60], set()).add(r.status) if any(k in r.url for k in ("/api/matched","/api/tags","/api/high-chance","/api/choice","/api/shift","/api/rf/catalog")) else None)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "9000004282")
        await page.fill(tid("entry-pin-input"), "4282")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
        await page.close()
        for i, (name, path, sel) in enumerate(PAGES):
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            try:
                await page.goto(BASE + path)
                await page.wait_for_selector(sel, timeout=45000)
                await asyncio.sleep(2.5)
                body = await page.inner_text("body")
                bad = [w for w in ("Something went wrong", "Unmatched Route", "This screen doesn't exist") if w in body]
                check(f"{name} opens", not bad, bad)
                await page.screenshot(path=f"{OUT}/{i:02d}_{path.strip('/').replace('/', '_').replace('?', '_')[:40]}.jpg", quality=40, type="jpeg")
            except Exception as e:
                check(f"{name} opens", False, e)
                await page.screenshot(path=f"{OUT}/{i:02d}_err.jpg", quality=40, type="jpeg")
            check(f"{name}: no page errors", not errs, errs[:2])
            await page.close()
        await b.close()
    print("blocked writes:", blocked)
    for k, v in sorted(api.items()): print("API", k, sorted(v))
    bad = [k for k, v in api.items() if any(x >= 500 for x in v)]
    check("no 5xx from shared-cache backed APIs", not bad, bad)
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
