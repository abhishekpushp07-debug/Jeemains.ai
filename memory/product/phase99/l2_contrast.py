# Pocket L2: contrast of Home text over the background, from l2_contrast.mjs's text-less frames + text boxes.
#   python3 /app/memory/product/phase99/l2_contrast.py /tmp/l2/contrast
# Ratio of the text colour against the background under its box: 10th-percentile luminance for dark text (90th for light
# text), so a few specks do not decide but a real droplet edge does. WCAG AA body text needs 4.5:1.
import glob, json, sys
from PIL import Image
def lum(c):
    f = lambda v: (v / 255) / 12.92 if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
rows = []
for j in sorted(glob.glob(sys.argv[1] + "/*.json")):
    im = Image.open(j[:-5] + ".png").convert("RGB"); px = im.load()
    for t in json.load(open(j)):
        L = sorted(lum(px[x, y]) for y in range(max(0, int(t["y"])), min(im.height, int(t["y"] + t["h"]) + 1)) for x in range(max(0, int(t["x"])), min(im.width, int(t["x"] + t["w"]) + 1)))
        if not L: continue
        lt = lum(t["color"]); dark = lt < 0.4
        bg = L[int(len(L) * (0.1 if dark else 0.9))]
        r = (max(lt, bg) + 0.05) / (min(lt, bg) + 0.05)
        rows.append((j.split("/")[-1][:-5], t["id"], t["text"].replace("\n", " ")[:22], round(r, 2)))
for r in rows: print(("FAIL " if r[3] < 4.5 else "ok   ") + "  ".join(map(str, r)))
print("worst", min(r[3] for r in rows), "fails", sum(r[3] < 4.5 for r in rows))
