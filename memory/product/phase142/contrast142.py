# Phase 142 (Q-14206, reused from Phase 141): contrast check on the review screens, from shots141.mjs' texts.json + screenshots.
# For every visible text node: its computed colour (alpha blended over the background) against the background colour
# actually painted under it (the most common screenshot colour in its box that is not the text's own colour).
# Usage: python3 contrast141.py <label>  -> prints a summary, writes shots/<label>/contrast.json
import json, sys
from collections import Counter
from PIL import Image

label = sys.argv[1]
base = f"/app/memory/product/phase142/shots/{label}"
data = json.load(open(f"{base}/texts.json"))

def lum(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c[:3]
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a[:3], b[:3])) ** 0.5

out, fails = [], []
for shot in data:
    im = Image.open(shot["file"]).convert("RGB")
    W, H = im.size
    px = im.load()
    for t in shot["texts"]:
        fg = t["fg"]
        x0, y0 = max(0, t["x"]), max(0, t["y"])
        x1, y1 = min(W, t["x"] + max(t["w"], 1)), min(H, t["y"] + max(t["h"], 1))
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        cnt = Counter()
        for yy in range(y0, y1, max(1, (y1 - y0) // 12)):
            for xx in range(x0, x1, max(1, (x1 - x0) // 40)):
                cnt[px[xx, yy]] += 1
        fgc = (fg["r"], fg["g"], fg["b"])
        cands = [c for c, _ in cnt.most_common() if dist(c, fgc) > 60]
        if not cands:
            continue
        bg = cands[0]
        a = fg.get("a", 1)
        eff = tuple(round(fgc[i] * a + bg[i] * (1 - a)) for i in range(3))
        r = round(ratio(eff, bg), 2)
        large = t["size"] >= 24 or (t["size"] >= 18.66 and t["weight"] >= 700)
        rec = {"screen": f'{shot["scheme"]}_{shot["w"]}_{shot["name"]}', "text": t["t"], "id": t["id"], "ratio": r, "size": t["size"], "large": large, "fg": eff, "bg": bg}
        out.append(rec)
        if r < 4.5:
            fails.append(rec)

json.dump({"checked": len(out), "under_4_5": fails}, open(f"{base}/contrast.json", "w"), indent=1)
print("checked", len(out), "text nodes;", "under 4.5:1:", len(fails))
by = Counter(f["screen"] for f in fails)
for k, v in sorted(by.items()):
    print(" ", k, v)
for f in fails[:80]:
    print(f'{f["ratio"]:5.2f} {f["screen"]:24s} {f["id"][:34]:34s} {f["text"][:30]!r} fg={f["fg"]} bg={f["bg"]}')
