# Phase 16 visual helpers: WCAG contrast of rendered pixels for buttons and typed input text.
import io, re
from PIL import Image

def lum(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])

def cr(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)

def rgb(s):
    return tuple(int(float(v)) for v in re.findall(r"[\d.]+", s)[:3])

BTN_JS = """el => { const r=el.getBoundingClientRect();
 const ts=[...el.querySelectorAll('div')].filter(d=>d.childElementCount===0 && d.textContent.trim() && getComputedStyle(d).opacity!=='0');
 const t=ts[0]; const tr=t?t.getBoundingClientRect():r; const face=el.firstElementChild?getComputedStyle(el.firstElementChild):getComputedStyle(el); const cs=getComputedStyle(el);
 return {r:[r.left,r.top,r.width,r.height], tr:[tr.left,tr.top,tr.width,tr.height], txt:(t?t.textContent:el.textContent).slice(0,24), color:t?getComputedStyle(t).color:cs.color,
  dis:el.getAttribute('aria-disabled'), faceBg:face.backgroundColor, faceBorder:face.borderColor+'/'+face.borderWidth, shadow:(face.boxShadow||'').slice(0,40), op:face.opacity, selfBg:cs.backgroundColor, selfBorder:cs.borderColor+'/'+cs.borderWidth, selfShadow:(cs.boxShadow||'').slice(0,40)} }"""

async def btn(page, tid, label=""):
    loc = page.locator(f'[data-testid="{tid}"]').first
    if await loc.count() == 0:
        print(f"  {tid}: NOT FOUND"); return None
    await loc.scroll_into_view_if_needed(); await page.wait_for_timeout(500)
    i = await loc.evaluate(BTN_JS)
    im = Image.open(io.BytesIO(await page.screenshot(type="png"))).convert("RGB")
    W, H = im.size
    lc = rgb(i["color"])
    x, y, w, h = i["tr"]
    pts = [(x - 4, y + h * 0.3), (x - 4, y + h * 0.7), (x + w + 4, y + h * 0.3), (x + w + 4, y + h * 0.7), (x + w / 2, y - 2), (x + w / 2, y + h + 2)]
    px = [im.getpixel((int(a), int(b))) for a, b in pts if 0 <= a < W and 0 <= b < H]
    mn = min(cr(lc, p) for p in px) if px else 0
    print(f"  {label}{tid} '{i['txt']}' aria-dis={i['dis']} label={i['color']} bgpx={px[:3]} labelContrast(min)={mn:.2f} | face={i['faceBg']} {i['faceBorder']} sh={i['shadow']} op={i['op']} | self={i['selfBg']} {i['selfBorder']} sh={i['selfShadow']}")
    return mn

async def typed(page, tid, label=""):
    loc = page.locator(f'[data-testid="{tid}"]').first
    if await loc.count() == 0:
        print(f"  {tid}: NOT FOUND"); return None
    info = await loc.evaluate("""el => { const r=el.getBoundingClientRect(); const cs=getComputedStyle(el); const top=document.elementFromPoint(r.left+20, r.top+r.height/2);
      return {r:[r.left,r.top,r.width,r.height], color:cs.color, pos:cs.position, top: top===el, topTag: top? top.tagName+'.'+(top.getAttribute('data-testid')||''):null} }""")
    im = Image.open(io.BytesIO(await page.screenshot(type="png"))).convert("RGB")
    x, y, w, h = info["r"]
    bg = im.getpixel((int(x + w - 8), int(y + h / 2)))
    bc, best = 0, None
    for xx in range(int(x + 4), int(x + w * 0.55)):
        for yy in range(int(y + h * 0.25), int(y + h * 0.75), 2):
            p = im.getpixel((xx, yy)); c = cr(p, bg)
            if c > bc: bc, best = c, p
    print(f"  {label}{tid}: css={info['color']} pos={info['pos']} inputOnTop={info['top']} ({info['topTag']}) bg={bg} textpx={best} contrast={bc:.2f} cssVsBg={cr(rgb(info['color']), bg):.2f}")
    return bc

async def setup(page, U, theme, tok):
    await page.goto(U)
    tokjs = f"localStorage.setItem('wc_session_token', JSON.stringify('{tok}'));" if tok else "localStorage.removeItem('wc_session_token');"
    await page.evaluate(f"() => {{ localStorage.setItem('witcards.look', '\"{theme}\"'); localStorage.setItem('witcards.exam', '\"JEE\"'); {tokjs} }}")
