"""Phase 75 step 3b: the small gold caption "— WITCARDS —" lifted out of the art (difference matte against the local
glow), and the glow plate with both the word and the caption removed (so it can cover any screen)."""
import sys, os, json
sys.path.insert(0, "/tmp/p75/py")
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = "/app/memory/product/phase75/ref/owner_logo_witcards.webp"
OUT = "/tmp/p75/out"
art = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64) / 255.0
AH, AW = art.shape[:2]
lum = art @ np.array([0.299, 0.587, 0.114])

# --- caption: region below the swoosh ---
cy0, cy1, cx0, cx1 = 1046, 1102, 500, 1160
reg = art[cy0:cy1, cx0:cx1]; L = lum[cy0:cy1, cx0:cx1]
# local glow brightness without the thin letters: a grey-closing (max filter then min) removes dark thin strokes
bgL = ndi.grey_closing(L, size=(15, 15))
bgL = ndi.gaussian_filter(bgL, 3)
d = bgL - L
a = np.clip((d - 0.05) / 0.22, 0, 1)
core = d > 0.10
lab, n = ndi.label(ndi.binary_dilation(core, iterations=2))
sizes = ndi.sum(core, lab, range(1, n + 1))
keep = np.isin(lab, 1 + np.nonzero(sizes > 25)[0])
a = a * keep
a[(reg[..., 0] - reg[..., 1]) > 0.33] = 0  # the swoosh's red tip, not the caption
a[a < 0.04] = 0
# colour: decontaminate against the local glow colour
bgC = np.dstack([ndi.gaussian_filter(ndi.grey_closing(reg[..., i], size=(15, 15)), 3) for i in range(3)])
F = np.where(a[..., None] > 0.05, (reg - (1 - a[..., None]) * bgC) / np.maximum(a[..., None], 0.05), reg)
F = np.clip(F, 0, 1)
ys, xs = np.nonzero(a > 0.05)
print('cap px', len(ys), ys.min(), ys.max(), xs.min(), xs.max())
by0, by1, bx0, bx1 = max(ys.min() - 3, 0), min(ys.max() + 4, a.shape[0]), max(xs.min() - 3, 0), min(xs.max() + 4, a.shape[1])
cap = Image.fromarray((np.dstack([F, a])[by0:by1, bx0:bx1] * 255 + 0.5).astype(np.uint8), "RGBA")
cap.save(f"{OUT}/caption_master.png")
capbox = dict(x=cx0 + int(bx0), y=cy0 + int(by0), w=int(bx1 - bx0), h=int(by1 - by0))
print("caption box", capbox)

# --- plate: remove word + caption, soft fill ---
alpha = np.load("/tmp/p75/alpha.npy").astype(np.float64)
A = np.zeros((AH, AW)); A[600:600 + alpha.shape[0], 100:100 + alpha.shape[1]] = alpha
C = np.zeros((AH, AW)); C[cy0:cy1, cx0:cx1] = a
hole = ndi.binary_dilation(A > 0.02, iterations=22) | ndi.binary_dilation(C > 0.04, iterations=6)
known = (~hole).astype(np.float64)
acc = np.zeros_like(art); wsum = np.zeros((AH, AW))
for sigma, wgt in ((10, 0.5), (28, 0.8), (60, 0.6), (120, 0.4)):
    k = ndi.gaussian_filter(known, sigma)
    c = np.dstack([ndi.gaussian_filter(art[..., i] * known, sigma) for i in range(3)])
    est = c / np.maximum(k, 1e-6)[..., None]
    conf = np.clip(k * 3, 0, 1) * wgt
    acc += est * conf[..., None]; wsum += conf
est = np.clip(acc / np.maximum(wsum, 1e-6)[..., None], 0, 1)
soft = np.maximum(ndi.gaussian_filter(ndi.binary_dilation(hole, iterations=6).astype(np.float64), 5), hole)
plate = art * (1 - soft[..., None]) + est * soft[..., None]
Image.fromarray((np.clip(plate, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{OUT}/plate_full.png")
m = json.load(open(f"{OUT}/meta.json")); m["caption"] = capbox
json.dump(m, open(f"{OUT}/meta.json", "w"))
