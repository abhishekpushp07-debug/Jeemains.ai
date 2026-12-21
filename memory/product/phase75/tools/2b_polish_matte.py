"""Phase 75 polish (step 2b, runs after 2_matte.py and before 3_meta_and_flat.py).

The first matte kept thin gold glints from the glow in the band between the bottoms of c-a-r-d and the swoosh, and the
semi-transparent edge pixels still carried the gold background's colour (a faint orange rim on dark navy). This step:
  1. estimates the *local* glow colour B behind every pixel from the art's own true-background pixels (normalised
     convolution; the inpainted plate is too pale for this);
  2. band only (x 430..1200 in crop coords, letter bottoms .. just under the swoosh): finds the swoosh's top and bottom
     edge per column, smooths them (running median over 101 columns, so a glint never shifts the edge) and treats everything between them as protected swoosh body;
     gold-glow-coloured pixels outside that body and more than 2 px from the ruby get their alpha lowered to the
     projection of (I - B) onto (F_ref - B). Alpha is only ever lowered; tiny leftover islands in the band are dropped;
  3. everywhere: un-premultiplies every semi-transparent edge pixel against B, F = (I - (1 - a) B) / a, then, on ruby edges
     only, clamps the remaining gold spill (green/blue no higher than the nearby opaque ruby's + a small margin).
Never touched: ruby pixels (G < 0.52 R) and 2 px around them (the bezel), the swoosh body incl. its silver highlight,
anything enclosed by the ruby (facet highlights), silver/white highlights outside the band, dark/bronze metal
(lum < 0.6), and every opaque pixel's colour. Letterforms unchanged. Writes /tmp/p75/alpha.npy + fg.npy (the first matte is kept as *_v1.npy)."""
import os, sys
sys.path.insert(0, "/tmp/p75/py")
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = "/app/memory/product/phase75/ref/owner_logo_witcards.webp"
X0, Y0, X1, Y1 = 100, 600, 1450, 1070
I = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64)[Y0:Y1, X0:X1] / 255.0
if not os.path.exists("/tmp/p75/alpha_v1.npy"):
    os.replace("/tmp/p75/alpha.npy", "/tmp/p75/alpha_v1.npy"); os.replace("/tmp/p75/fg.npy", "/tmp/p75/fg_v1.npy")
a0 = np.load("/tmp/p75/alpha_v1.npy").astype(np.float64)
fg0 = np.load("/tmp/p75/fg_v1.npy").astype(np.float64)
H, W = a0.shape
R, G, Bc = I[..., 0], I[..., 1], I[..., 2]
mx, mn = I.max(2), I.min(2)
sat = (mx - mn) / np.maximum(mx, 1e-3)
lum = I @ np.array([0.299, 0.587, 0.114])
BX0, BX1 = 430, 1200


def nconv(img, w, sigmas):
    """Normalised convolution of img (H,W,3) with weights w; the finest scale with support wins."""
    out = np.zeros_like(img); got = np.zeros((H, W))
    for s in sigmas:
        k = ndi.gaussian_filter(w, s)
        est = np.dstack([ndi.gaussian_filter(img[..., i] * w, s) for i in range(3)]) / np.maximum(k, 1e-9)[..., None]
        conf = np.clip(k * 6, 0, 1) * (1 - got)
        out += est * conf[..., None]; got += conf
    return out / np.maximum(got, 1e-9)[..., None]


ruby = (G < 0.52 * R) & (R > 0.25)
silver = (sat < 0.25) & (lum > 0.55)
metal = lum < 0.60
# 1. local glow colour from pixels the matte calls pure background; local opaque foreground colour
B = np.clip(nconv(I, ((a0 < 0.01) & ~ruby).astype(np.float64), (4, 9, 20, 45, 100)), 0, 1)
# (from ruby / metal / silver opaque pixels only, so a glow pocket that the first matte filled never counts as "foreground")
Fref = np.clip(nconv(fg0, ((a0 > 0.98) & (ruby | metal | silver)).astype(np.float64), (2, 4, 8, 16, 32)), 0, 1)

# 2a. the swoosh body in the band: the lowest opaque run of each column, edges smoothed
top = np.full(W, -1.0); bot = np.full(W, -1.0)
for x in range(BX0, BX1):
    lab, n = ndi.label(a0[:, x] > 0.5)
    if n:
        s = ndi.find_objects(lab)[-1][0]
        if s.stop - s.start <= 60 and s.start >= 330:
            top[x], bot[x] = s.start, s.stop - 1
ok = top >= 0
xs = np.nonzero(ok)[0]
med = lambda v: np.array([np.median(v[max(0, i - 50):i + 51]) for i in range(len(v))])
tops, bots = med(top[xs]), med(bot[xs])
body = np.zeros((H, W), bool); below = np.zeros((H, W), bool)
yy = np.arange(H)[:, None]
for x, t, b in zip(xs, tops, bots):
    body[int(np.floor(t)) - 1:int(np.ceil(b)) + 2, x] = True     # 1 px margin each side: the swoosh's own edge AA
    below[int(np.ceil(b)) + 2:int(np.ceil(b)) + 14, x] = True
# the tapering right tip: the running median lags there, so its last 60 columns use the raw run itself
for x in xs[xs > xs.max() - 60]:
    body[int(top[x]) - 1:int(bot[x]) + 2, x] = True
band = np.zeros((H, W), bool)
for x, t in zip(xs, tops):
    band[300:int(np.floor(t)) - 1, x] = True                       # letter bottoms .. swoosh top
band |= below
print("swoosh cols", len(xs), "top", tops.min(), tops.max(), "bottom", bots.min(), bots.max())

# 2b. gold-glow pixels in the band, away from the ruby and outside the swoosh body
gh = G / np.maximum(R, 1e-3); bh = Bc / np.maximum(R, 1e-3)
gold = (lum > 0.58) & (sat > 0.28) & (gh > 0.55) & (bh < 0.75)
near_ruby = ndi.binary_dilation(ruby, iterations=2)
protect = near_ruby | metal | body
# the band's glow is often near-white: inside the band, a pale pixel counts as glow unless it is part of the swoosh or
# within 2 px of the ruby. A candidate must also connect to the true background through other candidates, so a facet
# highlight enclosed by ruby is never a candidate.
glowish = (gold | silver) & band & ~protect & (a0 > 0)
lab, n = ndi.label(glowish | (a0 < 0.02))
keep = np.unique(lab[(a0 < 0.02) & (lab > 0)])
cand = glowish & np.isin(lab, keep)
d = Fref - B
a_est = np.clip(((I - B) * d).sum(2) / np.maximum((d * d).sum(2), 1e-4), 0, 1)
a1 = a0.copy()
a1[cand] = np.minimum(a0[cand], a_est[cand])
a1[cand & (a1 < 0.03)] = 0
# leftover small islands in the band (glints) that contain no ruby / metal / swoosh body
isl, n = ndi.label(a1 > 0.03)
sizes = ndi.sum(np.ones_like(a1), isl, range(1, n + 1))
for i in np.nonzero(sizes < 60)[0] + 1:
    m = isl == i
    if (m & band).any() and not (m & protect).any():
        a1[m] = 0

# 3. colour: un-premultiply edge pixels against B, then clamp the remaining gold spill
body_zone = ndi.binary_dilation(body, iterations=3)          # the swoosh's own edges keep the first matte's colour
edge = (a1 > 0) & (a1 < 0.985) & ~silver & ~body_zone
F = fg0.copy()
ae = np.maximum(a1[edge], 0.3)[:, None]
un = np.clip((I[edge] - (1 - ae) * B[edge]) / ae, 0, 1)
w = np.clip((a1[edge] - 0.1) / 0.3, 0, 1)[:, None]                 # tiny alpha: keep the ML estimate (less noisy)
F[edge] = un * w + fg0[edge] * (1 - w)
# the clamp is for ruby edges only: where the nearest opaque neighbours are ruby, not the swoosh's metal (whose own
# gold/silver must stay), and never on the swoosh body
op = a0 > 0.98
k_ruby = ndi.gaussian_filter((op & ruby).astype(np.float64), 4)
k_met = ndi.gaussian_filter((op & (metal | silver) & ~ruby).astype(np.float64), 4)
clampm = edge & (k_ruby > 2 * k_met)
for c in (1, 2):
    F[..., c] = np.where(clampm, np.minimum(F[..., c], Fref[..., c] + 0.06), F[..., c])
# keep the edge's brightness: the clamp removes hue (gold), not light
l0 = fg0 @ np.array([0.299, 0.587, 0.114]); l1 = F @ np.array([0.299, 0.587, 0.114])
gain = np.where(clampm, np.clip(l0 / np.maximum(l1, 1e-3), 1, 1.35), 1)
F = np.clip(F * gain[..., None], 0, 1)
F[~edge] = fg0[~edge]

np.save("/tmp/p75/alpha.npy", a1.astype(np.float32))
np.save("/tmp/p75/fg.npy", F.astype(np.float32))
chg = np.abs(a1 - a0) > 0.02
print("alpha lowered on", int(chg.sum()), "px (all in the band:", bool((chg <= band).all()), ")",
      "; ruby/bezel/silver/metal/swoosh-body px changed:", int((chg & protect).sum()))
print("colour changed on", int((np.abs(F - fg0).max(2) > 0.02).sum()), "edge px; opaque px colour changed:",
      int(((np.abs(F - fg0).max(2) > 0.0) & (a1 >= 0.985)).sum()))
