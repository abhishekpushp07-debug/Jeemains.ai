"""Phase 75 polish step 3c: rebuild the wordmark cut-out master from the polished matte (2b) in exactly the first
master's box (meta.json, so the aspect 1264/424 and every on-screen size stay the same), then re-export only the
wordmark sets: header 1x/2x/3x, large 1x/2x/3x (sign-in, chooser, splash word, native splash = wordmark@3x) and their
two web copies. The glow plate and the caption are not touched.
Usage: python3 3c_polish_export.py [alpha.npy fg.npy outdir]   (defaults: the polished matte -> the app's folders)"""
import os, sys, json, shutil
import numpy as np
import imagequant
from PIL import Image

A = sys.argv[1] if len(sys.argv) > 1 else "/tmp/p75/alpha.npy"
FGP = sys.argv[2] if len(sys.argv) > 2 else "/tmp/p75/fg.npy"
DST = sys.argv[3] if len(sys.argv) > 3 else None
FE = "/app/frontend"
BR = DST or f"{FE}/assets/images/brand"
PB = DST or f"{FE}/public/brand"
X0, Y0 = 100, 600
meta = json.load(open("/tmp/p75/out/meta.json"))
box = meta["box"]

alpha = np.load(A).astype(np.float64); fg = np.load(FGP).astype(np.float64)
alpha[alpha < 0.02] = 0
by0, bx0 = box["y"] - Y0, box["x"] - X0
wm = np.dstack([np.clip(fg, 0, 1), alpha])[by0:by0 + box["h"], bx0:bx0 + box["w"]]   # the crop clips h to 422, as before
WM = Image.fromarray((wm * 255 + 0.5).astype(np.uint8), "RGBA")
assert WM.size == (1264, 422), WM.size
if DST is None:
    WM.save("/tmp/p75/out/wordmark_master.png")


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


W, H = WM.size
sizes = {}
for s, suf in ((1, ""), (2, "@2x"), (3, "@3x")):
    h = 36 * s; w = round(h * W / H)
    sizes[f"brand/wordmark-header{suf}.png"] = save_png(premul_resize(WM, (w, h)), f"{BR}/wordmark-header{suf}.png")
for s, suf in ((1, ""), (2, "@2x"), (3, "@3x")):
    w = 304 * s; h = round(w * H / W)
    sizes[f"brand/wordmark{suf}.png"] = save_png(premul_resize(WM, (w, h)), f"{BR}/wordmark{suf}.png")
if DST is None:
    shutil.copy(f"{BR}/wordmark@2x.png", f"{PB}/wordmark.png")
    shutil.copy(f"{BR}/wordmark-header@3x.png", f"{PB}/wordmark-header.png")
    sizes["public/brand/wordmark.png"] = os.path.getsize(f"{PB}/wordmark.png")
    sizes["public/brand/wordmark-header.png"] = os.path.getsize(f"{PB}/wordmark-header.png")
for k, v in sizes.items():
    print(f"{k:36s} {v:7d} B")
