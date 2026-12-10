"""TEST-ONLY tooling (NeetLive Phase 19): summary of a P19 walk (p11_boxes.py with P19=1) and, given a before file, the layout / testid diff.
python3 scripts/neetlive/p19_summary.py <walk.json> [before.json]"""
import collections, json, sys

ART = {('Home', 'Rank', 'My Tests', 'Mission')}


def main():
    b = json.load(open(sys.argv[1]))['boxes']
    a = json.load(open(sys.argv[2]))['boxes'] if len(sys.argv) > 2 else None
    tot = lambda k: sum((v.get('contrast') or {}).get(k) or 0 for v in b.values())
    low = collections.Counter(); artefact = collections.Counter(); icons = collections.Counter(); teal = collections.Counter()
    for k, v in b.items():
        c = v.get('contrast') or {}; pg, w, th = k.split('__')[:3]
        for l in c.get('low', []):
            pix = l[6] if len(l) > 6 else None  # pixel-sampled ground (text hidden); for a plain 'solid' DOM ground it is the truth (pseudo-element grounds), glass / gradient keep the DOM worst case
            if l[2].startswith('solid') and pix is not None and pix >= 4.5:
                artefact[(pg, th, l[0][:12], l[3], pix)] += 1; continue
            low[(pg, th, l[0][:22], l[1], l[2], l[3], l[4][:28], pix)] += 1
        for l in c.get('iconLow', []):
            icons[(pg, th, l[0], l[1], l[2], l[3], l[4])] += 1
        for l in c.get('tealOff', []):
            teal[(pg, th, l[1])] += 1
    print('views', len(b), 'texts', tot('checked'), 'glass texts', tot('glassChecked'), 'icons', tot('icons'), 'white-on-orange', tot('whiteOnOrange'))
    print('text below', sum(low.values()), 'distinct', len(low)); [print(' ', c, k) for k, c in sorted(low.items())]
    print('DOM-only lows disproved by the pixel ground', sum(artefact.values())); [print(' ', c, k) for k, c in sorted(artefact.items())]
    print('icons below 3:1', sum(icons.values())); [print(' ', c, k) for k, c in sorted(icons.items())]
    print('teal text not Teal Ink', sum(teal.values())); [print(' ', c, k) for k, c in sorted(teal.items())]
    print('sideways', sorted(k for k, v in b.items() if v.get('sideways')))
    if a:
        com = [k for k in a if k in b]
        moved = [k for k in com if any(abs(p - q) > 2 for x in ('header', 'first') for p, q in zip(a[k].get(x) or [], b[k].get(x) or []))]
        tid = [(k, a[k]['testids'], b[k]['testids']) for k in com if a[k]['testids'] != b[k]['testids']]
        print('compared', len(com), 'moved', moved, 'testids differ', tid)


main()
