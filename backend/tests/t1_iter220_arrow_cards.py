# T1 iteration 220: find the arrow-sequence grid cards (wcf-87c791bc0afd5d61, wcf-875f61ddab2c964f) and test in the browser whether they wrap at 87 px
import asyncio, os, json, requests
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
IDS = {"wcf-87c791bc0afd5d61", "wcf-875f61ddab2c964f"}; found = []; p = pages = 1
while p <= pages:
    j = requests.get(f"{BASE}/api/rf/cards", params={"exam": "NEET", "subject": "Biology", "page": p, "limit": 200}, timeout=60, headers={"X-WC-Build": "1", "X-WC-Type": "neet"}).json(); pages = j["pages"]
    found += [c for c in (j.get("cards") or j.get("items") or []) if c["id"] in IDS]; p += 1
for c in found: print(c["id"], c.get("chapter"), c.get("topic"), c["diagram"].get("kind"), c["options"], (c.get("prompt") or c.get("question") or "")[:90])
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); page = await b.new_page(viewport={"width": 340, "height": 720})
        await page.goto(BASE); await page.wait_for_timeout(6000)
        r = await page.evaluate("""async (opts) => { await document.fonts.ready; return opts.map(o => { const d = document.createElement('div');
          d.style.cssText = 'position:absolute;width:87px;font:600 14px Figtree-600;line-height:20px;white-space:pre-wrap;overflow-wrap:break-word;word-break:normal';
          d.textContent = o; document.body.appendChild(d); const h = d.getBoundingClientRect().height; const s = d.scrollWidth; d.remove(); return [o, h, s]; }); }""", [o for c in found for o in c["options"]])
        print("rendered at 87 px, 14 px (height 20 = one line):", r)
        await b.close()
asyncio.run(main())
