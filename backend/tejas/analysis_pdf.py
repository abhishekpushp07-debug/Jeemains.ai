"""Analysis report (A4 PDF) and the share image, drawn only from the analysis JSON: no question text, no phone number."""
import html, io, os, re, textwrap
from datetime import datetime
from zoneinfo import ZoneInfo
import fitz

from .exam_profile import profile
from . import site
from . import brand_palette as palette

BRAND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'brand')
REPORT_LOGO = os.path.join(BRAND_DIR, 'neetlive-logo-report.png')  # A4 report header, on white
SHARE_LOGO = os.path.join(BRAND_DIR, 'neetlive-logo-share-dark.png')  # share picture, on the dark card

IST = ZoneInfo('Asia/Kolkata')
# One red did two jobs; now ACTION (headings, bands, the student's own bar) and WRONG (galat) are separate colours.
INK, MUTE, ACTION, WRONG, GREEN, AMBER, BLUE, LINE, SOFT, WHITE = (palette.pdf(k) for k in ('ink', 'mute', 'action', 'wrong', 'correct', 'amber', 'info', 'line', 'soft', 'white'))
RESULT = {'correct': 'Sahi', 'incorrect': 'Galat', 'skipped': 'Chhoda', 'dropped': 'Dropped', 'bonus': 'Bonus'}
TONE = {'correct': GREEN, 'incorrect': WRONG, 'skipped': MUTE, 'dropped': MUTE, 'bonus': GREEN}
SOURCE = {'students': 'students ke result se', 'early': 'shuruaati result se', 'paper': 'paper ke tag se', 'none': 'Not rated'}

# Percentile words (JeeLive): a site turns them off in its profile (NeetLive: marks and rank lead, Phase 31).
PCT = profile().get('percentile_words', True)


def plain(v):
    s = str('' if v is None else v)
    for a, b in (('→', '->'), ('—', '-'), ('–', '-'), ('−', '-'), ('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('…', '...')):
        s = s.replace(a, b)
    return s


def basic(s):
    """True when the built-in font can print it. Hindi and other scripts take the other path."""
    try:
        s.encode('latin-1')
        return True
    except UnicodeEncodeError:
        return False


def mmss(s):
    if s is None:
        return '-'
    s = round(s)
    return f'{s // 60}m {s % 60:02d}s'


def pc(v):
    return '-' if v is None else f'{v}%'


def when(an):
    return datetime.fromtimestamp(an.get('submitted_at') or 0, IST)


def file_name(an):
    title = re.sub(r'[^A-Za-z0-9]+', '_', an.get('title') or 'Mock').strip('_')[:60] or 'Mock'
    return f'NeetLive_{title}_{when(an):%Y-%m-%d}'


class Sheet:
    def __init__(self, title, sub):
        self.doc, self.title, self.sub, self.page, self.y, self.rich = fitz.open(), plain(title), plain(sub), None, 0, False

    def text(self, at, s, size=10, color=INK, bold=False):
        s = plain(s)
        if basic(s):
            self.page.insert_text(at, s, fontsize=size, fontname='hebo' if bold else 'helv', color=color)
            return
        # A name or note in Hindi or another script: MuPDF picks a font that has the letters and joins them correctly.
        self.rich = True
        css = f"p{{margin:0;font-family:sans-serif;font-size:{size}pt;font-weight:{'bold' if bold else 'normal'};color:rgb({','.join(str(round(255 * c)) for c in color)})}}"
        self.page.insert_htmlbox(fitz.Rect(at[0], at[1] - size, 555, at[1] + size), f'<p>{html.escape(s)}</p>', css=css)

    def box(self, x0, y0, x1, y1, fill=None, color=None, width=0.7):
        self.page.draw_rect(fitz.Rect(x0, y0, x1, y1), color=color or fill, fill=fill, width=width)

    def new(self):
        self.page = self.doc.new_page(width=595, height=842)
        self.box(0, 0, 595, 6, ACTION)
        self.page.insert_image(fitz.Rect(40, 18, 82, 30), filename=REPORT_LOGO, keep_proportion=True)
        self.text((88, 30), '|  ANALYSIS REPORT', 8, ACTION, True)
        self.text((40, 44), self.title[:95], 9, MUTE)
        self.y = 66

    def start(self, room=None):
        """A section opens a new page, unless `room` points are still free on this one."""
        if room is None or self.page is None or self.y + room > 792:
            self.new()
        else:
            self.y += 16

    def need(self, h):
        if self.page is None or self.y + h > 792:
            self.new()

    def h1(self, text, note=''):
        self.need(70)
        self.text((40, self.y + 18), text, 17, INK, True)
        self.y += 28
        if note:
            self.para(note, 9, MUTE)
        self.y += 4

    def h2(self, text, keep=60):
        """Section heading kept on the same page as the first lines below it."""
        self.need(44 + keep)
        self.y += 4
        self.text((40, self.y + 12), text, 11.5, ACTION, True)
        self.y += 20

    def para(self, text, size=10, color=INK, bold=False):
        for line in textwrap.wrap(plain(text), int(515 / (size * 0.5))) or ['']:
            self.need(size + 5)
            self.text((40, self.y + size), line, size, color, bold)
            self.y += size + 4

    def row(self, cells, widths, size, bold=False, fill=None):
        h = size + 9
        if fill:
            self.box(40, self.y, 40 + sum(widths), self.y + h, fill)
        x = 40
        for c, w in zip(cells, widths):
            self.text((x + 4, self.y + size + 3), plain(c)[:max(1, int(w / (size * 0.52)))], size, INK, bold)
            x += w
        self.page.draw_line((40, self.y + h), (40 + sum(widths), self.y + h), color=LINE, width=0.5)
        self.y += h

    def table(self, head, rows, widths, size=9):
        self.need(3 * (size + 9))
        self.row(head, widths, size, True, SOFT)
        for r in rows:
            if self.y + size + 9 > 792:
                self.new()
                self.row(head, widths, size, True, SOFT)
            self.row(r, widths, size)
        self.y += 12

    def tiles(self, items, x0=40, x1=555, h=48):
        self.need(h + 12)
        w = (x1 - x0) / len(items)
        for i, (label, value) in enumerate(items):
            a = x0 + i * w
            self.box(a, self.y, a + w - 6, self.y + h, color=LINE)
            self.text((a + 8, self.y + 15), label, 8, MUTE)
            self.text((a + 8, self.y + 37), value, 14, INK, True)
        self.y += h + 12

    def bar(self, label, value, most, color=ACTION, note=''):
        self.need(20)
        self.text((40, self.y + 10), plain(label)[:38], 9)
        self.box(220, self.y + 2, 460, self.y + 12, SOFT)
        if most and value and value > 0:
            self.box(220, self.y + 2, 220 + 240 * min(1, value / most), self.y + 12, color)
        self.text((468, self.y + 10), note, 9)
        self.y += 18

    def stack(self, parts):
        """One stacked bar with its legend: [(label, value, colour)]."""
        self.need(46)
        total = sum(max(0, v) for _, v, _ in parts) or 1
        x = 40
        for _, v, color in parts:
            w = 515 * max(0, v) / total
            if w > 0:
                self.box(x, self.y, x + w, self.y + 14, color)
            x += w
        self.y += 22
        x = 40
        for label, v, color in parts:
            self.box(x, self.y, x + 8, self.y + 8, color)
            note = plain(f'{label}: {v}')
            self.text((x + 12, self.y + 8), note, 8.5)
            x += 22 + len(note) * 4.5
        self.y += 20

    def frame(self, height, top, x0=70, x1=545):
        """Axes box with four grid lines; returns (x0, x1, y_top, y_bottom)."""
        self.need(height + 34)
        y0, y1 = self.y + 6, self.y + height
        for i in range(5):
            y = y1 - (y1 - y0) * i / 4
            self.page.draw_line((x0, y), (x1, y), color=LINE, width=0.4)
            self.text((44, y + 3), num(top * i / 4), 7, MUTE)
        return x0, x1, y0, y1

    def lines(self, series, left, right, height=120):
        """Line chart: [(name, values, colour)], all on the same x steps."""
        top = max([max(v) for _, v, _ in series if v] + [1])
        x0, x1, y0, y1 = self.frame(height, top)
        for _, vals, color in series:
            if len(vals) > 1:
                self.page.draw_polyline([fitz.Point(x0 + (x1 - x0) * i / (len(vals) - 1), y1 - (y1 - y0) * v / top) for i, v in enumerate(vals)], color=color, width=1.6)
        self.text((x0, y1 + 11), left, 7.5, MUTE)
        self.text((x1 - 4.2 * len(right), y1 + 11), right, 7.5, MUTE)
        self.legend([(n, c) for n, _, c in series], y1 + 22)
        self.y = y1 + 34

    def legend(self, items, y):
        x = 70
        for name, color in items:
            self.box(x, y - 7, x + 8, y + 1, color)
            self.text((x + 12, y), name, 8)
            x += 26 + len(name) * 4.6

    def blocks(self, items, height=110):
        """Stacked columns: [(label, right, wrong)]."""
        top = max([a + b for _, a, b in items] + [1])
        x0, x1, y0, y1 = self.frame(height, top)
        w = (x1 - x0) / max(len(items), 1)
        for i, (label, right, wrong) in enumerate(items):
            a = x0 + i * w + w * 0.2
            h1, h2 = (y1 - y0) * right / top, (y1 - y0) * wrong / top
            if right:
                self.box(a, y1 - h1, a + w * 0.6, y1, GREEN)
            if wrong:
                self.box(a, y1 - h1 - h2, a + w * 0.6, y1 - h1, WRONG)
            self.text((a, y1 + 10), label, 7, MUTE)
        self.legend([('Sahi', GREEN), ('Galat', WRONG)], y1 + 22)
        self.y = y1 + 34

    def scatter(self, points, height=150):
        """Speed-Accuracy map: one dot per question; x = time as a multiple of Par (0 to 3), three lanes by result."""
        self.need(height + 34)
        x0, x1, y0 = 110, 545, self.y + 4
        lane = (height - 8) / 3
        for i, (name, color) in enumerate((('Sahi', GREEN), ('Galat', WRONG), ('Chhoda', MUTE))):
            self.box(x0, y0 + i * lane, x1, y0 + (i + 1) * lane - 3, SOFT)
            self.text((44, y0 + i * lane + lane / 2 + 3), name, 9, color, True)
        for mult, label in ((0.5, '0.5x'), (1, 'Par'), (1.5, '1.5x'), (2, '2x'), (3, '3x+')):
            x = x0 + (x1 - x0) * mult / 3
            self.page.draw_line((x, y0), (x, y0 + height - 8), color=INK if mult == 1 else LINE, width=0.9 if mult == 1 else 0.5)
            self.text((x - 8, y0 + height + 4), label, 7.5, INK if mult == 1 else MUTE, mult == 1)
        for number, outcome, ratio in points:
            i = {'correct': 0, 'incorrect': 1}.get(outcome, 2)
            x = x0 + (x1 - x0) * min(3, ratio) / 3
            y = y0 + i * lane + 8 + (number * 37 % 100) / 100 * (lane - 19)
            self.page.draw_circle((x, y), 2.6, color=TONE.get(outcome, MUTE), fill=TONE.get(outcome, MUTE), width=0.3)
        self.y = y0 + height + 18

    def chips(self, items, cols=6, h=16):
        """Journey chips in rows: [(text, colour)]."""
        w = 515 / cols
        for i, (label, color) in enumerate(items):
            if i % cols == 0:
                self.need(h + 4)
            x = 40 + (i % cols) * w
            self.box(x, self.y, x + w - 4, self.y + h, color=color, width=0.8)
            self.box(x, self.y, x + 3, self.y + h, color)
            self.text((x + 7, self.y + 11), plain(label)[:22], 7.5)
            if i % cols == cols - 1 or i == len(items) - 1:
                self.y += h + 4

    def ring(self, cx, cy, r, share, color=ACTION):
        self.page.draw_circle((cx, cy), r, color=SOFT, fill=SOFT)
        if share > 0.999:
            self.page.draw_circle((cx, cy), r, color=color, fill=color)
        elif share > 0.001:
            self.page.draw_sector((cx, cy), (cx, cy - r), -360 * share, color=color, fill=color)
        self.page.draw_circle((cx, cy), r * 0.74, color=WHITE, fill=WHITE)

    def done(self):
        for i, p in enumerate(self.doc):
            self.page = p
            self.text((40, 822), f'{self.sub}  |  Personal study report  |  {i + 1} / {len(self.doc)}', 7.5, MUTE)
        if self.rich:
            self.doc.subset_fonts()
        return self.doc.tobytes(garbage=3, deflate=True)


def num(v):
    v = round(v, 1)
    return str(int(v)) if v == int(v) else str(v)


def render(an, notes=None):
    o, copy, tags, L = an['overview'], an['copy'], an['copy']['tags'], an['copy']['levels']
    name = (an.get('student') or {}).get('name')
    s = Sheet(an.get('title') or 'Mock', f"{an.get('exam') or 'NeetLive.ai'} | {when(an):%d %b %Y}" + (f' | {name}' if name else ''))
    rows = {q['id']: q for q in an['questions']}
    qn = lambda ids, most=45: (', '.join('Q' + str(rows[i]['number']) for i in ids[:most] if i in rows) + (f' +{len(ids) - most} aur' if len(ids) > most else '')) or '-'
    later = 'Is attempt mein har sawaal ka time record nahi hua tha. Yeh hissa agle mock se apne aap bharega.'
    klass = an['class']

    # Cover
    s.new()
    s.text((40, 110), 'ANALYSIS REPORT', 10, ACTION, True)
    y = 140
    for line in textwrap.wrap(plain(an.get('title') or 'Mock'), 34)[:3]:
        s.text((40, y), line, 24, INK, True)
        y += 30
    s.text((40, y + 2), ' | '.join(x for x in (an.get('exam'), f'{when(an):%d %b %Y}', name) if x), 11, MUTE)
    cy = y + 120
    s.ring(120, cy, 70, max(0, o['score']) / max(o['maximum'], 1))
    score = str(o['score'])
    s.text((120 - 8.6 * len(score), cy + 6), score, 30, INK, True)
    s.text((120 - 2.6 * len(f"/ {o['maximum']}"), cy + 24), f"/ {o['maximum']}", 10, MUTE)
    s.y = cy - 62
    s.tiles([('Rank', f"#{o['rank']} / {o['of']}" if o.get('rank') else '-')] + ([('Percentile', o.get('percentile', '-'))] if PCT else []), 220)
    s.tiles([('Accuracy', pc(o['accuracy'])), ('Time', mmss(o['time_used']))], 220)
    s.y = cy + 92
    s.box(40, s.y, 555, s.y + 3, ACTION)
    s.y += 14
    s.para(o['verdict']['text'], 12.5, INK, True)
    s.y += 6
    led = o['ledger']
    s.h2('Marks ka hisaab')
    s.stack([('Kamaye', led['earned'], GREEN), ('Galat mein reh gaye', led['left_wrong'], WRONG), ('Chhode mein reh gaye', led['left_skipped'], MUTE)])
    s.para(f"Negative mein kate: {led['negative']} marks. Net Score: {led['net']} / {led['maximum']}. Bina kisi galat jawab ke Score {led['no_negative']} hota.", 9.5)
    seen = an.get('solution_seen') or {}
    if seen.get('count'):
        n = seen['count']
        s.para(f"Solution dekha: paper ke dauraan {n} sawaal{'on' if n > 1 else ''} ka solution dekha ({mmss(seen.get('seconds', 0))}). "
               f"Solution khulne ke baad {'un sawaalon' if n > 1 else 'us sawaal'} ka jawab badla nahi ja sakta tha. Qs by Qs mein S."
               + (' Solution ka kul samay poora hone par paper apne-aap submit hua.' if seen.get('solution_time_over') else ''), 9.5, INK, True)
    s.h2('Is report mein')
    for i, line in enumerate(('Overview: Score, Rank, subject-wise aur agle mock ke 3 kaam', 'Performance: subject aur chapter ka hisaab', 'Score Potential: yahan se marks bach sakte the',
                              'Attempt Quality: har sawaal ka tag aur Speed-Accuracy map', 'Time kahan gaya: subject, blocks aur pace',
                              'Difficulty: Easy, Medium, Hard, Extremely hard aur Easy ka leak' if an['difficulty'].get('bands') else 'Difficulty: Easy, Moderate, Tough aur Easy ka leak',
                              'Question Journey: raasta, jawab badalna aur streaks', 'Qs by Qs: har sawaal ka poora hisaab'), 1):
        s.para(f'{i}. {line}', 9.5, MUTE)
    s.para('Yeh report sirf aapke jawab aur time se bani hai. Isme koi andaaza nahi hai.', 8.5, MUTE)

    # 1 Overview
    s.new()
    s.h1('1. Overview')
    s.tiles([('Attempted', o['attempted']), ('Sahi', o['correct']), ('Galat', o['incorrect']), ('Chhode', o['skipped'])])
    s.table(['Subject', 'Score', 'Sahi', 'Galat', 'Chhode', 'Accuracy', 'Time'],
            [[g['name'], f"{g['score']} / {g['maximum']}", g['correct'], g['incorrect'], g['skipped'], pc(g['accuracy']), mmss(g['time'])] for g in o['subjects']],
            [150, 75, 50, 50, 55, 65, 70])
    dist = o.get('distribution')
    if dist:
        s.h2(f"Aap kahan khade ho ({dist['n']} students mein)")
        most = max(b['count'] for b in dist['bins']) or 1
        for b in dist['bins']:
            if b['count'] or b['you']:
                s.bar(f"{b['from']} se {b['to']}" + ('  <- AAP' if b['you'] else ''), b['count'], most, ACTION if b['you'] else MUTE, str(b['count']))
        s.para(f"Class average {dist['average']}, median {dist['median']}, top Score {dist['top']}.", 9, MUTE)
    elif klass['state'] == 'ready':
        s.para(f"Abhi {klass['n']} student ne yeh paper diya hai. Aur students aate hi class ka chart yahan dikhega.", 9, MUTE)
    s.h2('Agle mock ke liye 3 kaam')
    for i, item in enumerate(o['next3'], 1):
        s.para(f"{i}. {item['title']} (+{item['marks']} marks): {item['detail']}")
    if not o['next3']:
        s.para('Is attempt mein koi bada sudhaar ka point nahi mila. Ab naye sawaal try karo.')
    mine = (notes or {}).get('mine') or []
    if mine:
        s.h2('Is test se meri 3 seekh')
        for i, line in enumerate(mine, 1):
            s.para(f'{i}. {line}')

    # 2 Performance
    s.new()
    perf = an['performance']
    s.h1('2. Performance', 'Har subject mein Score, Accuracy, Attempt rate aur negative marks.')
    numerical = any(g['types'].get('integer', {}).get('count') for g in perf['subjects'])   # a paper with no numerical question (NEET) has no Numerical column
    s.table(['Subject', 'Score', 'Accuracy', 'Attempt rate', 'Negative', 'Dekha nahi', 'MCQ sahi'] + (['Numerical'] if numerical else []),
            [[g['name'], f"{g['score']} / {g['maximum']}", pc(g['accuracy']), pc(g['attempt_rate']), g['negative'], g['not_seen'],
              f"{g['types'].get('mcq', {}).get('correct', 0)} / {g['types'].get('mcq', {}).get('count', 0)}"]
             + ([f"{g['types'].get('integer', {}).get('correct', 0)} / {g['types'].get('integer', {}).get('count', 0)}"] if numerical else []) for g in perf['subjects']],
            [100, 60, 58, 68, 54, 60, 55, 60] if numerical else [110, 66, 64, 74, 60, 66, 75])
    if perf['weak']:
        s.h2('Marks kis chapter se gaye')
        most = max(g['lost'] for g in perf['weak']) or 1
        for g in perf['weak'][:8]:
            s.bar(f"{g['name']} ({g['subject'][:4]})", g['lost'], most, WRONG, f"-{g['lost']}  ({g['wrong']} galat, {g['skipped']} chhode)")
        s.y += 6
    chapters = [[g['name'], c['name'], c['count'], c['correct'], c['incorrect'], c['skipped'], pc(c['accuracy']), {'strong': 'Mazboot', 'weak': 'Kamzor', 'steady': 'Theek'}.get(c['label'], '-')]
                for g in perf['subjects'] for c in g['chapters']]
    if chapters:
        s.h2('Chapter-wise')
        s.table(['Subject', 'Chapter', 'Sawaal', 'Sahi', 'Galat', 'Chhode', 'Accuracy', 'Haal'], chapters[:70], [80, 190, 42, 38, 38, 42, 50, 35], 8.5)
    else:
        s.para('Is paper ke sawaalon par chapter ka tag nahi hai, isliye chapter-wise hisaab nahi bana.', 9, MUTE)

    # 3 Score Potential
    s.new()
    pot = an['potential']
    s.h1('3. Score Potential', 'Yahan se marks bach sakte the. Seedha hisaab hai, har step ke peeche ke sawaal likhe hain.')
    step = {x['key']: x for x in pot['steps']}
    most = max(pot['paper_maximum'], 1)
    run = pot['current']
    s.bar('Abhi ka Score', run, most, MUTE, str(run))
    for key, label in (('careless', '+ Careless galti theek'), ('guard', '+ Mushkil par risk nahi'), ('reinvest', '+ Atka time wapas')):
        run += step[key]['marks']
        s.bar(label, run, most, AMBER, f"+{step[key]['marks']}")
    s.bar('Realistic target', pot['realistic'], most, GREEN, str(pot['realistic']))
    s.bar('Maximum potential', pot['maximum'], most, GREEN, str(pot['maximum']))
    s.y += 6
    if not pot['available']:
        s.para('Is attempt mein time record nahi hua, isliye Careless aur Time wale step 0 hain.', 9, MUTE)
    s.para(f"Careless galti ({len(step['careless']['questions'])}): {qn(step['careless']['questions'])}", 9)
    s.para(f"Mushkil par risk ({len(step['guard']['questions'])}): {qn(step['guard']['questions'])}", 9)
    s.para(f"Atka time ({step['reinvest']['minutes']} min) in sawaalon ko dete: {qn(step['reinvest']['questions'])}", 9)
    ranked = list({x['score']: x for x in pot['at'] if x.get('rank')}.values())
    if ranked:
        s.h2('Itne marks par Rank lagbhag')
        s.table(['Score', 'Rank'] + (['Percentile'] if PCT else []), [[x['score'], f"#{x['rank']} / {x['of']}"] + ([x['percentile']] if PCT else []) for x in ranked], [120, 120, 120][:3 if PCT else 2])
    g = pot['guess']
    s.h2('Guess ka niyam')
    s.para(f"Is paper mein sahi par +{g['pos']} aur galat par {g['neg']}. Jab aapko {g['break_even']}% se zyada yakeen ho tabhi jawab do. "
           f"4 option mein se 1 bhi pakka hata sako to guess faydemand hai; bilkul andhere mein chhodna behtar. Bina galat jawab ke Score {pot['no_negative']} hota.")

    # 4 Attempt Quality
    quality = an['quality']
    s.start(None if quality['available'] else 130)
    s.h1('4. Attempt Quality', 'Har sawaal ko ek hi tag milta hai. ' + copy['time_label'])
    if quality['available']:
        most = max(an['paper']['count'], 1)
        for key, value in quality['counts'].items():
            if value:
                s.bar(tags[key][0], value, most, GREEN if key == 'perfect' else WRONG if key in ('wasted', 'costly_overtime', 'concept_gap') else AMBER, str(value))
        s.y += 6
        s.table(['Subject', 'Perfect', 'Careless', 'Concept gap', 'Overtime', 'Confused', 'Smart skip'],
                [[x['name'], x['counts']['perfect'], x['counts']['wasted'], x['counts']['concept_gap'], x['counts']['slow_correct'] + x['counts']['costly_overtime'],
                  x['counts']['confused'], x['counts']['smart_skip']] for x in quality['by_subject']], [130, 60, 60, 75, 65, 60, 65])
        s.h2('Speed-Accuracy map')
        s.para('Har dot ek sawaal hai. Baayein = jaldi, daayein = der. "Par" line ideal time hai.', 8.5, MUTE)
        s.scatter([(q['number'], q['outcome'], q['time'] / q['par']) for q in an['questions'] if q['time'] and q['par'] and q['outcome'] in ('correct', 'incorrect', 'skipped')])
        if quality['painful']:
            s.para(f"Painful sawaal (galat bhi, Par se zyada time bhi): {qn(quality['painful'])}", 9)
        if quality['lucky']:
            s.para(f"Jaldi-sahi (Par ke 25% se kam mein sahi; tukka tha to concept ek baar dekh lo): {qn(quality['lucky'])}", 9)
        s.h2('Tags ke matlab')
        for key in ('perfect', 'slow_correct', 'wasted', 'concept_gap', 'costly_overtime', 'confused', 'smart_skip', 'not_seen'):
            s.para(f'{tags[key][0]}: {tags[key][1]}', 8.5, MUTE)
    else:
        s.para(later)

    # 5 Time
    time = an['time']
    s.start(None if time['available'] else 130)
    s.h1('5. Time kahan gaya', copy['time_label'])
    if time['available']:
        by = time['by_outcome']
        s.tiles([('Paper mein laga', mmss(time['elapsed'])), ('Screen par', mmss(time['on_screen'])), ('Screen se bahar', mmss(time['off_screen']))])
        s.stack([('Sahi par (sec)', by['correct'], GREEN), ('Galat par (sec)', by['incorrect'], WRONG), ('Bina jawab (sec)', by['unanswered'], MUTE)])
        share = {x['name']: x for x in time['share']}
        s.table(['Subject', 'Time', 'Time ka hissa', 'Marks ka hissa', 'Attempted', 'Accuracy'],
                [[x['name'], mmss(x['time']), pc(share[x['name']]['time_pct']), pc(share[x['name']]['weight_pct']), f"{x['attempted']} / {x['count']}", pc(x['accuracy'])] for x in time['by_subject']],
                [130, 80, 85, 85, 70, 65])
        s.h2('Time journey')
        s.blocks([(f"{b['from'] // 60}-{b['to'] // 60}m", b['correct'], b['incorrect']) for b in time['blocks']])
        split = time.get('pace_split')
        if time['pace'] and split:
            s.h2('Pace curve')
            s.lines([('Sab jawab', time['pace'], INK), ('Sahi', split['correct'], GREEN), ('Galat', split['incorrect'], WRONG)], '0 min', f"{round(an['paper']['duration'] / 60)} min")
        look = time['first_look']
        s.h2('Pehli nazar vs wapas aakar')
        s.table(['Kab jawab diya', 'Jawab', 'Sahi', 'Accuracy', 'Time'],
                [[label, look[k]['count'], look[k]['correct'], pc(look[k]['accuracy']), mmss(look[k]['time'])] for k, label in (('first', 'Pehli nazar mein'), ('return', 'Wapas aakar'))], [170, 80, 80, 90, 95])
        s.h2('Sabse dheeme 5 sawaal', 6 * 18)
        s.table(['Sawaal', 'Subject', 'Aapka time', 'Par time', 'Result'],
                [['Q' + str(rows[i]['number']), rows[i]['subject'], mmss(rows[i]['time']), mmss(rows[i]['par']), RESULT.get(rows[i]['outcome'], '-')] for i in time['slowest']], [80, 150, 95, 95, 95])
    else:
        s.para(later)

    # 6 Difficulty + Journey
    s.start(330)
    diff = an['difficulty']
    bands = diff.get('bands')   # this paper's level comes from each question's own card: four levels
    if bands:
        s.h1('6. Difficulty', 'Easy sawaal chhootna sabse mehnga padta hai. Level: Easy, Medium, Hard, Extremely hard.')
        s.table(['Level', 'Sawaal', 'Sahi', 'Galat', 'Chhode', 'Accuracy'],
                [[copy['bands'][l], x['count'], x['correct'], x['incorrect'], x['skipped'], pc(x['accuracy'])] for l in bands['order'] for x in [bands['all'][l]] if x['count']],
                [130, 75, 75, 75, 75, 85])
        said = [f'{n} sawaal: sawaal ke card se' if k == 'card' else f'{n} sawaal {SOURCE.get(k, k)}' for k, n in diff['sources'].items()]
        if said:
            s.para('Level kahan se aaya: ' + ', '.join(said) + '.', 9, MUTE)
    else:
        s.h1('6. Difficulty', 'Easy sawaal chhootna sabse mehnga padta hai. Jahan students ka data kam hai wahan "Not rated" likha hai, andaaza nahi lagaya.')
        s.table(['Level', 'Sawaal', 'Sahi', 'Galat', 'Chhode', 'Accuracy'],
                [[L[l], x['count'], x['correct'], x['incorrect'], x['skipped'], pc(x['accuracy'])] for l, x in diff['all'].items() if x['count']], [130, 75, 75, 75, 75, 85])
        s.para('Level kahan se aaya: ' + ', '.join(f'{n} sawaal {SOURCE.get(k, k)}' for k, n in diff['sources'].items()) + '.', 9, MUTE)
    leak = diff['leak']
    s.para(f"Leak: {len(leak['wrong'])} Easy galat ({qn(leak['wrong'])}) aur {len(leak['skipped'])} Easy chhoote ({qn(leak['skipped'])}). Yahan se {leak['marks']} marks bach sakte the.")
    if diff['tough_solved']:
        s.para(f"{'Hard aur Extremely hard sawaal' if bands else 'Tough'} jo aapne nikale: {qn(diff['tough_solved'])}.")
    trip, habits = an['journey'], an['habits']
    s.y += 8
    s.h1('7. Question Journey')
    if trip['available']:
        t = trip['summary']
        s.para(f"{t['total']} mein se {t['visited']} sawaal dekhe, {t['revisits']} baar wapas gaye, {t['thrice']} sawaal 3 ya zyada baar dekhe. Subject order: {' -> '.join(trip['order']) or '-'}.")
    else:
        s.para(later, 9, MUTE)
    ch = habits['changes']
    if ch['total']:
        g = ch['groups']
        s.para(f"Jawab badle: {ch['total']}. Galat se sahi {len(g['w2r'])}, sahi se galat {len(g['r2w'])}, galat se galat {len(g['w2w'])}, jawab hataya {len(g['r2s']) + len(g['w2s'])}. "
               f"Is badlav se net {'+' if ch['marks'] > 0 else ''}{ch['marks']} marks.")
    if habits['streaks']:
        s.para(f"Sabse lambi streak: {habits['streaks']['correct']} sahi lagataar, {habits['streaks']['incorrect']} galat lagataar.")
    if habits['last']:
        z = habits['last']
        s.para(f"Aakhri 20% time mein Accuracy {pc(z['late']['accuracy'])} ({z['late']['count']} jawab), usse pehle {pc(z['early']['accuracy'])} ({z['early']['count']} jawab).")
    if trip['available']:
        s.h2('Aapka raasta: har visit, time ke hisaab se')
        s.para('Ek dabba = ek baar sawaal khola, saath mein us par ruka time. Rang = us sawaal ka result (hara sahi, laal galat, grey jawab nahi). (2) = doosri baar. B->C = jawab badla. * = review ke liye mark.', 8, MUTE)
        size, groups = trip['block'], {}
        for v in trip['visits'][:300]:
            groups.setdefault(int(v['a'] // size), []).append(v)
        for i in sorted(groups):
            s.need(40)
            s.text((40, s.y + 10), f"{i * size // 60}-{(i + 1) * size // 60} min  |  {len(groups[i])} visits", 8.5, INK, True)
            s.y += 15
            s.chips([(f"Q{v['n']}" + (f"({v['v']})" if v['v'] > 1 else '') + f" {mmss(v['d'])}" + (f" {v['set']}" if v.get('set') else '') + (' *' if v.get('mark') else ''),
                      TONE.get((rows.get(v['q']) or {}).get('outcome'), MUTE)) for v in groups[i]])
            s.y += 4
        if len(trip['visits']) > 300:
            s.para(f"... aur {len(trip['visits']) - 300} visits. Poora raasta website par Question Journey mein hai.", 8, MUTE)

    # 8 Qs by Qs
    s.new()
    s.h1('8. Qs by Qs', 'Har sawaal ka poora hisaab. Class ke column tab bharte hain jab kaafi students ne paper diya ho.'
         + (' S = paper ke dauraan solution dekha.' if (an.get('solution_seen') or {}).get('count') else ''))
    s.table(['Q', 'Subject', 'Level', 'Aapka', 'Sahi', 'Result', 'Marks', 'Time', 'Par', 'Class avg', 'Topper', 'Class %', 'Tag'],
            [[f"{q['number']} S" if q.get('solution_seen') else q['number'], q['subject'][:13], copy['bands'][q['band'] or 'unrated'] if bands else L[q['difficulty']], q['response'] or '-', q['answer'], RESULT.get(q['outcome'], '-'), q['marks'], mmss(q['time']),
              mmss(q['par']), mmss((q['class'] or {}).get('avg_time')), mmss((q['class'] or {}).get('topper_time')), pc((q['class'] or {}).get('correct')),
              tags[q['tag']][0] if q['tag'] else '-'] for q in an['questions']],
            [22, 50, 56, 30, 32, 38, 28, 40, 40, 42, 40, 34, 63] if bands else [22, 54, 44, 32, 34, 38, 30, 42, 42, 44, 42, 36, 55], 7)
    return s.done()


def address_line(d, font, lead, host, room, size=30, least=20):
    """The site address on the share picture: host only, smaller until it fits (not below `least`), then cut in the middle with "…"; never at the edge."""
    for z in range(size, least - 1, -1):
        if d.textlength(lead + host, font=font(z)) <= room:
            return z, lead + host
    keep = len(host)
    while keep > 4 and d.textlength(f"{lead}{host[:(keep + 1) // 2]}…{host[len(host) - keep // 2:]}", font=font(least)) > room:
        keep -= 1
    return least, f"{lead}{host[:(keep + 1) // 2]}…{host[len(host) - keep // 2:]}"


def share_png(an):
    """Scorecard for WhatsApp: Score, Rank, Percentile and the display name if the student set one. Never the phone number."""
    import matplotlib
    from PIL import Image, ImageDraw, ImageFont
    base = matplotlib.get_data_path() + '/fonts/ttf/DejaVuSans'
    font = lambda size, bold=True: ImageFont.truetype(base + ('-Bold.ttf' if bold else '.ttf'), size)
    o, name = an['overview'], (an.get('student') or {}).get('name')
    img = Image.new('RGB', (1080, 1350), palette.hex_('share_bg'))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1080, 14), fill=palette.hex_('share_band'))

    def put(xy, s, size, bold, fill):
        s = plain(s)
        if basic(s):
            d.text(xy, s, font=font(size, bold), fill=fill)
            return
        # Hindi and other scripts: this font has no such letters, so MuPDF draws the line.
        doc = fitz.open()
        page = doc.new_page(width=1080 - xy[0], height=size * 2)
        page.insert_htmlbox(page.rect, f'<p style="margin:0;font-family:sans-serif;font-size:{size}pt;font-weight:{"bold" if bold else "normal"};color:{fill}">{html.escape(s)}</p>')
        pix = page.get_pixmap(alpha=True)
        line = Image.frombytes('RGBa', (pix.width, pix.height), pix.samples).convert('RGBA')
        img.paste(line, (int(xy[0]), int(xy[1])), line)

    logo = Image.open(SHARE_LOGO).convert('RGBA')
    logo = logo.resize((round(logo.width * 56 / logo.height), 56), Image.LANCZOS)
    img.paste(logo, (72, 78), logo)
    put((72, 150), ' · '.join(x for x in ((an.get('exam') or '').upper(), name) if x), 26, False, palette.hex_('share_muted'))
    y = 215
    for line in textwrap.wrap(plain(an.get('title') or 'Mock'), 30)[:3]:
        put((72, y), line, 50, True, palette.hex_('share_text'))
        y += 66
    top = y + 44
    d.rounded_rectangle((72, top, 1008, top + 300), 36, fill=palette.hex_('share_card'), outline=palette.hex_('share_card_line'), width=3)
    d.text((112, top + 32), 'SCORE', font=font(30), fill=palette.hex_('share_muted'))
    d.text((112, top + 80), str(o['score']), font=font(160), fill=palette.hex_('share_text'))
    d.text((112 + d.textlength(str(o['score']), font=font(160)) + 20, top + 190), f"/ {o['maximum']}", font=font(56, False), fill=palette.hex_('share_muted'))
    share = max(0, min(1, o['score'] / max(o['maximum'], 1)))
    d.arc((790, top + 70, 960, top + 240), 0, 360, fill=palette.hex_('share_track'), width=22)
    if share:
        d.arc((790, top + 70, 960, top + 240), -90, -90 + 360 * share, fill=palette.hex_('share_fill'), width=22)
    pct = f"{round(100 * share)}%"
    d.text((875 - d.textlength(pct, font=font(34)) / 2, top + 135), pct, font=font(34), fill=palette.hex_('share_text'))
    tiles = [('RANK', f"#{o['rank']}" if o.get('rank') else '-', f"{o['of']} mein se" if o.get('rank') else 'Result ke baad'),
             ('PERCENTILE', str(o.get('percentile', '-')), 'is paper par'), ('ACCURACY', pc(o['accuracy']), f"{o['correct']} sahi / {o['attempted']}")]
    y = top + 340
    for i, (label, value, note) in enumerate(tiles):
        x = 72 + i * 320
        d.rounded_rectangle((x, y, x + 296, y + 220), 28, fill=palette.hex_('share_tile'), outline=palette.hex_('share_tile_line'), width=2)
        d.text((x + 28, y + 28), label, font=font(24), fill=palette.hex_('share_muted'))
        d.text((x + 28, y + 74), value, font=font(60), fill=palette.hex_('share_rank') if i == 0 else palette.hex_('share_text'))
        d.text((x + 28, y + 168), note, font=font(22, False), fill=palette.hex_('share_dim'))
    y += 250
    subjects = o.get('subjects') or []
    if subjects and y + 120 < 1140:
        w = 936 / min(4, len(subjects))
        for i, g in enumerate(subjects[:4]):
            x = 72 + i * w
            put((x, y), plain(g['name'])[:14].upper(), 20, True, palette.hex_('share_dim'))
            d.text((x, y + 30), f"{g['score']}/{g['maximum']}", font=font(34), fill=palette.hex_('share_text'))
            d.rounded_rectangle((x, y + 80, x + w - 24, y + 92), 6, fill=palette.hex_('share_track'))
            part = max(0, min(1, g['score'] / max(g['maximum'], 1)))
            if part:
                d.rounded_rectangle((x, y + 80, x + max(12, (w - 24) * part), y + 92), 6, fill=palette.subject(g.get('subject') or g['name']))
    d.text((72, 1160), f"{when(an):%d %b %Y}", font=font(28, False), fill=palette.hex_('share_muted'))
    size, line = address_line(d, font, 'Free mock tests + poora analysis: ', site.public_host(), 936)
    d.text((72, 1215 + (30 - size) // 2), line, font=font(size), fill=palette.hex_('share_text'))
    out = io.BytesIO()
    img.save(out, 'PNG', optimize=True)
    return out.getvalue()
