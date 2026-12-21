"""Phase 76 contrast: WCAG ratio of each face text's colour against the worst rendered panel pixel behind it."""
import json, re
from PIL import Image

def lum(c):
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])

def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

import os, sys
TAG = os.environ.get('TAG', '')
rects = json.load(open(os.environ.get('RECTS', '/tmp/p76/contrast_rects.json')))
out = {}
for look, items in rects.items():
    im = Image.open(f'/tmp/p76/contrast{TAG}_{look}.png').convert('RGB')
    worst = {}
    for it in items:
        col = tuple(int(v) for v in re.findall(r'[\d.]+', it['color'])[:3])
        x0, y0, x1, y1 = int(it['x']), int(it['y']), int(it['x'] + it['w']), int(it['y'] + it['h'])
        px = [im.getpixel((x, y)) for x in range(max(0, x0), min(im.width, x1), 2) for y in range(max(0, y0), min(im.height, y1), 2)]
        if not px:
            continue
        r = min(ratio(col, p) for p in px)
        role = it['role'].replace('keyfact-', '')
        if role not in worst or r < worst[role]['ratio']:
            worst[role] = {'ratio': round(r, 2), 'color': it['color'], 'face': it['face'], 'size': it['size']}
    out[look] = worst
json.dump(out, open(os.environ.get('OUTJ', '/app/memory/product/phase76/contrast.json'), 'w'), indent=1)
for look, w in out.items():
    for role, v in sorted(w.items()):
        print(look, role, v['ratio'], v['color'], v['size'], v['face'])
