"""Phase 75 step 1: the trimap for the ruby wordmark (letters + swoosh), from the owner's art, no redrawing."""
import sys
sys.path.insert(0, "/tmp/p75/py")
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = "/app/memory/product/phase75/ref/owner_logo_witcards.webp"
X0, Y0, X1, Y1 = 100, 600, 1450, 1070   # the wordmark + swoosh (the caption below y≈1060 is excluded)
im = np.asarray(Image.open(SRC).convert("RGB")).astype(float)[Y0:Y1, X0:X1] / 255.0
R, G, B = im[..., 0], im[..., 1], im[..., 2]
mx, mn = im.max(2), im.min(2)
sat = (mx - mn) / np.maximum(mx, 1e-3)
lum = 0.299 * R + 0.587 * G + 0.114 * B

red = (G < 0.52 * R) & (R > 0.25)
dark = lum < 0.35
core = red | dark
core = ndi.binary_opening(core, iterations=1)
# drop specks
lab, n = ndi.label(core)
sizes = ndi.sum(core, lab, range(1, n + 1))
core = np.isin(lab, 1 + np.nonzero(sizes > 400)[0])
disk = lambda r: (np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r)
closed = ndi.binary_closing(core, structure=disk(5))

# swoosh: the metal band (low saturation or darker greys) along a curve under the letters
H, W = core.shape
metal = ((sat < 0.30) | ((lum < 0.62) & ~red)) & ~closed
ys, xs = [], []
for x in range(0, W, 4):
    col = np.nonzero(metal[300:, x])[0]
    if len(col) > 3:
        ys.append(300 + np.median(col)); xs.append(x)
xs, ys = np.array(xs), np.array(ys)
np.save("/tmp/p75/sw_pts.npy", np.stack([xs, ys]))
print("swoosh pts", len(xs), xs.min() if len(xs) else None, xs.max() if len(xs) else None)
np.save("/tmp/p75/closed.npy", closed)
np.save("/tmp/p75/metal.npy", metal)
v = np.zeros((H, W, 3), np.uint8)
v[closed] = (255, 255, 255)
v[metal & ~closed] = (0, 160, 255)
for x, y in zip(xs, ys):
    v[int(y) - 1:int(y) + 2, int(x)] = (255, 0, 0)
Image.fromarray(v).resize((W // 2, H // 2)).save("/tmp/p75/dbg_core.png")
