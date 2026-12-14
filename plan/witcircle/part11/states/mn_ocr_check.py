"""Scans of a tabstate.py state's own files (official entries): every rank Claude read from a page must also be on that page as
tesseract reads it (300 dpi, psm 11 + 6), a reader apart from Claude's. -> data/<st>/ocr_check.json
Run: python3 mn_ocr_check.py [mn|ml]"""
import gzip, io, json, subprocess, os, sys
import pymupdf
from PIL import Image
sys.path.insert(0, '.')
from audit_all import number_in
import tabstate as T
st = sys.argv[1] if len(sys.argv) > 1 else 'mn'
c = T.CFG[st]; res = {}
for e in T.entries(c):
    if not e.get('hint'):
        continue
    rows = [json.loads(x) for x in gzip.open(f"data/{st}/{e['id']}.jsonl.gz", 'rt')]
    doc = pymupdf.open(f"data/{st}/{e['file']}")
    ocr = {}

    def read_at(p, turn):
        pix = doc[p - 1].get_pixmap(matrix=pymupdf.Matrix(300 / 72, 300 / 72).prerotate(turn), colorspace=pymupdf.csGRAY)
        pix.set_dpi(300, 300)
        return "\n".join(subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', m], input=pix.tobytes('png'), capture_output=True,
                                        env=dict(os.environ, OMP_THREAD_LIMIT='1')).stdout.decode('utf-8', 'ignore') for m in ('11', '6'))
    for p in sorted({r['page'] for r in rows}):
        ocr[p] = read_at(p, e.get('turn', 0))
        mine = [r for r in rows if r['page'] == p]
        if sum(number_in(r['rank'], ocr[p]) for r in mine) * 2 < len(mine):  # a page printed sideways (mirror copies give no turn)
            ocr[p] += "\n" + "\n".join(read_at(p, t) for t in (90, 180, 270) if t != e.get('turn', 0))
    hit = [r['rank'] for r in rows if number_in(r['rank'], ocr[r['page']])]
    miss = [(r['page'], r['sno'], r['rank']) for r in rows if not number_in(r['rank'], ocr[r['page']])]
    joined = {}  # a rank wrapped in its cell ("18927" over "9", Meghalaya): tesseract's word boxes, a number and the digit(s) under it
    for p in sorted({m[0] for m in miss}):
        pix = doc[p - 1].get_pixmap(matrix=pymupdf.Matrix(300 / 72, 300 / 72).prerotate(e.get('turn', 0)), colorspace=pymupdf.csGRAY)
        pix.set_dpi(300, 300)
        tsv = subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', '11', 'tsv'], input=pix.tobytes('png'), capture_output=True,
                             env=dict(os.environ, OMP_THREAD_LIMIT='1')).stdout.decode('utf-8', 'ignore').splitlines()[1:]
        w = [(int(x[6]), int(x[7]), int(x[8]), int(x[9]), x[11].strip(".,|")) for x in (l.split('\t') for l in tsv) if len(x) == 12]
        nums = [x for x in w if x[4].isdigit()]
        joined[p] = {a[4] + b[4] for a in nums if len(a[4]) >= 3 for b in nums if len(b[4]) <= 2 and 0 < b[1] - a[1] < 2 * a[3]
                     and a[0] - a[2] < b[0] < a[0] + a[2]}
        for h in [x for x in w if x[4].lower() == "rank"]:  # the rank column alone (found by its heading), read line by line
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            buf = io.BytesIO()
            img.crop((max(0, h[0] - h[2]), h[1], min(img.width, h[0] + 2 * h[2]), img.height)).save(buf, "PNG", dpi=(300, 300))
            lines = [l.strip(" .,|") for l in subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', '6', '-c',
                     'tessedit_char_whitelist=0123456789'], input=buf.getvalue(), capture_output=True,
                     env=dict(os.environ, OMP_THREAD_LIMIT='1')).stdout.decode('utf-8', 'ignore').splitlines() if l.strip()]
            joined[p] |= set(lines) | {a + b for a, b in zip(lines, lines[1:]) if len(a) >= 3 and len(b) <= 2}
        joined[p] |= {"prefix:" + x[4] for x in nums if len(x[4]) >= 4}
    seen_joined = [m for m in miss if str(m[2]) in joined[m[0]]]
    # a wrapped cell's lone last digit is beyond tesseract (it reads a printed "2" as "9"): only its first line is checked
    seen_prefix = [m for m in miss if m not in seen_joined and "prefix:" + str(m[2])[:-1] in joined[m[0]]]
    miss = [m for m in miss if m not in seen_joined and m not in seen_prefix]
    full = {(r['rank'], r.get('score')) for r in rows if (r['page'], r['sno'], r['rank']) not in seen_prefix + miss}
    res[e['id']] = {'rows': len(rows), 'year': e.get('year'), 'rank_seen_by_ocr': len(hit), 'seen_as_wrapped_cell': len(seen_joined),
                    'first_line_only': [list(m) + [next(r.get('score') for r in rows if (r['page'], r['sno'], r['rank']) == m)]
                                        for m in seen_prefix], 'not_seen': miss, '_full': full}
    print(e['id'], len(rows), 'rank seen by OCR', len(hit), 'as a wrapped cell', len(seen_joined), 'first line only', len(seen_prefix),
          'not seen', miss[:12], flush=True)
# a first-line-only rank is whole only if another official list of the same year has that rank, with the same score, wholly seen by OCR
for k, v in res.items():
    other = set().union(*[w['_full'] for j, w in res.items() if j != k and w['year'] == v['year']] or [set()])
    v['whole_in_other_list'] = [m for m in v['first_line_only'] if m[3] and (m[2], m[3]) in other]
    v['unsettled'] = [m for m in v['first_line_only'] if m not in v['whole_in_other_list']] + v['not_seen']
    print(k, 'first line only', len(v['first_line_only']), 'whole in another list', len(v['whole_in_other_list']),
          'unsettled', v['unsettled'])
for v in res.values():
    del v['_full']
json.dump(res, open(f'data/{st}/ocr_check.json', 'w'), indent=1)
