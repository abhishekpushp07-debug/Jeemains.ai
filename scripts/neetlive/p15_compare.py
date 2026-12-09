"""TEST-ONLY tooling (NeetLive Phase 15, JRN-143..146): before / after walk compare (boxes ±2 px, testids, sideways) + the contrast walk (re-parsed in Python)."""
import collections, json, re, sys
A, B = sys.argv[1], sys.argv[2]


def rgb(c):
    n = [float(x) for x in re.findall(r'[\d.]+', c)]
    return [x * 255 for x in n[:3]] if c.startswith('color(') else n[:3]


def lum(c):
    v = [x / 255 for x in c]; v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]; return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def ratio(a, b):
    a, b = lum(rgb(a)), lum(rgb(b)); return (max(a, b) + .05) / (min(a, b) + .05)


a = json.load(open(A))['boxes']; b = json.load(open(B))['boxes']; bad = []
for k in a:
    for f in ('header', 'first', 'logo'):
        x, y = a[k][f], b[k][f]
        if x and y and max(abs(p - q) for p, q in zip(x, y)) > 2:
            bad.append((k, f, x, y))
    if a[k]['testids'] != b[k]['testids']:
        bad.append((k, 'testids', a[k]['testids'], b[k]['testids']))
    if a[k]['sideways'] != b[k]['sideways']:
        bad.append((k, 'sideways'))
low = [(k, l[0][:24], l[1], l[2], round(ratio(l[1], l[2]), 2)) for k, v in b.items() for l in v['contrast']['low'] if ratio(l[1], l[2]) < 4.5]
print('views', len(a), len(b), 'moved / testid / sideways', bad)
print('contrast: text elements on a flat ground checked', sum(v['contrast']['checked'] for v in b.values()), 'on gradients / images (not computable)', sum(v['contrast']['skipped'] for v in b.values()), 'below', len(low), 'white-on-orange', sum(v['contrast']['whiteOnOrange'] for v in b.values()))
for x in low[:20]:
    print('  LOW', x)
print('theme colour', collections.Counter((k.split('__')[2], v['theme_color']) for k, v in b.items()), 'dark html bg', {v['html_bg'] for k, v in b.items() if '__dark__' in k})
