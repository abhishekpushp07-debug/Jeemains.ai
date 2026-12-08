# Stories 2.0 Phase 2: owner page 'Coming-soon pictures', every owner answer given IN THE BROWSER (no real sign-in, nothing saved).
# Checks: each of the three shows its current picture; Upload without a file / with a wrong type is stopped on the page;
# Upload sends the file itself with its type; the new picture is shown; 'Use the earlier picture' only when there is one
# and it asks for it; a refusal from our server is shown and the button comes back; no sideways scroll at 390/340.
import asyncio, io
from PIL import Image
from playwright.async_api import async_playwright
BASE = [l.split("=", 1)[1].strip().rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
tid = lambda t: f'[data-testid="{t}"]'
OK, BAD, puts, errs, real = [], [], [], [], []
def check(n, c, info=""):
    (OK if c else BAD).append(n); print(("PASS " if c else "FAIL ") + n + (f"  [{str(info)[:240]}]" if info else ""), flush=True)
ITEMS = [{"id": i, "name": n, "state": s} for i, n, s in (("friends", "Friends", "live"), ("pyq", "JEE PYQs", "live"), ("bitsat", "BITSAT", "live"),
         ("bloodline", "Bloodline", "live"), ("wingfire", "Wing Fire", "live"), ("chapters", "Chapter-wise", "live"),
         ("comedk", "COMEDK Mocks", "soon"), ("wb", "WB Mocks", "soon"), ("advanced", "JEE Advanced Mock", "soon"))]
D = {"date": None, "source": None, "by": None, "at": None}
DATES = {"comedk": D, "wb": D, "advanced": D}
def png():
    out = io.BytesIO(); Image.new("RGB", (900, 700), (200, 80, 120)).save(out, "PNG"); return out.getvalue()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        for W in (390, 340):
            ctx = await b.new_context(viewport={"width": W, "height": 844})
            art = {"comedk": {"sha": "c0c0c0c0c0c0c0c0", "at": "2026-12-01T10:00:00+00:00", "by": None, "size": 22884, "earlier": False},
                   "wb": {"sha": "b0b0b0b0b0b0b0b0", "at": None, "by": None, "size": 57300, "earlier": False},
                   "advanced": {"sha": "a0a0a0a0a0a0a0a0", "at": None, "by": None, "size": 30000, "earlier": False}}
            pics = []
            async def owner(route):
                r = route.request
                if r.url.endswith("/owner/stories/data") and r.method == "GET":
                    await route.fulfill(json={"who": "te***@test", "version": "x", "items": ITEMS, "defaults": ITEMS, "updated_at": None, "updated_by": None, "dates": DATES, "cards": [], "art": art})
                elif "/owner/stories/art/" in r.url and r.method == "PUT":
                    sid = r.url.split("/owner/stories/art/")[1].split("/")[0]
                    puts.append((r.url.split("/owner/stories/")[1], r.headers.get("content-type"), len(r.post_data_buffer or b"")))
                    if sid == "advanced":
                        await route.fulfill(status=422, json={"detail": "That picture has too much fine detail to fit in 64 KB. Try a simpler one."})
                        return
                    if r.url.endswith("/previous"):
                        art[sid] = {**art[sid], "sha": "1111111111111111", "earlier": True}
                    else:
                        art[sid] = {**art[sid], "sha": "9999999999999999", "at": "2026-12-08T10:00:00+00:00", "by": "te***@test", "earlier": True}
                    await route.fulfill(json={"who": "te***@test", "dates": DATES, "cards": [], "art": art})
                elif r.url.endswith("/owner/stories/taps") and r.method == "GET":
                    await route.fulfill(json={"from": "2026-11-25", "to": "2026-12-08", "stories": [], "days": [], "cards": {}})
                elif r.url.split("?")[0].endswith("/owner/stories"):
                    await route.continue_()
                else:
                    real.append(f"{r.method} {r.url}"); await route.fulfill(status=418, json={})
            async def picture(route):
                pics.append(route.request.url.split("/art/")[1]); await route.fulfill(body=png(), content_type="image/png")
            await ctx.route("**/api/owner/**", owner)
            await ctx.route("**/api/app/stories/art/**", picture)
            page = await ctx.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
            await page.goto(BASE + "/api/owner/stories"); await page.wait_for_selector(tid("stories-artrow-wb"), state="visible", timeout=30000)
            await asyncio.sleep(1)
            check(f"{W}: the three pictures asked for by their version", sorted(pics) == ["advanced?v=a0a0a0a0a0a0a0a0", "comedk?v=c0c0c0c0c0c0c0c0", "wb?v=b0b0b0b0b0b0b0b0"], pics)
            check(f"{W}: 'earlier' off when there is none", await page.is_disabled(tid("stories-art-previous-wb")))
            await page.click(tid("stories-art-upload-wb"))
            check(f"{W}: Upload without a file is stopped on the page", "Pick a picture" in await page.inner_text(tid("stories-art-note-wb")) and not puts)
            await page.set_input_files(tid("stories-art-file-wb"), files=[{"name": "x.gif", "mimeType": "image/gif", "buffer": b"GIF89a"}])
            await page.click(tid("stories-art-upload-wb"))
            check(f"{W}: a wrong type is stopped on the page", "WebP, PNG or JPEG" in await page.inner_text(tid("stories-art-note-wb")) and not puts)
            data = png()
            await page.set_input_files(tid("stories-art-file-wb"), files=[{"name": "wb.png", "mimeType": "image/png", "buffer": data}])
            await page.click(tid("stories-art-upload-wb")); await asyncio.sleep(1.2)
            check(f"{W}: Upload sends the file itself with its type", puts and puts[-1] == ("art/wb", "image/png", len(data)), puts)
            check(f"{W}: the new picture is shown and saved is said", "wb?v=9999999999999999" in pics and "Saved" in await page.inner_text(tid("stories-art-note-wb")), pics[-2:])
            check(f"{W}: 'earlier' on now", not await page.is_disabled(tid("stories-art-previous-wb")))
            await page.click(tid("stories-art-previous-wb")); await asyncio.sleep(1.2)
            check(f"{W}: 'earlier' asks for the earlier picture", puts[-1][0] == "art/wb/previous" and "wb?v=1111111111111111" in pics, puts[-1])
            await page.set_input_files(tid("stories-art-file-advanced"), files=[{"name": "a.png", "mimeType": "image/png", "buffer": data}])
            await page.click(tid("stories-art-upload-advanced")); await asyncio.sleep(1.2)
            check(f"{W}: a refusal is shown and Upload comes back", "fine detail" in await page.inner_text(tid("stories-art-note-advanced")) and not await page.is_disabled(tid("stories-art-upload-advanced")))
            sw = await page.evaluate("() => document.documentElement.scrollWidth")
            check(f"{W}: no sideways scroll", sw <= W, sw)
            await page.locator(tid("stories-art")).screenshot(path=f"/tmp/owner_art_{W}.jpeg", quality=40)
            await ctx.close(); puts.clear()
        check("no page errors / no real owner calls", not errs and not real, (errs[:2], real[:3]))
        print(f"RESULT: {len(OK)} passed, {len(BAD)} failed: {BAD}")
        await b.close()
asyncio.run(main())
