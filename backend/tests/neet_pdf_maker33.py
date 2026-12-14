"""TEST-ONLY Phase 33 (REQ-293): synthetic TEST NEET UG book PDFs. Never real content; every page says TEST.
make(variant) -> (pdf bytes, truth) where truth = {'numbers', 'subjects', 'keys', 'pages': {...}}.
Variants: base, two_column, diagrams, formulas, bilingual, options_1234, restart, mixed_bilingual, big (≈100 MB, noise pictures).
"""
import random
import fitz

SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
HINDI = '/usr/share/fonts/truetype/freefont/FreeSans.ttf'
W, H = 595, 842
INSTR = ['NEET UG Instructions', 'Duration: 200 minutes', 'Total Questions: 180', 'Correct: +4', 'Wrong: -1', 'Unanswered: 0',
         'All questions are compulsory']
FORMULA = ['H₂SO₄ reacts with 2 NaOH', 'Fe³⁺ + e⁻ → Fe²⁺', 'x² + y² = r²', 'CO₂ and H₂O form H₂CO₃', 'Ca²⁺ and SO₄²⁻ ions']
HINDI_Q = 'परीक्षण प्रश्न: सही विकल्प चुनिए'


def key(n):
    return 'ABCD'[(n - 1) % 4]


class Book:
    def __init__(self, variant):
        self.v, self.doc, self.truth = variant, fitz.open(), {'questions': {}, 'key_pages': [], 'solution_pages': [], 'hindi_pages': [],
                                                              'mixed_pages': [], 'diagram_q': [], 'table_q': [], 'formula_q': {}}
        self.page = None

    def new(self, title=None):
        self.page = self.doc.new_page(width=W, height=H)
        self.page.insert_font(fontname='dj', fontfile=SANS)
        self.page.insert_font(fontname='hi', fontfile=HINDI)
        self.page.insert_text((40, 30), 'TEST synthetic NEET book · not real content', fontsize=7, fontname='dj')
        if title:
            self.page.insert_text((40, 62), title, fontsize=14, fontname='dj')
        return self.page

    def text(self, x, y, s, size=10.5, font='dj'):
        self.page.insert_text((x, y), s, fontsize=size, fontname=font)


def question_lines(v, n, shown):
    labels = ['(1)', '(2)', '(3)', '(4)'] if v == 'options_1234' else ['(A)', '(B)', '(C)', '(D)']
    stem = f'TEST {SUBJ[(n - 1) // 45]} question {n}: choose the keyed option.' if v != 'two_column' else f'TEST {SUBJ[(n - 1) // 45]} Q{n}: pick one.'
    if v == 'formulas' and n % 3 == 0:
        stem = f'TEST question {n}: {FORMULA[n % len(FORMULA)]}. Choose one.'
    return f'{shown}. {stem}', [f'{lab} option {lab.strip("()")} for {n}' for lab in labels]


def place(b, n, x, y, colw):
    shown = (n - 1) % 45 + 1 if b.v == 'restart' else n
    head, opts = question_lines(b.v, n, shown)
    b.text(x, y, head); y += 16
    if b.v == 'formulas' and n % 3 == 0:
        b.truth['formula_q'][n] = FORMULA[n % len(FORMULA)]
    if b.v in ('diagrams', 'touching') and n % 10 == 0:
        r = fitz.Rect(x + 20, y, x + 20 + min(140, colw - 40), y + 50)
        b.page.draw_rect(r, color=(0, 0, 0), width=1); b.page.draw_circle(r.tl + (30, 25), 15, color=(0, 0, 0))
        b.page.draw_line(r.tl + (60, 10), r.br - (10, 10), color=(0, 0, 0))
        b.truth['diagram_q'].append(n); b.truth.setdefault('rects', {}).setdefault(n, []).append([r.x0 / W, r.y0 / H, r.x1 / W, r.y1 / H]); y += 58 if b.v == 'touching' else 66
    if b.v == 'diagrams' and n % 15 == 0:
        for i in range(3):
            for j in range(3):
                c = fitz.Rect(x + 20 + j * 50, y + i * 16, x + 70 + j * 50, y + 16 + i * 16)
                b.page.draw_rect(c, color=(0, 0, 0), width=.6)
                b.text(c.x0 + 4, c.y1 - 4, f'r{i}c{j}', size=8)
        b.truth['table_q'].append(n); b.truth.setdefault('rects', {}).setdefault(n, []).append([(x + 20) / W, y / H, (x + 170) / W, (y + 48) / H]); y += 66
    for i, o in enumerate(opts):
        b.text(x + 18, y, o)
        if b.v == 'crossing' and n == 50 and i == 2:
            # A small figure printed far to the right of option C: the cutter cannot tell whose it is, so the cut is held;
            # the owner draws the hissa boxes by hand (FixMock) and the question is cut again.
            r = fitz.Rect(470, y - 8, 545, y + 2)
            b.page.draw_rect(r, color=(0, 0, 0), width=1); b.page.draw_line(r.tl, r.br, color=(0, 0, 0))
            b.truth['crossing'] = {'q': n, 'page': len(b.doc), 'rect': [r.x0 / W, r.y0 / H, r.x1 / W, r.y1 / H]}
        y += 15
    b.truth['questions'][n] = {'shown': shown, 'subject': SUBJ[(n - 1) // 45], 'key': key(n), 'page': len(b.doc)}
    return y + 12


def questions(b):
    two = b.v == 'two_column'
    cols = [(40, 250), (310, 250)] if two else [(40, 515)]
    n = 1
    for s in SUBJ:
        first = True
        while n <= SUBJ.index(s) * 45 + 45:
            b.new(s if first else None); first = False
            for x, colw in cols:
                y = 100
                while n <= SUBJ.index(s) * 45 + 45 and y < H - 170:
                    y = place(b, n, x, y, colw); n += 1
            if b.v in ('bilingual', 'mixed_bilingual'):
                hindi_page(b, s)


def hindi_page(b, s):
    """The Hindi print of the page just made: same numbers, Devanagari text (bilingual) — or both scripts on one page (mixed)."""
    nums = [n for n, q in b.truth['questions'].items() if q['page'] == len(b.doc)]
    if b.v == 'mixed_bilingual':
        if len(b.truth['mixed_pages']) >= 1:
            return
        y = H - 150
        b.text(40, y, f'{nums[0]}. {HINDI_Q}', font='hi'); b.truth['mixed_pages'].append(len(b.doc))
        return
    b.new()
    b.text(40, 62, {'Physics': 'भौतिकी', 'Chemistry': 'रसायन विज्ञान', 'Botany': 'वनस्पति विज्ञान', 'Zoology': 'प्राणी विज्ञान'}[s], size=14, font='hi')
    y = 100
    for n in nums:
        b.text(40, y, f'{n}. {HINDI_Q} ({n})', font='hi'); y += 16
        for lab in 'ABCD':
            b.text(58, y, f'({lab}) विकल्प {lab}', font='hi'); y += 15
        y += 12
    b.truth['hindi_pages'].append(len(b.doc))


def key_pages(b):
    """The answer key as a grid of number | key cells, 10 pairs a row (restart: one table per subject, each on its own page).
    columns4: the same keys printed as four columns of 'Q1. (A)' lines (not a supported print: it must be held, never guessed)."""
    def label(n):
        return str('ABCD'.index(key(n)) + 1) if b.v == 'options_1234' else key(n)
    if b.v == 'columns4':
        b.new('Answer Key'); y = 100; col = 0
        for n in range(1, 181):
            b.text(40 + col * 130, y, f'Q{n}. ({label(n)})'); y += 15
            if y > H - 60:
                col += 1; y = 100
        b.truth['key_pages'].append(len(b.doc)); return
    groups = [(s, list(range(i * 45 + 1, i * 45 + 46))) for i, s in enumerate(SUBJ)] if b.v == 'restart' else [('', list(range(1, 181)))]
    for s, nums in groups:
        b.new('Answer Key'); y = 100
        if s:
            b.text(40, 84, s, size=11)
        for row in range(0, len(nums), 10):
            for j, n in enumerate(nums[row:row + 10]):
                shown = (n - 1) % 45 + 1 if b.v == 'restart' else n
                b.text(40 + j * 52, y, str(shown)); b.text(62 + j * 52, y, f'({label(n)})')
            y += 22
        b.truth['key_pages'].append(len(b.doc))


def solution_pages(b):
    b.new('Solutions'); y = 100
    for n in range(1, 181):
        if y > H - 70:
            b.truth['solution_pages'].append(len(b.doc)); b.new(); y = 70
        shown = (n - 1) % 45 + 1 if b.v == 'restart' else n
        if b.v == 'restart' and shown == 1:
            b.text(40, y, SUBJ[(n - 1) // 45], size=12); y += 20
        b.text(40, y, f'Solution {shown}'); y += 15
        b.text(52, y, f'TEST worked step for question {n}: the keyed option is {key(n)}.', size=9.5); y += 20
    b.truth['solution_pages'].append(len(b.doc))


def noise(b, rnd):
    """≈1.6 MB of incompressible picture on a page (for the 100 MB book)."""
    pix = fitz.Pixmap(fitz.csRGB, 740, 740, rnd.randbytes(740 * 740 * 3), False)
    b.page.insert_image(fitz.Rect(W - 60, H - 60, W - 20, H - 20), pixmap=pix)


def make(variant='base'):
    b = Book(variant)
    b.new('TEST NEET UG Mock Book'); b.text(40, 90, 'TEST synthetic practice book with answer keys and solutions.')
    b.new('Mock Test 1'); y = 90
    for line in INSTR:
        b.text(40, y, line); y += 20
    questions(b)
    key_pages(b)
    solution_pages(b)
    if variant == 'big':
        rnd = random.Random(33)
        while len(b.doc) < 62:
            b.new(); b.text(40, 80, 'TEST appendix page (picture only)')
        for i in range(len(b.doc)):
            b.page = b.doc[i]; noise(b, rnd)
    raw = b.doc.tobytes(deflate=False if variant == 'big' else True)
    b.truth['pages'] = len(b.doc)
    return raw, b.truth


if __name__ == '__main__':
    import sys
    for v in sys.argv[1:] or ['base']:
        raw, t = make(v)
        print(v, len(raw), 'bytes', t['pages'], 'pages', 'keys', t['key_pages'], 'sol', t['solution_pages'][:2], 'hindi', len(t['hindi_pages']))
