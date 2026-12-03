# T1 iteration 185 — set page "Resume attempt" (frontend/app/set/[id].tsx), BROWSER-ONLY fixtures, nothing written.
# Signs in TEST account B (9000004282) and answers /api/jl/my/tests?tab=progress INSIDE the browser:
#  a) item for this set, resumable -> "Resume attempt", tap -> /attempt/<fixture id>, NO POST /sets/<id>/start
#  b) progress read 500 / aborted -> "Start attempt", no error box
#  c) item for another set / resumable false -> "Start attempt"
#  d) signed out -> "Sign in to start", no progress read
# Every non-GET under /api/jl outside /auth is stopped (418) and listed, so a mistaken Start never reaches the website.
import asyncio, json, os, re
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
OUT = "/tmp/t1_resume_fx"
OK, BAD, errors, stopped, progress_reads, starts = [], [], [], [], [], []
tid = lambda t: f'[data-testid="{t}"]'
FX = "fx-t1-resume-0001"
state = {"mode": "real", "set": None}

def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)

def item(set_id, resumable=True, aid=FX):
    return {"id": aid, "set_id": set_id, "title": "TEST fixture", "status": "active", "resumable": resumable, "exam": "JEE Main"}

async def progress(route):
    progress_reads.append(route.request.url)
    m, s = state["mode"], state["set"]
    if m == "real":
        return await route.continue_()
    if m == "500":
        return await route.fulfill(status=500, content_type="application/json", body=json.dumps({"detail": "boom"}))
    if m == "abort":
        return await route.abort()
    items = {"resume": [item(s)], "other": [item("some-other-set-id")], "false": [item(s, resumable=False)], "empty": []}[m]
    body = {"data": {"items": items, "total": len(items), "page": 1, "per_page": 100}, "error": None, "meta": {"api_version": "1"}}
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(body))

async def writes(route):
    r = route.request
    if r.method != "GET" and "/auth" not in r.url:
        stopped.append(f"{r.method} {r.url.split('/api/')[1][:100]}")
        if re.search(r"/sets/[^/]+/start", r.url): starts.append(r.url)
        return await route.fulfill(status=418, content_type="application/json", body='{"detail":"stopped by T1 test"}')
    if FX in r.url:
        return await route.fulfill(status=404, content_type="application/json", body='{"detail":"fixture attempt"}')
    await route.continue_()

async def label(page):
    await page.wait_for_selector(tid("set-start-button"), timeout=60000)
    await asyncio.sleep(4)
    return (await page.locator(tid("set-start-button")).inner_text()).strip()

async def err_text(page):
    loc = page.locator(tid("set-error"))
    return (await loc.inner_text()).strip() if await loc.count() else ""

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.route(re.compile(r".*/api/jl/.*"), writes)
        await page.route(re.compile(r".*/api/jl/my/tests\?.*tab=progress.*"), progress)
        try:
            await page.goto(BASE)
            await page.wait_for_selector(tid("entry-phone-input"), timeout=90000)
            await page.fill(tid("entry-phone-input"), "9000004282")
            await page.fill(tid("entry-pin-input"), "4282")
            await page.wait_for_selector(tid("entry-continue-button") + ':not([aria-disabled="true"])', timeout=45000)
            await page.click(tid("entry-continue-button"))
            await page.wait_for_selector(tid("home-tile-score200"), timeout=60000)
            check("signed in as TEST B", True)
            await page.goto(BASE + "/catalogue?slug=jee-main&kind=chapters")
            await page.wait_for_selector('[data-testid^="set-row-"]', timeout=60000)
            await asyncio.sleep(2)
            rows = page.locator('[data-testid^="set-row-"]')
            rid = None
            for i in range(await rows.count()):
                lab = await rows.nth(i).get_attribute("aria-label") or ""
                if lab.endswith(". Start"):
                    rid = await rows.nth(i).get_attribute("data-testid"); print("picked:", lab); break
            await page.locator(tid(rid)).click()
            await page.wait_for_selector(tid("set-start-button"), timeout=60000)
            sid = page.url.split("/set/")[1].split("?")[0]
            state["set"] = sid
            print("set id:", sid, "row:", rid)
            for mode, want in [("empty", "Start attempt"), ("500", "Start attempt"), ("abort", "Start attempt"), ("other", "Start attempt"), ("false", "Start attempt"), ("resume", "Resume attempt")]:
                state["mode"] = mode
                n = len(progress_reads)
                await page.goto(f"{BASE}/set/{sid}")
                lab = await label(page)
                e = await err_text(page)
                check(f"{mode}: button says {want}", lab == want, lab)
                check(f"{mode}: progress list was read", len(progress_reads) > n)
                check(f"{mode}: no error box", e == "", e)
                if mode in ("500", "resume"):
                    await page.screenshot(path=f"{OUT}/{mode}.jpg", quality=40, type="jpeg")
            # a) tap Resume -> fixture attempt, no start
            before = len(starts)
            await page.click(tid("set-start-button"))
            ok = False
            for _ in range(30):
                if f"/attempt/{FX}" in page.url: ok = True; break
                await asyncio.sleep(0.5)
            check("resume: tap goes to /attempt/<fixture id>", ok, page.url)
            await asyncio.sleep(2)
            check("resume: NO POST /sets/<id>/start sent", len(starts) == before, starts)
            await page.screenshot(path=f"{OUT}/resume_tap.jpg", quality=40, type="jpeg")
            # c2) Same page after a Resume page: switch to 'other' and reload -> state not stale
            state["mode"] = "other"
            await page.goto(f"{BASE}/set/{sid}")
            check("after resume, reload with other-set item -> Start attempt", await label(page) == "Start attempt")
        except Exception as ex:
            check("signed-in flow ran without exception", False, ex)
            await page.screenshot(path=f"{OUT}/err.jpg", quality=40, type="jpeg")
        await ctx.close()
        # d) signed out
        ctx2 = await b.new_context(viewport={"width": 390, "height": 844})
        p2 = await ctx2.new_page()
        p2.on("pageerror", lambda e: errors.append(str(e)))
        await p2.route(re.compile(r".*/api/jl/.*"), writes)
        await p2.route(re.compile(r".*/api/jl/my/tests\?.*tab=progress.*"), progress)
        try:
            n = len(progress_reads)
            state["mode"] = "resume"
            await p2.goto(f"{BASE}/set/{state['set']}")
            await p2.wait_for_selector(tid("set-signin-button") + ", " + tid("entry-phone-input"), timeout=90000)
            await asyncio.sleep(3)
            if await p2.locator(tid("set-signin-button")).count():
                t = (await p2.locator(tid("set-signin-button")).inner_text()).strip()
                check("signed out: Sign in to start", t == "Sign in to start", t)
            else:
                check("signed out: app guard sends /set/<id> to the entry screen (pre-existing, 'Sign in to start' not reachable)", "/entry" in p2.url, p2.url)
            check("signed out: no Start/Resume button", await p2.locator(tid("set-start-button")).count() == 0)
            check("signed out: no progress read", len(progress_reads) == n, progress_reads[n:])
            await p2.screenshot(path=f"{OUT}/signed_out.jpg", quality=40, type="jpeg")
        except Exception as ex:
            check("signed-out flow ran without exception", False, ex)
            await p2.screenshot(path=f"{OUT}/err2.jpg", quality=40, type="jpeg")
        await b.close()
    check("no page errors", not errors, errors[:3])
    print("stopped writes:", stopped)
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
