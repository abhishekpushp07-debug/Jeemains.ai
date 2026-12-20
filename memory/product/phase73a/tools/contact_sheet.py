"""Phase 73a contact sheet: the icon at 48/96/192/512 on light and dark, the adaptive icon under circle, squircle and
rounded-square masks (with the 66 dp safe zone), the themed monochrome icon and the web favicons."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

I = "/app/frontend/assets/images/"
P = "/app/frontend/public/"
OUT = "/app/memory/product/phase73a/shots/icon_contact_sheet.jpg"
LIGHT, DARK = (242, 242, 247), (18, 18, 20)
try:
    F = ImageFont.truetype("/app/frontend/assets/fonts/Geist-500.ttf", 18)
    FS = ImageFont.truetype("/app/frontend/assets/fonts/Geist-500.ttf", 14)
except Exception:
    F = FS = ImageFont.load_default()

icon = Image.open(I + "icon.png").convert("RGB")
bg = Image.open(I + "adaptive-bg.png").convert("RGBA")
fg = Image.open(I + "adaptive-icon.png").convert("RGBA")
mono = Image.open(I + "adaptive-mono.png").convert("RGBA")


def mask(kind, s, ss=4):
    S = s * ss
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    if kind == "circle":
        d.ellipse((0, 0, S - 1, S - 1), fill=255)
    elif kind == "rounded":
        d.rounded_rectangle((0, 0, S - 1, S - 1), radius=S * 0.16, fill=255)
    elif kind == "ios":
        d.rounded_rectangle((0, 0, S - 1, S - 1), radius=S * 0.2237, fill=255)
    else:  # squircle |x|^5 + |y|^5 <= 1
        y, x = np.mgrid[:S, :S]
        u, v = (x - S / 2) / (S / 2), (y - S / 2) / (S / 2)
        m = Image.fromarray(((np.abs(u) ** 5 + np.abs(v) ** 5) <= 1).astype(np.uint8) * 255)
    return m.resize((s, s), Image.LANCZOS)


def masked(img, kind, s):
    out = img.convert("RGBA").resize((s, s), Image.LANCZOS)
    out.putalpha(mask(kind, s))
    return out


def adaptive(s, layer=None):
    """Android: 108 dp layers, the launcher shows the central 72 dp."""
    full = Image.alpha_composite(bg, fg) if layer is None else layer
    c = 512 * 72 / 108
    o = (512 - c) / 2
    return full.crop((round(o), round(o), round(o + c), round(o + c))).resize((s, s), Image.LANCZOS)


W, H = 1500, 1890
sheet = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(sheet)
d.text((24, 16), "Wit Cards: Phase 73a icon set (from the approved master art)", font=F, fill=(20, 20, 30))

# Rows 1-2: the icon (launcher rounded corners) at 48/96/192/512 on light and dark, plus the favicons.
y = 56
for name, col in (("light launcher", LIGHT), ("dark launcher", DARK)):
    d.rectangle((16, y, W - 16, y + 560), fill=col)
    d.text((32, y + 10), f"App icon on {name}: 48, 96, 192, 512 px", font=FS, fill=(90, 90, 100) if col == LIGHT else (200, 200, 210))
    x = 32
    for s in (48, 96, 192, 512):
        sheet.paste(masked(icon, "ios", s), (x, y + 36 + (512 - s)), masked(icon, "ios", s))
        x += s + 40
    # favicons at real size (a browser tab strip)
    fx = x + 10
    d.rounded_rectangle((fx, y + 440, fx + 190, y + 500), radius=10, fill=(255, 255, 255) if col == LIGHT else (52, 53, 60))
    for k, (f, s) in enumerate(((P + "favicon-32.png", 32), (I + "favicon.png", 48))):
        im = Image.open(f).convert("RGBA")
        sheet.paste(im, (fx + 14 + k * 60, y + 470 - s // 2), im)
    d.text((fx, y + 510), "favicon 32 / 48", font=FS, fill=(90, 90, 100) if col == LIGHT else (200, 200, 210))
    y += 580

# Row 3: adaptive icon under circle, squircle, rounded square (light + dark), and the safe-zone proof.
d.text((24, y), "Android adaptive icon (background + foreground), 192 px, under the launcher masks", font=FS, fill=(40, 40, 50))
y += 28
x = 24
for col in (LIGHT, DARK):
    d.rectangle((x, y, x + 680, y + 240), fill=col)
    for k, kind in enumerate(("circle", "squircle", "rounded")):
        a = adaptive(192)
        a.putalpha(mask(kind, 192))
        sheet.paste(a, (x + 20 + k * 220, y + 24), a)
        d.text((x + 20 + k * 220, y + 218), kind if kind != "rounded" else "rounded square", font=FS, fill=(90, 90, 100) if col == LIGHT else (200, 200, 210))
    x += 700
y += 260
# safe-zone proof: the full 108 dp layer, the 72 dp visible viewport (blue) and the 66 dp safe circle (red)
proof = Image.alpha_composite(bg, fg).resize((300, 300), Image.LANCZOS).convert("RGB")
pd = ImageDraw.Draw(proof)
v = 300 * 72 / 108
pd.rectangle(((300 - v) / 2, (300 - v) / 2, (300 + v) / 2, (300 + v) / 2), outline=(80, 160, 255), width=2)
sz = 300 * 66 / 108
pd.ellipse(((300 - sz) / 2, (300 - sz) / 2, (300 + sz) / 2, (300 + sz) / 2), outline=(255, 70, 70), width=2)
sheet.paste(proof, (24, y))
fgp = fg.resize((300, 300), Image.LANCZOS)
chk = Image.new("RGBA", (300, 300), (200, 200, 200, 255))
cd = ImageDraw.Draw(chk)
for i in range(0, 300, 20):
    for j in range(0, 300, 20):
        if (i + j) // 20 % 2:
            cd.rectangle((i, j, i + 19, j + 19), fill=(235, 235, 235, 255))
chk = Image.alpha_composite(chk, fgp)
ImageDraw.Draw(chk).ellipse(((300 - sz) / 2, (300 - sz) / 2, (300 + sz) / 2, (300 + sz) / 2), outline=(255, 70, 70, 255), width=2)
sheet.paste(chk.convert("RGB"), (344, y))
d.text((24, y + 306), "full 108 dp layer: blue = visible 72 dp, red = 66 dp safe zone", font=FS, fill=(40, 40, 50))
d.text((344, y + 324), "foreground alone (transparent), orb inside the safe zone", font=FS, fill=(40, 40, 50))

# Monochrome themed icon (Android 13+ tints it with the wallpaper colours).
mx = 700
d.text((mx, y - 2), "Monochrome themed icon (system-tinted), 192 px", font=FS, fill=(40, 40, 50))
for k, (back, tint) in enumerate((((216, 228, 255), (27, 58, 107)), ((40, 52, 74), (214, 226, 255)))):
    layer = Image.new("RGBA", (512, 512), back + (255,))
    t = Image.new("RGBA", mono.size, tint + (255,))
    t.putalpha(mono.getchannel("A"))
    layer.alpha_composite(t.resize((512, 512), Image.LANCZOS))
    a = adaptive(192, layer)
    a.putalpha(mask("circle", 192))
    sheet.paste(a, (mx + k * 220, y + 26), a)
sheet.save(OUT, quality=90)
print(OUT)
