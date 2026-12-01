# BITSAT card colours on the Score 200 page: the chosen "Shaahi Baingani" (what the app has) next to the other two
# options, "Neeli Bijli" and "Panna", repainted IN THE BROWSER only (no app change), for the owner to see side by side.
# READ-ONLY: TEST account 9000004282 only; every non-GET under /api/jl outside /auth is stopped (418) and listed.
import asyncio, os, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

def env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")
BASE = env("EXPO_PUBLIC_BACKEND_URL")
OUT = "/tmp/bitsat_looks"
PHONE, PIN = "9000004282", "4282"

ROYAL = {"night": "#13051F", "deep": "#3B0E66", "mid": "#6A27C9", "bright": "#A35BFF", "gold": "#FFCF5C", "light": "#EBDDFF",
         "ink": "#1F0838", "line": "rgba(196,150,255,0.45)"}
OTHERS = {
    "neeli_bijli": {"night": "#020C1A", "deep": "#06305A", "mid": "#0A6EA8", "bright": "#22D3EE", "gold": "#7DF3FF", "light": "#DDFBFF",
                    "ink": "#021826", "line": "rgba(34,211,238,0.45)"},
    "panna": {"night": "#021410", "deep": "#064E3B", "mid": "#0E8A63", "bright": "#34D399", "gold": "#FFCF5C", "light": "#D8FBEA",
              "ink": "#062016", "line": "rgba(52,211,153,0.45)"},
}
REPAINT = """([from, to]) => {
  const probe = document.createElement('div'); document.body.appendChild(probe);
  const norm = v => { probe.style.color = ''; probe.style.color = v; return getComputedStyle(probe).color; };
  const map = {}; Object.keys(from).forEach(k => { map[norm(from[k])] = to[k]; });
  const card = document.querySelector('[data-testid="s200-bitsat"]'); let n = 0;
  card.querySelectorAll('*').forEach(el => {
    ['fill', 'stroke', 'stop-color'].forEach(a => { const v = el.getAttribute(a); if (v && map[norm(v)]) { el.setAttribute(a, map[norm(v)]); n++; } });
    const cs = getComputedStyle(el);
    [['backgroundColor', 'background-color'], ['color', 'color'], ['borderTopColor', 'border-color']].forEach(([p, css]) => {
      const to = map[cs[p]]; if (to) { el.style.setProperty(css, to, 'important'); n++; } });
  });
  probe.remove(); return n;
}"""

async def main():
    os.makedirs(OUT, exist_ok=True)
    blocked = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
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
        await page.wait_for_timeout(2500)
        card = page.locator('[data-testid="s200-bitsat"]')
        await card.scroll_into_view_if_needed()
        await page.wait_for_timeout(600)
        await page.screenshot(path=f"{OUT}/page_shaahi_baingani.png")
        # The strike's moment: wait for the arrow to stand in the target so all three show the same frame.
        shots = {}
        async def snap(name):
            await page.wait_for_timeout(1500)
            bb = await card.bounding_box()
            path = f"{OUT}/card_{name}.png"
            await page.screenshot(path=path, clip={"x": 0, "y": bb["y"] - 14, "width": 390, "height": bb["height"] + 28})
            shots[name] = path
        await snap("shaahi_baingani")
        cur = ROYAL
        for name, look in OTHERS.items():
            n = await page.evaluate(REPAINT, [cur, look])
            print(name, "repainted", n)
            cur = look
            await snap(name)
        await b.close()
    print("blocked writes:", blocked)
    # One picture: the three cards side by side, each with its name.
    labels = {"shaahi_baingani": "1. Shaahi Baingani  (chuna gaya)", "neeli_bijli": "2. Neeli Bijli", "panna": "3. Panna"}
    ims = [Image.open(shots[k]) for k in labels]
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 30)
    except Exception:
        font = ImageFont.load_default()
    gap, head = 24, 64
    W = sum(i.width for i in ims) + gap * (len(ims) + 1)
    H = max(i.height for i in ims) + head + gap
    sheet = Image.new("RGB", (W, H), (8, 1, 3))
    d = ImageDraw.Draw(sheet)
    x = gap
    for (k, lab), im in zip(labels.items(), ims):
        d.text((x + 8, 18), lab, fill=(255, 255, 255), font=font)
        sheet.paste(im, (x, head))
        x += im.width + gap
    sheet.save(f"{OUT}/teeno_rang.png")
    print("sheet", sheet.size)

asyncio.run(main())
