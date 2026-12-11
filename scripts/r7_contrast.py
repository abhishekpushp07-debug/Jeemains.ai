"""Iteration 7 contrast audit on PNG screenshots in /app/.screenshots (r7p_*)."""
import json
import numpy as np
from PIL import Image

D = json.load(open("/app/.screenshots/r7p_data.json"))


def lum(c):
    c = np.asarray(c, dtype=float) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def ratio_arr(fg, bgs):
    lf = float(lum(fg)); lb = lum(bgs)
    hi = np.maximum(lf, lb); lo = np.minimum(lf, lb)
    return (hi + 0.05) / (lo + 0.05)


def parse(c):
    return [int(float(v)) for v in c.replace("rgba(", "").replace("rgb(", "").replace(")", "").split(",")[:3]]


def measure(im, t, k):
    fg = parse(t["c"])
    x0, y0, x1, y1 = [int(round(v * k)) for v in (t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"])]
    p = int(3 * k)
    H, W = im.shape[:2]
    a = im[max(0, y0 - p):min(H, y1 + p), max(0, x0 - p):min(W, x1 + p)].astype(int)
    mask = np.ones(a.shape[:2], bool)
    mask[(y0 - max(0, y0 - p)):(y0 - max(0, y0 - p)) + (y1 - y0), (x0 - max(0, x0 - p)):(x0 - max(0, x0 - p)) + (x1 - x0)] = False
    ring = a[mask].reshape(-1, 3)
    # inside box: background pixels = 50% farthest from fg (glyph gaps)
    inside = im[y0:y1, x0:x1].reshape(-1, 3).astype(int)
    dist = np.abs(inside - np.array(fg)).sum(1)
    gaps = inside[dist >= np.percentile(dist, 60)]
    r_ring = ratio_arr(fg, ring)
    r_gap = ratio_arr(fg, gaps)
    return fg, np.median(ring, 0).astype(int).tolist(), round(float(np.median(r_ring)), 2), round(float(np.percentile(r_ring, 5)), 2), round(float(np.median(r_gap)), 2), round(float(np.percentile(r_gap, 10)), 2)


for name, texts in D.items():
    im = np.asarray(Image.open(f"/app/.screenshots/{name}.png").convert("RGB"))
    vw = 390 if "390" in name else 340
    vh = 844 if vw == 390 else 720
    k = im.shape[1] / vw
    rows = []
    for t in texts:
        if t["y"] < 2 or t["y"] + t["h"] > vh - 2 or t["x"] < 2 or t["x"] + t["w"] > vw - 2:
            continue
        fg, bg, med, p5, gmed, g10 = measure(im, t, k)
        rows.append((med, p5, gmed, g10, t["t"], t.get("id"), fg, bg))
    rows.sort()
    print(f"== {name}: n={len(rows)} min ring-median={rows[0][0]}")
    focus = ("Dark", "JEE", "11", "12", "Me", "Home", "Good evening", "Physics")
    for r in rows:
        if r[0] < 5.0 or r[4] in focus:
            print("   ", r)
