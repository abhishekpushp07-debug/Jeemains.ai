"""Phase 75 polish proof sheets: 300% header crops (dark navy / light pearl) before vs after, the letters-to-swoosh band
before vs after, and the real in-app 3x captures. Before = the shipped first-matte files (kept in /tmp/p75pol/before_*)."""
import numpy as np
from PIL import Image, ImageDraw
OUT = "/app/memory/product/phase75/shots/polish"
import os; os.makedirs(OUT, exist_ok=True)
real = {k: Image.open(f"/tmp/p75pol/shots/real_{k}.png").convert("RGB") for k in ("dark", "light")}
bg = {k: np.asarray(real[k])[3, 3].astype(float) for k in real}          # the header glass right behind the logo
print({k: v.astype(int).tolist() for k, v in bg.items()})
before = Image.open("/tmp/p75pol/before_pb/wordmark-header.png").convert("RGBA")
after = Image.open("/app/frontend/public/brand/wordmark-header.png").convert("RGBA")


def comp(img, col, z):
    a = np.asarray(img).astype(float) / 255
    c = a[..., :3] * 255 * a[..., 3:4] + col * (1 - a[..., 3:4])
    im = Image.fromarray(c.clip(0, 255).astype(np.uint8))
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def label(im, text, dark):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 * len(text) + 10, 16), fill=(0, 0, 0) if not dark else (255, 255, 255))
    d.text((5, 2), text, fill=(255, 255, 255) if not dark else (0, 0, 0)); return im


for k in ("dark", "light"):
    b3, a3 = comp(before, bg[k], 3), comp(after, bg[k], 3)          # 323x108 @3x file shown at 300% (969x324)
    sheet = Image.new("RGB", (b3.width, b3.height * 2 + 6), (128, 128, 128))
    sheet.paste(label(b3, f"BEFORE  {k}  300%", k == "dark"), (0, 0)); sheet.paste(label(a3, f"AFTER  {k}  300%", k == "dark"), (0, b3.height + 6))
    sheet.save(f"{OUT}/header_300pct_{k}_before_after.png", optimize=True)
    a3.save(f"{OUT}/header_300pct_{k}_after.png", optimize=True)
# the band: bottoms of c-a-r-d .. swoosh, header @3x file, 600%
x0, y0, x1, y1 = 112, 56, 300, 96
rows = []
for k in ("dark", "light"):
    for tag, img in (("BEFORE", before), ("AFTER", after)):
        rows.append(label(comp(img.crop((x0, y0, x1, y1)), bg[k], 6), f"{tag}  {k}  band c-a-r-d / swoosh  600%", k == "dark"))
sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows) + 6 * 3), (128, 128, 128))
y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 6
sheet.save(f"{OUT}/band_before_after_600pct.png", optimize=True)
# real in-app captures (DPR 3 = 300%)
for k in real: real[k].save(f"{OUT}/inapp_home_logo_390_{k}_dpr3.png", optimize=True)
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(f"{OUT}/{f}"))
