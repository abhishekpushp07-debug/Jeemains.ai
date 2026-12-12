"""TEST-ONLY (NeetLive Phase 66b): the synthetic NEET UG Score 650 TEST bank in the release layout of
memory/neetlive/NEET_SCORE650_BANK_FORMAT.md: a Bloodline question-bank PDF (mock maps, locator, 180-slot mocks, 4 x 45 MCQ,
3-inch question block + four 1.2-inch option blocks, answer key, nine-part worked solutions) and its DNA Excel (Question Tags,
Search Evidence, Factor Profiles). Every text is TEST. Also the owner's "Format aur sample" download.
Use: from tejas.t200_sample import bank; pdf, xlsx, rows = bank(mocks=2)
"""
import io
import os
import fitz

SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
PER, PAPER = 45, 180
ALLOC = {'Physics': ['Kinematics', 'Current Electricity', 'Optics'], 'Chemistry': ['Chemical Bonding', 'Thermodynamics', 'Hydrocarbons'],
         'Botany': ['Plant Kingdom', 'Photosynthesis in Higher Plants', 'Principles of Inheritance and Variation'],
         'Zoology': ['Human Physiology', 'Animal Kingdom', 'Biotechnology and Its Applications']}
BINS = [('[40, 45)', 42.5), ('[45, 50)', 47.5), ('[50, 55)', 52.5), ('[55, 60]', 57.5)]
PARTS = ['Concept', 'Given / required', 'Steps', 'Check', 'Answer', 'Insight', 'Useful shortcut', 'Common mistakes', 'Exam route / attempt advice']
LEVEL = {'[40, 45)': 'Easy', '[45, 50)': 'Moderate', '[50, 55)': 'Moderate', '[55, 60]': 'Hard'}


WORDS = ('cell membrane enzyme tissue organ nerve muscle blood plasma hormone gene allele protein lipid sugar starch leaf root stem flower seed fruit '
         'pollen ovule embryo zygote chromosome nucleus ribosome vacuole chloroplast mitochondria current voltage charge field force mass energy power '
         'momentum velocity lens mirror wave photon electron atom bond acid base salt ester alkane alkene benzene oxide metal ion catalyst rate heat entropy '
         'gas liquid solid pressure volume density friction spring orbit planet magnet coil resistor capacitor diode kidney liver heart lung brain eye ear '
         'skin bone joint insect fish bird reptile frog fungus algae moss fern pine virus bacteria soil water light carbon nitrogen oxygen').split()


def _stem(qid, s, alloc):
    import hashlib
    h = hashlib.sha256(qid.encode()).digest()
    return f'TEST {s} {alloc}: ' + ' '.join(WORDS[b % len(WORDS)] for b in h[:14]) + '?'   # distinct words, so no two read alike


def items(mocks):
    out = []
    for m in range(1, mocks + 1):
        for pos in range(1, PAPER + 1):
            s = SUBJ[(pos - 1) // PER]
            k = (pos - 1) % PER
            alloc = ALLOC[s][k % 3]
            b, score = BINS[k % 4]   # every mock has the same chapter x bin cells, so a sample paper can be drawn from the other mocks
            out.append({'id': f'BL-{m:02d}-{pos:03d}', 'mock': m, 'pos': pos, 'subject': s, 'alloc': alloc, 'bin': b, 'score': score,
                        'key': 'ABCD'[(pos + m) % 4], 'level': LEVEL[b], 'stem': _stem(f'BL-{m:02d}-{pos:03d}', s, alloc),
                        'options': [f'TEST option {x} for {m}.{pos}' for x in 'ABCD']})
    return out


FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'   # prints "›" (the release's path mark)


def _t(page, at, text, size):
    if not os.path.exists(FONT):   # no Unicode font on this machine: the built-in one (prints "·" for "›")
        page.insert_text(at, text, fontsize=size)
        return
    if 'dv' not in [f[3] for f in page.get_fonts()]:
        page.insert_font(fontname='dv', fontfile=FONT)
    page.insert_text(at, text, fontsize=size, fontname='dv')


def spec_pdf(md):
    """The plain-words format (NEET_SCORE650_BANK_FORMAT.md) as a PDF for the owner's content team."""
    doc = fitz.open()
    lines = [l.rstrip() for l in md.splitlines()]
    for k in range(0, len(lines), 60):
        p = doc.new_page()
        _lines(p, 40, 40, [l[:110] for l in lines[k:k + 60]], 8, 12.5)
    raw = doc.tobytes(garbage=3, deflate=True)
    doc.close()
    return raw


def _lines(page, x, y, rows, size=9, step=12):
    for t in rows:
        _t(page, (x, y), t, size)
        y += step
    return y


def _cols(page, rows, per, size=5, step=8.4, width=130):
    for c in range(0, len(rows), per):
        _lines(page, 40 + (c // per) * width, 30, rows[c:c + per], size, step)


def _rect(page, y, h):
    r = fitz.Rect(42, y, 553.3, y + h)
    page.draw_rect(r, color=(0.2, 0.2, 0.2), fill=(1, 1, 1), width=0.8)
    return r


def pdf(mocks=2):
    rows = items(mocks)
    doc = fitz.open()
    toc = []
    p = doc.new_page(); _lines(p, 60, 80, ['Bloodline', 'TEST NEET UG Score 650 question bank (synthetic, Phase 66)', f'{mocks} mocks x {PAPER} slots, 4 x {PER} MCQ'], 14, 20)
    p = doc.new_page(); _lines(p, 60, 80, ['Chapter and difficulty weightage', 'TEST'], 12); toc.append([1, 'Chapter and difficulty weightage', 2])
    p = doc.new_page(); _lines(p, 60, 80, ['Chapter directory', *[f'{s}: ' + ', '.join(a) for s, a in ALLOC.items()]], 10); toc.append([1, 'Chapter directory', 3])
    doc.new_page(); doc.new_page()
    for m in range(1, mocks + 1):   # pages 6 .. : one detailed mock map a mock
        p = doc.new_page()
        mine = [r for r in rows if r['mock'] == m]
        t = [f'Mock {m:02d} / {PAPER} slots', 'Chapter', *[b for b, _ in BINS], 'Total', 'Num', 'Fig']
        for s in SUBJ:
            sub = [r for r in mine if r['subject'] == s]
            t += [s, *[str(sum(r['bin'] == b for r in sub)) for b, _ in BINS], str(len(sub)), '0', '0']
            for a in ALLOC[s]:
                ch = [r for r in sub if r['alloc'] == a]
                t += [a, *[str(sum(r['bin'] == b for r in ch)) for b, _ in BINS], str(len(ch)), '0', '0']
        t += ['Mock total', *[str(sum(r['bin'] == b for r in mine)) for b, _ in BINS], str(len(mine)), '0', '0']
        _cols(p, t, 88, 5, 8.6)
    loc_first = len(doc) + 1
    toc.append([1, 'Mock-order question locator', loc_first])
    qpage = {}
    first_q = loc_first + mocks
    for i, r in enumerate(rows):
        qpage[r['id']] = first_q + i
    for m in range(1, mocks + 1):
        p = doc.new_page()
        t = [f'Mock {m:02d} / Question locator']
        for r in rows:
            if r['mock'] == m:
                t += [r['id'], str(qpage[r['id']])]
        _cols(p, t, 92, 5, 8.6)
    for i, r in enumerate(rows):
        p = doc.new_page()
        if i == 0:
            _t(p, (42, 30), 'QUESTIONS', 10)
        y = _lines(p, 42, 60, [f"{r['subject']} › {r['alloc']}", f"{r['id']} Question {r['pos']} {r['score']}/85 · Single-correct MCQ",
                               f"{r['level']} · {r['bin']} · Historical group share 2.5% · PW original TEST-{r['id']}"], 9, 14)
        _lines(p, 42, y + 4, [f"{r['alloc']} › TEST topic › TEST subtopic"], 8)
        q = _rect(p, 140, 216.0)
        _lines(p, 50, q.y0 + 20, [r['stem']], 10)
        y = q.y1 + 9.6
        for x, text in zip('ABCD', r['options']):
            o = _rect(p, y, 86.4)
            _t(p, (50, o.y0 + 24), f'{x}.', 10)
            _t(p, (82, o.y0 + 24), text, 10)
            y = o.y1 + 9.6
    first_k = len(doc) + 1
    for k in range(0, len(rows), 120):
        p = doc.new_page()
        t = (['ANSWER KEY'] if k == 0 else []) + [v for r in rows[k:k + 120] for v in (r['id'], r['key'])]
        _cols(p, t, 86, 5, 8.6)
    for k in range(0, len(rows), 3):
        p = doc.new_page()
        y = 30
        if k == 0:
            _t(p, (42, y), 'WORKED SOLUTIONS', 10)
        y = 60
        for r in rows[k:k + 3]:
            _t(p, (42, y), f"Solution {r['pos']}", 9)
            y += 18
            _t(p, (42, y), f"{r['id']} · {r['subject']} · TEST", 9)
            y += 18
            for part in PARTS:
                line = f"Answer ({r['key']})" if part == 'Answer' else '1. TEST step one' if part == 'Steps' else f'{part} TEST'
                _t(p, (48, y), line, 8)
                y += 11
            _t(p, (42, y), 'Back to question', 8)
            y += 40
    doc.set_toc(toc)
    doc.set_metadata({'title': 'Bloodline TEST NEET UG Score 650 bank'})
    raw = doc.tobytes(garbage=3, deflate=True)
    doc.close()
    return raw, rows, qpage


def xlsx(rows, qpage):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active; ws.title = 'Question Tags'
    head = ['Question ID', 'Subject', 'Mock', 'Question', 'Answer key', 'Answer format', 'Difficulty /85', 'Question PDF page', 'Historical archive chapter',
            'Primary chapter', 'Primary topic', 'Primary subtopic', 'Route ID', 'Question style', 'Estimated seconds', 'Release status', 'Credited figure',
            'Supplied visual type']
    ws.append(head)
    for r in rows:
        ws.append([r['id'], r['subject'], r['mock'], r['pos'], r['key'], 'Single-correct MCQ', r['score'], qpage[r['id']], r['alloc'], r['alloc'], 'TEST topic',
                   'TEST subtopic', f"R-{r['subject'][:3].upper()}-{r['alloc'][:4].upper()}-{r['mock']}{r['pos']:03d}", 'Conceptual', 60, 'Released', False, None])
    ev = wb.create_sheet('Search Evidence'); ev.append(['Question ID', 'Source stem transcription', 'Option A', 'Option B', 'Option C', 'Option D'])
    fa = wb.create_sheet('Factor Profiles'); fa.append(['Question ID', 'F01 /85', 'F02 /85', 'F03 /85', 'F04 /85', 'F05 /85'])
    for r in rows:
        ev.append([r['id'], r['stem'], *r['options']])
        fa.append([r['id'], 60, 50, 40, 70 if r['pos'] % 2 else 30, 20])
    f = io.BytesIO(); wb.save(f)
    return f.getvalue()


def bank(mocks=2):
    raw, rows, qpage = pdf(mocks)
    return raw, xlsx(rows, qpage), rows
