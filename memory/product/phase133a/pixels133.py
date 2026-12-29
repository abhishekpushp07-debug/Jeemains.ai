"""Q-13302: differing pixels per screen between two pixels133.mjs runs.
Usage: python pixels133.py <out> <labelA> <labelB>  -> table of changed pixels (channel delta > 2) and the max delta."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

out, a, b = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
tot = 0
for fa in sorted((out / a).glob("*.png")):
    fb = out / b / fa.name
    A = np.asarray(Image.open(fa).convert("RGB"), dtype=np.int16)
    B = np.asarray(Image.open(fb).convert("RGB"), dtype=np.int16)
    if A.shape != B.shape:
        print(f"{fa.stem:26s} SIZE {A.shape} vs {B.shape}")
        continue
    d = np.abs(A - B).max(axis=2)
    n = int((d > 2).sum())
    tot += n
    print(f"{fa.stem:26s} changed_px={n:7d} max_delta={int(d.max()):3d}")
print("total changed px", tot)
