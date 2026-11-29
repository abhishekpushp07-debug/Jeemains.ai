#!/usr/bin/env python3
"""The pictures of Part 9 of the hand-off (question tags), from the app's WEB PREVIEW.
TEST account A only (never the owner's). Signing in is the one write. Every other write to the website and to the app's
Rapid Fire side is answered by the browser and never sent. One finished chapter test of TEST account A is opened; its
tags are the preview's made-up samples (backend/tests/tags_sample.py show).

    cd /app/handoff/feature_book && python3 take_shots_tags.py      -> shots/z01 … z04"""
import asyncio
import re
import sys
from pathlib import Path

sys.path.insert(0, "/app/tests")
from dotenv import dotenv_values  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
import shine_helpers  # noqa: E402

shine_helpers.PHONE, shine_helpers.PIN = "9000004281", "4281"  # TEST account A
OUT = Path(__file__).resolve().parent / "shots"
BASE = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
AID = "ae9dad9f-db19-4d00-b0c2-8910c7dab382"  # the finished "08 Redox Reactions" of TEST account A
T = lambda i: f'[data-testid="{i}"]'  # noqa: E731
taken, errors = [], []


async def guard(route):
    req = route.request
    if req.method == "GET" or "/auth" in req.url or req.url.split("?")[0].endswith("/api/rf/access"):
        await route.fallback()
    else:
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dreams":[]}')


async def shot(page, name, tid, top=150):
    await page.evaluate("""([id, top]) => { const e = [...document.querySelectorAll(`[data-testid="${id}"]`)].find(x => x.offsetParent);
        let sc = e && e.parentElement; while (sc && !(sc.scrollHeight > sc.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
        if (sc) sc.scrollTop += e.getBoundingClientRect().top - top; }""", [tid, top])
    await page.wait_for_timeout(1200)
    await page.screenshot(path=str(OUT / f"{name}.jpg"), type="jpeg", quality=72)
    taken.append(name)


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        await ctx.route(re.compile(r".*/api/(jl|rf)/.*"), guard)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        await page.goto(BASE + "/", wait_until="domcontentloaded")
        await shine_helpers.sign_in(page, board=False)
        await page.goto(f"{BASE}/result/{AID}", wait_until="domcontentloaded")
        await page.wait_for_selector(T("a2-tag-card-0"), timeout=60000)
        await shot(page, "z01_tag_cards", "a2-tag-card-0", 330)
        await page.click(T("a2-nav-performance"))
        await page.wait_for_selector(T("a2-tag-table-topic"), timeout=20000)
        await shot(page, "z02_tag_table", "a2-block-tags-topic")
        await page.click(T("a2-nav-qs"))
        await page.wait_for_selector(T("a2-qs-tags-1"), timeout=20000)
        await shot(page, "z03_tag_chips", "a2-block-qs")
        await page.click(T("a2-qs-card-3"))
        await page.wait_for_selector(T("tag-jee-0"), timeout=20000)
        await shot(page, "z04_tag_jee", "tag-jee-0", 190)
        await ctx.close()
        await b.close()
    print("taken", taken, "page errors", errors[:3])


asyncio.run(main())
