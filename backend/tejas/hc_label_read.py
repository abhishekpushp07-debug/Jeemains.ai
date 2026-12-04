"""High Chance "Machine se kaato" (pocket 1): a label-style book (PHY-001, CHE-001, MAT-001 ...) read from its own print, free, no AI.
Input is the safe PDF reader's page text (lines with their place on the page). Each page is a question, key, solution or index page.
A question runs from its label to the next label (or a UNIT heading), its picture box from just under the label line. Options are the
lone letters A-D with the words beside them. The answer comes from the key table (QUESTION / KEY / ... / PAGE, read by its own column
headers), the solution from the PAGE column, and the "Answer (D)" printed on the solution is checked against the key. The chapter comes
from the UNIT heading above a question or the book's own index, matched to the official NTA unit. Nothing is dropped quietly: a question
that can't be used says why. Pure code: no database, no AI."""
import re
from collections import Counter

from .hc_ai_read import answer_of, unit_name
from .hc_chapters import key_of
from .hc_gaps import unit_of

LABEL = re.compile(r'^([A-Z]{2,5})-(\d{2,4})$')
UNIT = re.compile(r'^unit\s*(\d{1,2})\b', re.I)
LETTER = re.compile(r'^\(?([A-D])[).]?$')
NUMBER = re.compile(r'^\d{2,4}$')
ANSWER_MCQ = re.compile(r'Answer\b(?!\s*key)[\s\S]{0,160}?\(\s*([A-D])\s*\)')   # "(D)" may sit a few lines under "Answer"
ANSWER_NUM = re.compile(r'Answer\b(?!\s*key)\s*\n?([^\n]{0,120})')
TOP, BOTTOM = .045, .958        # the printed header and footer bands
LEFT, RIGHT = .06, .94          # the page's text width, with a little margin
ROW = .012                      # lines closer than this (centre to centre) share a row


def printed_number(line):
    """'10ϕ=21 when ϕ is in eV' -> '21'; '12.5' -> '12.5'; '' when no number is printed."""
    tail = line.rsplit('=', 1)[-1]
    m = re.search(r'[-+−]?\d+(?:\.\d+)?', tail)
    return m.group(0).replace('−', '-') if m else ''


def _mid(l):
    return (l['rect'][1] + l['rect'][3]) / 2


def _body(lines):
    return [l for l in lines if TOP < l['rect'][1] and l['rect'][3] < BOTTOM]


def kind_of(lines, prefix):
    """'index' | 'key' | 'solution' | 'question' | 'other' for one page."""
    words = {l['text'].strip() for l in lines}
    head = ' '.join(l['text'] for l in lines if l['rect'][1] <= TOP or l['rect'][3] >= BOTTOM).lower()
    text = '\n'.join(l['text'] for l in lines)
    if 'index' in head:
        return 'index'
    if {'QUESTION', 'KEY'} <= words and ({'PAGE', 'RESULT'} & words):   # the key table's own capital headers
        return 'key'
    if ANSWER_MCQ.search(text) or re.search(r'(?im)^answer\b(?!\s*key)', text) or 'solution' in head:
        return 'solution'
    if any((m := LABEL.match(l['text'].strip())) and m.group(1) == prefix for l in lines):
        return 'question'
    return 'other'


def prefix_of(pages):
    """The book's label (PHY, CHE, MAT ...): the commonest one, if it is printed at least 5 times."""
    c = Counter(m.group(1) for lines in pages for l in lines if (m := LABEL.match(l['text'].strip())))
    top = c.most_common(1)
    return top[0][0] if top and top[0][1] >= 5 else ''


def _unit_name(subject, number, name):
    u = unit_of(subject, key_of(name)) if name else None
    return unit_name(subject, u) if u else ''


def _options(region):
    """The lone letters A-D in a question and the words on their row, up to the next letter."""
    letters = sorted([(LETTER.match(l['text'].strip()).group(1), l) for l in region if LETTER.match(l['text'].strip())], key=lambda x: x[0])
    out = {}
    for k, (letter, l) in enumerate(letters):
        row = [x for x in region if x is not l and abs(_mid(x) - _mid(l)) < ROW and x['rect'][0] > l['rect'][0]]
        nxt = [o['rect'][0] for _, o in letters if o is not l and abs(_mid(o) - _mid(l)) < ROW and o['rect'][0] > l['rect'][0]]
        edge = min(nxt) if nxt else 1.0
        words = ' '.join(x['text'].strip() for x in sorted(row, key=lambda x: x['rect'][0]) if x['rect'][0] < edge)
        out.setdefault(letter, words[:600])
    first = min((l['rect'][1] for _, l in letters), default=None)
    return out, first


def questions(pages, kinds, prefix, subject):
    """Every labelled question in the question pages: [{label, number, page, boxes, type, text, options, heading}]."""
    out, unit = [], ''
    for n, lines in enumerate(pages, 1):
        if kinds[n - 1] != 'question':
            continue
        body = sorted(_body(lines), key=lambda l: (l['rect'][1], l['rect'][0]))
        marks = []   # (y, kind, line): labels and UNIT headings, in reading order
        for i, l in enumerate(body):
            t = l['text'].strip()
            if (m := LABEL.match(t)) and m.group(1) == prefix:
                marks.append((l['rect'][1], 'label', l))
            elif UNIT.match(t):
                nxt = next((x for x in body[i + 1:] if x['rect'][1] > l['rect'][1] + .002), None)
                marks.append((l['rect'][1], 'unit', (int(UNIT.match(t).group(1)), nxt['text'].strip() if nxt else '')))
        for k, (y, what, l) in enumerate(marks):
            if what == 'unit':
                unit = _unit_name(subject, *l)
                continue
            row = [x for x in body if x is not l and abs(_mid(x) - _mid(l)) < ROW]
            kind = 'integer' if any(re.search(r'numer|integer', x['text'], re.I) for x in row) else 'mcq'
            top = max(x['rect'][3] for x in [l] + row) + .003
            end = marks[k + 1][0] - .006 if k + 1 < len(marks) else None
            region = [x for x in body if x['rect'][1] >= top - .001 and (end is None or x['rect'][3] <= end + .004)]
            low = max([x['rect'][3] for x in region] + [top + .02])
            bottom = max(end - .010, low + .004) if end is not None else low + .02   # stop before the next card's edge; the last one keeps its box border
            options, first = _options(region) if kind == 'mcq' else ({}, None)
            text = ' '.join(x['text'].strip() for x in region if first is None or x['rect'][3] <= first + .002)
            out.append({'label': l['text'].strip(), 'number': int(LABEL.match(l['text'].strip()).group(2)), 'page': n,
                        'boxes': [(n, [LEFT, round(top, 4), RIGHT, round(min(bottom, BOTTOM), 4)])], 'type': kind, 'text': text[:4000],
                        'options': [options.get(c, '') for c in 'ABCD' if c in options] if options else [], 'heading': unit})
    return out


def keys(pages, kinds, prefix):
    """The key table, read by its own column headers: {label: {'key': 'D', 'page': 170}}."""
    out = {}
    for n, lines in enumerate(pages, 1):
        if kinds[n - 1] != 'key':
            continue
        head = {l['text'].strip().upper(): l['rect'][0] for l in lines if l['text'].strip().upper() in ('QUESTION', 'KEY', 'RESULT', 'PAGE')}
        kx, rx, px = head.get('KEY'), head.get('RESULT'), head.get('PAGE')
        for l in lines:
            m = LABEL.match(l['text'].strip())
            if not m or m.group(1) != prefix:
                continue
            row = [x for x in lines if x is not l and abs(_mid(x) - _mid(l)) < ROW]
            key = next((x['text'].strip() for x in sorted(row, key=lambda x: x['rect'][0])
                        if kx is not None and kx - .02 <= x['rect'][0] < (rx - .01 if rx else (px - .03 if px else 1))), '')
            page = next((int(x['text']) for x in row if px is not None and x['rect'][0] >= px - .03 and x['text'].strip().isdigit()), None)
            out.setdefault(l['text'].strip(), {'key': key, 'page': page})
    return out


def solutions(pages, kinds, table):
    """{label: (first page, last page, printed answer)} from the PAGE column; a solution runs until the next one starts."""
    starts = sorted({v['page'] for v in table.values() if v['page'] and 1 <= v['page'] <= len(pages) and kinds[v['page'] - 1] == 'solution'})
    out = {}
    for label, v in table.items():
        s = v['page']
        if s not in starts:
            continue
        e = s
        while e + 1 <= len(pages) and kinds[e] == 'solution' and e + 1 not in starts:
            e += 1
        text = '\n'.join(l['text'] for p in range(s, e + 1) for l in pages[p - 1])
        mcq, num = ANSWER_MCQ.search(text), ANSWER_NUM.search(text)
        out[label] = (s, e, mcq.group(1) if mcq else '', printed_number(num.group(1)) if num else '')
    return out


def index_units(pages, kinds, subject):
    """{number: official unit} from the book's own index pages (a UNIT line, its name, then question numbers)."""
    out = {}
    for n, lines in enumerate(pages, 1):
        if kinds[n - 1] != 'index':
            continue
        body, unit = _body(lines), ''
        for i, l in enumerate(body):
            t = l['text'].strip()
            if UNIT.match(t):
                rest = re.sub(r'^unit\s*\d{1,2}\b\s*[/·:-]?\s*', '', t, flags=re.I)
                name = rest if rest and 'index' not in rest.lower() else (body[i + 1]['text'] if i + 1 < len(body) else '')
                unit = _unit_name(subject, int(UNIT.match(t).group(1)), name.split('·')[0].strip())
            elif unit and NUMBER.match(t):
                out.setdefault(int(t), unit)
    return out


def _ranges(nums):
    out = []
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return out


def understand(pages, subject):
    """pages: [[line, ...] per page] -> (card, questions ready for the list). The card says what the machine understood."""
    prefix = prefix_of(pages)
    kinds = [kind_of(lines, prefix) for lines in pages]
    qs = questions(pages, kinds, prefix, subject) if prefix else []
    table = keys(pages, kinds, prefix) if prefix else {}
    sols = solutions(pages, kinds, table)
    units = index_units(pages, kinds, subject)
    seen = Counter(q['label'] for q in qs)
    for q in qs:
        k = table.get(q['label']) or {}
        q['answer'] = answer_of(k.get('key', ''), q['type'], q['options'] or 'ABCD') if k else ''
        s = sols.get(q['label'])
        q['solutions'] = [(p, [LEFT, TOP, RIGHT, BOTTOM]) for p in range(s[0], s[1] + 1)] if s else []
        printed = answer_of(s[2] if q['type'] == 'mcq' else s[3], q['type'], q['options'] or 'ABCD') if s else ''
        q['chapter'] = q['heading'] or units.get(q['number'], '')
        q['why'] = ('Label do baar chhapa hai' if seen[q['label']] > 1 else 'Key mein nahi mili' if not k
                    else 'Key samajh nahi aayi' if not q['answer']
                    else 'Key aur solution ka jawab alag' if printed and printed != q['answer']
                    else 'Options poore nahi' if q['type'] == 'mcq' and len(q['options']) < 2 else '')
    where = {k: _ranges([n for n, x in enumerate(kinds, 1) if x == k]) for k in ('question', 'key', 'solution', 'index')}
    card = {'label': prefix, 'pages': len(pages), 'where': where, 'questions': len(qs), 'mcq': sum(q['type'] == 'mcq' for q in qs),
            'integer': sum(q['type'] == 'integer' for q in qs), 'keys': sum(bool(q['answer']) for q in qs),
            'solutions': sum(bool(q['solutions']) for q in qs), 'chapters': sum(bool(q['chapter']) for q in qs),
            'ready': sum(not q['why'] for q in qs), 'ok': bool(prefix and qs and any(q['answer'] for q in qs))}
    return card, qs
