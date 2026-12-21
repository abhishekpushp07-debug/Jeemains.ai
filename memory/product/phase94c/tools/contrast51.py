# v5.1 contrast (WCAG 2.x relative luminance) on rendered pixels, per tile hue. shots.mjs `contrast` mode writes, per
# board, A = /tmp/c51_<tag>.png (as shown), B = .B.png (the white ink made transparent, its dark outline kept) and
# C = .C.png (ink and outline hidden), plus the white line boxes (.json); device scale 2. Per line box:
#   glyph   = pixels where A and B differ (the white ink, exactly);
#   outline = pixels where B and C differ (the dark soft outline the ink sits in);
#   ink-vs-outline = the ink core's 10th-percentile luminance (dimmest) vs the outline ring touching the ink (read in
#                    B): its median = the outline's colour (reported per line, min over lines), and the 75th percentile
#                    (the lighter quarter of the ring) as the conservative figure;
#   ink-vs-body    = the same ink vs the 95th-percentile body pixel of C in the box (the candy alone, no outline).
import glob, json, sys
from PIL import Image

def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def lum(p):
    return 0.2126 * lin(p[0]) + 0.7152 * lin(p[1]) + 0.0722 * lin(p[2])

def ratio(a, b):
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)

def diff(p, q):
    return max(abs(p[0] - q[0]), abs(p[1] - q[1]), abs(p[2] - q[2]))

def pct(v, q):
    v = sorted(v)
    return v[max(0, min(len(v) - 1, int(len(v) * q)))]

per = {}
for js in sorted(glob.glob('/tmp/c51_*.json')):
    base = js[:-5]
    A, B, C = (Image.open(f).convert('RGB') for f in (base + '.png', base + '.B.png', base + '.C.png'))
    W, H = A.size; a, b, c = A.load(), B.load(), C.load()
    for t in json.load(open(js)):
        for (x, y, w, h) in t['boxes']:
            x0, y0, x1, y1 = max(0, int(x * 2) - 4), max(0, int(y * 2) - 4), min(W, int((x + w) * 2) + 4), min(H, int((y + h) * 2) + 4)
            box = [(i, j) for i in range(x0, x1) for j in range(y0, y1)]
            glyph = {k for k in box if diff(a[k], b[k]) > 40}
            if len(glyph) < 30:
                continue
            core = [v for v in (lum(a[k]) for k in glyph) if v >= 0.8]  # the ink's solid core (its anti-aliased rim, blended into the outline, left out)
            out = [k for k in box if k not in glyph and diff(b[k], c[k]) > 12 and any((k[0] + di, k[1] + dj) in glyph for di in (-1, 0, 1) for dj in (-1, 0, 1))]  # the ring touching the ink
            body = [lum(c[k]) for k in box if k not in glyph and diff(b[k], c[k]) <= 12]
            if not core or not out:
                continue
            ink = pct(core, 0.1)
            d = per.setdefault(t['hue'], {'o': [], 'b': [], 'n': 0}); d['n'] += 1
            ol = [lum(b[k]) for k in out]
            d['o'].append(ratio(ink, pct(ol, 0.5))); d.setdefault('o75', []).append(ratio(ink, pct(ol, 0.75)))
            if body:
                d['b'].append(ratio(ink, pct(body, 0.95)))

res = {h: {'lines': d['n'], 'ink_vs_outline_min': round(min(d['o']), 2), 'ink_vs_outline_median': round(pct(d['o'], 0.5), 2), 'ink_vs_outline_p75_min': round(min(d['o75']), 2),
           'ink_vs_body_min': round(min(d['b']), 2) if d['b'] else None, 'ink_vs_body_median': round(pct(d['b'], 0.5), 2) if d['b'] else None} for h, d in sorted(per.items())}
json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else '/app/memory/product/phase94c/contrast_v51.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
