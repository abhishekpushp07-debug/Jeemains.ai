# T1 iteration 200: full-platform independent audit. QA learner READ-ONLY: every non-GET under /api/jl outside /auth
# is stopped (418) and listed; story taps / rf name answered in the browser. Usage: python3 tests/t1_audit_iter200.py <mode> [W] [H]
import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
MODE = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 390; H = int(sys.argv[3]) if len(sys.argv) > 3 else 844
OUT = "/app/tests/out_t1_200"; os.makedirs(OUT, exist_ok=True)
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked, errs, cons, writes, brand = [], [], [], [], [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:500]}]" if info != "" else ""), flush=True)

async def setup(p, sign_in=True):
    b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    ctx = await b.new_context(viewport={"width": W, "height": H})
    async def jl(route):
        r = route.request
        if r.method != "GET" and "/api/jl/auth" not in r.url and not r.url.endswith("/api/jl/my/tests/compare"):
            blocked.append(f"{r.method} {r.url.split('/api/')[1][:90]}"); await route.fulfill(status=418, body="{}")
        else: await route.continue_()
    await ctx.route("**/api/jl/**", jl)
    await ctx.route("**/api/app/stories/tap", lambda route: route.fulfill(status=204, body=""))
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errs.append(str(e)[:300]))
    page.on("console", lambda m: cons.append(m.text[:200]) if m.type == "error" else None)
    def onreq(r):
        u = r.url
        if "/api/brand/" in u: brand.append(u.split("/api/")[1][:80])
        if "/api/" in u and r.method not in ("GET", "HEAD", "OPTIONS"): writes.append(f"{r.method} {u.split('/api/')[1][:90]}")
    page.on("request", onreq)
    await page.goto(BASE)
    if sign_in:
        await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
        await page.fill(tid("entry-phone-input"), "7004186276")
        await page.fill(tid("entry-pin-input"), "5524")
        await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
        await page.click(tid("entry-continue-button"))
        await page.wait_for_selector(tid("home-screen"), timeout=60000)
        await asyncio.sleep(3)
    return b, page

async def ids(page, pat=None):
    return await page.evaluate("""(pat) => Array.from(document.querySelectorAll('[data-testid]')).filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && (!pat || e.dataset.testid.includes(pat)); }).map(e => e.dataset.testid)""", pat)

async def overflow(page):
    """Visible elements sticking out to the right of the viewport, or text clipped (scrollWidth > clientWidth) in leaf text nodes."""
    return await page.evaluate("""() => { const W = window.innerWidth, out = [];
      for (const e of document.querySelectorAll('div[dir="auto"], span')) { const r = e.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) continue; const s = getComputedStyle(e);
        let p = e, hidden = false; while (p) { const ps = getComputedStyle(p); if (ps.display === 'none' || ps.visibility === 'hidden' || ps.opacity === '0') { hidden = true; break; } p = p.parentElement; }
        if (hidden) continue;
        const txt = (e.innerText || '').trim().slice(0, 50); if (!txt || e.children.length > 2) continue;
        if (r.right > W + 1 && r.left < W) out.push('RIGHT>' + Math.round(r.right) + ' ' + txt);
        if (e.scrollWidth > e.clientWidth + 2 && s.overflow === 'hidden' && s.textOverflow !== 'ellipsis' && !s.webkitLineClamp) out.push('CLIP ' + txt);
      } return Array.from(new Set(out)).slice(0, 25); }""")

async def shot(page, name):
    await page.screenshot(path=f"{OUT}/{name}_{W}.jpg", quality=40, type="jpeg")

async def text(page):
    return await page.evaluate("() => document.body.innerText")

def summary():
    print("\n== OK", len(OK), "BAD", len(BAD), BAD)
    print("blocked writes:", blocked); print("other writes:", [w for w in writes if not w.startswith("jl/auth")][:30])
    print("page errors:", errs[:10]); print("console errors:", list(dict.fromkeys(cons))[:15]); print("brand requests:", brand[:5])

async def discover(page, name):
    await shot(page, name)
    print(f"--- {name} ids:", (await ids(page))[:150])
    print(f"--- {name} overflow:", await overflow(page))

async def main():
    async with async_playwright() as p:
        guest = MODE.startswith("guest")
        b, page = await setup(p, sign_in=not guest)
        try:
            mod = __import__("t1_audit_iter200_modes")
            await getattr(mod, MODE)(page, sys.modules[__name__])
        except Exception as e:
            check("mode crashed", False, repr(e)[:400]); await shot(page, "crash_" + MODE)
        summary(); await b.close()

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(__file__)); asyncio.run(main())
