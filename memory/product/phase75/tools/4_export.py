"""Phase 75 step 4: export the wordmark sets (header 1x/2x/3x, large 1x/2x/3x), the glow plate (webp), web copies."""
import os, json, shutil
import numpy as np
import imagequant
from PIL import Image

OUT = "/tmp/p75/out"
FE = "/app/frontend"
BR = f"{FE}/assets/images/brand"
PB = f"{FE}/public/brand"
os.makedirs(BR, exist_ok=True); os.makedirs(PB, exist_ok=True)
meta = json.load(open(f"{OUT}/meta.json"))
wm = Image.open(f"{OUT}/wordmark_master.png").convert("RGBA")
W, H = wm.size


def premul_resize(img, size):
    """Lanczos on premultiplied colour, so transparent pixels never bleed dark or light fringes into the edge."""
    a = np.asarray(img).astype(np.float64) / 255.0
    pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    chans = [Image.fromarray((pm[..., i] * 255).astype(np.float32), "F").resize(size, Image.LANCZOS) for i in range(4)]
    r = np.dstack([np.asarray(c) / 255.0 for c in chans])
    al = np.clip(r[..., 3], 0, 1)
    rgb = np.where(al[..., None] > 1e-4, r[..., :3] / np.maximum(al[..., None], 1e-4), 0)
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255 + 0.5).astype(np.uint8), "RGBA")


def save_png(img, path, colors=256):
    q = imagequant.quantize_pil_image(img, dithering_level=1.0, max_colors=colors, min_quality=0, max_quality=100)
    q.save(path, "PNG", optimize=True)
    return os.path.getsize(path)


sizes = {}
# header: 36 pt tall
for s, suf in ((1, ""), (2, "@2x"), (3, "@3x")):
    h = 36 * s; w = round(h * W / H)
    sizes[f"brand/wordmark-header{suf}.png"] = save_png(premul_resize(wm, (w, h)), f"{BR}/wordmark-header{suf}.png")
# large: 304 pt wide (splash, chooser, sign-in)
for s, suf in ((1, ""), (2, "@2x"), (3, "@3x")):
    w = 304 * s; h = round(w * H / W)
    sizes[f"brand/wordmark{suf}.png"] = save_png(premul_resize(wm, (w, h)), f"{BR}/wordmark{suf}.png")

# glow plate: the art with the word and caption lifted out; it covers the screen behind them (opaque webp)
plate = Image.open(f"{OUT}/plate_full.png").convert("RGB")
PW = 1000; PH = round(PW * plate.height / plate.width)
plate.resize((PW, PH), Image.LANCZOS).save(f"{BR}/splash-glow.webp", "WEBP", quality=70, method=6)
sizes["brand/splash-glow.webp"] = os.path.getsize(f"{BR}/splash-glow.webp")
# caption: 154 pt wide on the splash (2x / 3x)
cap = Image.open(f"{OUT}/caption_master.png").convert("RGBA")
for s_, suf in ((1, ""), (2, "@2x"), (3, "@3x")):
    w = round(154.15 * s_); h = round(w * cap.height / cap.width)
    sizes[f"brand/splash-caption{suf}.png"] = save_png(premul_resize(cap, (w, h)), f"{BR}/splash-caption{suf}.png", 128)
# web: the HTML splash paints these before any script; the web BootSplash uses the same URLs (browser cache)
shutil.copy(f"{BR}/splash-glow.webp", f"{PB}/splash-glow.webp")
shutil.copy(f"{BR}/wordmark@2x.png", f"{PB}/wordmark.png")
shutil.copy(f"{BR}/splash-caption@3x.png", f"{PB}/splash-caption.png")
shutil.copy(f"{BR}/wordmark-header@3x.png", f"{PB}/wordmark-header.png")
sizes["public/brand/splash-caption.png"] = os.path.getsize(f"{PB}/splash-caption.png")
sizes["public/brand/splash-glow.webp"] = os.path.getsize(f"{PB}/splash-glow.webp")
sizes["public/brand/wordmark.png"] = os.path.getsize(f"{PB}/wordmark.png")
tot = 0
for k, v in sizes.items():
    print(f"{k:36s} {v / 1024:7.1f} KB"); tot += v
print(f"{'TOTAL':36s} {tot / 1024:7.1f} KB  ({tot} B)")
print(json.dumps(meta))
