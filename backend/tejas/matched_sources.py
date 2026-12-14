"""Matched (AITS JEE Main): the owner's two tag workbooks read into rows of typed values. Pure: no database, no AI, and no formula is ever
run (openpyxl read-only with saved values: a formula cell gives its saved value as data, a missing one stays unknown). Every original cell
is kept beside its typed value, so nothing a workbook said is lost. Source A = 'Question Tags' + 'Search Evidence'; Source B = 'Cards'."""
import hashlib
import io
import json
import re
import unicodedata
import zipfile

from openpyxl import load_workbook

from .exam_profile import nl   # noqa: E402  Matched owner words on NeetLive
from . import matched_rubric as R

MAX_BYTES, MAX_UNZIPPED, MAX_ROWS, MAX_CELL = 40 * 2**20, 400 * 2**20, 20000, 32000
PROFILES = {'A': 'source-a-v1', 'B': 'source-b-v1'}
FORMAT = {'single-correct mcq': 'mcq', 'mcq': 'mcq', 'numerical entry': 'numerical', 'numerical': 'numerical', 'num': 'numerical'}
RATING_HEADERS = {f: f.replace('_', ' ').capitalize() + ' /100' for f in R.RATINGS[1:]}
RATING_HEADERS['precision_and_constraints'] = 'Precision and constraints /100'
PATHS = [(f'path{i}_{part}', f'{pos} {part}') for i, pos in ((1, 'Primary'), (2, 'Secondary'), (3, 'Third')) for part in ('chapter', 'topic', 'subtopic')]
A_TAGS = [('AITS ID', 'aits_id', 'text'), ('Mock', 'mock', 'int'), ('Question', 'q', 'int'), ('Subject', 'subject', 'subject'),
          *[(h, f, 'text') for f, h in PATHS],
          ('Difficulty /100', 'a_level', 'score'), ('Difficulty band', 'a_band', 'text'), ('Answer format', 'format', 'format'),
          ('Question style', 'style', 'text'), ('Supplied visual type', 'visual_type', 'text'), ('Estimated seconds', 'expected_seconds', 'int'),
          ('Time evidence', 'time_evidence', 'text'), ('Shortcut evidence', 'shortcut_evidence', 'text'), ('Distinct chapters', 'distinct_chapters', 'int'),
          ('Chapter frequency flag', 'chapter_frequency_flag', 'text'), ('Historic share of subject', 'historic_share', 'num'),
          ('Historical archive chapter', 'historical_chapter', 'text'), ('2025 items out of 475', 'items_2025', 'int'), ('2026 items out of 475', 'items_2026', 'int'),
          ('2027 syllabus screen', 'syllabus_2027', 'text'), ('Internal repeat category', 'internal_repeat_category', 'text'),
          ('Nearest AITS ID', 'nearest_aits_id', 'text'), ('Strong neighbour count', 'strong_neighbours', 'int'), ('Source volume', 'source_volume', 'text'),
          ('Original question page', 'question_page', 'int'), ('Original key page', 'key_page', 'int'), ('Original solution page', 'solution_page', 'int'),
          ('Atlas page', 'atlas_page', 'int'), ('Printed answer', 'printed_answer', 'answer'), ('Original AITS chapter label', 'original_chapter_label', 'text'),
          *[(h, f, 'score') for f, h in RATING_HEADERS.items()]]
A_EVIDENCE = [('AITS ID', 'aits_id', 'text'), ('Subject', 'evidence_subject', 'subject'), ('Taxonomy path / question family', 'family', 'text'),
              ('What the item asks', 'asked_target', 'text'), ('Key givens and constraints', 'givens', 'text'), ('Decisive concept', 'decisive_concept', 'text'),
              ('Ordered solution route', 'solution_route', 'text'), ('Source decisive insight', 'decisive_insight', 'text'), ('Decisive step detail', 'decisive_step', 'text'),
              ('Worked-step evidence', 'worked_steps', 'text'), ('Traps or distractors', 'traps', 'text'), ('Shortcut or strategy', 'shortcut', 'text'),
              ('Source stem transcription', 'stem', 'text'), ('Option A', 'option_a', 'text'), ('Option B', 'option_b', 'text'), ('Option C', 'option_c', 'text'),
              ('Option D', 'option_d', 'text'), ('Printed answer', 'evidence_answer', 'text'), ('Number-normalized retrieval text', 'retrieval_text', 'text'),
              ('Full worked-solution text', 'solution_text', 'text'), ('Supplied visual type', 'evidence_visual_type', 'text'), ('Visual / notation review', 'visual_review', 'text'),
              ('Best internal candidate', 'internal_candidate', 'text'), ('Candidate comparison evidence', 'candidate_evidence', 'text'),
              ('How the source visual is used', 'visual_use', 'text'), ('Graph representation', 'graph_representation', 'text'),
              ('Difficulty calibration evidence (when reviewed)', 'calibration_evidence', 'text')]
B_CARDS = [('Mock', 'mock', 'int'), ('Q', 'q', 'int'), ('Subject', 'subject', 'subject'), ('Type', 'format', 'format'), ('Class', 'class_level', 'text'),
           ('Style', 'b_style', 'text'), ('Skill', 'b_skill', 'text'),
           *[(h, f'path{i}_{part}', 'text') for i, suffix in ((1, ''), (2, ' 2'), (3, ' 3')) for part, h in
             (('chapter', 'Chapter' + suffix), ('topic', 'Topic' + suffix), ('subtopic', 'Subtopic' + suffix))],
           ('12 Level /100', 'b_level', 'score'), ('Level band', 'b_band', 'text'), ('13 Theoretical - Numerical', 'b_theoretical_numerical', 'score'),
           ('14 Graph involved', 'b_graph_involved', 'score'), ('15 Concept complexity', 'b_concept_complexity', 'score'), ('16 Time demand', 'b_time_demand', 'score'),
           ('17 Shortcut available', 'b_shortcut_available', 'score'), ('18 Chapter significance', 'b_chapter_significance', 'score'),
           (f'19 Repetition in {R.EXAM_KEY} PYQs', 'b_pyq_repetition', 'score'), ("Judge's estimate for the template (input to tag 20)", 'b_judge_estimate', 'score'),
           (f'20 {R.EXAM_KEY} 2027 match potential', 'b_match_potential_2027', 'score'), ('21 Calculation load', 'b_calculation_load', 'score'),
           ('22 Trap / silly-mistake risk', 'b_trap_risk', 'score'), ('23 NCERT alignment', 'b_ncert_alignment', 'score'),
           ('24 Multi-concept mixing', 'b_multi_concept', 'score'), ('25 Formula / memory dependence', 'b_formula_memory', 'score'),
           ('26 Figure / diagram dependence', 'b_figure_dependence', 'score'), (f'27 Same topic in the {R.MOCKS} mocks (count)', 'b_same_topic_count', 'int'),
           (f'27 Same chapter in the {R.MOCKS} mocks (count)', 'b_same_chapter_count', 'int'), ('Concept gist', 'concept_gist', 'text'),
           ('Answer key', 'printed_answer', 'answer'), ('Book', 'b_book', 'text'), ('Question page', 'question_page', 'int'), ('Solution page', 'solution_page', 'int'),
           (f'Hit in {R.EXAM_KEY} 2027? (Y / N)', 'b_hit', 'text'), ('Matched real question (date, shift, Q no.)', 'b_hit_question', 'text')]
SHEETS = {'A': {'Question Tags': (A_TAGS, ('AITS ID', 'Mock', 'Question', 'Subject', 'Answer format', 'Printed answer', *(RATING_HEADERS[k] for k in R.INPUTS))),
                'Search Evidence': (A_EVIDENCE, ('AITS ID',))},
          'B': {'Cards': (B_CARDS, ('Mock', 'Q', 'Subject', 'Type', 'Answer key'))}}
SAY = {'id': nl('AITS ID ka roop galat hai (jaise AITS-M01-Q01).') if R.QW == 2 else nl(f'AITS ID ka roop galat hai (jaise {R.aits_id(1, 1)}).'), 'id_mismatch': nl('AITS ID aur Mock/Question alag hain.'),
       'scope': 'Mock 1–50 aur Q 1–75 ke bahar.' if (R.MOCKS, R.PER_MOCK) == (50, 75) else f'Mock 1–{R.MOCKS} aur Q 1–{R.PER_MOCK} ke bahar.', 'duplicate': 'Yeh sawaal workbook mein do baar alag-alag likha hai.',
       'subject': 'Subject khaali ya Physics/Chemistry/Mathematics nahi.' if R.FORMATS == ('mcq', 'numerical') else f"Subject khaali ya {'/'.join(R.SUBJECTS)} nahi.",
       'format': 'MCQ/numerical samajh nahi aaya.' if R.FORMATS == ('mcq', 'numerical') else 'Sirf single-correct MCQ chalta hai; yeh MCQ nahi.',
       'answer': 'Printed answer is format ke hisaab se sahi nahi.', 'invalid': 'Score 0–100 ka poora number nahi.',
       'pending': 'Difficulty ke chhe score mein se koi khaali hai.', 'evidence_missing': 'Search Evidence mein is sawaal ki line nahi.',
       'evidence_subject': 'Search Evidence ka subject alag.', 'evidence_answer': 'Search Evidence ka printed answer alag.',
       'evidence_duplicate': 'Search Evidence mein is sawaal ki alag-alag lines hain.',
       'level_recompute': 'Workbook ki Difficulty formula se nahi milti.'}
REJECT = {'id', 'id_mismatch', 'scope', 'duplicate'}
INFO = {'level_recompute'}


class SourceError(ValueError):
    def __init__(self, code, say):
        super().__init__(say)
        self.code, self.say = code, say


def label(text):
    """A header as compared: case, spacing and the kind of dash or quote never matter."""
    text = unicodedata.normalize('NFKC', str(text or '')).replace('\u2019', "'")
    return ' '.join(re.sub('[\u2212\u2013\u2014\u2010\u2011]', '-', text).split()).casefold()


def check_file(raw):
    """A real, plain .xlsx within the limits; never a macro workbook, a protected file or a zip that unpacks too large."""
    if len(raw) > MAX_BYTES:
        raise SourceError('too_big', 'Workbook 40 MB se bada hai.')
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
        names = z.namelist()
        unzipped = sum(i.file_size for i in z.infolist())
    except zipfile.BadZipFile:
        raise SourceError('not_xlsx', 'Yeh .xlsx workbook nahi hai (ya password wali file hai).') from None
    if 'xl/workbook.xml' not in names:
        raise SourceError('not_xlsx', 'Yeh .xlsx workbook nahi hai.')
    if any(n.lower().endswith('vbaproject.bin') for n in names):
        raise SourceError('macro', 'Macro wali workbook nahi li jaati. Plain .xlsx bhejiye.')
    if unzipped > MAX_UNZIPPED:
        raise SourceError('too_big', 'Workbook khulne par bahut badi ho jaati hai.')


def _cell(v):
    if isinstance(v, str):
        return v[:MAX_CELL]
    if isinstance(v, (int, float, bool)) or v is None:
        return v
    return str(v)[:MAX_CELL]   # a date or time stays readable text


def typed(kind, v):
    """(value, problem code or None) for one cell."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return None, None
    if kind == 'text':
        return (v.strip() if isinstance(v, str) else str(v)), None
    if kind == 'score':
        s = R.score(v)
        return s, None if s is not None else 'invalid'
    if kind == 'int':
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        if isinstance(v, str) and re.fullmatch(r'\s*\d{1,6}\s*', v):
            v = int(v)
        return (v, None) if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else (None, 'invalid')
    if kind == 'num':
        try:
            return float(v), None
        except (TypeError, ValueError):
            return None, 'invalid'
    if kind == 'subject':
        hit = next((s for s in R.SUBJECTS if s.casefold() == label(v)), None)
        return hit, None if hit else 'subject'
    if kind == 'format':
        hit = FORMAT.get(label(v))
        return (hit, None) if hit in R.FORMATS else (None, 'format')   # NeetLive: a numerical row is a format problem (MCQ only)
    return (str(v).strip() if not isinstance(v, str) else v.strip()), None   # 'answer': checked once the format is known


def read_sheet(ws, manifest, required):
    """(rows, report) of one sheet: rows = [(sheet row, {field: (typed, original, problem)})]."""
    it = ws.iter_rows(values_only=True)
    header = next(it, None) or ()
    at, seen, collisions = {}, {}, []
    for i, h in enumerate(header):
        key = label(h)
        if not key:
            continue
        if key in seen:
            collisions.append(str(h))
        seen.setdefault(key, i)
    known = {label(h): (f, kind) for h, f, kind in manifest}
    for key, i in seen.items():
        if key in known:
            at[i] = known[key]
    missing = [h for h in required if label(h) not in seen]
    unmapped = [str(header[i]) for k, i in seen.items() if k not in known]
    report = {'name': ws.title, 'missing': missing, 'unmapped': unmapped, 'collisions': collisions, 'rows': 0}
    rows = []
    if missing or collisions:
        return rows, report
    for n, raw in enumerate(it, start=2):
        if not any(v is not None and str(v).strip() for v in raw):
            continue
        report['rows'] += 1
        if report['rows'] > MAX_ROWS:
            raise SourceError('too_many_rows', f'{ws.title} mein {MAX_ROWS} se zyada lines hain.')
        cells = {}
        for i, (f, kind) in at.items():
            orig = _cell(raw[i]) if i < len(raw) else None
            value, problem = typed(kind, orig)
            cells[f] = (value, orig, problem)
        rows.append((n, cells))
    return rows, report


def _problem(code, field=''):
    return {'code': code, 'field': field, 'say': SAY[code], 'level': 'reject' if code in REJECT else 'info' if code in INFO else 'review'}


def _row(key, mock, q, sheet_rows, cells):
    values = {f: v for f, (v, _, _) in cells.items()}
    raw = {f: o for f, (_, o, _) in cells.items()}
    problems = [_problem(p, f) for f, (_, _, p) in cells.items() if p]
    for f, code in (('subject', 'subject'), ('format', 'format')):
        if f in values and values[f] is None and not any(p['field'] == f for p in problems):
            problems.append(_problem(code, f))
    fmt = values.get('format')
    if values.get('printed_answer') is not None:
        values['printed_answer'] = R.answer(fmt, values['printed_answer']) if fmt else None
        if values['printed_answer'] is None:
            problems.append(_problem('answer', 'printed_answer'))
    elif fmt:
        problems.append(_problem('answer', 'printed_answer'))
    return {'key': key, 'mock': mock, 'q': q, 'sheet_rows': sheet_rows, 'values': values, 'raw': raw, 'problems': problems}


def _finish(row):
    once = {}
    for p in row['problems']:
        once.setdefault(p['code'], p)
    row['problems'] = list(once.values())
    levels = {p['level'] for p in row['problems']}
    row['state'] = 'rejected' if 'reject' in levels else 'review' if 'review' in levels else 'ok'
    row['digest'] = hashlib.sha256(json.dumps(row['values'], sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
    return row


def _dedupe(rows):
    """Copies of one key: identical copies are one row; copies that differ are all rejected, for the owner to see."""
    by = {}
    for r in rows:
        by.setdefault(r['key'], []).append(r)
    out = []
    for group in by.values():
        if len({json.dumps(r['values'], sort_keys=True, default=str) for r in group}) > 1:
            for r in group:
                r['problems'].append(_problem('duplicate'))
                out.append(r)
        else:
            out.append(group[0])
    return out


def _summary(source, reports, rows, skipped, extra=None):
    paused = any(r['missing'] or r['collisions'] for r in reports)
    counts = {s: sum(r['state'] == s for r in rows) for s in ('ok', 'review', 'rejected')}
    keys = {r['key'] for r in rows if r['state'] != 'rejected'}
    expected = [R.card_key(m, q) for m in range(1, R.MOCKS + 1) for q in range(1, R.PER_MOCK + 1)]
    absent = [k for k in expected if k not in keys]
    per_subject = {s: sum(1 for r in rows if r['values'].get('subject') == s) for s in R.SUBJECTS}
    return {'source': source, 'profile': PROFILES[source], 'paused': paused, 'sheets': reports, 'skipped_sheets': skipped,
            'rows': rows if not paused else [], 'counts': {'rows': len(rows), **counts, 'expected': len(expected), 'absent': len(absent)},
            'absent_first': absent[:20], 'per_subject': per_subject, **(extra or {})}


def _open(raw, source):
    check_file(raw)
    try:
        wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    except Exception:  # noqa: BLE001  a damaged workbook is the owner's to fix, never a crash
        raise SourceError('not_xlsx', 'Workbook khul nahi saki. Excel mein khol kar dobara save karke bhejiye.') from None
    names = {label(n): n for n in wb.sheetnames}
    want = SHEETS[source]
    lost = [s for s in want if label(s) not in names]
    if lost:
        wb.close()
        raise SourceError('sheet', 'Sheet nahi mili: ' + ', '.join(lost) + ('. Source A mein "Question Tags" aur "Search Evidence" chahiye.' if source == 'A' else '. Source B mein "Cards" chahiye.'))
    return wb, names, [n for n in wb.sheetnames if label(n) not in {label(s) for s in want}]


def read_a(raw):
    wb, names, skipped = _open(raw, 'A')
    try:
        tags, rep_t = read_sheet(wb[names[label('Question Tags')]], *SHEETS['A']['Question Tags'])
        evidence, rep_e = read_sheet(wb[names[label('Search Evidence')]], *SHEETS['A']['Search Evidence'])
    finally:
        wb.close()
    ev = {}
    for n, cells in evidence:
        copies = ev.setdefault((cells.get('aits_id') or (None,))[0], [])
        if not any(c == cells for _, c in copies):   # identical copies of one line are one line
            copies.append((n, cells))
    rows, used = [], set()
    for n, cells in tags:
        aid = cells['aits_id'][0]
        parsed = R.parse_id(aid)
        mock, q = cells['mock'][0], cells['q'][0]
        key = R.card_key(*parsed) if parsed else f'row-{n}'
        joined = ev.get(aid) or []
        e_cells = joined[0][1] if len(joined) == 1 else {}
        row = _row(key, parsed[0] if parsed else mock, parsed[1] if parsed else q, {'Question Tags': n, 'Search Evidence': joined[0][0] if len(joined) == 1 else None},
                   {**{f: c for f, c in e_cells.items() if f != 'aits_id'}, **cells})
        if not parsed:
            row['problems'].append(_problem('id', 'aits_id'))
        elif (mock, q) != parsed:
            row['problems'].append(_problem('id_mismatch', 'aits_id'))
        elif not R.in_scope(*parsed):
            row['problems'].append(_problem('scope', 'aits_id'))
        if len(joined) != 1:
            row['problems'].append(_problem('evidence_duplicate' if joined else 'evidence_missing'))
        else:
            used.add(aid)
            v = row['values']
            if v.get('evidence_subject') and v.get('subject') and v['evidence_subject'] != v['subject']:
                row['problems'].append(_problem('evidence_subject', 'evidence_subject'))
            if v.get('evidence_answer') is not None and v.get('printed_answer') and R.answer(v.get('format'), v['evidence_answer']) != v['printed_answer']:
                row['problems'].append(_problem('evidence_answer', 'evidence_answer'))
        level, _, missing = R.difficulty(row['values'])
        if missing:
            row['problems'].append(_problem('pending', ','.join(missing)))
        elif row['values'].get('a_level') is not None and row['values']['a_level'] != level:
            row['problems'].append(_problem('level_recompute', 'a_level'))
        rows.append(row)
    rows = [_finish(r) for r in _dedupe(rows)]
    orphans = sorted(str(k) for k in ev if k not in used)
    return _summary('A', [rep_t, rep_e], rows, skipped, {'evidence_orphans': len(orphans), 'evidence_orphans_first': orphans[:20]})


def read_b(raw):
    wb, names, skipped = _open(raw, 'B')
    try:
        cards, rep = read_sheet(wb[names[label('Cards')]], *SHEETS['B']['Cards'])
    finally:
        wb.close()
    rows = []
    for n, cells in cards:
        mock, q = cells['mock'][0], cells['q'][0]
        ok = isinstance(mock, int) and isinstance(q, int)
        row = _row(R.card_key(mock, q) if ok and mock < 1000 and q < 1000 else f'row-{n}', mock, q, {'Cards': n}, cells)
        if not ok:
            row['problems'].append(_problem('id', 'mock'))
        elif not R.in_scope(mock, q):
            row['problems'].append(_problem('scope', 'mock'))
        rows.append(row)
    rows = [_finish(r) for r in _dedupe(rows)]
    return _summary('B', [rep], rows, skipped)


def read(source, raw):
    return read_a(raw) if source == 'A' else read_b(raw)
