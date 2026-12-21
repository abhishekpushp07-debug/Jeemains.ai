"""Phase 75 step 3: wordmark exports, the glow plate (art with the wordmark lifted out), the flat splash colour."""
import os, sys, json
sys.path.insert(0, "/tmp/p75/py")
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

SRC = "/app/memory/product/phase75/ref/owner_logo_witcards.webp"
OUT = "/tmp/p75/out"; os.makedirs(OUT, exist_ok=True)
X0, Y0 = 100, 600
art = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64) / 255.0
AH, AW = art.shape[:2]
alpha = np.load("/tmp/p75/alpha.npy").astype(np.float64)
fg = np.load("/tmp/p75/fg.npy").astype(np.float64)
alpha[alpha < 0.02] = 0

# --- the cut-out master, tight bbox + 6 px pad (in art coordinates) ---
ys, xs = np.nonzero(alpha > 0.02)
by0, by1, bx0, bx1 = ys.min() - 6, ys.max() + 7, xs.min() - 6, xs.max() + 7
wm = np.dstack([np.clip(fg, 0, 1), alpha])[by0:by1, bx0:bx1]
WM = Image.fromarray((wm * 255 + 0.5).astype(np.uint8), "RGBA")
box = dict(x=X0 + int(bx0), y=Y0 + int(by0), w=int(bx1 - bx0), h=int(by1 - by0), artW=AW, artH=AH)
print("wordmark box in art", box)
WM.save(f"{OUT}/wordmark_master.png")

# --- the glow plate: the art with the wordmark lifted out (normalised-convolution fill of the soft glow) ---
A = np.zeros((AH, AW)); A[Y0:Y0 + alpha.shape[0], X0:X0 + alpha.shape[1]] = alpha
hole = ndi.binary_dilation(A > 0.02, iterations=15)
known = (~hole).astype(np.float64)
fill = art.copy()
acc = np.zeros_like(art); wsum = np.zeros((AH, AW))
for sigma, wgt in ((6, 1.0), (16, 0.6), (40, 0.35), (90, 0.2)):
    k = ndi.gaussian_filter(known, sigma)
    c = np.dstack([ndi.gaussian_filter(art[..., i] * known, sigma) for i in range(3)])
    est = c / np.maximum(k, 1e-6)[..., None]
    conf = np.clip(k * 4, 0, 1) * wgt
    acc += est * conf[..., None]; wsum += conf
est = acc / np.maximum(wsum, 1e-6)[..., None]
# keep a little of the art's own sparkle texture inside the filled area so it does not read as a flat smudge
tex = art - np.dstack([ndi.gaussian_filter(art[..., i], 3) for i in range(3)])
soft_hole = ndi.gaussian_filter(hole.astype(np.float64), 4)
plate = art * (1 - soft_hole[..., None]) + np.clip(est, 0, 1) * soft_hole[..., None]
Image.fromarray((np.clip(plate, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{OUT}/plate_full.png")

# --- the flat splash colour: the median of the art's outer ring (where the plate is feathered into it) ---
ring = np.ones((AH, AW), bool); m = int(AW * 0.08); ring[m:-m, m:-m] = False
flat = np.median(art[ring], axis=0)
hexc = "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in flat)
print("flat", hexc, (flat * 255).round())
json.dump(dict(box=box, flat=hexc), open(f"{OUT}/meta.json", "w"))
