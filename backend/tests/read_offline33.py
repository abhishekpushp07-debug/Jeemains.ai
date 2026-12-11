"""TEST-ONLY Phase 33: read a synthetic book page by page with book_reader.read_page (no DB) — a fast root-cause aid.
Run: cd /app/backend && set -a && . ./.env && set +a && python tests/read_offline33.py base 30 34
"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from neet_pdf_maker33 import make  # noqa: E402
from tejas.book_pdf import inspect_many  # noqa: E402
from tejas.book_reader import read_page  # noqa: E402


def read(variant):
    raw, truth = make(variant)
    path = f'/tmp/p33_{variant}.pdf'; Path(path).write_bytes(raw)
    data = inspect_many(path, [{'action': 'text', 'page': n} for n in range(1, truth['pages'] + 1)])
    ctx, out = {}, []
    for n, d in enumerate(data, 1):
        m, ctx = read_page(d['lines'], ctx, d.get('geometry', []), d.get('images', []))
        out.append((n, m, dict(ctx), d))
    return out, truth


if __name__ == '__main__':
    v, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    out, truth = read(v)
    for n, m, ctx, d in out[a - 1:b]:
        rs = [(r.role, r.subject[:3], r.number, ''.join(r.option_labels), r.answer) for r in m.regions]
        print(n, m.classification, collections.Counter(r.role for r in m.regions), rs[:4], m.issues[:2], {k: ctx.get(k) for k in ('role', 'subject', 'mock')})
        if '-v' in sys.argv:
            print('   ', [x['text'][:50] for x in d['lines'][:8]])
