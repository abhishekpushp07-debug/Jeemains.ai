# Pocket 5 (plan.md, Phase 1): a page on the owner's preview only, with the screenshots the website asked for, each to be
# saved from the phone. Read only: nothing is written. Checks the page at 390 and 340, every picture, and that nothing
# else can be read through it.   python3 tests/preview_shots_check.py
import asyncio, os, sys
import urllib.request, urllib.error
from playwright.async_api import async_playwright

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
PAGE = f"{BASE}/api/preview/shots"
DIR = "/app/plan/screens_for_website_5dec"
OK, BAD = [], []


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info else ""), flush=True)


def get(url):  # as a phone's browser: the preview's edge refuses Python's own name (403, "error code: 1010")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.headers.get("content-type", ""), r.headers.get("cache-control", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("content-type", ""), "", e.read()


async def main():
    files = sorted(f for f in os.listdir(DIR) if f.endswith((".jpeg", ".png")))
    status, kind, cache, body = get(PAGE)
    html = body.decode("utf-8", "replace")
    check("the page opens on the preview", status == 200 and kind.startswith("text/html"), (status, kind))
    check("the page is never kept by a browser or a proxy", "no-store" in cache, cache)
    check("every screenshot of the folder is on the page", all(f'/api/preview/shots/{f}"' in html for f in files), [f for f in files if f not in html])
    check("it says these are the preview's pictures, not a real phone's", "asli phone ki nahi" in html)
    for f in files:
        s, k, c, b = get(f"{PAGE}/{f}")
        check(f"picture {f}", s == 200 and k.startswith("image/") and b == open(f"{DIR}/{f}", "rb").read() and "no-store" in c, (s, k, len(b)))
    for bad in ("..%2Fbackend%2Fserver.py", "server.py", "nope.jpeg", "..", "%2E%2E%2Fmemory%2Ftest_credentials.md", "A.JPEG", "x.svg"):
        s, _, _, b = get(f"{PAGE}/{bad}")
        check(f"nothing else is read: {bad}", s == 404 and b"import" not in b and b"PIN" not in b, s)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for width in (390, 340):
            page = await (await br.new_context(viewport={"width": width, "height": 844})).new_page()
            await page.goto(PAGE, wait_until="domcontentloaded", timeout=90000)
            await page.wait_for_load_state("load", timeout=90000)
            for _ in range(60):  # the pictures load as they come on the screen: scroll to the end, then wait for every one
                await page.mouse.wheel(0, 700)
                await asyncio.sleep(0.2)
            await page.wait_for_function("() => [...document.images].every(i => i.complete)", timeout=60000)
            sizes = await page.evaluate("() => [...document.images].map(i => [i.complete, i.naturalWidth, i.getBoundingClientRect().right])")
            check(f"{width}: every picture loads", len(sizes) == len(files) and all(c and n > 0 for c, n, _ in sizes), sizes[:3])
            check(f"{width}: no picture past the screen's side", all(r <= width + 0.5 for _, _, r in sizes))
            check(f"{width}: the page does not scroll sideways", await page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"))
            links = await page.evaluate("() => [...document.querySelectorAll('a[download]')].map(a => a.getAttribute('href'))")
            check(f"{width}: a Save link under each picture", len(links) == len(files), len(links))
            await page.screenshot(path=f"/tmp/preview_shots_{width}.jpeg", type="jpeg", quality=40)
        await br.close()
    print(f"\n{len(OK)} passed, {len(BAD)} failed", flush=True)

asyncio.run(main())
