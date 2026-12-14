"""TEST-ONLY (NeetLive Phase 11.1, JRN-121a): compare a logo mark (rendered SVG or picture) with the mark in the owner's master picture.
Separates the orange layer (hexagon) and the red layer (pulse + arrow) by colour, crops each mark to its own bounding box, scales to 400 px
and scores IoU per layer (1.0 = identical shapes). Writes a side-by-side sheet. Usage: logo_compare.py <candidate.svg|png> <sheet.png>"""
import io, sys
import numpy as np
from PIL import Image

MASTER = '/app/docs/neetlive/brand/owner_2026-12-09/WA0329_MASTER.webp'


def load(p, w=2000):
    if p.endswith('.svg'):
        import cairosvg
        return Image.open(io.BytesIO(cairosvg.svg2png(url=p, output_width=w))).convert('RGB')
    return Image.open(p).convert('RGB')


def layers(im):
    a = np.asarray(im).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    col = (r > 90) & (r - b > 50)
    red = col & (g < 38) & (r - g > 70) & (r < 200)  # the dark red pulse (#A50000..#7A0000); bright #FF3D00 orange stays orange
    orange = col & ~red
    return orange, red


def mark(im):
    o, rd = layers(im)
    rows = np.where((o | rd).any(1))[0]
    # the mark is the tallest coloured block; a wordmark below it is cut at the first empty band
    gaps = np.where(np.diff(rows) > 8)[0]
    end = rows[gaps[0]] if len(gaps) else rows[-1]
    o, rd = o[rows[0]:end + 1], rd[rows[0]:end + 1]
    cols = np.where((o | rd).any(0))[0]
    o, rd = o[:, cols[0]:cols[-1] + 1], rd[:, cols[0]:cols[-1] + 1]
    f = lambda m: np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((400, round(400 * m.shape[0] / m.shape[1])), Image.BILINEAR)) > 127
    return f(o), f(rd)


def iou(a, b):
    h = min(a.shape[0], b.shape[0]); a, b = a[:h], b[:h]
    return (a & b).sum() / max((a | b).sum(), 1)


if __name__ == '__main__':
    cand, sheet = sys.argv[1], sys.argv[2]
    mo, mr = mark(load(MASTER)); co, cr = mark(load(cand))
    so, sr = iou(mo, co), iou(mr, cr)
    print(f'{cand.split("/")[-1]}: orange IoU {so:.3f} red IoU {sr:.3f} score {(so + sr) / 2:.3f} (aspect master {mo.shape[0] / 400:.3f} cand {co.shape[0] / 400:.3f})')
    def pic(o, r):
        x = np.zeros(o.shape + (3,), 'uint8'); x[o] = (255, 140, 0); x[r] = (160, 0, 0); return Image.fromarray(x)
    A, B = pic(mo, mr), pic(co, cr); h = max(A.height, B.height)
    S = Image.new('RGB', (820, h + 10), '#0B122B'); S.paste(A, (5, 5)); S.paste(B, (415, 5)); S.save(sheet)
