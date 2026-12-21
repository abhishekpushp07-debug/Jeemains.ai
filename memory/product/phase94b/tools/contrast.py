# v3 contrast maths (WCAG 2.x relative luminance). For each tile line box: the glyph pixels are the ones nearest the
# text colour; the background is the rest. Worst case = the background pixel (5th percentile toward the text's
# luminance) that is closest in luminance to the text, i.e. a conservative ratio.
import glob, json, re
from PIL import Image

def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def lum(p):
    return 0.2126 * lin(p[0]) + 0.7152 * lin(p[1]) + 0.0722 * lin(p[2])

def ratio(a, b):
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)

out = {}
hues = {}
for js in sorted(glob.glob('/root/p94b/contrast_*.json')):
    tag = js.split('contrast_')[1][:-5]
    im = Image.open(js[:-5] + '.png').convert('RGB')
    per = {}
    for t in json.load(open(js)):
        m = re.findall(r'[\d.]+', t['color'] or '')
        if len(m) < 3:
            continue
        tl = lum(tuple(float(v) for v in m[:3]))
        bg = []
        for (x, y, w, h) in t['boxes']:
            box = im.crop((int(x * 2), int(y * 2), int((x + w) * 2), int((y + h) * 2)))
            ls = sorted(lum(px) for px in box.getdata())
            if not ls:
                continue
            n = len(ls)
            # background = the half of the pixels farthest from the text luminance (glyph coverage < 40 % in a line box)
            half = ls[: n // 2] if tl > 0.5 else ls[n // 2:]
            k = max(0, int(len(half) * 0.95) - 1) if tl > 0.5 else min(len(half) - 1, int(len(half) * 0.05))
            bg.append(half[k])
        if not bg:
            continue
        worst = max(bg) if tl > 0.5 else min(bg)
        look = tag.split('_')[0]
        per.setdefault(t['kind'], []).append(round(ratio(tl, worst), 2))
        hues.setdefault((t.get('hue') or 'none', look), []).append(round(ratio(tl, worst), 2))
    out[tag] = {k: {'tiles': len(v), 'min': min(v), 'median': sorted(v)[len(v) // 2]} for k, v in per.items()}
out['by_hue'] = {f'{h} {l}': {'tiles': len(v), 'min': min(v), 'median': sorted(v)[len(v) // 2]} for (h, l), v in sorted(hues.items())}
print(json.dumps(out['by_hue'], indent=1))
json.dump(out, open('/app/memory/product/phase94b/contrast_v4.json', 'w'), indent=1)
