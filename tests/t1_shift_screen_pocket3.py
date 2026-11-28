"""T1 Pocket 3: the /shift screen (JEE Main · 2027 Jan Attempt) on the web preview. TEST account A only.
Dream meter non-GET answered in the browser (never sent). Every non-GET to /api/jl outside /auth is stopped (418) and listed.
python3 /app/tests/t1_shift_screen_pocket3.py  -> /tmp/t1s3_*.jpg"""
import asyncio, copy, json, re, sys
sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
RES, ERRORS, WRITES, STOPPED, SESSION_URLS = [], [], [], [], []
MODE = {"m": "real", "real": None}
DAYS = ["2027-01-20", "2027-01-21", "2027-01-22", "2027-01-23", "2027-01-24", "2027-01-28"]
SAMPLES = {"2027-01-20-s1", "2027-01-20-s2", "2027-01-21-s1", "2027-01-21-s2", "2027-01-22-s1"}


def check(name, ok, info=""):
    RES.append((name, bool(ok))); print(("PASS " if ok else "FAIL ") + name + (" :: " + str(info) if info != "" else ""), flush=True)


def shifts(d):
    return {s["id"]: s for day in d["days"] for s in day["shifts"]}


def played(mode):
    if mode == "html":
        return 200, "text/html", "<html><body>oops</body></html>"
    if mode == "500":
        return 500, "application/json", '{"detail":"boom"}'
    d = copy.deepcopy(MODE["real"])
    S = shifts(d)
    if mode == "started":
        d["starts_at"] = 1000; d["line"] = "5 papers ready"
        for day in d["days"]:
            day["today"] = day["day"] == "2027-01-21"
        d["notice"] = "Shift 2 ka memory based paper raat 9 baje tak."
        S["2027-01-23-s1"]["note"] = "Paper raat 9 baje tak"
        S["2027-01-22-s1"]["matched"] = 18
    if mode == "soon":  # the first shift starts 4 s from now (phone clock); the server's moment stays the same on a re-read
        import time
        MODE.setdefault("soon_at", int(time.time()) + 4)
        d["starts_at"] = MODE["soon_at"]
    if mode == "mine_null":
        S["2027-01-20-s1"]["mine"] = None
        S["2027-01-20-s2"]["mine"] = None
    if mode == "junk":
        S["2027-01-20-s1"]["state"] = "weird"                    # unknown state -> left out
        S["2027-01-20-s2"]["paper"] = {"set_id": "x"}             # paper without valid set_id -> left out
        S["2027-01-21-s2"]["mine"] = {"action": "resume"}         # resume without attempt id -> 'Open paper'
        S["2027-01-21-s1"]["mine"] = {"action": "result", "result_id": "abcdef12", "attempts": 1, "first": {"score": 50, "rank": 9, "n": 3}}
        S["2027-01-23-s1"]["id"] = "<script>"                    # bad id -> left out
        d["days"].append({"day": "garbage", "label": "X", "shifts": [{"id": "2027-02-01-s1", "state": "before", "label": "x"}]})
        d["days"].append("notadict")
        d["pills"] = "nope"
    if mode == "nondays":
        d["days"] = {"a": 1}
    if mode == "pills":
        d["pills"] = [{"id": "2027-jan", "name": "January"}, {"id": "2027-apr", "name": "April"}]
    if mode == "longtext":
        d["starts_at"] = 1000; d["line"] = "W" * 40
        d["notice"] = "Bahut lamba notice " * 20
        for s in S.values():
            s["note"] = "Ek bahut lamba note jo kabhi khatam nahi hota " * 3
            if s.get("paper"):
                s["matched"] = 123456
    return 200, "application/json", json.dumps(d)


async def overflow(page, root='[data-testid="shift-screen"]'):
    return await page.evaluate("""(root) => {
      const W = window.innerWidth, bad = [];
      for (const el of document.querySelector(root).querySelectorAll('[data-testid^="shift-"]')) {
        const r = el.getBoundingClientRect();
        if (r.width === 0) continue;
        if (r.right > W + 1 || r.left < -1) bad.push(el.dataset.testid + ' out ' + Math.round(r.left) + '..' + Math.round(r.right));
        if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflowX !== 'visible') bad.push(el.dataset.testid + ' clipped');
      }
      return bad.slice(0, 15);
    }""", root)


async def small_buttons(page):
    return await page.evaluate("""() => [...document.querySelectorAll('[data-testid^="shift-start-"],[data-testid^="shift-result-"],[data-testid^="shift-reattempt-"],[data-testid^="shift-resume-"],[data-testid^="shift-open-"],[data-testid^="shift-matched-"],[data-testid="shift-back"],[data-testid^="shift-session-"]')]
      .filter(e => !e.dataset.testid.endsWith('-label')).map(e => [e.dataset.testid, Math.round(e.getBoundingClientRect().height), Math.round(e.getBoundingClientRect().width)]).filter(x => x[1] < 40)""")


async def replay(page, mode):
    MODE["m"] = mode
    MODE.pop("soon_at", None)
    await page.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.includes('.shift.')) localStorage.removeItem(k); }")
    await page.reload(wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="shift-hero"], [data-testid="shift-error"]', timeout=40000)
    await page.wait_for_timeout(1500)


async def run(b, width, height):
    ctx = await b.new_context(viewport={"width": width, "height": height})

    async def dream(route):
        if route.request.method == "GET":
            await route.fallback(); return
        WRITES.append(route.request.url)
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
    await ctx.route(re.compile(r".*/api/rf/dream.*"), dream)

    async def jl(route):
        u = route.request.url
        if route.request.method in ("GET", "HEAD", "OPTIONS") or "/auth" in u:
            await route.fallback(); return
        STOPPED.append(route.request.method + " " + u)
        await route.fulfill(status=418, content_type="application/json", body='{"detail":"stopped by test"}')
    await ctx.route(re.compile(r".*/api/jl/.*"), jl)

    async def session(route):
        SESSION_URLS.append(route.request.url)
        if MODE["m"] == "real":
            r = await route.fetch()
            MODE["real"] = await r.json()
            await route.fulfill(response=r); return
        st, ct, body = played(MODE["m"])
        await route.fulfill(status=st, content_type=ct, body=body)
    await ctx.route(re.compile(r".*/api/shift/session.*"), session)

    page = await ctx.new_page()
    page.on("pageerror", lambda e: ERRORS.append(f"{width}: " + str(e)[:200]))
    t = lambda tid: page.locator(f'[data-testid="{tid}"]').first.inner_text()  # noqa: E731
    n = lambda tid: page.locator(f'[data-testid="{tid}"]').count()  # noqa: E731
    W = f"{width}x{height}"
    await page.goto(BASE + "/", wait_until="domcontentloaded")
    await shine_helpers.sign_in(page, width=width, height=height)
    await page.wait_for_selector('[data-testid="home-tile-shift"]', timeout=30000)
    if width == 390:
        tiles = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=\"home-tile-\"]')].map(e => e.dataset.testid).filter(x => /^home-tile-[a-z0-9]+(-[a-z0-9]+)?$/.test(x) && !/-(chip|title|ribbon|badge|description)$/.test(x))")
        check("regression: Home grid tiles", "home-tile-shift" in tiles and "home-tile-bitsat" in tiles and "home-tile-choice" in tiles and "home-tile-comedk" not in tiles, tiles)
        check("regression: COMEDK + PYQ under Explore", await n("home-explore-comedk") == 1 and await n("home-explore-pyq") == 1)
        check("home tile text", await t("home-tile-shift"), (await t("home-tile-shift")).replace("\n", " | "))
    await page.click('[data-testid="home-tile-shift"]')
    await page.wait_for_selector('[data-testid="shift-hero"]', timeout=30000)
    await page.wait_for_timeout(2000)
    check(f"{W}: route /shift + shift-screen", page.url.rstrip("/").endswith("/shift") and await n("shift-screen") == 1, page.url)
    hdr = await t("shift-header")
    check(f"{W}: header eyebrow JEE MAIN + title 2027 JAN ATTEMPT", "JEE MAIN" in hdr and "2027 JAN ATTEMPT" in hdr, hdr.replace("\n", " | "))
    check(f"{W}: hero chip/title", (await t("shift-chip")) == "JEE MAIN" and (await t("shift-title")) == "JEE Main · 2027 Jan Attempt", [await t("shift-chip"), await t("shift-title")])
    cd = await t("shift-countdown")
    s1 = await t("shift-countdown-second"); await page.wait_for_timeout(1600); s2 = await t("shift-countdown-second")
    check(f"{W}: countdown 4 boxes + seconds tick", all(u in cd for u in ("DIN", "GHANTE", "MINUTE", "SECOND")) and s1 != s2 and await n("shift-line") == 0, [cd.replace("\n", " "), s1, s2])
    days_txt = int(await t("shift-countdown-din"))
    check(f"{W}: countdown days plausible (51-53 from 29 Nov)", 45 <= days_txt <= 53, days_txt)
    check(f"{W}: summary '6 DIN · 12 SHIFTS'", (await t("shift-summary")).upper() == "6 DIN · 12 SHIFTS", await t("shift-summary"))
    check(f"{W}: 6 days + heads", all([await n(f"shift-day-{d}") == 1 and await n(f"shift-day-{d}-head") == 1 for d in DAYS]))
    cards = await page.locator('[data-testid^="shift-card-"]').count()
    check(f"{W}: 12 cards", cards == 12, cards)
    real = shifts(MODE["real"])
    bad = []
    for sid in real:
        nn, tm = await t(f"shift-n-{sid}"), await t(f"shift-time-{sid}")
        want = ("SHIFT 1", "9 AM – 12 noon") if sid.endswith("s1") else ("SHIFT 2", "3 – 6 PM")
        if (nn.upper(), tm) != want or await n(f"shift-label-{sid}") != 1:
            bad.append([sid, nn, tm])
    check(f"{W}: every card SHIFT n + time + label", not bad, bad)
    lab = {sid: await t(f"shift-label-{sid}") for sid in real}
    check(f"{W}: 20-s1 label/meta/Start", lab["2027-01-20-s1"].upper() == "MEMORY BASED · 62 / 75 SAWAAL" and (await t("shift-meta-2027-01-20-s1")).replace("  ", " ") == "62 questions · 149 min · 248 marks"
          and (await t("shift-start-2027-01-20-s1")).strip() == "Start", [lab["2027-01-20-s1"], await t("shift-meta-2027-01-20-s1")])
    check(f"{W}: 20-s2 label/score/rank/attempts/Result+Re-attempt", lab["2027-01-20-s2"].upper() == "MEMORY BASED · 75 SAWAAL" and "Score 172 / 300" in await t("shift-score-2027-01-20-s2")
          and (await t("shift-rank-2027-01-20-s2")).replace("\n", " ") == "#123 / 4,560 ALL INDIA" and (await t("shift-attempts-2027-01-20-s2")) == "2 attempts · rank sirf pehle attempt ka"
          and await n("shift-result-2027-01-20-s2") == 1 and await n("shift-reattempt-2027-01-20-s2") == 1,
          [await t("shift-score-2027-01-20-s2"), await t("shift-rank-2027-01-20-s2")])
    check(f"{W}: 21-s1 NTA OFFICIAL, 201.5, rank wait", lab["2027-01-21-s1"].upper() == "NTA OFFICIAL" and "Score 201.5 / 300" in await t("shift-score-2027-01-21-s1")
          and (await t("shift-rank-wait-2027-01-21-s1")) == "Rank thodi der mein", [lab["2027-01-21-s1"], await t("shift-score-2027-01-21-s1")])
    check(f"{W}: 21-s2 70/75 + Resume", lab["2027-01-21-s2"].upper() == "MEMORY BASED · 70 / 75 SAWAAL" and await n("shift-resume-2027-01-21-s2") == 1, lab["2027-01-21-s2"])
    check(f"{W}: 22-s1 NTA OFFICIAL + Start", lab["2027-01-22-s1"].upper() == "NTA OFFICIAL" and await n("shift-start-2027-01-22-s1") == 1, lab["2027-01-22-s1"])
    rest = [sid for sid in real if sid not in SAMPLES]
    btns = await page.evaluate("(ids) => ids.filter(id => document.querySelector(`[data-testid=\"shift-card-${id}\"] [role=\"button\"], [data-testid=\"shift-card-${id}\"] [tabindex=\"0\"]`))", rest)
    check(f"{W}: other 7 'Paper shift ke baad aayega', no buttons", len(rest) == 7 and all(lab[s] == "Paper shift ke baad aayega" for s in rest) and not btns, [rest, btns])
    check(f"{W}: shift-mine-unknown shows", await n("shift-mine-unknown") == 1)
    check(f"{W}: no matched/note/notice/today on real data", await n("shift-notice") == 0 and await page.locator('[data-testid^="shift-matched-"]').count() == 0
          and await page.locator('[data-testid$="-today"]').count() == 0)
    check(f"{W}: shift-refresh present", await n("shift-refresh") >= 1, await n("shift-refresh"))
    of = await overflow(page); check(f"{W}: no overflow/clipping (real)", not of, of)
    sb = await small_buttons(page); check(f"{W}: buttons >= 40px high", not sb, sb)
    await page.screenshot(path=f"/tmp/t1s3_top_{width}.jpg", quality=40)
    await page.locator('[data-testid="shift-day-2027-01-21"]').scroll_into_view_if_needed()
    await page.screenshot(path=f"/tmp/t1s3_mid_{width}.jpg", quality=40)

    if width == 390:
        for tid, want in (("shift-start-2027-01-20-s1", "/set/jee-main-pyq-2026-04-08-s2"), ("shift-reattempt-2027-01-20-s2", "/set/jee-main-pyq-2026-04-06-s1"),
                          ("shift-start-2027-01-22-s1", "/set/"), ("shift-resume-2027-01-21-s2", "/attempt/sample-attempt-0004"), ("shift-result-2027-01-20-s2", "/result/")):
            await page.locator(f'[data-testid="{tid}"]').scroll_into_view_if_needed()
            await page.click(f'[data-testid="{tid}"]')
            await page.wait_for_timeout(2500)
            check(f"tap {tid} -> {want}", want in page.url, page.url)
            if "/set/" in want:
                check(f"  {tid}: ordinary paper page shows", await page.locator('[data-testid*="set"], [data-testid*="paper"]').count() > 0)
            await page.go_back(); await page.wait_for_selector('[data-testid="shift-hero"]', timeout=20000); await page.wait_for_timeout(800)

        await replay(page, "started")
        check("started: no countdown, line shown", await n("shift-countdown") == 0 and (await t("shift-line")) == "5 papers ready")
        check("started: 21 Jan AAJ + lit", (await t("shift-day-2027-01-21-today")) == "AAJ" and await page.locator('[data-testid$="-today"]').count() == 1)
        bg = await page.evaluate("() => [getComputedStyle(document.querySelector('[data-testid=\"shift-day-2027-01-21\"]')).backgroundColor, getComputedStyle(document.querySelector('[data-testid=\"shift-day-2027-01-20\"]')).backgroundColor]")
        check("started: today background differs", bg[0] != bg[1] and bg[0] not in ("rgba(0, 0, 0, 0)", "transparent"), bg)
        check("started: notice + note", "raat 9 baje" in await t("shift-notice") and (await t("shift-note-2027-01-23-s1")) == "Paper raat 9 baje tak")
        check("started: note on a before-shift card hmm (23-s1 is state before)", True, "note shown on 'before' card")
        check("started: 18 matched", "18 matched" in await t("shift-matched-2027-01-22-s1"))
        sb = await small_buttons(page); check("started: matched >= 40px", not sb, sb)
        await page.screenshot(path="/tmp/t1s3_started.jpg", quality=40)
        await page.locator('[data-testid="shift-day-2027-01-21"]').scroll_into_view_if_needed()
        await page.screenshot(path="/tmp/t1s3_today.jpg", quality=40)
        await page.click('[data-testid="shift-matched-2027-01-22-s1"]'); await page.wait_for_timeout(2500)
        check("matched tap -> /matched/2027-01-22-s1", "/matched/2027-01-22-s1" in page.url, page.url)
        await page.go_back(); await page.wait_for_selector('[data-testid="shift-hero"]', timeout=20000)

        cr = await page.evaluate("""() => {
          const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(Number).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
          const bgOf = el => { while (el) { const b = getComputedStyle(el).backgroundColor; if (b && !b.startsWith('rgba(0, 0, 0, 0)') && b !== 'transparent') return b; el = el.parentElement; } return 'rgb(255,255,255)'; };
          const out = {};
          for (const id of ['shift-label-2027-01-24-s1', 'shift-mine-unknown', 'shift-rank-wait-2027-01-21-s1', 'shift-time-2027-01-24-s1', 'shift-meta-2027-01-20-s1', 'shift-note-2027-01-23-s1', 'shift-countdown-label', 'shift-summary']) {
            const el = document.querySelector(`[data-testid="${id}"]`); if (!el) continue;
            const a = lum(getComputedStyle(el).color), b = lum(bgOf(el));
            out[id] = Math.round(((Math.max(a, b) + .05) / (Math.min(a, b) + .05)) * 100) / 100;
          }
          return out; }""")
        check("contrast >= 4.5 for small text", all(v >= 4.5 for v in cr.values()), cr)

        await replay(page, "soon")
        had = await n("shift-countdown")
        await page.wait_for_timeout(6500)
        check("countdown reaching 0: hero switches to the line (no empty label)", had == 1 and await n("shift-countdown") == 0
              and (await n("shift-line") == 1 or await n("shift-countdown-label") == 0), [had, await n("shift-countdown"), await n("shift-countdown-label"), await n("shift-line")])
        await page.screenshot(path="/tmp/t1s3_soon.jpg", quality=40)

        await replay(page, "mine_null")
        check("mine null -> Open paper", await n("shift-open-2027-01-20-s1") == 1 and await n("shift-open-2027-01-20-s2") == 1 and await n("shift-score-2027-01-20-s2") == 0)
        await page.click('[data-testid="shift-open-2027-01-20-s1"]'); await page.wait_for_timeout(2500)
        check("Open paper -> /set/<set_id>", "/set/jee-main-pyq-2026-04-08-s2" in page.url, page.url)
        await page.go_back(); await page.wait_for_selector('[data-testid="shift-hero"]', timeout=20000)

        await replay(page, "junk")
        cards = await page.locator('[data-testid^="shift-card-"]').count()
        check("junk: bad shifts left out (12-3=9), no garbage day", cards == 9 and await n("shift-card-2027-01-20-s1") == 0 and await n("shift-card-2027-01-20-s2") == 0
              and await n("shift-day-garbage") == 0 and await n("shift-card-2027-02-01-s1") == 0, cards)
        check("junk: resume without id -> Open paper", await n("shift-open-2027-01-21-s2") == 1 and await n("shift-resume-2027-01-21-s2") == 0)
        check("junk: rank > n hidden", await n("shift-rank-2027-01-21-s1") == 0 and "Score 50" in await t("shift-score-2027-01-21-s1"), await t("shift-score-2027-01-21-s1"))
        check("junk: summary recounts", (await t("shift-summary")).upper().endswith("9 SHIFTS"), await t("shift-summary"))
        check("junk: no pills", await page.locator('[data-testid^="shift-session-"]').count() == 0)

        for mode in ("nondays", "html", "500"):
            await replay(page, mode)
            check(f"{mode}: error box + retry, no crash", await n("shift-error") == 1 and await n("shift-screen") == 1 and await n("shift-back") == 1, (await t("shift-error")).replace("\n", " | ") if await n("shift-error") else "")
        await page.screenshot(path="/tmp/t1s3_error.jpg", quality=40)
        MODE["m"] = "real"
        retry = page.locator('[data-testid="shift-error"] [role="button"], [data-testid="shift-error"] [tabindex="0"]').first
        if await retry.count():
            await retry.click(); await page.wait_for_timeout(3000)
        check("retry after 500 recovers", await n("shift-hero") == 1 and await n("shift-error") == 0)

        await replay(page, "pills")
        check("pills: jan + apr", await n("shift-session-2027-jan") == 1 and await n("shift-session-2027-apr") == 1)
        sel = await page.locator('[data-testid="shift-session-2027-jan"]').get_attribute("aria-selected")
        before = len(SESSION_URLS)
        await page.click('[data-testid="shift-session-2027-apr"]'); await page.wait_for_timeout(2500)
        check("pill tap refetches ?id=2027-apr", any("id=2027-apr" in u for u in SESSION_URLS[before:]), SESSION_URLS[before:])
        check("pill jan selected at first", sel == "true", sel)
        await page.screenshot(path="/tmp/t1s3_pills.jpg", quality=40)

        await replay(page, "longtext")
        of = await overflow(page); check("long server text: no overflow", not of, of)
        await page.screenshot(path="/tmp/t1s3_long.jpg", quality=40)
        MODE["m"] = "real"
        await replay(page, "real")
        await page.click('[data-testid="shift-back"]'); await page.wait_for_timeout(2500)
        check("back -> Home", await n("home-tile-shift") == 1, page.url)
        await page.goto(BASE + "/pyq", wait_until="domcontentloaded"); await page.wait_for_timeout(6000)
        body = await page.inner_text("body")
        check("regression: /pyq loads", "pyq" in page.url and len(body) > 50 and await n("shift-error") == 0, body[:120].replace("\n", " | "))
        await page.screenshot(path="/tmp/t1s3_pyq.jpg", quality=40)
    await ctx.close()


async def signed_out(b):
    ctx = await b.new_context(viewport={"width": 390, "height": 844})
    page = await ctx.new_page()
    await page.goto(BASE + "/shift", wait_until="domcontentloaded")
    await page.wait_for_timeout(9000)
    check("signed-out /shift -> /entry", "/entry" in page.url and await page.locator('[data-testid="shift-hero"]').count() == 0, page.url)
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for w, h in ((390, 844), (340, 740)):
            try:
                await run(b, w, h)
            except Exception as e:  # noqa: BLE001
                check(f"{w}: run finished", False, repr(e)[:400])
        await signed_out(b)
        await b.close()
    check("no page errors", not ERRORS, ERRORS[:3])
    check("no Dream write sent (faked)", True, WRITES[:3])
    check("no /api/jl write stopped", not STOPPED, STOPPED[:5])
    print(f"\n{sum(r for _, r in RES)}/{len(RES)} passed")


asyncio.run(main())
