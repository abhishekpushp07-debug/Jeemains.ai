"""Score 200 (Tejas 200) · Bloodline and Wing Fire: reads one released question-bank PDF, page by page, without a database.
Gives each item's printed header (ID, mock, position, subject, allocation chapter, score, format, level, bracket, primary path),
its 3-inch question block and 1.2-inch option / response blocks (PDF points), stem and option text, figure presence, the answer
key, the worked-solution region and its nine parts, the mock-order locator and every mock's printed chapter x score map."""
import re

import fitz
from .exam_profile import profile as _exam_profile
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

SERIES = {'BL': 'bloodline', 'WF': 'wingfire'}
NAME = {'bloodline': 'Bloodline', 'wingfire': 'Wing Fire'}
from .exam_profile import profile as _p
SUBJECTS, PER, PAPER = tuple(_p()['subjects']), _p()['per_subject'], _p()['paper']   # JeeLive 3 × 25 = 75; NEET UG 4 × 45 = 180
NUMQ = 5 if _p()['numerical'] else 0   # numerical questions a subject (JEE 5; NEET none: MCQ only)
FIGS = _p()['score_figures']   # credited figures a subject: JEE release DNA 8; NEET no figure-count rule (None)
QBLOCK, OBLOCK, TOL = 216.0, 86.4, 0.8
# the release's sizes come from the profile (Phase 66): JeeLive 75 slots, 2-digit positions, 24 mocks (byte-identical);
# NEET UG 180 slots, 3-digit positions (BL-01-001), the mocks the bank actually prints (memory/neetlive/NEET_SCORE650_BANK_FORMAT.md)
POS = 2 if PAPER < 100 else 3
MOCKS = 24 if _p()['key'] == 'JEE Main' else None
PRACTICE = f"{_p()['key']} 2027 Practice"
ID = re.compile(r'\b(BL|WF)-(\d{2})-(\d{%d})\b' % POS)
HEAD = re.compile(r'^(BL|WF)-(\d{2})-(\d{%d}) Question (\d{1,%d}) (\d{1,2}(?:\.\d+)?)/85 · (Single-correct MCQ|Numerical response)\s*$' % (POS, POS))
BRACKET = re.compile(r'([\[(]\d{2}, \d{2}[\])])')
PARTS = ('Concept', 'Given / required', 'Steps', 'Check', 'Answer', 'Insight', 'Useful shortcut', 'Common mistakes', 'Exam route / attempt advice')
PANEL = (0.957, 0.965, 0.98)


def qid_parts(qid):
    m = ID.fullmatch(qid)
    return (SERIES[m.group(1)], int(m.group(2)), int(m.group(3))) if m else (None, None, None)


def subject_of(pos):
    return SUBJECTS[(pos - 1) // PER] if 1 <= pos <= PAPER else None


def _near(a, b, tol=TOL):
    return abs(a - b) <= tol


def _rect(r):
    return [round(r.x0, 2), round(r.y0, 2), round(r.x1, 2), round(r.y1, 2)]


def _toc_pages(doc):
    """Section start pages from the PDF outline (one-based)."""
    out = {}
    for level, title, page in doc.get_toc():
        if level == 1:
            out[title.strip()] = page
    return out


def _lines(page):
    return [ln.strip() for ln in page.get_text().split('\n') if ln.strip()]


def _numbers(tokens):
    return all(re.fullmatch(r'\d+', t) for t in tokens)


def read_table(page, nbins):
    """A printed chapter x score table (detailed mock map / combined plan): [(name, [bin counts], total, num, fig)]."""
    lines, rows, name, i = _lines(page), [], [], 0
    try:
        i = lines.index('Fig') + 1
    except ValueError:
        return rows
    width = nbins + 3
    while i < len(lines):
        t = lines[i]
        if re.fullmatch(r'\d+', t):
            nums = lines[i:i + width]
            if len(nums) == width and _numbers(nums) and name:
                v = [int(x) for x in nums]
                rows.append((' '.join(name), v[:nbins], v[nbins], v[nbins + 1], v[nbins + 2]))
                name, i = [], i + width
                continue
            name, i = [], i + 1
            continue
        if t in ('Index', PRACTICE) or t.startswith('Subject t'):
            break
        name.append(t)
        i += 1
    return rows


def read_mock_maps(doc, first, nbins):
    """{mock: {'subjects': {S: {'total':..,'num':..,'fig':..,'bins':[..], 'chapters': {alloc: {'bins':[..],'total','num','fig'}}}}, 'total': [...]}}."""
    out = {}
    for m in range(1, (MOCKS or len(doc)) + 1):
        if first + m - 2 >= len(doc):
            break
        page = doc[first + m - 2]
        text = page.get_text()
        found = re.search(r'Mock (\d{2}) / %d slots' % PAPER, text)
        if not found and MOCKS is None:
            break   # NEET: the maps end where the bank's mocks end
        if not found or int(found.group(1)) != m:
            continue
        subjects, cur, total = {}, None, None
        for name, bins, tot, num, fig in read_table(page, nbins):
            if name in SUBJECTS:
                cur = subjects.setdefault(name, {'bins': bins, 'total': tot, 'num': num, 'fig': fig, 'chapters': {}})
            elif name == 'Mock total':
                total = {'bins': bins, 'total': tot, 'num': num, 'fig': fig}
            elif cur is not None:
                cur['chapters'][name] = {'bins': bins, 'total': tot, 'num': num, 'fig': fig}
        out[m] = {'subjects': subjects, 'total': total}
    return out


def read_locator(doc, first):
    """{mock: [(position, id, page)]} from the 24 mock-order locator pages."""
    out = {}
    for m in range(1, (MOCKS or len(doc)) + 1):
        if first + m - 2 >= len(doc):
            break
        tokens = _lines(doc[first + m - 2])
        found = re.search(r'Mock (\d{2}) / Question locator', ' '.join(tokens))
        if not found:
            if MOCKS is None:
                break
            continue
        rows = []
        for k, t in enumerate(tokens[:-1]):
            if ID.fullmatch(t) and re.fullmatch(r'\d{1,4}', tokens[k + 1]):
                _, mock, pos = qid_parts(t)
                rows.append((pos, t, int(tokens[k + 1])))
        out[int(found.group(1))] = sorted(rows)
    return out


def read_keys(doc, first, last):
    """{id: printed key} from the answer-key pages (a letter for an MCQ, a signed integer for a numerical response)."""
    out = {}
    for p in range(first - 1, last):
        tokens = _lines(doc[p])
        for k, t in enumerate(tokens[:-1]):
            if ID.fullmatch(t) and re.fullmatch(r'[A-D]|[+\-−]?\d{1,20}', tokens[k + 1]):
                out[t] = tokens[k + 1].replace('−', '-')
    return out


def _blocks(drawings):
    q, opts, panels = None, [], []
    for d in drawings:
        r = d['rect']
        if d.get('type') != 'fs' or not _near(r.x0, 42, 1.5) or r.width < 400:
            if d.get('type') == 'fs' and d.get('fill') and all(_near(a, b, 0.01) for a, b in zip(d['fill'], PANEL)):
                panels.append(r)
            continue
        if _near(r.height, QBLOCK) and q is None:
            q = r
        elif _near(r.height, OBLOCK):
            opts.append(r)
    return q, sorted(opts, key=lambda r: r.y0), panels


def _text_in(page, rect, exclude=()):
    words = [w for w in page.get_text('words', clip=rect) if not any(fitz.Rect(w[:4]).intersects(e) for e in exclude)]
    lines, last = [], None
    for w in sorted(words, key=lambda w: (w[5], w[6], w[7])):
        key = (w[5], w[6])
        if key != last:
            lines.append([])
            last = key
        lines[-1].append(w[4])
    return '\n'.join(' '.join(x) for x in lines).strip()


def _content_box(page, rect, skip_x=None):
    """The tight box of what is printed inside rect (text and linework), ignoring the block frame and an option's letter column."""
    box = fitz.Rect()
    for w in page.get_text('words', clip=rect):
        r = fitz.Rect(w[:4])
        if skip_x and r.x1 <= skip_x:
            continue
        box |= r
    for d in page.get_drawings():
        r = d['rect']
        if not rect.contains(r) or r == rect or (r.width > rect.width - 4 and r.height > rect.height - 4):
            continue
        if skip_x and r.x1 <= skip_x + 1:
            continue
        box |= r
    for info in page.get_image_info():
        r = fitz.Rect(info['bbox'])
        if rect.intersects(r):
            box |= (r & rect)
    return box


def read_question(page, number):
    """One question page: header, blocks, text, figures. Problems are listed, never guessed."""
    out = {'page': number, 'problems': []}
    lines = _lines(page)
    heads = [(i, HEAD.match(t)) for i, t in enumerate(lines) if HEAD.match(t)]
    if len(heads) != 1:
        out['problems'].append(f'page {number}: {len(heads)} question headers')
        return out
    i, m = heads[0]
    qid = f'{m.group(1)}-{m.group(2)}-{m.group(3)}'
    out.update(id=qid, header_number=int(m.group(4)), score=float(m.group(5)), format='mcq' if m.group(6).startswith('Single') else 'integer')
    crumb = lines[i - 1] if i >= 1 else ''
    if '›' in crumb:
        s, alloc = [x.strip() for x in crumb.split('›', 1)]
        out.update(subject=s, alloc=alloc)
    meta = lines[i + 1] if i + 1 < len(lines) else ''
    parts = [x.strip() for x in meta.split('·')]
    out['level'] = parts[0] if parts else ''
    b = BRACKET.search(meta)
    out['bracket'] = b.group(1) if b else ''
    share = re.search(r'Historical group share ([\d.]+)%', meta)
    out['share'] = float(share.group(1)) / 100 if share else None
    pw = re.search(r'PW original (\S+)', meta)
    out['pw'] = pw.group(1) if pw else None
    drawings = page.get_drawings()
    q, opts, panels = _blocks(drawings)
    if q is None:
        out['problems'].append(f'{qid}: 3-inch question block not found')
        return out
    head_y = next((b[3] for b in page.get_text('blocks') if HEAD.match(b[4].strip())), 100)
    region = [ln.strip() for ln in page.get_text(clip=fitz.Rect(42, head_y + 1, 553.3, (q.y0 - 1) if q else 168)).split('\n') if ln.strip()]
    groups = []
    for ln in region[1:]:
        if not groups or ln.startswith(('Secondary ', 'Third ')):
            groups.append(ln)
        else:
            groups[-1] += ' ' + ln
    def split_path(text):
        bits = [x.strip() for x in text.split('›')] if text else []
        return {'chapter': bits[0] if bits else '', 'topic': bits[1] if len(bits) > 1 else '', 'subtopic': ' › '.join(bits[2:]) if len(bits) > 2 else ''}
    out['primary'] = split_path(groups[0] if groups else '')
    out['secondary'] = split_path(next((g[len('Secondary '):] for g in groups if g.startswith('Secondary ')), ''))
    out['third'] = split_path(next((g[len('Third '):] for g in groups if g.startswith('Third ')), ''))
    panel = [r for r in panels if q.contains(r)]
    out['blocks'] = {'q': _rect(q), 'q_h': round(q.height, 2), 'options': [_rect(r) for r in opts], 'o_h': [round(r.height, 2) for r in opts]}
    out['stem'] = _text_in(page, q, exclude=panel)
    out['figure_text'] = _text_in(page, panel[0]) if panel else ''
    images = [fitz.Rect(x['bbox']) for x in page.get_image_info() if q.intersects(fitz.Rect(x['bbox']))]
    out['figure'] = bool(panel or images)
    want = 4 if out['format'] == 'mcq' else 1
    if len(opts) != want:
        out['problems'].append(f'{qid}: {len(opts)} response blocks, {want} expected')
    if not _near(q.height, QBLOCK) or any(not _near(r.height, OBLOCK) for r in opts):
        out['problems'].append(f'{qid}: block height differs from 216 / 86.4 pt')
    letters, texts, figs = [], [], []
    if out['format'] == 'mcq':
        for k, r in enumerate(opts[:4]):
            raw = _text_in(page, r)
            lab = re.match(r'^([A-D])\.\s*', raw)
            letters.append(lab.group(1) if lab else '')
            texts.append(re.sub(r'^[A-D]\.\s*', '', raw).strip())
            inner = [d for d in drawings if r.contains(d['rect']) and d['rect'] != r and not (d['rect'].width < 1 and _near(d['rect'].x0, 74, 1.5))]
            figs.append(bool(inner) or any(r.intersects(fitz.Rect(x['bbox'])) for x in page.get_image_info()))
        if letters != ['A', 'B', 'C', 'D'][:len(letters)] or len(letters) != 4:
            out['problems'].append(f'{qid}: option letters {letters}')
    out.update(options=texts, option_figures=figs)
    # display crops: the question block trimmed to its printed content (bottom only); each option's content without its printed letter
    inner = fitz.Rect(q.x0 + 2, q.y0 + 2, q.x1 - 2, q.y1 - 2)
    box = _content_box(page, inner)
    qcrop = fitz.Rect(inner.x0, inner.y0, inner.x1, min(inner.y1, (box.y1 if not box.is_empty else inner.y0 + 40) + 10))
    crops = {'q': _rect(qcrop), 'options': []}
    for r in opts[:4] if out['format'] == 'mcq' else []:
        oin = fitz.Rect(76, r.y0 + 2, r.x1 - 2, r.y1 - 2)
        cb = _content_box(page, oin, skip_x=76)
        if cb.is_empty:
            out['problems'].append(f'{qid}: an option block is empty')
            cb = fitz.Rect(oin.x0, oin.y0, oin.x0 + 40, oin.y1)
        crops['options'].append(_rect(fitz.Rect(max(oin.x0, cb.x0 - 6), max(oin.y0, cb.y0 - 6), min(oin.x1, cb.x1 + 8), min(oin.y1, cb.y1 + 6))))
    out['crops'] = crops
    if not out.get('subject') or not out['stem']:
        out['problems'].append(f'{qid}: subject or stem missing')
    return out


def read_solution(page, number):
    """[(id, region rect, parts found, printed answer)] for each worked solution on one page."""
    found = []
    for blk in page.get_text('blocks'):
        text = blk[4].strip()
        m = re.match(r'^(BL|WF)-(\d{2})-(\d{%d}) · ' % POS, text)
        if m:
            found.append((f'{m.group(1)}-{m.group(2)}-{m.group(3)}', fitz.Rect(blk[:4])))
    out = []
    backs = [fitz.Rect(b[:4]) for b in page.get_text('blocks') if b[4].strip() == 'Back to question']
    heads = {}
    for blk in page.get_text('blocks'):
        if re.match(r'^(Question|Solution) \d{1,%d}\s*$' % POS, blk[4].strip()):
            heads[round(blk[3], 1)] = fitz.Rect(blk[:4])
    for k, (qid, r) in enumerate(found):
        above = [h for y, h in heads.items() if h.y1 <= r.y0 + 1 and r.y0 - h.y1 < 20]
        top = (above[0].y0 if above else r.y0) - 4
        nxt = found[k + 1][1].y0 - 30 if k + 1 < len(found) else 800
        below = [b for b in backs if b.y0 > r.y0 and b.y0 < nxt + 30]
        bottom = (below[0].y0 - 3) if below else nxt
        region = fitz.Rect(42, max(48, top), 553.3, min(800, bottom))
        text = page.get_text(clip=region)
        got = [p for p in PARTS if (p == 'Steps' and re.search(r'^\s*1\. ', text, re.M)) or (p != 'Steps' and re.search(r'^\s*' + re.escape(p), text, re.M))]
        ans = re.search(r'^\s*Answer\s+(?:Enter\s+|\()?([A-D](?=\))|[+\-−]?\d+)\b', text, re.M)
        out.append({'id': qid, 'page': number, 'rect': _rect(region), 'parts': got, 'printed': ans.group(1).replace('−', '-') if ans else '',
                    'text': text.strip()[:6000]})
    return out


def read_pdf(raw, progress=None):
    """The whole release: {'series', 'pages', 'sections', 'items': {id: {...}}, 'locator', 'keys', 'mock_maps', 'problems'}."""
    doc = fitz.open(stream=raw, filetype='pdf')
    try:
        toc = _toc_pages(doc)
        title = (doc.metadata or {}).get('title', '')
        series = 'bloodline' if title.lower().startswith('bloodline') else 'wingfire' if title.lower().startswith('wing fire') else None
        need = ('Chapter and difficulty weightage', 'Mock-order question locator', 'Chapter directory')
        problems = [f'PDF outline lacks "{n}"' for n in need if n not in toc]
        first_q = next((p for p in range(1, len(doc) + 1) if 'QUESTIONS' in doc[p - 1].get_text()[:120]), None)
        first_k = next((p for p in range(first_q or 1, len(doc) + 1) if 'ANSWER KEY' in doc[p - 1].get_text()[:120]), None)
        first_s = next((p for p in range(first_k or 1, len(doc) + 1) if 'WORKED SOLUTIONS' in doc[p - 1].get_text()[:120]), None)
        if not (series and first_q and first_k and first_s):
            raise ValueError(f'Yeh {SCORE} ka question bank PDF nahi lagta (Questions / Answer key / Worked solutions nahi mile).')
        nbins = 4 if series == 'bloodline' else 6
        mock_first = 6
        maps = read_mock_maps(doc, mock_first, nbins)
        locator = read_locator(doc, toc.get('Mock-order question locator', 33))
        keys = read_keys(doc, first_k, first_s - 1)
        items = {}
        for p in range(first_q, first_k):
            it = read_question(doc[p - 1], p)
            problems += it.pop('problems')
            if it.get('id'):
                if it['id'] in items:
                    problems.append(f"{it['id']}: printed twice (pages {items[it['id']]['page']} and {p})")
                items[it['id']] = it
            if progress and p % 200 == 0:
                progress('sawaal', p - first_q, first_k - first_q)
        solutions = {}
        for p in range(first_s, len(doc) + 1):
            for s in read_solution(doc[p - 1], p):
                solutions.setdefault(s['id'], s)
            if progress and p % 200 == 0:
                progress('solution', p - first_s, len(doc) + 1 - first_s)
        for qid, it in items.items():
            it['key'] = keys.get(qid, '')
            it['solution'] = solutions.get(qid)
        return {'series': series, 'pages': len(doc), 'sections': {'questions': first_q, 'answer_key': first_k, 'solutions': first_s},
                'items': items, 'locator': locator, 'keys': keys, 'mock_maps': maps, 'problems': problems, 'nbins': nbins}
    finally:
        doc.close()
