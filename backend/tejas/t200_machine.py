"""Score 200 · the main upload machine's own cutting engine (PDF Engine 2.0, book_pdf.run, same sandbox) cuts every question a second
time, independently of the Score 200 reader. Both agree when the machine finds the same printed boxes, its pictures stay inside them,
and nothing dark is printed in a box outside the machine's picture. A question where they differ is held for the owner's eye."""
import os
import tempfile

import fitz
import numpy as np

from .book_pdf import run
from .exam_profile import profile as _exam_profile
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

BATCH, TOL, DARK, LEFT, SPARE = 24, 3.0, 150, 76, 6


def _pts(r, W, H):
    return [r[0] * W, r[1] * H, r[2] * W, r[3] * H]


def _inside(a, b):
    return a[0] >= b[0] - TOL and a[1] >= b[1] - TOL and a[2] <= b[2] + TOL and a[3] <= b[3] + TOL


def _near(a, b):
    return all(abs(x - y) <= TOL for x, y in zip(a, b))


def _boxes(it):
    return [it['blocks']['q'], *it['blocks']['options']] if it['format'] == 'mcq' else [it['blocks']['q']]


def _request(page, it):
    W, H, bl = page.rect.width, page.rect.height, _boxes(it)
    rect = [min(b[0] for b in bl) / W, min(b[1] for b in bl) / H, max(b[2] for b in bl) / W, max(b[3] for b in bl) / H]
    return {'action': 'cut', 'page': it['page'], 'rect': [round(x, 5) for x in rect], 'labels': ['A', 'B', 'C', 'D'] if it['format'] == 'mcq' else []}


def dark_outside(page, b, r, skip_x=None):
    """Dark printed pixels inside box b but outside the picture r (the box's own border and an option's printed letter left out)."""
    B = fitz.Rect(b[0] + 2.5, b[1] + 2.5, b[2] - 2.5, b[3] - 2.5)
    if skip_x:
        B.x0 = max(B.x0, skip_x)
    pix = page.get_pixmap(clip=B, matrix=fitz.Matrix(1.5, 1.5), colorspace=fitz.csGRAY, alpha=False)
    ink = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.stride)[:, :pix.width] < DARK
    R = fitz.Rect(r[0] - 1.5, r[1] - 1.5, r[2] + 1.5, r[3] + 1.5)
    ys, xs = B.y0 + (np.arange(pix.height) + 0.5) / 1.5, B.x0 + (np.arange(pix.width) + 0.5) / 1.5
    kept = np.outer((ys >= R.y0) & (ys <= R.y1), (xs >= R.x0) & (xs <= R.x1))
    return int((ink & ~kept).sum())


def verdict(it, cut, page):
    """'' when the machine's cut agrees with the Score 200 boxes, else why (in the owner's words)."""
    if not cut or cut.get('status') not in ('ok', 'trim'):
        return f"machine ne nahi kaata ({(cut or {}).get('reason') or (cut or {}).get('status') or 'koi jawab nahi'})"[:160]
    W, H, boxes = page.rect.width, page.rect.height, _boxes(it)
    frames = [_pts(f, W, H) for f in cut.get('frames') or []]
    if not all(any(_near(f, b) for f in frames) for b in boxes):
        return f'machine ko {len(frames)} box mile, {SCORE} ko {len(boxes)}'
    for part, b in zip(['q', 'A', 'B', 'C', 'D'], boxes):
        name = 'sawaal' if part == 'q' else f'option {part}'
        piece = (cut.get('pieces') or {}).get(part)
        if not piece:
            return f'{name} ki picture machine ne nahi banayi'
        r = _pts(piece['rect'], W, H)
        if not _inside(r, b):
            return f'{name} ki picture apne box se bahar'
        left = dark_outside(page, b, r, LEFT if part != 'q' else None)
        if left > SPARE:
            return f'{name} ka kuch chhapa hissa machine ki picture se bahar ({left} pixel)'
    return ''


def machine_cuts(raw, items, progress=None):
    """{qid: '' (both cuts agree) or why} for every item the Score 200 reader found its boxes for."""
    from . import pdf_seal   # Phase 39 S1 (L4): page sizes and the verdicts come from the sealed worker; this process never opens the PDF
    rows = [it for it in items.values() if it.get('blocks') and it.get('page')]
    out = {}
    with tempfile.TemporaryDirectory(prefix='t200-machine-') as tmp:
        path = os.path.join(tmp, 'source.pdf')
        with open(path, 'wb') as f:
            f.write(raw)
        sizes = pdf_seal.call(raw, 'page_sizes', pages=sorted({it['page'] for it in rows})) if rows else {}
        for k in range(0, len(rows), BATCH):
            group = rows[k:k + BATCH]
            try:
                got = run(path, [_request(_Size(*sizes[str(it['page'])]), it) for it in group])
            except ValueError as e:
                got = [{'error': str(e)}] * len(group)
            ask = [(it, r.get('cut')) for it, r in zip(group, got) if not r.get('error')]
            said = iter(pdf_seal.call(raw, 'verdicts', rows=ask) if ask else [])
            for it, r in zip(group, got):
                out[it['id']] = f"machine ne nahi kaata ({r['error'][:100]})" if r.get('error') else next(said)
            if progress:
                progress('original machine cut', k + len(group), len(rows))
    return out


class _Size:
    """Just a page's size, for _request (the page itself stays in the sealed worker)."""
    def __init__(self, w, h):
        self.rect = type('R', (), {'width': w, 'height': h})()
