# SR1 (plan/plan_contacts_stories.md): the moving story ring. TEST A (9000004281), read-only (non-GET under /api/jl
# outside /auth answered 418 and listed). Usage: python3 tests/stories_ring_check.py [width]
# Checks: the live rings not opened today turn (rotation changes over time); one smooth Instagram gradient (no gaps);
# the ray crosses; Home
# keeps 60 fps with no long tasks; the rings stop while a story is open and carry on from the same angle after it
# closes (no jump); with Reduce Motion they stand still; the row is still 114 px; no page errors.
import asyncio, os, re, sys
from playwright.async_api import async_playwright

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844
OUT = "/tmp/stories_sr1"
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, blocked = [], [], []

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

ANGLE_JS = """(id) => { const r = document.querySelector(`[data-testid="story-ring-${id}-new"]`); if (!r) return null;
  const t = getComputedStyle(r.firstElementChild).transform; if (!t || t === 'none') return 0;
  const m = t.match(/matrix\\(([^)]+)\\)/); if (!m) return null; const [a, b] = m[1].split(',').map(Number);
  return (Math.atan2(b, a) * 180 / Math.PI + 360) % 360; }"""
RAY_JS = """(id) => { const r = document.querySelector(`[data-testid="story-ring-${id}-new"]`); if (!r) return null;
  const clip = r.lastElementChild, ray = clip && clip.lastElementChild; if (!ray) return null;
  return getComputedStyle(ray).transform + ' | ' + getComputedStyle(ray).opacity; }"""
# The turning layer's gradient: [svg circles inside the ring (must be 0), colour stops, the CSS gradient].
GRAD_JS = """(id) => { const r = document.querySelector(`[data-testid="story-ring-${id}-new"]`); if (!r) return null;
  const g = r.firstElementChild && r.firstElementChild.firstElementChild; const bg = g ? getComputedStyle(g).backgroundImage : '';
  return [r.querySelectorAll('circle').length, (bg.match(/rgba?\\(/g) || []).length, bg.slice(0, 160)]; }"""

async def sign_in(ctx):
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(BASE)
    await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
    await page.fill(tid("entry-phone-input"), "9000004281")
    await page.fill(tid("entry-pin-input"), "4281")
    await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
    await page.click(tid("entry-continue-button"))
    await page.wait_for_selector(tid("home-stories"), timeout=60000)
    await asyncio.sleep(2.5)
    return page, errs

def gap(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url.split('/api/')[1][:80]}"); await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()

        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        await ctx.route("**/api/jl/**", jl)
        page, errs = await sign_in(ctx)

        # 1. Turning: the angle moves on; five arcs; the ray crosses now and then.
        a0 = await page.evaluate(ANGLE_JS, "pyq"); await asyncio.sleep(0.6); a1 = await page.evaluate(ANGLE_JS, "pyq")
        check("the ring turns (angle changes in 0.6 s)", a0 is not None and a1 is not None and gap(a0, a1) > 10, (a0, a1))
        grad = await page.evaluate(GRAD_JS, "pyq")
        check("one smooth Instagram gradient (5 colours blended, no gaps, no arcs)", grad and grad[0] == 0 and grad[1] >= 5 and "linear-gradient" in grad[2], grad)
        rays = set()
        for _ in range(16):
            rays.add(await page.evaluate(RAY_JS, "pyq")); await asyncio.sleep(0.25)
        on = [r for r in rays if r and not r.endswith("| 0")]
        check("the ray crosses (seen moving within 4 s)", len(on) >= 2, list(rays)[:4])
        for i in range(3):
            await page.screenshot(path=f"{OUT}/ring_{W}_{i}.jpeg", quality=60, clip={"x": 0, "y": 140, "width": W, "height": 90}); await asyncio.sleep(0.4)
        n_new = await page.locator("[data-testid$='-new'][data-testid^='story-ring-']").count()
        # Stories 2.0 (plan/plan.md §1): in a new 12-hour edition all nine rings move, "Jaldi aa raha" ones too.
        check("every ring not opened in this edition is moving (9)", n_new == 9, n_new)

        # 2. Smooth: 60 fps, no long tasks, while the rings turn.
        fr = await page.evaluate("""() => new Promise(res => { const t = []; let last = performance.now(); const end = last + 3000;
          function f(now) { t.push(now - last); last = now; if (now < end) requestAnimationFrame(f); else res(t); } requestAnimationFrame(f); })""")
        fr = sorted(fr[1:])
        p95 = fr[int(len(fr) * 0.95)]
        check("Home keeps ~60 fps with the rings (p95 frame < 20 ms)", p95 < 20, (len(fr), round(fr[len(fr) // 2], 1), round(p95, 1)))
        lt = await page.evaluate("""() => new Promise(res => { const out = []; const o = new PerformanceObserver(l => l.getEntries().forEach(e => out.push(Math.round(e.duration))));
          try { o.observe({ type: 'longtask', buffered: false }); } catch (e) {} setTimeout(() => { o.disconnect(); res(out); }, 3000); })""")
        check("no long tasks in 3 s", not lt, lt)
        bx = await page.locator(tid("home-stories")).bounding_box()
        check("row still 114 px", bx and abs(bx["height"] - 114) <= 1, bx and bx["height"])

        # 3. Paused while a story is open (Home is behind it), and carries on from the same angle after it closes.
        await page.click(tid("story-ring-bitsat"))
        await page.wait_for_selector(tid("story-page-bitsat"), timeout=20000)
        await asyncio.sleep(1.0)
        p0 = await page.evaluate(ANGLE_JS, "pyq"); await asyncio.sleep(1.0); p1 = await page.evaluate(ANGLE_JS, "pyq")
        check("rings stop while a story is open", p0 is not None and p1 is not None and gap(p0, p1) < 1, (p0, p1))
        await page.click(tid("story-close"))
        await page.wait_for_selector(tid("home-stories"), timeout=15000)
        r0 = await page.evaluate(ANGLE_JS, "pyq")
        check("after closing it carries on from the same angle (no jump)", r0 is not None and p1 is not None and gap(r0, p1) < 40, (p1, r0))
        await asyncio.sleep(0.6)
        r1 = await page.evaluate(ANGLE_JS, "pyq")
        check("and turns again", r1 is not None and gap(r0, r1) > 10, (r0, r1))
        check("the opened story's ring is grey, not moving", await page.locator(tid("story-ring-bitsat-new")).count() == 0)
        check("no page errors", not errs, errs[:3])
        await ctx.close()

        # 4. Reduce Motion: the rings stand still (same colours).
        ctx = await b.new_context(viewport={"width": W, "height": H}, reduced_motion="reduce")
        await ctx.route("**/api/jl/**", jl)
        page, errs = await sign_in(ctx)
        m0 = await page.evaluate(ANGLE_JS, "pyq"); await asyncio.sleep(1.0); m1 = await page.evaluate(ANGLE_JS, "pyq")
        check("Reduce Motion: the ring stands still", m0 is not None and m1 is not None and gap(m0, m1) < 1, (m0, m1))
        grad = await page.evaluate(GRAD_JS, "pyq")
        check("Reduce Motion: still the same gradient", grad and grad[1] >= 5, grad)
        check("Reduce Motion: no page errors", not errs, errs[:3])
        await ctx.close()

        check("no website writes", not blocked, blocked)
        await b.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}")

asyncio.run(main())
