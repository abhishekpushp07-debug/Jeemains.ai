#!/usr/bin/env python3
"""Phase 1, pocket V: how fast today's app is on a slow phone, the yardstick for every later pocket.

    cd /app/plan/witcircle/phase1 && TEST_PHONE=... TEST_PIN=... python3 tools/speed.py

The slow-phone profile is Lighthouse's mobile profile: the processor 4 times slower (Chrome's own throttling) and every
call to the servers 150 ms later (added in the browser). Three runs, each in a fresh browser; the JS bundle comes from the
browser's cache after the first run's first load, as an installed app has it on the phone.
  start-up     the sign-in screen drawn after opening the app (signed out)
  Home ready   Home drawn after "Sign in", and its Stories row drawn
  arena open   the Quiz lobby drawn after tapping the Quiz key
  Rank answer  the Rank card drawn after "Show" with 187 marks
The web preview runs a development build, slower than a store build: compare only with this same script's later runs.
TEST account only; writes other than signing in are answered in the browser (as in tools/shots.py)."""
import asyncio
import os
import statistics
import time
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parents[1]
ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
PHONE, PIN = os.environ.get("TEST_PHONE", ""), os.environ.get("TEST_PIN", "")
PASS = ("/api/jl/auth/", "/api/rf/access", "/api/rank/")  # Rank's POSTs only calculate (backend/rank_predictor.py): nothing is saved
LATENCY = 0.150


async def setup(browser, cache_dir):
    ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="en-IN")

    async def slow(route):
        req = route.request
        await asyncio.sleep(LATENCY)
        if req.method in ("GET", "HEAD", "OPTIONS") or any(p in req.url for p in PASS):
            await route.continue_()
        else:
            await route.fulfill(status=200, content_type="application/json",
                                body='{"data": {}, "error": null, "meta": {"api_version": "1"}}' if "/api/jl/" in req.url else "{}")
    await ctx.route("**/api/**", slow)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    page.set_default_timeout(120000)
    return ctx, page


async def visible(page, test_id):
    await page.locator(f'[data-testid="{test_id}"]:visible').first.wait_for(timeout=120000)


async def run(browser):
    ctx, page = await setup(browser, None)
    out = {}
    await page.goto(URL + "/entry")  # loads the bundle once (cache), not counted
    await visible(page, "entry-screen")
    t = time.perf_counter()
    await page.reload()
    await visible(page, "entry-phone-input")
    out["start-up"] = time.perf_counter() - t
    await page.fill('[data-testid="entry-phone-input"]', PHONE)
    await page.fill('[data-testid="entry-pin-input"]', PIN)
    await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])')
    t = time.perf_counter()
    await page.click('[data-testid="entry-continue-button"]')
    await visible(page, "home-screen")
    out["Home ready"] = time.perf_counter() - t
    await page.locator('[data-testid^="story-ring-"]:visible').first.wait_for(timeout=120000)
    out["Home's Stories row"] = time.perf_counter() - t
    t = time.perf_counter()
    await page.click('[data-testid="tab-rapid"]')
    await visible(page, "arena-screen")
    out["arena open"] = time.perf_counter() - t
    await page.goto(URL + "/")  # the arena has its own tab bar: Rank's key is on Home's
    await visible(page, "home-screen")
    await page.click('[data-testid="tab-rank"]')  # the way a student opens it (as tests/t1_iter195_rank_answer_kept.py)
    await visible(page, "rank-screen")
    await page.click('[data-testid="rank-tool-rank"]')
    await page.wait_for_timeout(1500)
    if await page.locator('[data-testid="rp-input-collapsed"]').count() and not await page.locator('[data-testid="rp-marks-input"]').count():
        await page.locator('[data-testid="rp-input-collapsed"]').first.click()
    await visible(page, "rp-marks-input")
    await page.fill('[data-testid="rp-marks-input"]', "187")
    t = time.perf_counter()
    await page.locator('[data-testid="rp-show"]:visible').first.click()
    await visible(page, "rp-card")
    out["Rank answer"] = time.perf_counter() - t
    await ctx.close()
    return out


async def main():
    assert PHONE.startswith("90000042") and len(PIN) == 4, "TEST accounts only"
    runs = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for _ in range(3):
            runs.append(await run(browser))
        await browser.close()
    stamp = time.strftime("%d %b %Y %H:%M")
    lines = [f"# V. Speed today on a slow phone ({stamp})", "", (__doc__ or "").split("\n\n", 2)[2].strip(), "",
             "| Moment | Median | Fastest | Slowest | Runs (s) |", "| --- | ---: | ---: | ---: | --- |"]
    for k in runs[0]:
        v = [r[k] for r in runs]
        lines.append(f"| {k} | {statistics.median(v):.2f} s | {min(v):.2f} s | {max(v):.2f} s | {', '.join(f'{x:.2f}' for x in v)} |")
    (HERE / "V_speed.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[-len(runs[0]):]))


if __name__ == "__main__":
    asyncio.run(main())
