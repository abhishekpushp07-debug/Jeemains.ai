# Phase 141 revision 2: icon-only cutouts of the owner's Home tile art (the icon on its baked glass slab -> the icon alone
# on a transparent background). Pure numpy + PIL. Per tile: fit the slab's smooth inner background (robust 2-D poly),
# un-mix each pixel against it (C = B + a(F - B), smallest alpha that reproduces C, scaled up so the icon keeps its body),
# keep only the icon's rows (the printed word below it becomes live text in the app), crop, square, 320 px webp.
import sys, json
import numpy as np
from PIL import Image, ImageFilter

SRC = "/tmp/r2/"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/r2/out/"
# rim (left, top, right, bottom) of 1600 from subjectArt.ts
TILES = {
    "physics": ("b74c7f3c5f700157_IMG-20261223-WA0312", (341, 291, 1246, 1316)),
    "chemistry": ("75ad986fae89d747_IMG-20261223-WA0313", (340, 290, 1246, 1316)),
    "mathematics": ("790486d87f456903_IMG-20261223-WA0314", (339, 291, 1243, 1315)),
    "english": ("c22c9608fd06139e_IMG-20261223-WA0317", (339, 291, 1246, 1315)),
    "lr": ("c5b2ad973485a898_IMG-20261223-WA0315", (340, 292, 1252, 1316)),
    "colleges": ("f9fcdcc09885fc66_IMG-20261223-WA0318", (339, 291, 1259, 1314)),
    "botany": ("d6f2a44891f68413_IMG-20261223-WA0321", (339, 292, 1248, 1316)),
    "zoology": ("40ea710ab9a9ddd0_IMG-20261223-WA0320", (340, 291, 1249, 1321)),
    "profile": ("7f331bd54d8e98bd_IMG-20261223-WA0319", (340, 291, 1248, 1316)),
}
INSET = 70  # past the bevel
# LR's word sits right under its puzzle piece (rows 465+ of the interior): cut just above it
CUT_BOTTOM = {"lr": 446}
DARK_K = 26.0
WIN = 640  # of 1600 (the slab is ~905 wide): the icon window, 0.707 of the slab width


def poly_terms(x, y, deg=3):
    return np.stack([x ** i * y ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1)


def fit_bg(img, box):
    l, t, r, b = box
    H, W, _ = img.shape
    s = 4  # fit on a 1/4 grid
    ys, xs = np.mgrid[t:b:s, l:r:s]
    x = (xs - l) / (r - l); y = (ys - t) / (b - t)
    P = poly_terms(x.ravel(), y.ravel())
    C = img[t:b:s, l:r:s].reshape(-1, 3).astype(np.float64)
    keep = np.ones(len(C), bool)
    for _ in range(6):
        coef, *_ = np.linalg.lstsq(P[keep], C[keep], rcond=None)
        res = np.abs(C - P @ coef).max(1)
        thr = max(6.0, np.percentile(res[keep], 70) * 2.0)
        keep = res < thr
    yy, xx = np.mgrid[t:b, l:r]
    PF = poly_terms(((xx - l) / (r - l)).ravel(), ((yy - t) / (b - t)).ravel())
    return (PF @ coef).reshape(b - t, r - l, 3).clip(0, 255)


def unmix(C, B, t, k=64.0):
    d = C - B
    dist = np.abs(d).max(-1)
    a = np.clip((dist - t) / k, 0, 1)
    F = B + d / np.maximum(a, 1e-3)[..., None]
    return a, F.clip(0, 255), dist


def clusters(profile, gap):
    on = np.where(profile)[0]
    if not len(on):
        return []
    out, s, p = [], on[0], on[0]
    for i in on[1:]:
        if i - p > gap:
            out.append((s, p)); s = i
        p = i
    out.append((s, p))
    return out


def run(name, stem, rim, size=320, k=64.0, suffix=""):
    im = np.asarray(Image.open(SRC + stem + ".webp").convert("RGB")).astype(np.float64)
    box = (rim[0] + INSET, rim[1] + INSET, rim[2] - INSET, rim[3] - INSET)
    B = fit_bg(im, box)
    C = im[box[1]:box[3], box[0]:box[2]]
    dist0 = np.abs(C - B).max(-1)
    # where the icon is: the difference map blurred (sparkle and grain average out, the icon's body does not)
    bl = np.asarray(Image.fromarray(dist0.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(float)
    m = bl > np.percentile(bl, 50) * 2.2 + 4
    H = m.shape[0]
    m[:, :24] = m[:, -24:] = False; m[:24] = m[-24:] = False  # the bevel's inner edge is not content
    rows = [c for c in clusters(m.sum(1) > 6, 18) if c[1] - c[0] > 20 and c[0] < H * 0.62]
    # the icon is the biggest blob in the upper part; the printed word under it is dropped (it becomes live text)
    t0, t1 = max(rows, key=lambda c: m[c[0]:c[1]].sum())
    t1 = min(t1, CUT_BOTTOM.get(name, t1))
    cols = np.where(m[t0:t1 + 1].sum(0) > 12)[0]
    c0, c1 = cols[0], cols[-1]
    # the noise floor: the background's own grain/sparkle away from the icon
    t = float(np.percentile(dist0[~m], 97)) * 0.9 + 3
    a, F, dist = unmix(C, B, t, k)
    shape = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(5))
    keep = np.zeros_like(a); pad = 20
    t0, t1, c0, c1 = max(0, t0 - pad), min(H, t1 + pad), max(0, c0 - pad), min(m.shape[1], c1 + pad)
    keep[t0:t1, c0:c1] = 1
    keep[:, :24] = keep[:, -24:] = 0
    if name in CUT_BOTTOM:
        keep[CUT_BOTTOM[name] + 6:] = 0
    a = a * keep * (np.asarray(shape) / 255.0)
    a = np.where(a < 0.012, 0, a)
    F = F * (a > 0)[..., None]  # clear pixels carry no colour (smaller file, no fringe)
    rgba = np.dstack([F, a * 255]).round().astype(np.uint8)
    # one fixed window for every icon (WIN source px, centred on the icon), so the icons keep their sizes relative to each
    # other and to the tile exactly as on the owner's slabs (the puzzle stays small, the atom large)
    cy, cx = (t0 + t1) // 2, (c0 + c1) // 2
    canvas = Image.new("RGBA", (WIN, WIN), (0, 0, 0, 0))
    y0, x0 = cy - WIN // 2, cx - WIN // 2
    sub = rgba[max(0, y0):y0 + WIN, max(0, x0):x0 + WIN]
    canvas.paste(Image.fromarray(np.ascontiguousarray(sub), "RGBA"), (max(0, -x0), max(0, -y0)))
    canvas = canvas.resize((size, size), Image.LANCZOS)
    path = f"{OUT}{name}{suffix}.webp"
    canvas.save(path, "WEBP", quality=80, alpha_quality=70, method=4)
    return {"name": name, "box": [int(c0 + box[0]), int(t0 + box[1]), int(c1 + box[0]), int(t1 + box[1])], "noise": round(t, 1), "bytes": __import__("os").path.getsize(path)}


if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    # light: un-mixed against the slab (the icon looks exactly as on the white slab); dark: a steeper alpha, so the pale
    # glass icons keep their own light colours on the navy instead of turning see-through
    res = [run(n, *v) for n, v in TILES.items()] + [run(n, *v, k=DARK_K, suffix="_dark") for n, v in TILES.items()]
    print(json.dumps(res, indent=1))
