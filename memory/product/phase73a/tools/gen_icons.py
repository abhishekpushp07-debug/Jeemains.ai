"""Phase 73a: build the Wit Cards icon set from the approved master art.

Master (full-bleed): https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/4d977eafe4e9b588fc13c9a99848f71d5125a4e006df3141d02c04ed7d504a40.jpeg
Run:  curl -o /tmp/p73/full.jpg <master> && pip install imagequant && python3 gen_icons.py
Resizes are Lanczos; PNGs are quantised with libimagequant (the pngquant engine) and zlib-optimised.
"""
import os
import numpy as np
import imagequant
from PIL import Image, ImageDraw, ImageFilter

SRC = "/tmp/p73/full.jpg"
FE = "/app/frontend"
IMG = f"{FE}/assets/images"
PUB = f"{FE}/public"
os.makedirs(PUB, exist_ok=True)

CX, CY, R = 511, 512, 357          # the orb in the 1024 master (measured from the rainbow rim)
# Splash / adaptive navy #0B1036 (11,16,54), sampled: the median outside the orb is about (12,15,58).

full = Image.open(SRC).convert("RGB")
yy, xx = np.mgrid[:1024, :1024]
dist = np.hypot(xx - CX, yy - CY)


def save_q(img, path, colors=256, dither=1.0):
    """RGBA palette PNG (keeps transparency)."""
    q = imagequant.quantize_pil_image(img.convert("RGBA"), dithering_level=dither, max_colors=colors, min_quality=0, max_quality=100)
    q.save(path, "PNG", optimize=True)
    return os.path.getsize(path)


def save_rgb_q(img, path, colors=256, dither=1.0):
    """Opaque palette PNG: no tRNS chunk, so it has no alpha (App Store icons must not)."""
    q = imagequant.quantize_pil_image(img.convert("RGB").convert("RGBA"), dithering_level=dither, max_colors=colors, min_quality=0, max_quality=100)
    out = Image.frombytes("P", q.size, q.tobytes())
    out.putpalette(q.getpalette()[: 3 * colors])
    out.save(path, "PNG", optimize=True)
    return os.path.getsize(path)


# 1. The full-bleed icon. The background outside the orb is lightly de-noised (invisible JPEG grain costs bytes).
soft = full.filter(ImageFilter.GaussianBlur(2.2))
m = np.clip((dist - (R + 6)) / 10, 0, 1)[..., None]
clean = Image.fromarray((np.asarray(full) * (1 - m) + np.asarray(soft) * m).astype(np.uint8))

# 2. The orb cut out on transparency: a circular alpha mask with a 3 px feathered edge.
alpha = np.clip((R + 3 - dist) / 3.0, 0, 1)
orb = clean.convert("RGBA")
orb.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)))
orb = orb.crop((CX - R - 4, CY - R - 4, CX + R + 4, CY + R + 4))


def glow_layer(size, orb_d, color=(236, 40, 58), strength=0.55):
    """The soft ruby halo under the orb (as in the master), kept inside the canvas' visible mask."""
    g = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    c, rr = size / 2, orb_d / 2
    d.ellipse((c - rr * 0.9, c - rr * 0.70, c + rr * 0.9, c + rr * 0.98), fill=color + (int(255 * strength),))
    return g.filter(ImageFilter.GaussianBlur(orb_d * 0.055))


def fg(size, frac, glow=True):
    """A transparent canvas with the orb centred, `frac` of the width across."""
    d = round(size * frac)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if glow:
        canvas = Image.alpha_composite(canvas, glow_layer(size, d))
    canvas.alpha_composite(orb.resize((d, d), Image.LANCZOS), ((size - d) // 2, (size - d) // 2))
    return canvas


def aurora(size):
    """The Android adaptive background: soft violet and cyan ribbons on the navy-indigo field."""
    s, w = size, size / 1024
    t = np.linspace(0, 1, s)[:, None, None]
    base = np.array([10, 22, 70]) * (1 - t) + np.array([7, 8, 44]) * t
    img = Image.fromarray(np.repeat(base, s, axis=1).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line([(-60 * w, 430 * w), (150 * w, 520 * w), (330 * w, 600 * w)], fill=(132, 80, 240, 230), width=int(110 * w))
    d.line([(-40 * w, 560 * w), (180 * w, 620 * w)], fill=(40, 180, 230, 200), width=int(70 * w))
    d.line([(640 * w, 120 * w), (800 * w, 210 * w), (1080 * w, 330 * w)], fill=(136, 86, 246, 220), width=int(120 * w))
    d.line([(720 * w, 300 * w), (1080 * w, 340 * w)], fill=(46, 196, 236, 190), width=int(80 * w))
    lay = lay.filter(ImageFilter.GaussianBlur(64 * w))
    return Image.alpha_composite(img, lay).convert("RGB")


def mono(size):
    """The monochrome themed icon: a white orb outline, liquid and W silhouette inside the safe zone."""
    S = 4 * size
    c, r, sw = S / 2, S * 0.285, S * 0.035
    im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(im).ellipse((c - r, c - r, c + r, c + r), outline=255, width=int(sw))
    liq = Image.new("L", (S, S), 0)
    pts = [(c - r, c + r * 0.05)] + [(c - r + 2 * r * i / 40, c + r * 0.05 + np.sin(i / 40 * 2 * np.pi * 1.1 + 0.6) * r * 0.07) for i in range(41)]
    pts += [(c + r, c + r * 1.2), (c - r, c + r * 1.2)]
    ImageDraw.Draw(liq).polygon(pts, fill=255)
    disc = Image.new("L", (S, S), 0)
    ImageDraw.Draw(disc).ellipse((c - r + sw * 1.6, c - r + sw * 1.6, c + r - sw * 1.6, c + r - sw * 1.6), fill=255)
    im = Image.fromarray(np.maximum(np.asarray(im), np.minimum(np.asarray(liq), np.asarray(disc))))
    d = ImageDraw.Draw(im)
    k = r / R
    P = lambda x, y: (c + (x - CX) * k, c + (y - CY) * k)
    for a, b, e in [((408, 288), (470, 448), (543, 288)), ((483, 288), (548, 448), (614, 288))]:   # the W: two overlapping Vs
        d.line([P(*a), P(*b), P(*e)], fill=255, width=int(S * 0.021), joint="curve")
    out = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    out.putalpha(im.resize((size, size), Image.LANCZOS))
    return out


sizes = {
    # iOS / generic icon: 1024, opaque.
    "icon.png": save_rgb_q(clean, f"{IMG}/icon.png", 80, 0.8),
    # Android adaptive foreground (108 dp canvas, 66 dp safe circle = 61 %): orb 57 %, halo inside 66 %.
    # The same file is the native splash image and the in-app hand-off orb, so it ships once.
    "adaptive-icon.png": save_q(fg(512, 0.57), f"{IMG}/adaptive-icon.png", 256),
    "adaptive-bg.png": save_rgb_q(aurora(512), f"{IMG}/adaptive-bg.png", 64),
    "adaptive-mono.png": save_q(mono(432), f"{IMG}/adaptive-mono.png", 16, 0),
    # Web: favicon 48 (Expo builds favicon.ico from it) and 32; the PWA 192 / 512 (the master's orb is 70 % of the
    # width, inside the maskable 80 % safe circle, so one 512 serves "any" and "maskable"; 192 is also the apple-touch icon).
    "favicon.png": save_q(clean.resize((48, 48), Image.LANCZOS), f"{IMG}/favicon.png", 256),
    "public/favicon-32.png": save_q(clean.resize((32, 32), Image.LANCZOS), f"{PUB}/favicon-32.png", 256),
    "public/icon-192.png": save_rgb_q(clean.resize((192, 192), Image.LANCZOS), f"{PUB}/icon-192.png", 256),
    "public/icon-512.png": save_rgb_q(clean.resize((512, 512), Image.LANCZOS), f"{PUB}/icon-512.png", 72, 0.8),
    # The web cold-open splash orb, painted by the HTML before any script (orb 308 px = 1.5x of the 182 px it shows at).
    "public/splash-orb.png": save_q(fg(440, 0.70), f"{PUB}/splash-orb.png", 128),
}
for k, v in sizes.items():
    print(f"{k:28s} {v / 1024:7.1f} KB")
print(f"{'TOTAL':28s} {sum(sizes.values()) / 1024:7.1f} KB")
