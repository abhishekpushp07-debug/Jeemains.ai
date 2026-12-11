"""Phase 39 S1: Score 200 / 650 pictures from the release PDF (moved here from t200_store, unchanged). Runs only inside the sealed
worker (tejas/pdf_seal_worker.py); never in the API process."""
import fitz

SCALE = 2.0


def _crops(doc, it, scale=SCALE):
    """[(role, part, page, rect, png)] for one item: the question piece, each option piece, the worked solution (smaller scale)."""
    out, page, c = [], doc[it['pages']['q'] - 1], it['crops']
    pieces = [('c', 'q', fitz.Rect(c['q']))] + [('c', 'ABCD'[k], fitz.Rect(r)) for k, r in enumerate(c['options'])]
    for role, part, rect in pieces:
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False)
        out.append((role, part, it['pages']['q'], rect, pix.tobytes('png')))
    s = it['solution']
    if s.get('page') and s.get('rect'):
        rect = fitz.Rect(s['rect'])
        pix = doc[s['page'] - 1].get_pixmap(matrix=fitz.Matrix(min(scale, 1.6), min(scale, 1.6)), clip=rect, alpha=False)
        out.append(('s', 'solution', s['page'], rect, pix.tobytes('png')))
    return out


def render_many(raw, items, scale=SCALE):
    doc = fitz.open(stream=raw, filetype='pdf')
    try:
        return [(it['qid'], _crops(doc, it, scale)) for it in items]
    finally:
        doc.close()


def page_png(raw, page, scale=1.4):
    with fitz.open(stream=raw, filetype='pdf') as d:
        if not 1 <= page <= d.page_count:
            raise ValueError('Page nahi hai.')
        return d[page - 1].get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).tobytes('png')


