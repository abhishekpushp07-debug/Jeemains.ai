"""High Chance "Machine se kaato" (pocket 1): a label-style book (PHY-001, CHE-001, MAT-001 ...) read from its own print, free, no AI.
Input is the safe PDF reader's page text (lines with their place on the page). Each page is a question, key, solution or index page.
A question runs from its label to the next label (or a UNIT heading), its picture box from just under the label line; a question that runs
onto the top of the next page gets that part as a second box. Options are the lone letters A-D with the words beside them. The answer comes
from the key table (QUESTION / KEY / ... / PAGE, read by its own column headers), the solution from the PAGE column (two solutions on one
page are split at their labels), and the "Answer (D)" printed on the solution is checked against the key. The chapter comes from the UNIT
heading above a question or the book's own index, matched to the official NTA unit. Nothing is dropped quietly: a question that can't be
used says why, and a key-table label whose question was not found is held too. Pure code: no database, no AI."""
import re
from collections import Counter, defaultdict

from .hc_ai_read import answer_of, unit_name
from .hc_chapters import key_of
from .hc_gaps import unit_of
from .hc_syllabus import label_reason

LABEL = re.compile(r'^([A-Z]{2,5})-(\d{2,4})$')
UNIT = re.compile(r'^unit\s*(\d{1,2})\b', re.I)
LETTER = re.compile(r'^\(?([A-D])[).]?$')
NUMBER = re.compile(r'^\d{2,4}$')
TYPE = re.compile(r'mcq|numer|integer|single|multiple|correct', re.I)       # the question-type words printed beside a question's label
ANSWER_MCQ = re.compile(r'Answer\b(?!\s*(?i:key))[\s\S]{0,160}?\(\s*([A-D])\s*\)')   # "(D)" may sit a few lines under "Answer"
ANSWER_NUM = re.compile(r'Answer\b(?!\s*(?i:key))\s*\n?([^\n]{0,120})')
ANSWER_LINE = re.compile(r'(?im)^answer\b(?!\s*key)')
TOP, BOTTOM = .045, .958        # the printed header and footer bands
LEFT, RIGHT = .06, .94          # the page's text width, with a little margin
ROW = .012                      # lines closer than this (centre to centre) share a row
LOW = .8                        # a question whose last line is below this may run onto the next page


def printed_number(line):
    """'10ϕ=21 when ϕ is in eV' -> '21'; '12.5' -> '12.5'; '' when no number is printed."""
    tail = line.rsplit('=', 1)[-1]
    m = re.search(r'[-+−]?\d+(?:\.\d+)?', tail)
    return m.group(0).replace('−', '-') if m else ''


def _mid(l):
    return (l['rect'][1] + l['rect'][3]) / 2


def _body(lines):
    return [l for l in lines if TOP < l['rect'][1] and l['rect'][3] < BOTTOM]


def _row(lines, l):
    return [x for x in lines if x is not l and abs(_mid(x) - _mid(l)) < ROW]


def _labels(lines, prefix):
    return [l for l in _body(lines) if (m := LABEL.match(l['text'].strip())) and m.group(1) == prefix]


def kind_of(lines, prefix):
    """'index' | 'key' | 'solution' | 'question' | 'other' for one page."""
    words = {l['text'].strip() for l in lines}
    head = ' '.join(l['text'] for l in lines if l['rect'][1] <= TOP or l['rect'][3] >= BOTTOM).lower()
    text = '\n'.join(l['text'] for l in lines)
    labels = _labels(lines, prefix)
    if 'index' in head:
        return 'index'
    if {'QUESTION', 'KEY'} <= words and ({'PAGE', 'RESULT'} & words):   # the key table's own capital headers
        return 'key'
    if 'solution' in head:
        return 'solution'
    if any(TYPE.search(x['text']) for l in labels for x in _row(lines, l)):   # "PHY-001 · Single-correct MCQ": a question, whatever its words say
        return 'question'
    if ANSWER_MCQ.search(text) or ANSWER_LINE.search(text):
        return 'solution'
    return 'question' if labels else 'other'


def prefix_of(pages):
    """The book's label (PHY, CHE, MAT ...): the commonest one, if it is printed at least 5 times."""
    c = Counter(m.group(1) for lines in pages for l in lines if (m := LABEL.match(l['text'].strip())))
    top = c.most_common(1)
    return top[0][0] if top and top[0][1] >= 5 else ''


def _unit_name(subject, number, name):
    u = unit_of(subject, key_of(name)) if name else None
    return unit_name(subject, u) if u else ''


def _options(region):
    """{letter: words} for the lone letters A-D in a region and the words on their row, up to the next letter; and the first letter's top."""
    letters = sorted([(LETTER.match(l['text'].strip()).group(1), l) for l in region if LETTER.match(l['text'].strip())], key=lambda x: x[0])
    out = {}
    for letter, l in letters:
        row = [x for x in _row(region, l) if x['rect'][0] > l['rect'][0]]
        nxt = [o['rect'][0] for _, o in letters if o is not l and abs(_mid(o) - _mid(l)) < ROW and o['rect'][0] > l['rect'][0]]
        edge = min(nxt) if nxt else 1.0
        words = ' '.join(x['text'].strip() for x in sorted(row, key=lambda x: x['rect'][0]) if x['rect'][0] < edge)
        out.setdefault(letter, words[:600])
    first = min((l['rect'][1] for _, l in letters), default=None)
    return out, first


def _carry(q, n, lead):
    """The top of page n, above its first label, is the rest of question q (which ended low on page n-1): a second box, its missing options."""
    top, low = min(x['rect'][1] for x in lead), max(x['rect'][3] for x in lead)
    q['boxes'].append((n, [LEFT, round(max(TOP, top - .006), 4), RIGHT, round(min(BOTTOM, low + .02), 4)]))
    if q['type'] == 'mcq':
        more, _ = _options(lead)
        for k, v in more.items():
            q['_opts'].setdefault(k, v)


def _marks(body, prefix):
    """(y, kind, line) for the labels and UNIT headings of a page, in reading order."""
    marks = []
    for i, l in enumerate(body):
        t = l['text'].strip()
        if (m := LABEL.match(t)) and m.group(1) == prefix:
            marks.append((l['rect'][1], 'label', l))
        elif UNIT.match(t):
            nxt = next((x for x in body[i + 1:] if x['rect'][1] > l['rect'][1] + .002), None)
            marks.append((l['rect'][1], 'unit', (int(UNIT.match(t).group(1)), nxt['text'].strip() if nxt else '')))
    return marks


def _plain(t):
    return re.sub(r'\d+', '#', t.strip().lower())


def questions(pages, kinds, prefix, subject):
    """Every labelled question in the question pages: [{label, number, page, boxes, type, text, options, heading}]."""
    out, unit, laid = [], '', []
    for n, lines in enumerate(pages, 1):
        if kinds[n - 1] == 'question':
            body = sorted(_body(lines), key=lambda l: (l['rect'][1], l['rect'][0]))
            marks = _marks(body, prefix)
            first_mark = marks[0][0] if marks else 1.0
            laid.append((n, body, marks, [x for x in body if x['rect'][3] <= first_mark - .004]))
    seen = Counter(t for *_, lead in laid for t in {_plain(x['text']) for x in lead})
    furniture = {t for t, c in seen.items() if c >= 3 and c >= .3 * len(laid)}   # "Questions 006-007", the same instruction on every page
    for n, body, marks, lead in laid:
        lead = [x for x in lead if _plain(x['text']) not in furniture]
        prev = out[-1] if out else None
        if lead and prev and prev['boxes'][-1][0] == n - 1 and prev['boxes'][-1][1][3] > LOW:
            _carry(prev, n, lead)
        for k, (y, what, l) in enumerate(marks):
            if what == 'unit':
                unit = _unit_name(subject, *l)
                continue
            row = _row(body, l)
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
                        '_opts': options, 'heading': unit})
    for q in out:
        o = q.pop('_opts')
        q['options'] = [o.get(c, '') for c in 'ABCD' if c in o] if o else []
    return out


def keys(pages, kinds, prefix):
    """The key table, read by its own column headers: {label: {'key': 'D', 'page': 170, 'at': key page}}."""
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
            row = _row(lines, l)
            key = next((x['text'].strip() for x in sorted(row, key=lambda x: x['rect'][0])
                        if kx is not None and kx - .02 <= x['rect'][0] < (rx - .01 if rx else (px - .03 if px else 1))), '')
            page = next((int(x['text'].strip()) for x in row if px is not None and x['rect'][0] >= px - .03 and re.fullmatch(r'\d{1,4}', x['text'].strip())), None)
            out.setdefault(l['text'].strip(), {'key': key.replace('−', '-'), 'page': page, 'at': n})
    return out


def _printed(text):
    mcq, num = ANSWER_MCQ.search(text), ANSWER_NUM.search(text)
    return mcq.group(1) if mcq else '', printed_number(num.group(1)) if num else ''


def solutions(pages, kinds, table):
    """{label: (first page, last page, printed letter, printed number, box on the first page or None)} from the PAGE column.
    A solution runs until the next one starts; two solutions on one page are split at their labels."""
    starts = defaultdict(list)
    for label, v in table.items():
        if v['page'] and 1 <= v['page'] <= len(pages) and kinds[v['page'] - 1] == 'solution':
            starts[v['page']].append(label)
    out = {}
    for s, labels in starts.items():
        e = s
        while e + 1 <= len(pages) and kinds[e] == 'solution' and e + 1 not in starts:
            e += 1
        lines = sorted(pages[s - 1], key=lambda l: (l['rect'][1], l['rect'][0]))
        at = {lab: next((l['rect'][1] for l in _body(lines) if l['text'].strip() == lab or l['text'].strip().startswith(lab + ' ')), None) for lab in labels}
        if len(labels) == 1 or any(y is None for y in at.values()):
            text = '\n'.join(l['text'] for p in range(s, e + 1) for l in pages[p - 1])
            for lab in labels:
                out[lab] = (s, e, *_printed(text), None)
            continue
        order = sorted(labels, key=lambda lab: at[lab])
        for i, lab in enumerate(order):
            y0, y1 = at[lab], (at[order[i + 1]] if i + 1 < len(order) else BOTTOM)
            last = i + 1 == len(order)
            part = [l for l in lines if y0 - .002 <= l['rect'][1] < y1 - .002]
            text = '\n'.join(l['text'] for l in part) + ('\n' + '\n'.join(l['text'] for p in range(s + 1, e + 1) for l in pages[p - 1]) if last else '')
            out[lab] = (s, e if last else s, *_printed(text), [LEFT, round(max(TOP, y0 - .01), 4), RIGHT, round(min(BOTTOM, y1 - .006), 4)])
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


def _lost(label, k):
    """A key-table label whose question was not found on any question page: held, so the owner sees it."""
    return {'label': label, 'number': int(LABEL.match(label).group(2)), 'page': k['at'], 'boxes': [], 'type': 'mcq', 'text': '', 'options': [],
            'heading': '', 'answer': '', 'solutions': [], 'chapter': '', 'why': 'Key mein hai, sawaal nahi mila'}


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
        q['solutions'] = ([(s[0], s[4])] + [(p, [LEFT, TOP, RIGHT, BOTTOM]) for p in range(s[0] + 1, s[1] + 1)] if s[4]
                          else [(p, [LEFT, TOP, RIGHT, BOTTOM]) for p in range(s[0], s[1] + 1)]) if s else []
        printed = answer_of(s[2] if q['type'] == 'mcq' else s[3], q['type'], q['options'] or 'ABCD') if s else ''
        q['chapter'] = q['heading'] or units.get(q['number'], '')
        q['why'] = ('Label do baar chhapa hai' if seen[q['label']] > 1 else 'Key mein nahi mili' if not k
                    else 'Key samajh nahi aayi' if not q['answer']
                    else 'Key aur solution ka jawab alag' if printed and printed != q['answer']
                    else 'Options poore nahi' if q['type'] == 'mcq' and len(q['options']) < 2 else '')
    lost = [_lost(label, k) for label, k in table.items() if label not in seen]
    # another subject's label printed inside this PDF (ZOO-001 in a Botany book): held with its reason, never dropped quietly (Phase 66)
    other = {}
    for n, lines in enumerate(pages, 1):
        if kinds[n - 1] == 'question':
            for l in _body(lines):
                m = LABEL.match(l['text'].strip())
                if m and prefix and m.group(1) != prefix and l['text'].strip() not in other:
                    other[l['text'].strip()] = n
    lost += [{**_lost(label, {'at': n}), 'why': label_reason(label.split('-')[0], subject) or 'Is PDF ke label se alag label'} for label, n in other.items()]
    where = {k: _ranges([n for n, x in enumerate(kinds, 1) if x == k]) for k in ('question', 'key', 'solution', 'index')}
    card = {'label': prefix, 'pages': len(pages), 'where': where, 'questions': len(qs), 'mcq': sum(q['type'] == 'mcq' for q in qs),
            'integer': sum(q['type'] == 'integer' for q in qs), 'keys': sum(bool(q['answer']) for q in qs), 'in_key': len(table), 'missing': len(lost),
            'solutions': sum(bool(q['solutions']) for q in qs), 'chapters': sum(bool(q['chapter']) for q in qs),
            'ready': sum(not q['why'] for q in qs), 'ok': bool(prefix and qs and any(q['answer'] for q in qs))}
    held = label_reason(prefix, subject) if prefix else ''
    if held:   # NEET: MAT- / unknown / another subject's label -> every row held with the reason, nothing ready
        card.update(held=held, ok=False, ready=0)
        for q in qs + lost:
            q['why'] = held
    return card, qs + lost
