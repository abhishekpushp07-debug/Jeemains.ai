# UI iter68: fee big tiles not truncated + fees tab fits card (in-place + story), 340x720 and 390x844
import asyncio, os, json, sys
from dotenv import load_dotenv
from playwright.async_api import async_playwright
load_dotenv('/app/frontend/.env')
URL = os.environ['EXPO_PACKAGER_PROXY_URL'].rstrip('/')
IDS = ["siksha-o-anusandhan-bhubaneswar-medical", "amrita-vishwa-vidyapeetham-coimbatore-medical",
       "christian-medical-college-vellore", "madras-medical-college-and-government-general-hospital-chenn", "aiims-delhi-new-delhi"]
SIZES = [(340, 720), (390, 844)]
MEASURE = """() => {
  const all = [...document.querySelectorAll('[data-testid="college-lead-big"]')].filter(e => e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().left >= -2 && e.getBoundingClientRect().left < window.innerWidth);
  const big = all[0]; if (!big) return {err: 'no lead-big'};
  const tiles = [...big.children].map(t => {
    const r = t.getBoundingClientRect();
    const v = t.children[0], l = t.children[1];
    return {value: v.textContent, label: l && l.textContent, trunc: v.scrollWidth > v.clientWidth + 1, fs: getComputedStyle(v).fontSize, top: Math.round(r.top), w: Math.round(r.width)};
  });
  // container: nearest ancestor with overflow hidden smaller than the viewport
  let c = big.parentElement;
  while (c && !(getComputedStyle(c).overflow.includes('hidden') && c.getBoundingClientRect().height < window.innerHeight)) c = c.parentElement;
  const cr = c ? c.getBoundingClientRect() : {top: 0, bottom: window.innerHeight};
  const wrap = big.parentElement;  // LeadBody wrap
  let page = wrap; for (let i = 0; i < 3 && page.parentElement; i++) page = page.parentElement;
  const texts = [...page.querySelectorAll('div,span')].filter(e => e.children.length === 0 && e.textContent.trim() && e.getBoundingClientRect().height > 0);
  const below = texts.filter(e => e.getBoundingClientRect().bottom > cr.bottom + 1).map(e => e.textContent.slice(0, 40));
  const ell = texts.filter(e => e.textContent.trim().endsWith('…') || (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).textOverflow === 'ellipsis')).map(e => e.textContent.slice(0, 40));
  const head = document.querySelector('[data-testid="college-lead-headline"]');
  return {tiles, container: [Math.round(cr.top), Math.round(cr.bottom)], wrapBottom: Math.round(wrap.getBoundingClientRect().bottom), below, ell, headline: head && head.textContent,
          lines: [...document.querySelectorAll('[data-testid^="college-lead-line-"]')].map(e => e.textContent)};
}"""

async def inplace(page, cid, w, h):
    await page.goto(f"{URL}/colleges/{cid}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="college-section-fees"]', timeout=40000)
    await page.click('[data-testid="college-section-fees"]', force=True)
    await page.wait_for_selector('[data-testid="college-lead-big"]', timeout=30000)
    await page.wait_for_timeout(1500)
    return await page.evaluate(MEASURE)

async def story(page, cid, w, h):
    await page.goto(f"{URL}/colleges/story/{cid}", wait_until="domcontentloaded")
    await page.wait_for_selector('[data-testid="college-story-tap"]', timeout=40000)
    await page.wait_for_timeout(1200)
    try:
        await page.click('[data-testid="college-story-pause"]', force=True, timeout=3000)
    except Exception:
        pass
    for _ in range(60):
        topic = await page.evaluate("""() => { const e = document.querySelector('[data-testid=college-story-tap] [data-testid^=college-story-topic-]'); return e && e.getAttribute('data-testid'); }""")
        if topic == 'college-story-topic-fees':
            break
        await page.mouse.click(w - 40, h / 2)
        await page.wait_for_timeout(350)
    else:
        return {"err": f"fees topic not reached (last {topic})"}
    await page.wait_for_selector('[data-testid="college-lead-big"]', timeout=20000)
    await page.wait_for_timeout(1500)
    return await page.evaluate(MEASURE)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for (w, h) in SIZES:
            ctx = await b.new_context(viewport={"width": w, "height": h})
            await ctx.add_init_script("localStorage.setItem('witcards.exam', JSON.stringify('NEET'))")
            page = await ctx.new_page()
            for cid in IDS:
                for mode, fn in (("inplace", inplace), ("story", story)):
                    try:
                        r = await fn(page, cid, w, h)
                        bad = r.get('err') or any(t['trunc'] for t in r['tiles']) or r['below'] or r['ell']
                        print(f"{'FAIL' if bad else 'PASS'} {w}x{h} {mode:7} {cid[:40]}: {json.dumps(r, ensure_ascii=False)[:900]}")
                        await page.screenshot(path=f"/app/tests/shots_iter68/fees_{w}_{mode}_{cid[:20]}.jpeg", quality=40)
                    except Exception as e:
                        print(f"ERROR {w}x{h} {mode} {cid}: {e}")
            await ctx.close()
        await b.close()

os.makedirs('/app/tests/shots_iter68', exist_ok=True)
asyncio.run(main())
