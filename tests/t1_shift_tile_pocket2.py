"""T1 check, Pocket 2: Home's '2027 JAN ATTEMPT' tile in COMEDK's place (TEST account A only, reads only).
python3 /app/tests/t1_shift_tile_pocket2.py -> /tmp/t1shift/*.jpg. Dream meter writes answered in the browser; every other
non-GET under /api/jl (outside /auth) is stopped and listed; tile states are played by the browser answering /api/shift/home."""
import asyncio, json, os, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A, never the owner's
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
OUT = "/tmp/t1shift"; os.makedirs(OUT, exist_ok=True)
RES, ERRORS, STOPPED = [], [], []
TILE = {"mode": "real"}
LONG = "JEE MAIN APRIL ATTEMPT 2"  # 24 chars
BODIES = {
    "off": (200, {"on": False}),
    "ready": (200, {"on": True, "id": "2027-jan", "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", "line": "3 papers ready", "ribbon": "", "ready": 3}),
    "junk": (200, {"on": True, "name": 7}),
    "junk_blank": (200, {"on": True, "name": "   ", "chip": "JEE MAIN"}),
    "junk_on_str": (200, {"on": "true", "name": "2027 JAN ATTEMPT"}),
    "junk_null": (200, None),
    "junk_html": (200, "<html>oops</html>"),
    "e500": (500, {"detail": "boom"}),
    "long": (200, {"on": True, "name": LONG, "chip": "JEE MAIN", "line": "20 Jan se", "ribbon": "COMING SOON"}),
    "ribbon16": (200, {"on": True, "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", "line": "12 papers ready", "ribbon": "SIRF 2 DIN BAAKI"}),
    "toolong": (200, {"on": True, "name": LONG + "XYZ123", "chip": "JEE MAIN", "line": "20 Jan se", "ribbon": "COMING SOON"}),
}


def check(name, ok, info=""):
    RES.append((name, bool(ok))); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


GRID_IDS = "els => els.map(e => e.dataset.testid).filter(t => /^home-tile-[a-z-]+$/.test(t) && !/-(chip|title|description|ribbon|badge|label)$/.test(t))"


async def tile_ids(page):
    return await page.locator('[data-testid="home-exam-grid"] [data-testid^="home-tile-"]').evaluate_all(GRID_IDS)


async def fits(page, tid):
    """True when the text is not cut (no ellipsis) and on one line."""
    return await page.locator(f'[data-testid="{tid}"]').first.evaluate(
        "e => ({cut: e.scrollWidth > e.clientWidth + 1, h: e.getBoundingClientRect().height, lh: parseFloat(getComputedStyle(e).lineHeight)||0, fs: getComputedStyle(e).fontSize, sw: e.scrollWidth, cw: e.clientWidth})")


async def ribbon_geom(page):
    return await page.evaluate("""() => {
      const tile = document.querySelector('[data-testid="home-tile-shift"]').getBoundingClientRect();
      const band = document.querySelector('[data-testid="home-tile-shift-ribbon"]');
      const word = band.querySelector('div');
      const r = word.getBoundingClientRect();           // rotated box of the word
      const w = word.scrollWidth, cw = word.clientWidth; // unrotated length
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2, d = w / 2 / Math.SQRT2;
      const ends = [[cx - d, cy - d], [cx + d, cy + d]];
      const inside = ends.every(([x, y]) => x >= tile.left && x <= tile.right && y >= tile.top && y <= tile.bottom);
      // the tile's rounded corner (radius 24) cuts the top right: the word's top end must be clear of it
      const R = 24, ccx = tile.right - R, ccy = tile.top + R;
      const [tx, ty] = ends[1][0] > ends[0][0] ? ends[1] : ends[0];
      const inCorner = tx > ccx && ty < ccy ? Math.hypot(tx - ccx, ty - ccy) <= R : true;
      return {inside, inCorner, cut: w > cw + 1, text: word.textContent, ends, tile: [tile.left, tile.top, tile.right, tile.bottom]};
    }""")


async def run(b, width):
    ctx = await b.new_context(viewport={"width": width, "height": 844}, device_scale_factor=2)

    async def dream(route):
        if route.request.method == "GET":
            await route.fallback(); return
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def jl(route):
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS") or "/auth" in req.url:
            await route.fallback(); return
        STOPPED.append(f"{req.method} {req.url}")
        await route.fulfill(status=418, content_type="application/json", body='{"error":"stopped by test"}')
    await ctx.route(re.compile(r".*/api/jl/.*"), jl)

    async def tile(route):
        if TILE["mode"] == "real":
            await route.fallback(); return
        status, body = BODIES[TILE["mode"]]
        await route.fulfill(status=status, content_type="application/json" if not isinstance(body, str) else "text/html",
                            body=body if isinstance(body, str) else json.dumps(body))
    await ctx.route(re.compile(r".*/api/shift/home.*"), tile)

    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(f"{width}: {str(e)[:200]}"))
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, aits=None, board=False, width=width)
    await page.wait_for_selector('[data-testid="home-tile-shift"]', timeout=30000)
    grid = page.locator('[data-testid="home-exam-grid"]')
    await grid.scroll_into_view_if_needed(); await page.wait_for_timeout(1500)
    ids = await tile_ids(page)
    check(f"{width}: order JEE MAIN, BITSAT, SHIFT, CHOICE; no comedk tile", ids == ["home-tile-jee-main", "home-tile-bitsat", "home-tile-shift", "home-tile-choice"], ids)
    txt = lambda k: page.locator(f'[data-testid="home-tile-shift-{k}"]').first.inner_text()  # noqa: E731
    vals = [await txt("chip"), await txt("title"), await txt("description"), await txt("ribbon")]
    check(f"{width}: chip/title/line/ribbon texts", vals == ["JEE MAIN", "2027 JAN ATTEMPT", "20 Jan se", "COMING SOON"], vals)
    f = await fits(page, "home-tile-shift-title")
    check(f"{width}: title one line, not cut", not f["cut"], f)
    for k in ("chip", "description"):
        f2 = await fits(page, f"home-tile-shift-{k}")
        check(f"{width}: {k} not cut", not f2["cut"], f2)
    g = await ribbon_geom(page)
    check(f"{width}: ribbon word not cut, inside tile and clear of rounded corner", g["inside"] and g["inCorner"] and not g["cut"], g)
    # ribbon must not cover the name/chip
    await page.locator('[data-testid="home-tile-shift"]').screenshot(path=f"{OUT}/tile_{width}.png")
    # other tiles as before
    jb = await page.locator('[data-testid="home-tile-jee-main-badge-label"]').inner_text()
    cb = await page.locator('[data-testid="home-tile-choice-badge-label"]').inner_text()
    bb = await page.locator('[data-testid="home-tile-bitsat-badge"]').count()
    other = [await page.locator(f'[data-testid="home-tile-{t}-title"]').inner_text() for t in ("jee-main", "bitsat", "choice")]
    desc = [await page.locator(f'[data-testid="home-tile-{t}-description"]').inner_text() for t in ("jee-main", "bitsat", "choice")]
    check(f"{width}: other tiles (PYQ, NEW badges, names, lines)", jb == "PYQ" and cb == "NEW" and bb == 0 and other == ["JEE MAIN", "BITSAT", "STUDENT CHOICE"]
          and desc == ["pyq papers", "mock tests", "apne chapters chuno"], [jb, cb, bb, other, desc])
    for t in ("jee-main", "bitsat", "choice"):
        ff = await fits(page, f"home-tile-{t}-title")
        check(f"{width}: {t} title not cut", not ff["cut"], ff)
    no_chip = sum([await page.locator(f'[data-testid="home-tile-{t}-{k}"]').count() for t in ("jee-main", "bitsat", "choice") for k in ("chip", "ribbon")])
    check(f"{width}: other tiles have no chip/ribbon", no_chip == 0)
    heights = await page.locator('[data-testid="home-exam-grid"] [data-testid^="home-tile-"]').evaluate_all(
        "els => els.filter(e => /^home-tile-[a-z-]+$/.test(e.dataset.testid) && !/-(chip|title|description|ribbon|badge|label)$/.test(e.dataset.testid)).map(e => Math.round(e.getBoundingClientRect().height) + 'x' + Math.round(e.getBoundingClientRect().width))")
    check(f"{width}: four tiles same size", len(set(heights)) == 1, heights)
    await grid.screenshot(path=f"{OUT}/grid_{width}.jpg", quality=60, type="jpeg")
    # rest of Home present
    present = {}
    for tid in ("home-greeting", "home-for-you", "home-misfire", "home-dream", "home-explore", "home-share-card", "home-explore-comedk", "home-explore-bitsat", "home-explore-pyq"):
        present[tid] = await page.locator(f'[data-testid="{tid}"]').count()
    present["series_or_matched"] = await page.locator('[data-testid="home-matched"], [data-testid="home-series-bar"], [data-testid="all-india-series-banner"]').count()
    check(f"{width}: rest of Home present", all(v >= 1 for v in present.values()), present)
    # taps on the other tiles
    for t, want in (("jee-main", "/exam/jee-main"), ("bitsat", "/exam/bitsat"), ("choice", "/choice")):
        await page.click(f'[data-testid="home-tile-{t}"]'); await page.wait_for_timeout(1500)
        check(f"{width}: tap {t} -> {want}", page.url.split("?")[0].rstrip("/").endswith(want), page.url)
        await page.go_back(); await page.wait_for_selector('[data-testid="home-tile-shift"]', timeout=20000)
    await page.locator('[data-testid="home-explore-comedk"]').scroll_into_view_if_needed()
    await page.click('[data-testid="home-explore-comedk"]'); await page.wait_for_timeout(1500)
    check(f"{width}: explore comedk -> catalogue comedk mocks", "/catalogue" in page.url and "slug=comedk" in page.url and "kind=mocks" in page.url, page.url)
    await page.go_back(); await page.wait_for_selector('[data-testid="home-tile-shift"]', timeout=20000)
    await page.locator('[data-testid="home-tile-shift"]').scroll_into_view_if_needed()
    await page.click('[data-testid="home-tile-shift"]'); await page.wait_for_timeout(1500)
    check(f"{width}: tap shift -> /shift", page.url.split("?")[0].rstrip("/").endswith("/shift"), page.url)
    await page.screenshot(path=f"{OUT}/shift_route_{width}.jpg", quality=40)

    async def reload_with(mode, clear=True):
        TILE["mode"] = mode
        if clear:
            await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('shift.home')) localStorage.removeItem(k); }")
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await page.wait_for_selector('[data-testid="home-exam-grid"]', timeout=45000)
        await page.wait_for_timeout(3000)
        return await tile_ids(page)

    for mode in ("off", "junk", "junk_blank", "junk_on_str", "junk_null", "junk_html", "e500"):
        ids = await reload_with(mode)
        ok = ids == ["home-tile-jee-main", "home-tile-bitsat", "home-tile-comedk", "home-tile-choice"]
        extra = ""
        if ok:
            extra = [await page.locator('[data-testid="home-tile-comedk-title"]').inner_text(), await page.locator('[data-testid="home-tile-comedk-description"]').inner_text(),
                     await page.locator('[data-testid="home-tile-comedk-chip"]').count(), await page.locator('[data-testid="home-tile-comedk-ribbon"]').count()]
            ok = extra == ["COMEDK", "mock tests", 0, 0]
        check(f"{width}: server {mode} -> COMEDK tile exactly as before", ok, [ids, extra])
        if mode == "off":
            await grid.screenshot(path=f"{OUT}/grid_off_{width}.jpg", quality=60, type="jpeg")
            await page.click('[data-testid="home-tile-comedk"]'); await page.wait_for_timeout(1500)
            check(f"{width}: comedk tile tap -> /exam/comedk", page.url.split("?")[0].rstrip("/").endswith("/exam/comedk"), page.url)
    ids = await reload_with("ready")
    ok = "home-tile-shift" in ids and await page.locator('[data-testid="home-tile-shift-ribbon"]').count() == 0 \
        and (await txt("description")) == "3 papers ready" and (await txt("chip")) == "JEE MAIN"
    fr = await fits(page, "home-tile-shift-description")
    check(f"{width}: server ready -> no ribbon, '3 papers ready' (not cut)", ok and not fr["cut"], [ids, fr])
    await grid.screenshot(path=f"{OUT}/grid_ready_{width}.jpg", quality=60, type="jpeg")
    for mode in ("long", "toolong"):
        ids = await reload_with(mode)
        t = await txt("title"); fl = await fits(page, "home-tile-shift-title")
        check(f"{width}: server {mode} -> name cut at a whole word, one line, not cut", "home-tile-shift" in ids and t == "JEE MAIN APRIL" and not fl["cut"] and fl["h"] < 30, [t, fl])
        await grid.screenshot(path=f"{OUT}/grid_{mode}_{width}.jpg", quality=60, type="jpeg")
    ids = await reload_with("ribbon16")
    g = await ribbon_geom(page); fr = await fits(page, "home-tile-shift-description")
    rb = await txt("ribbon")
    check(f"{width}: 16-char ribbon cut at a word (SIRF 2 DIN), inside tile / 2-digit line not cut", rb == "SIRF 2 DIN" and g["inside"] and not g["cut"] and not fr["cut"], [rb, g["inside"], g["ends"], g["tile"], fr])
    await page.locator('[data-testid="home-tile-shift"]').screenshot(path=f"{OUT}/tile_ribbon16_{width}.png")
    # cached 'on' and the server then says off (no clearing): the tile should give its place back after revalidation
    await reload_with("real")
    ids = await reload_with("off", clear=False)
    check(f"{width}: kept 'on' copy, server now off -> COMEDK back (no clear)", "home-tile-comedk" in ids, ids)
    TILE["mode"] = "real"
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w in (390, 340):
            try:
                await run(b, w)
            except Exception as e:  # noqa: BLE001
                check(f"{w}: run finished", False, repr(e)[:300])
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:5])
    check("no write stopped (none sent)", not STOPPED, STOPPED[:5])
    print(f"\n{sum(ok for _, ok in RES)}/{len(RES)} passed")


asyncio.run(main())
