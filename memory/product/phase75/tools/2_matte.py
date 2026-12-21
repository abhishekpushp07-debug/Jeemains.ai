"""Phase 75 step 2: trimap (letters + swoosh) -> closed-form alpha matte -> decontaminated foreground."""
import sys
sys.path.insert(0, "/tmp/p75/py")
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pymatting import estimate_alpha_cf, estimate_foreground_ml

SRC = "/app/memory/product/phase75/ref/owner_logo_witcards.webp"
X0, Y0, X1, Y1 = 100, 600, 1450, 1070
img = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64)[Y0:Y1, X0:X1] / 255.0
closed = np.load("/tmp/p75/closed.npy")
metal = np.load("/tmp/p75/metal.npy")
H, W = closed.shape
disk = lambda r: (np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r)

# the swoosh: long thin metal components below the letters' baseline area
band = np.zeros_like(metal); band[300:, :] = True
mm = ndi.binary_closing(metal & band, structure=disk(2))
lab, n = ndi.label(mm)
sw = np.zeros_like(mm)
for i, sl in enumerate(ndi.find_objects(lab), start=1):
    w = sl[1].stop - sl[1].start
    if w > 250 and (sl[0].stop - sl[0].start) < 120:
        sw |= lab == i
        print("swoosh part", sl, w)
fg0 = closed | sw
fg0 = ndi.binary_closing(fg0, structure=disk(3))
rows = np.zeros_like(fg0); rows[330:, :] = True
fg0 |= ndi.binary_closing(fg0 & rows, structure=np.ones((3, 25), bool)) & rows
holes = ndi.binary_fill_holes(fg0) & ~fg0
hl, hn = ndi.label(holes)
for i, sl in enumerate(ndi.find_objects(hl), start=1):
    area = (hl[sl] == i).sum()
    if area < 250 or (sl[0].start >= 340 and sl[0].stop - sl[0].start <= 30):
        fg0[sl][hl[sl] == i] = True
        print("filled hole", area, sl)
sure = ndi.binary_erosion(fg0, structure=disk(2))
# the swoosh's bright silver highlight is close to the glow's colour: its interior is certain foreground
sw_body = ndi.binary_closing(sw, structure=np.ones((7, 41), bool))
sure |= ndi.binary_erosion(sw_body, structure=disk(2))
fg0 |= sw_body
maybe = ndi.binary_dilation(fg0, structure=disk(int(sys.argv[1]) if len(sys.argv) > 1 else 5))
tri = np.zeros((H, W)); tri[maybe] = 0.5; tri[sure] = 1.0
Image.fromarray((tri * 255).astype(np.uint8)).resize((W // 2, H // 2)).save("/tmp/p75/dbg_tri.png")
alpha = estimate_alpha_cf(img, tri)
alpha = np.clip(alpha, 0, 1)
alpha[~maybe] = 0
fg = estimate_foreground_ml(img, alpha)
np.save("/tmp/p75/alpha.npy", alpha.astype(np.float32))
np.save("/tmp/p75/fg.npy", fg.astype(np.float32))
rgba = np.dstack([np.clip(fg, 0, 1), alpha])
Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save("/tmp/p75/wordmark_full.png")
print("done", alpha.mean())
