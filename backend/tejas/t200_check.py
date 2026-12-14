"""Score 200: joins the PDF reading with the DNA (Wing Fire text / Bloodline workbook) by exact Question ID and accounts for every
item as matched, held or unresolved. Held / unresolved items are ineligible for new papers; notes (taxonomy, score estimate,
typography, figure presence) stay visible to reviewers and do not block. Also builds each published mock's recipe from its items
and checks it against the printed mock map."""
import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher

from .t200_meta import evidence, tag
from .t200_read import ID, MOCKS, NUMQ, PAPER, PER, SUBJECTS, qid_parts, subject_of
from .exam_profile import profile as _exam_profile
SCORE = _exam_profile()['score_name']   # 'Score 200' (JeeLive) / 'Score 650' (NEET UG)

BINS = {'bloodline': [('[40, 45)', 40, 45, True, False), ('[45, 50)', 45, 50, True, False), ('[50, 55)', 50, 55, True, False), ('[55, 60]', 55, 60, True, True)],
        'wingfire': [('(55, 60)', 55, 60, False, False), ('[60, 65)', 60, 65, True, False), ('[65, 70)', 65, 70, True, False), ('[70, 75)', 70, 75, True, False),
                     ('[75, 80)', 75, 80, True, False), ('[80, 85]', 80, 85, True, True)]}
BANDS = {'bloodline': [('[40, 50)', 40, 50, True, False), ('[50, 60]', 50, 60, True, True)],
         'wingfire': [('(55, 65)', 55, 65, False, False), ('[65, 80)', 65, 80, True, False), ('[80, 85]', 80, 85, True, True)]}
EXPECT = {'bloodline': {'supplied': 599, 'credited': 576, 'bands': [1260, 540]}, 'wingfire': {'supplied': 597, 'credited': 576, 'bands': [540, 900, 360]}}
OUTSIDE_QUOTA = {'BL-02-20', 'BL-03-16', 'BL-06-05', 'BL-07-18', 'BL-07-43', 'BL-09-01', 'BL-09-40', 'BL-10-04', 'BL-11-16', 'BL-13-20', 'BL-14-02',
                 'BL-14-27', 'BL-15-41', 'BL-16-42', 'BL-17-27', 'BL-17-28', 'BL-19-04', 'BL-19-08', 'BL-20-03', 'BL-20-05', 'BL-21-02', 'BL-23-23', 'BL-23-36'}
PHASES = [(1, 4, 'Accuracy baseline'), (5, 8, 'Fluency'), (9, 12, 'Route recognition'), (13, 16, 'Timed selection'), (17, 20, 'Mixed transfer'),
          (21, 24, 'Readiness check')]
BLOCKING = ('answer', 'stem', 'options', 'figure', 'solution', 'crop', 'missing', 'staff')
FAMILIES = {'Physics': 14, 'Chemistry': 16, 'Mathematics': 16}   # JeeLive's chapter-family floors; NEET UG has none yet (Phase 66: the owner's bank decides)


def phase_of(mock):
    return next((name for a, b, name in PHASES if a <= mock <= b), '')


def _in(score, lo, hi, lo_in, hi_in):
    return (score >= lo if lo_in else score > lo) and (score <= hi if hi_in else score < hi)


def bin_of(series, score):
    return next((name for name, *edge in BINS[series] if _in(score, *edge)), None)


def band_of(series, score):
    return next((name for name, *edge in BANDS[series] if _in(score, *edge)), None)


def norm(text):
    t = unicodedata.normalize('NFKC', str(text or '')).lower()
    t = t.replace('−', '-').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s=+\-/().,%<>]', ' ', t)).strip()


def similar(a, b):
    a, b = norm(a), norm(b)
    if not a and not b:
        return 1.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def _path(rec, which):
    if not rec:
        return {'chapter': '', 'topic': '', 'subtopic': ''}
    return {k.lower(): str(tag(rec, f'{which} {k.lower()}') or '') for k in ('Chapter', 'Topic', 'Subtopic')}


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# The AITS card's rule for `skill`: the largest of the five thinking scores (a tie keeps the first).
SKILLS = (('F01 /85', 'Concept'), ('F02 /85', 'Reasoning'), ('F03 /85', 'Calculation'), ('F04 /85', 'Recall'), ('F05 /85', 'Interpretation'))


def skill_of(rec):
    f = (rec or {}).get('factors') or {}
    got = [(v, name) for k, name in SKILLS if (v := _num(f.get(k))) is not None]
    return max(got, key=lambda x: x[0])[1] if got else ''


def item_record(series, qid, p, rec, problems, machine=''):
    """One normalized item from its PDF reading p and its DNA record rec (None while the Bloodline workbook has not come)."""
    _, mock, pos = qid_parts(qid)
    reasons, notes = [], []

    def hold(kind, text):
        reasons.append({'kind': kind, 'text': text})

    def note(kind, text):
        notes.append({'kind': kind, 'text': text})
    if p is None:
        hold('missing', 'PDF mein yeh ID nahi mili.')
        p = {}
    if p and rec is None and series == 'wingfire':
        hold('missing', 'Text file mein yeh ID nahi mili.')
    for x in problems:
        hold('crop', x)
    if machine and p:
        hold('machine', f'Original upload machine ka cut alag: {machine}.')
    subject = p.get('subject') or subject_of(pos)
    if subject != subject_of(pos):
        hold('stem', f'Subject {subject} ID ki jagah ({subject_of(pos)}) se nahi milta.')
    score = p.get('score')
    key = p.get('key', '')
    fmt = p.get('format')
    sol = p.get('solution') or {}
    if not key:
        hold('answer', 'Answer key page par is ID ki key nahi mili.')
    if sol and sol.get('printed') and key and sol['printed'] != key:
        hold('answer', f"Answer key {key} aur solution ka Answer {sol['printed']} alag.")
    if fmt == 'mcq' and key and key not in 'ABCD':
        hold('answer', f'MCQ ki key {key} A-D nahi.')
    if fmt == 'integer' and key and not re.fullmatch(r'[+-]?\d{1,20}', key):
        hold('answer', f'Numerical ki key {key} integer nahi.')
    if not sol:
        hold('solution', 'Worked solution nahi mila.')
    elif len(sol.get('parts') or []) < 9:
        hold('solution', 'Solution ke 9 hisse poore nahi: ' + ', '.join(sorted(set(['Concept', 'Given / required', 'Steps', 'Check', 'Answer', 'Insight', 'Useful shortcut',
                                                                                     'Common mistakes', 'Exam route / attempt advice']) - set(sol.get('parts') or []))))
    computed = bin_of(series, score) if score is not None else None
    if p and computed != p.get('bracket'):
        hold('stem', f"Printed bracket {p.get('bracket')} score {score} se nahi milta.")
    alloc, primary = p.get('alloc', ''), p.get('primary') or {}
    route, seconds, credited, supplied = None, None, None, bool(p.get('figure') or any(p.get('option_figures') or []))
    style, skill = '', ''
    hist = {}
    if rec is not None:
        t = rec
        if str(tag(t, 'Subject') or '') != subject:
            hold('stem', f"DNA subject {tag(t, 'Subject')} alag.")
        if _num(tag(t, 'Mock')) not in (None, mock) or _num(tag(t, 'Question')) not in (None, pos):
            hold('missing', 'DNA mein mock / position ID se nahi milte.')
        dkey = str(tag(t, 'Answer key') or '').replace('−', '-')
        if dkey and key and dkey != key:
            hold('answer', f'PDF key {key}, DNA key {dkey}.')
        dfmt = str(tag(t, 'Answer format') or '')
        if dfmt and (('Numerical' in dfmt) != (fmt == 'integer')):
            hold('stem', f'Format alag: PDF {fmt}, DNA {dfmt}.')
        dscore = _num(tag(t, 'Difficulty /85'))
        if dscore is not None and score is not None and abs(dscore - score) > 0.006:
            note('score', f'Score PDF {score}, DNA {dscore} (DNA ka score lagaya).')
            score = dscore
        dpage = _num(tag(t, 'Question PDF page'))
        if dpage and p.get('page') and int(dpage) != p['page']:
            note('page', f"Question page PDF {p['page']}, DNA {int(dpage)}.")
        arch = str(tag(t, 'Historical archive chapter') or '')
        if arch and alloc and arch != alloc:
            note('taxonomy', f'Allocation chapter PDF "{alloc}", DNA "{arch}" (DNA wala lagaya).')
            alloc = arch
        dprim = _path(t, 'Primary')
        if dprim['chapter'] and dprim['chapter'] != primary.get('chapter'):
            note('taxonomy', f"Primary chapter PDF \"{primary.get('chapter')}\", DNA \"{dprim['chapter']}\".")
        primary = dprim if dprim['chapter'] else primary
        stem_dna = evidence(t, 'Source stem transcription')
        if stem_dna and p.get('stem'):
            r = similar(p['stem'], stem_dna)
            if r < 0.6:
                hold('stem', f'Stem ka text DNA se bahut alag ({round(r * 100)}% mila).')
            elif r < 0.9:
                note('typography', f'Stem ka text {round(r * 100)}% milta hai (likhai ka farq).')
        if fmt == 'mcq':
            for k, letter in enumerate('ABCD'):
                o = evidence(t, f'Option {letter}')
                if o is not None and k < len(p.get('options') or []) and p['options'][k] and not p.get('option_figures', [False] * 4)[k]:
                    r = similar(p['options'][k], o)
                    if r < 0.5:
                        hold('options', f'Option {letter} ka text DNA se alag ({round(r * 100)}%).')
                    elif r < 0.85:
                        note('typography', f'Option {letter} {round(r * 100)}% milta hai.')
        vis = tag(t, 'Supplied visual type')
        if bool(vis) != supplied:
            note('figure', 'PDF mein figure hai, DNA mein visual nahi likha.' if supplied else 'DNA mein visual likha hai par PDF block mein figure nahi mila.')
        credited = rec.get('credited')
        if credited is None:
            credited = bool(vis) and qid not in OUTSIDE_QUOTA
        if credited and not supplied:
            hold('figure', 'Credited figure DNA mein hai par PDF mein figure nahi mila.')
        route = tag(t, 'Route ID')
        style, skill = str(tag(t, 'Question style') or ''), skill_of(rec)
        seconds = _num(tag(t, 'Estimated seconds'))
        hist = {'y2025': [_num(tag(t, '2025 indexed items')), _num(tag(t, '2025 indexed sample'))],
                'y2026': [_num(tag(t, '2026 indexed items')), _num(tag(t, '2026 indexed sample'))],
                'share': _num(tag(t, 'Historic share of subject')), 'flag': tag(t, 'Chapter frequency flag')}
        status_dna = str(tag(t, 'Release status') or '')
        if status_dna and not status_dna.startswith('Released'):
            hold('missing', f'DNA release status: {status_dna}.')
        secondary, third = _path(t, 'Secondary'), _path(t, 'Third')
    else:
        credited = supplied and qid not in OUTSIDE_QUOTA
        empty = {'chapter': '', 'topic': '', 'subtopic': ''}
        secondary, third = p.get('secondary') or empty, p.get('third') or empty
        hist = {'share': p.get('share')}
        note('dna', 'Excel abhi nahi aaya: route, time ka anumaan aur 2025/2026 ginti Excel aane par.')
    if score is not None:
        computed = bin_of(series, score)
    status = 'unresolved' if any(r['kind'] in ('missing', 'crop') for r in reasons) else 'held' if reasons else 'matched'
    return {'_id': f'{series}:{qid}', 'series': series, 'qid': qid, 'mock': mock, 'pos': pos, 'phase': phase_of(mock or 0), 'subject': subject,
            'format': fmt, 'key': key, 'alloc': alloc, 'primary': primary, 'secondary': secondary, 'third': third, 'score': score, 'bin': computed,
            'band': band_of(series, score) if score is not None else None, 'level': p.get('level', ''), 'route': route, 'seconds': seconds,
            'style': style, 'skill': skill,
            'supplied': supplied, 'credited': bool(credited), 'pw': p.get('pw'), 'hist': hist,
            'pages': {'q': p.get('page'), 'key': None, 'sol': sol.get('page')}, 'blocks': p.get('blocks'), 'crops': p.get('crops'),
            'solution': {'page': sol.get('page'), 'rect': sol.get('rect'), 'parts': sol.get('parts') or [], 'printed': sol.get('printed', '')},
            'solution_text': sol.get('text', ''), 'stem': p.get('stem', ''), 'options': p.get('options') or [], 'option_figures': p.get('option_figures') or [],
            'figure_text': p.get('figure_text', ''), 'status': status, 'reasons': reasons, 'notes': notes, 'sources': ['pdf'] + ([rec and 'dna'] if rec else [])}


def recipe_from(items):
    """A reference recipe from one mock's 75 items: per subject, allocation chapter x bin counts and the format / figure placement."""
    out = {}
    for s in SUBJECTS:
        rows = [x for x in items if x['subject'] == s]
        cells = Counter((x['alloc'], x['bin']) for x in rows)
        out[s] = {'cells': [[a, b, n] for (a, b), n in sorted(cells.items())],
                  'cell_num': [[a, b, n] for (a, b), n in sorted(Counter((x['alloc'], x['bin']) for x in rows if x['format'] == 'integer').items())],
                  'cell_fig': [[a, b, n] for (a, b), n in sorted(Counter((x['alloc'], x['bin']) for x in rows if x['credited']).items())],
                  'count': len(rows), 'mcq': sum(x['format'] == 'mcq' for x in rows), 'num': sum(x['format'] == 'integer' for x in rows),
                  'fig': sum(x['credited'] for x in rows), 'families': len({x['alloc'] for x in rows}),
                  'bands': dict(Counter(x['band'] for x in rows)), 'seconds': sum(x['seconds'] or 0 for x in rows) or None}
    return out


def map_check(series, recipe, printed):
    """Printed detailed mock map (allocation chapter x bin) against the recipe the items give. [] when they agree."""
    bins = [b[0] for b in BINS[series]]
    out = []
    for s in SUBJECTS:
        want = {(a, bins[i]): n for a, row in ((printed.get('subjects') or {}).get(s, {}).get('chapters', {}) or {}).items() for i, n in enumerate(row['bins']) if n}
        got = {(a, b): n for a, b, n in recipe[s]['cells']}
        for cell in sorted(set(want) | set(got)):
            if want.get(cell, 0) != got.get(cell, 0):
                out.append(f'{s} · {cell[0]} · {cell[1]}: map {want.get(cell, 0)}, sawaal {got.get(cell, 0)}')
        ps = (printed.get('subjects') or {}).get(s) or {}
        if ps and (ps.get('num') != recipe[s]['num'] or ps.get('fig') != recipe[s]['fig']):
            out.append(f"{s}: map num/fig {ps.get('num')}/{ps.get('fig')}, sawaal {recipe[s]['num']}/{recipe[s]['fig']}")
    return out


def reconcile(series, pdf, meta, machine=None):
    """Every item accounted for, plus the release-level report. machine: {qid: '' or why} from the main machine's own cut (None: it did not run)."""
    items_pdf, rec = pdf['items'], (meta or {}).get('items') or {}
    ids = sorted(set(items_pdf) | set(rec) | {q for rows in pdf['locator'].values() for _, q, _ in rows})
    probs = defaultdict(list)
    for x in pdf.get('problems') or []:
        m = re.match(r'^((?:BL|WF)-\d{2}-\d{%d}):' % (2 if PAPER < 100 else 3), x)
        if m:
            probs[m.group(1)].append(x)
    prefix = 'BL' if series == 'bloodline' else 'WF'
    items = [item_record(series, q, items_pdf.get(q), rec.get(q) if meta else None, probs.get(q, []), (machine or {}).get(q, ''))
             for q in ids if q.startswith(prefix + '-')]
    stray = [q for q in ids if not q.startswith(prefix + '-')]
    by_mock = defaultdict(list)
    for it in items:
        by_mock[it['mock']].append(it)
    mocks, report_mocks = {}, []
    locs = {int(k): v for k, v in pdf['locator'].items()}   # the worker's JSON may give the mock numbers as text
    count = MOCKS or max([*locs, *map(int, by_mock), 0])   # JeeLive 24; NEET: the mocks the bank prints (Phase 66)
    for m in range(1, count + 1):
        loc = locs.get(m) or []
        order = [q for _, q, _ in sorted(loc)]
        rows = sorted(by_mock.get(m, []), key=lambda x: x['pos'])
        recipe = recipe_from(rows)
        issues = map_check(series, recipe, {int(k): v for k, v in (pdf.get('mock_maps') or {}).items()}.get(m) or {})
        if order != [x['qid'] for x in rows]:
            issues.append('Locator ka order sawaalon ki ID se nahi milta.')
        if len(rows) != PAPER:
            issues.append(f'{len(rows)} sawaal, {PAPER} chahiye.')
        for s in SUBJECTS:
            sub = [x for x in rows if x['subject'] == s]
            if [x['format'] for x in sub] != ['mcq'] * (PER - NUMQ) + ['integer'] * NUMQ:
                issues.append(f'{s}: {PER - NUMQ} MCQ phir {NUMQ} numerical ka order nahi.')
        mocks[m] = {'mock': m, 'phase': phase_of(m), 'ids': order or [x['qid'] for x in rows], 'recipe': recipe, 'issues': issues}
        report_mocks.append({'mock': m, 'phase': phase_of(m), 'count': len(rows), 'issues': issues,
                             'held': sum(x['status'] != 'matched' for x in rows), 'minutes': round(sum((recipe.get(s, {}).get('seconds') or 0) / 60 for s in SUBJECTS), 1) or None})
    status = Counter(x['status'] for x in items)
    exp = EXPECT[series] if MOCKS else {}
    summary = {'ids': len(items), 'distinct': len({x['qid'] for x in items}), 'mocks': sum(1 for m in mocks.values() if len(m['ids']) == PAPER),
               'by_subject': dict(Counter(x['subject'] for x in items)), 'matched': status['matched'], 'held': status['held'], 'unresolved': status['unresolved'],
               'eligible': status['matched'], 'supplied': sum(x['supplied'] for x in items), 'credited': sum(x['credited'] for x in items),
               'expected': exp, 'bands': dict(Counter(x['band'] for x in items)), 'bins': dict(Counter(x['bin'] for x in items)),
               'formats': dict(Counter(x['format'] for x in items)), 'notes': dict(Counter(n['kind'] for x in items for n in x['notes'])),
               'reasons': dict(Counter(r['kind'] for x in items for r in x['reasons'])), 'stray': stray[:20], 'pages': pdf['pages'],
               'dna': (meta or {}).get('kind'), 'mock_issues': sum(len(m['issues']) for m in mocks.values()),
               'machine': None if machine is None else {'cut': len(machine), 'agree': sum(not v for v in machine.values()), 'differ': sum(bool(v) for v in machine.values())}}
    mc = summary['machine']
    if MOCKS is None:   # NEET UG (Phase 66): the release's own size; the JeeLive figure / band totals are JeeLive's release only
        checks = [(f'{count * PAPER} alag Question ID ({count} mock × {PAPER})', count > 0 and summary['distinct'] == count * PAPER, summary['distinct']),
                  (f'{count} published mock, har ek {PAPER}', count > 0 and summary['mocks'] == count, summary['mocks']),
                  (f'Har subject {count * PER}', all(summary['by_subject'].get(s) == count * PER for s in SUBJECTS), summary['by_subject']),
                  ('Sirf MCQ (NEET)', summary['formats'].get('integer', 0) == 0, summary['formats']),
                  ('Mock map = sawaal (har mock)', summary['mock_issues'] == 0, summary['mock_issues']),
                  (f'Original machine ka cut = {SCORE} cut (har sawaal)', bool(mc) and mc['differ'] == 0 and mc['cut'] == len(items_pdf),
                   'machine nahi chali' if not mc else f"{mc['agree']} mile, {mc['differ']} alag" + (': ' + ', '.join(sorted(q for q, v in machine.items() if v))[:300] if mc['differ'] else ''))]
    else:
        checks = [('1,800 alag Question ID', summary['distinct'] == 1800, summary['distinct']),
                  (f'24 published mock, har ek {PAPER}', summary['mocks'] == 24, summary['mocks']),
                  ('Har subject 600', all(summary['by_subject'].get(s) == 600 for s in SUBJECTS), summary['by_subject']),
                  (f"Figure diye {exp['supplied']}", summary['supplied'] == exp['supplied'],
                   summary['supplied'] if summary['supplied'] == exp['supplied'] else
                   f"{summary['supplied']} PDF mein; farq: " + ', '.join(x['qid'] for x in items if any(n['kind'] == 'figure' for n in x['notes']))[:300]),
                  (f"Figure credited {exp['credited']}", summary['credited'] == exp['credited'], summary['credited']),
                  ('Band split ' + ' / '.join(map(str, exp['bands'])), [summary['bands'].get(b[0], 0) for b in BANDS[series]] == exp['bands'],
                   [summary['bands'].get(b[0], 0) for b in BANDS[series]]),
                  ('Mock map = sawaal (har mock)', summary['mock_issues'] == 0, summary['mock_issues']),
                  (f'Original machine ka cut = {SCORE} cut (har sawaal)', bool(mc) and mc['differ'] == 0 and mc['cut'] == len(items_pdf),
                   'machine nahi chali' if not mc else f"{mc['agree']} mile, {mc['differ']} alag" + (': ' + ', '.join(sorted(q for q, v in machine.items() if v))[:300] if mc['differ'] else ''))]
    summary['checks'] = [{'name': n, 'ok': bool(ok), 'value': v} for n, ok, v in checks]
    return items, mocks, {'summary': summary, 'mocks': report_mocks}
