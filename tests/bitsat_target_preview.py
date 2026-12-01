# BITSAT card, "Neeli Bijli": three new looks for the target where the arrow lands, drawn IN THE BROWSER only (the
# app's own target is swapped for each, nothing in the app changes), arrow standing in it (reduced motion), stacked
# one under the other for the owner to choose on a phone.
# READ-ONLY: TEST account 9000004282 only; every non-GET under /api/jl outside /auth is stopped (418) and listed.
import asyncio, os
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/bitsat_targets"
PHONE, PIN = "9000004282", "4282"

OPEN = '<svg width="88" height="88" viewBox="0 0 88 88" xmlns="http://www.w3.org/2000/svg">'
TARGETS = {
    "A. Lock-on: fighter jet ka nishaana": OPEN + """
<defs><radialGradient id="tA" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#22D3EE" stop-opacity="0.55"/>
<stop offset="0.6" stop-color="#22D3EE" stop-opacity="0.12"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient></defs>
<circle cx="44" cy="44" r="44" fill="url(#tA)"/>
<circle cx="44" cy="44" r="33" fill="none" stroke="#7DF3FF" stroke-width="2.2" stroke-dasharray="38.8 13" stroke-dashoffset="45.3" stroke-linecap="round"/>
<circle cx="44" cy="44" r="23" fill="#06305A" fill-opacity="0.85" stroke="#22D3EE" stroke-width="2"/>
<circle cx="44" cy="44" r="13" fill="none" stroke="#DDFBFF" stroke-width="1.4" stroke-opacity="0.9"/>
<g stroke="#DDFBFF" stroke-width="2" stroke-linecap="round"><line x1="44" y1="4" x2="44" y2="16"/><line x1="44" y1="72" x2="44" y2="84"/>
<line x1="4" y1="44" x2="16" y2="44"/><line x1="72" y1="44" x2="84" y2="44"/></g>
<g fill="none" stroke="#7DF3FF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
<path d="M8 20 V8 H20"/><path d="M68 8 H80 V20"/><path d="M80 68 V80 H68"/><path d="M20 80 H8 V68"/></g>
<path d="M44 37 L51 44 L44 51 L37 44 Z" fill="#7DF3FF"/><circle cx="44" cy="44" r="2.6" fill="#FFFFFF"/></svg>""",
    "B. Olympic: asli teerandazi ka board": OPEN + """
<defs><radialGradient id="tB" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.5"/>
<stop offset="0.45" stop-color="#FFFFFF" stop-opacity="0.04"/><stop offset="1" stop-color="#000000" stop-opacity="0.32"/></radialGradient></defs>
<circle cx="46.5" cy="47.5" r="41" fill="#000000" fill-opacity="0.38"/>
<circle cx="44" cy="44" r="42" fill="#F4F7FB" stroke="#DDFBFF" stroke-width="1.5"/>
<circle cx="44" cy="44" r="38" fill="none" stroke="#15181E" stroke-opacity="0.22" stroke-width="0.8"/>
<circle cx="44" cy="44" r="34" fill="#15181E"/><circle cx="44" cy="44" r="30" fill="none" stroke="#FFFFFF" stroke-opacity="0.28" stroke-width="0.8"/>
<circle cx="44" cy="44" r="26" fill="#1E9FE8"/><circle cx="44" cy="44" r="22" fill="none" stroke="#FFFFFF" stroke-opacity="0.3" stroke-width="0.8"/>
<circle cx="44" cy="44" r="18" fill="#E5343D"/><circle cx="44" cy="44" r="14" fill="none" stroke="#000000" stroke-opacity="0.2" stroke-width="0.8"/>
<circle cx="44" cy="44" r="10" fill="#FFD23F"/><circle cx="44" cy="44" r="5" fill="none" stroke="#7A5C00" stroke-opacity="0.55" stroke-width="0.8"/>
<path d="M42 44 H46 M44 42 V46" stroke="#5A4500" stroke-width="1"/>
<circle cx="44" cy="44" r="42" fill="url(#tB)"/></svg>""",
    "C. Bijli Core: chamakta urja ka gola": OPEN + """
<defs><radialGradient id="tCh" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#22D3EE" stop-opacity="0.75"/>
<stop offset="0.55" stop-color="#22D3EE" stop-opacity="0.18"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient>
<radialGradient id="tCc" cx="42%" cy="38%" r="62%"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.3" stop-color="#BFF8FF"/>
<stop offset="0.7" stop-color="#22D3EE"/><stop offset="1" stop-color="#0A6EA8"/></radialGradient></defs>
<circle cx="44" cy="44" r="44" fill="url(#tCh)"/>
<ellipse cx="44" cy="44" rx="40" ry="12" fill="none" stroke="#7DF3FF" stroke-width="1.6" stroke-opacity="0.85" transform="rotate(-24 44 44)"/>
<circle cx="44" cy="44" r="21" fill="url(#tCc)"/>
<ellipse cx="44" cy="44" rx="36" ry="10" fill="none" stroke="#DDFBFF" stroke-width="1.2" stroke-opacity="0.75" transform="rotate(38 44 44)"/>
<g fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
<path d="M12 12 L18 19 L15 21 L21 28"/><path d="M78 64 L72 58 L75 56 L68 50"/><path d="M77 13 L72 20 L75 21 L70 28"/></g>
<circle cx="10" cy="62" r="1.8" fill="#7DF3FF"/><circle cx="82" cy="38" r="1.5" fill="#DDFBFF"/><circle cx="60" cy="82" r="1.4" fill="#7DF3FF"/></svg>""",
}
SWAP = """(markup) => {
  const box = document.querySelector('[data-testid="s200-bitsat-target"]');
  box.querySelector('svg').outerHTML = markup; return !!box.querySelector('svg');
}"""

async def main():
    os.makedirs(OUT, exist_ok=True)
    blocked, shots = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, reduced_motion="reduce")
        page = await ctx.new_page()
        async def jl(route):
            r = route.request
            if r.method != "GET" and "/api/jl/auth" not in r.url:
                blocked.append(f"{r.method} {r.url}")
                await route.fulfill(status=418, body="{}")
            else:
                await route.continue_()
        await page.route("**/api/jl/**", jl)
        await page.goto(BASE)
        await page.wait_for_selector('[data-testid="entry-phone-input"]', timeout=90000)
        await page.fill('[data-testid="entry-phone-input"]', PHONE)
        await page.fill('[data-testid="entry-pin-input"]', PIN)
        await page.wait_for_selector('[data-testid="entry-continue-button"]:not([aria-disabled="true"])', timeout=45000)
        await page.click('[data-testid="entry-continue-button"]')
        await page.wait_for_selector('[data-testid="home-tile-score200"]', timeout=60000)
        await page.click('[data-testid="home-tile-score200"]')
        await page.wait_for_selector('[data-testid="s200-bitsat-title"]', timeout=45000)
        card = page.locator('[data-testid="s200-bitsat"]')
        await card.scroll_into_view_if_needed()
        await page.wait_for_timeout(2500)
        await page.screenshot(path=f"{OUT}/page_neeli_bijli.png")
        for i, (label, svg) in enumerate([("Abhi wala", None)] + list(TARGETS.items())):
            if svg:
                print(label, "swapped", await page.evaluate(SWAP, svg))
            await page.wait_for_timeout(500)
            bb = await card.bounding_box()
            path = f"{OUT}/card_{i}.png"
            await page.screenshot(path=path, clip={"x": 0, "y": bb["y"] - 12, "width": 390, "height": bb["height"] + 24})
            shots.append((label, path))
        # The cyan line must wrap before the target, never run under it (390 and a small 340 phone).
        for vw in (390, 340):
            await page.set_viewport_size({"width": vw, "height": 844})
            await page.wait_for_timeout(1200)
            ln = await page.locator('[data-testid="s200-bitsat-line"]').bounding_box()
            tg = await page.locator('[data-testid="s200-bitsat-target"]').bounding_box()
            txt = await page.locator('[data-testid="s200-bitsat-line"]').inner_text()
            arrow = await page.evaluate("""() => { const r = document.querySelector('[data-testid="s200-bitsat-arrow"]').getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }""")
            print(vw, "line", ln, "target", tg, "clear" if ln["x"] + ln["width"] <= tg["x"] else "OVERLAP", repr(txt), "arrow box", arrow)
            await page.screenshot(path=f"{OUT}/card_{vw}.png", clip={"x": 0, "y": (await card.bounding_box())["y"] - 12, "width": vw, "height": 240})
        await b.close()
    print("blocked writes:", blocked)
    font = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 34)
    ims = [(lab, Image.open(pth)) for lab, pth in shots[1:]]
    head, gap = 70, 18
    W = max(im.width for _, im in ims)
    H = sum(im.height + head for _, im in ims) + gap
    sheet = Image.new("RGB", (W, H), (8, 1, 3))
    d = ImageDraw.Draw(sheet)
    y = gap
    for lab, im in ims:
        d.text((32, y + 14), lab, fill=(255, 255, 255), font=font)
        sheet.paste(im, (0, y + head - 8))
        y += im.height + head
    sheet.save(f"{OUT}/nishaana_teen_options.png")
    print("sheet", sheet.size)

asyncio.run(main())
