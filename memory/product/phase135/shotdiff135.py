"""Phase 135: pixel diff of shots135.mjs pairs. python3 shotdiff135.py <labelA> <labelB> -> share of pixels that differ per screen."""
import glob
import json
import os
import sys

from PIL import Image, ImageChops

A, B = sys.argv[1], sys.argv[2]
out = {}
for fa in sorted(glob.glob(f"/tmp/p135/shots/{A}_*.png")):
    key = os.path.basename(fa)[len(A) + 1:-4]
    fb = f"/tmp/p135/shots/{B}_{key}.png"
    ia, ib = Image.open(fa).convert("RGB"), Image.open(fb).convert("RGB")
    d = ImageChops.difference(ia, ib).convert("L").point(lambda v: 255 if v > 24 else 0)
    n = sum(1 for v in d.getdata() if v)
    box = d.getbbox()
    out[key] = {"pixels_differing": n, "pct": round(100 * n / (ia.width * ia.height), 3), "box": box}
    if n:
        d.save(f"/tmp/p135/shots/diff_{A}_{B}_{key}.png")
    print(f"{key:18} {n:7} px ({out[key]['pct']}%) box={box}")
json.dump(out, open(f"/app/memory/product/phase135/runs/shotdiff_{A}_{B}.json", "w"), indent=1)
