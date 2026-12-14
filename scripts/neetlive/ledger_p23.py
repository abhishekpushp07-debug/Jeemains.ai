"""TEST-ONLY tool (NeetLive Phase 23, pockets B / W): every backend hit of a 3-subject / 75 / 25 / 90 / Mathematics / PCM / numerical
assumption, each with its status — fixed (Phase 23, read from the exam profile / record) or explained (JEE-only code kept for the hidden
exams, or not a subject assumption). Writes memory/neetlive/LEDGER_P23.csv; prints the counts. Run: python3 scripts/neetlive/ledger_p23.py"""
import csv, re, subprocess
from pathlib import Path

ROOT = Path('/app/backend')
PATTERNS = {'maths': r'Mathematics|Maths\b|\bPCM\b', 'n75': r'\b75\b', 'n25': r'\b25\b', 'n90': r'\b90\b', 'numerical': r'numerical|integer_type|\bnat\b',
            'subjects': r'SUBJECTS\s*=|SUBJECT_ORDER|subject_order'}
SUBJECTY = re.compile(r'question|sawaal|subject|paper|mock|Physics|Chemistry|per_subject|TOP\b|chapter', re.I)
GEOMETRY = re.compile(r'\.25 \* size|90% of its duration')   # cutter geometry / time share: not subject assumptions
FIXED = {   # file: what Phase 23 changed so the hit now reads the home exam's profile / record
    'tejas/choice.py': 'SUBJECTS / SHORT / MINUTES / EXAMS / TOP / labels from exam_profile (NEET: P C B Z, 1.4 / 1.0 / 0.8 / 0.8, 180)',
    'tejas/high_chance.py': 'EXAM / CODE / TOP / per-subject cap 45 / OpenSubjects B Z from exam_profile',
    'tejas/hc_cw.py': 'Subject literal + Counts gain Botany / Zoology; subjects checked against the profile; per-subject cap',
    'tejas/t200_read.py': 'SUBJECTS / PER / PAPER from the profile (NEET 4 × 45 = 180)',
    'tejas/t200_papers.py': 'paper size / subject order from t200_read PER / PAPER; Score name from the profile',
    'tejas/t200_engine.py': 'paper size / per-subject slices from PER / PAPER',
    'tejas/t200_check.py': 'paper size from PAPER; Score name from the profile',
    'tejas/series_insights.py': 'ORDER is the profile SUBJECTS (live)',
    'tejas/cohorts.py': "the home exam's subject order first; per-subject rows from summary.subjects",
    'tejas/misfire_mock.py': 'TOP per subject from the profile (25 JEE / 45 NEET)',
    'tejas/my_tests.py': 'exam filter accepts NEET UG (RULE_EXAMS)',
    'tejas/chapter_time.py': "chapter tests of the home exam (exam key from the profile); minutes by the profile's ratio",
    'tejas/chapter_books.py': "NEET chapter books get each chapter's time by the ratio; parser-exam checks use PARSER_EXAMS",
    'tejas/request_contracts.py': 'Misfire / Choice counts, chapters, exact and minutes gain Botany / Zoology (Mathematics optional)',
    'tejas/structure.py': 'RULE_EXAMS = PARSER_EXAMS + NEET UG (upload rules 180 / +4 / −1); JEE / BITSAT / COMEDK rows are the kept hidden exams',
    'tejas/content.py': 'NEET UG questions are single-correct MCQ only (as BITSAT)',
    'tejas/book_models.py': "rules.exam may be 'NEET UG'",
    'tejas/pdf_organiser_worker.py': 'subject headings read Botany / Zoology too',
    'tejas/chapter_reader.py': 'subject words read Botany / Zoology too; the JEE chapter lists stay for the hidden exams',
    'tejas/book_publish.py': "a per-subject count after 'questions:' may name Botany / Zoology",
    'tejas/analysis_pdf.py': 'the Numerical column shows only when the paper has numerical questions (NEET: none)',
    'tejas/learning_progress.py': 'NEET UG 180 questions, no bonus',
    'tejas/t200_student.py': "Score N rules: paper size from the profile (NEET 180)",
    'tejas/exam_profile.py': 'the MACHINE profile itself: JeeLive JEE Main default (P C M, 75, 25) kept as the default',
}
JEE_ONLY = {   # file: why the hit is JEE-only (code kept for the hidden JEE Main / BITSAT / COMEDK; never reached by a NEET paper)
    'tejas/exam_packs/jee-main.json': 'JEE Main exam pack (hidden exam)', 'tejas/exam_packs/bitsat.json': 'BITSAT exam pack (hidden exam)',
    'tejas/bitsat_branches.py': 'BITSAT branch cutoffs (hidden exam; Rank pages are Phase 40s)', 'tejas/hc_syllabus.py': 'JEE Main High chance syllabus units (NEET syllabus lands with the NEET High chance list, Phase 33)',
    'tejas/jee_transfer.py': 'JEE chapter-book transfer timings', 'tejas/jee_chapter_parser.py': 'JEE chapter book cover parser',
    'tejas/live_series.py': 'All India JEE series paper shape (75: 20 MCQ + 5 numerical); the series moves in Phase 30',
    'tejas/shift_papers.py': 'JEE Main shift papers (NEET has no shift, Phase 22)', 'tejas/seo_pyq.py': 'JEE Main public PYQ pages (SEO words, Phase 31)',
    'tejas/matched_sources.py': 'Matched (JEE All India ↔ JEE PYQ) product', 'tejas/matched_rubric.py': 'Matched (JEE) product', 'tejas/matched_publish.py': 'Matched (JEE) product',
    'tejas/matched_api.py': 'Matched (JEE) product', 'tejas/yaad_cards.py': 'Yaad cards over JEE sources (NEET sources later)',
    'tejas/chapter_name.py': 'JEE chapter numbering (class 11 / 12 levels, Phase 27)', 'tejas/chapter_book_organiser_worker.py': 'JEE chapter book cover subjects',
    'tejas/book_reader.py': "'Maths' spelled as 'Mathematics' when a JEE PDF prints it (reading only)", 'tejas/t200_engine.py': '',
    'tejas/written.py': "a typed 'maths' is read as Mathematics (spelling map; NEET subjects are in the same map)", 'tejas/mock_parser.py': 'JEE / BITSAT section names the parser knows',
    'tejas/imports.py': 'High chance upload subject list (JEE High chance; NEET list Phase 33)',
    'tejas/bank_api.py': 'JEE question bank (matched) review', 'tejas/matched_pairs.py': 'Matched (JEE AITS ↔ PYQ) pairs', 'tejas/matched_store.py': 'Matched (JEE) store',
    'tejas/dreams.py': 'Rank goal paper sizes per JEE / BITSAT / COMEDK (Rank pages move to NEET in the Phase 40s)', 'tejas/pyq_import.py': 'JEE Main PYQ import (75-question papers)',
    'tejas/series_admin.py': 'All India JEE series rule (the series moves in Phase 30)',
}
NOT_SUBJECT = 'not a subject assumption (size, pixels, percent, time, page or text width)'


def hits():
    for kind, pat in PATTERNS.items():
        out = subprocess.run(['rg', '-n', '--no-heading', '-e', pat, 'tejas', 'server.py'], cwd=ROOT, capture_output=True, text=True).stdout
        for line in out.splitlines():
            f, n, text = line.split(':', 2)
            yield kind, f, int(n), text.strip()[:160]


HEAD = {}


def changed(f, text):
    """True when this line's text is not in the last saved version of the file (git HEAD), i.e. this phase wrote it."""
    if f not in HEAD:
        HEAD[f] = subprocess.run(['git', 'show', f'HEAD:backend/{f}'], cwd='/app', capture_output=True, text=True).stdout
    return text.strip() not in HEAD[f]


DEFERRED = {   # file: (phase, why) — NEET work planned for a later phase; the JEE value stays until then
    'tejas/t200_check.py': ('Phase 26', 'Score 650 bank DNA (families, bins, credited figures) is the JEE releases; NEET releases + MCQ-only rules in Phase 26'),
    'tejas/t200_engine.py': ('Phase 26', 'Score 650 credited-figure count (FIG 8) is JEE release DNA; NEET fresh-paper rules in Phase 26 / 28'),
    'tejas/levels.py': ('Phase 27', 'Level aur Tags runs on the JEE Matched rubric (404 for NEET UG today); NEET syllabus + levels in Phase 27'),
    'tejas/question_versions.py': ('Phase 27', 'changed-question sheet is JEE Main only today; with the NEET syllabus'),
    'tejas/solution_rules.py': ('Phase 26', 'solution rules name JEE Main papers; NEET MCQ-only solution rules in Phase 26'),
}


ROWS = [   # (file, text snippet, status, why) for single lines the file rules above do not cover
    ('tejas/pdf_organiser_worker.py', "replace('Maths','Mathematics')", 'explained', "JEE-only: a JEE PDF's 'Maths' heading spelled as Mathematics (reading only)"),
    ('tejas/pdf_organiser_worker.py', 'else 25', 'explained', NOT_SUBJECT), ('tejas/pdf_organiser_worker.py', 'height-25', 'explained', NOT_SUBJECT),
    ('tejas/chapter_reader.py', "'Mathematics': ['Sets", 'deferred', 'Phase 27: JEE chapter lists (Mathematics) stay for the hidden exams; NEET chapter lists come with the NEET syllabus'),
    ('tejas/chapter_reader.py', 'Fundamentals of Mathematics', 'deferred', 'Phase 27: JEE Mathematics chapter list (hidden exams)'),
    ('tejas/chapter_reader.py', "return {'maths': 'Mathematics'", 'explained', 'spelling map of subject words (Botany / Zoology are read as themselves)'),
    ('tejas/chapter_reader.py', "('Maths' and 'Mathematics' are one)", 'explained', 'spelling map docstring'),
    ('tejas/chapter_reader.py', 'len(text) > 90', 'explained', NOT_SUBJECT),
    ('tejas/hc_cw.py', 'Mathematics: int = Field(default=0, ge=0, le=TOP)', 'explained', 'JEE field kept (optional) for the hidden exam; home subjects checked against the profile'),
    ('tejas/request_contracts.py', 'Mathematics: int = Field(default=0', 'explained', 'JEE field kept (default 0) beside Botany / Zoology'),
    ('tejas/request_contracts.py', 'Mathematics: ChapterNames', 'explained', 'JEE field kept (optional) beside Botany / Zoology'),
    ('tejas/request_contracts.py', 'Mathematics: ExactCounts', 'explained', 'JEE field kept (optional) beside Botany / Zoology'),
    ('tejas/book_publish.py', "# '75 questions: 25 Mathematics", 'explained', 'comment describing a JEE PDF print'),
    ('tejas/chapter_books.py', "if subject not in ('Physics','Chemistry','Mathematics')", 'explained', 'JEE-only: the BITSAT chapter list route (hidden exam)'),
    ('tejas/structure.py', "('jee-main', 'JEE Main', 'JEE', ['Physics', 'Chemistry', 'Mathematics']", 'explained', 'JEE-only: KNOWN_EXAMS keeps the hidden JEE Main (Phase 21)'),
    ('tejas/structure.py', "('bitsat', 'BITSAT', 'BITS'", 'explained', 'JEE-only: KNOWN_EXAMS keeps the hidden BITSAT (Phase 21)'),
    ('tejas/structure.py', "('comedk', 'COMEDK', 'COMEDK'", 'explained', 'JEE-only: KNOWN_EXAMS keeps the hidden COMEDK (Phase 21)'),
    ('tejas/analysis_pdf.py', '[130, 60, 60, 75, 65, 60, 65]', 'explained', NOT_SUBJECT), ('tejas/analysis_pdf.py', '[100, 60, 58, 68, 54, 60, 55, 60]', 'explained', NOT_SUBJECT),
    ('tejas/t200_read.py', '/ 75 slots', 'deferred', 'Phase 26: the JEE release locator prints 75 slots; NEET release locator with the NEET releases'),
    ('tejas/t200_papers.py', "> 90", 'explained', NOT_SUBJECT),
    ('tejas/choice.py', 'integer\\s+(type', 'explained', 'reads JEE question headers (text cleaning)'),
]


def status(kind, f, text):
    for rf, snip, st, why in ROWS:
        if rf == f and snip in text:
            return st, why
    if kind == 'numerical':
        return 'deferred', 'Phase 26 (MCQ only): numerical paths stay for JEE; NEET papers are MCQ-only (content.question_issues) and Phase 26 hides / closes them'
    if f in FIXED and (kind in ('maths', 'subjects') or SUBJECTY.search(text)) and changed(f, text):
        return 'fixed', FIXED[f]
    if f in DEFERRED and (kind in ('maths', 'subjects', 'numerical') or SUBJECTY.search(text)):
        return 'deferred', f'{DEFERRED[f][0]}: {DEFERRED[f][1]}'
    if f in JEE_ONLY and JEE_ONLY[f]:
        return 'explained', 'JEE-only: ' + JEE_ONLY[f]
    if f in FIXED and kind in ('maths', 'subjects', 'numerical'):
        return 'open', 'in a fixed file but this line did not change'
    if kind in ('maths', 'subjects', 'numerical'):
        return 'explained', 'JEE-only: ' + ('numerical answers exist only in JEE papers; NEET papers are MCQ-only (content.question_issues)' if kind == 'numerical'
                                            else 'kept for the hidden JEE / BITSAT / COMEDK exams')
    if SUBJECTY.search(text) and not GEOMETRY.search(text):
        return 'open', 'review'
    return 'explained', NOT_SUBJECT


def main():
    rows = [(k, f, n, t, *status(k, f, t)) for k, f, n, t in hits()]
    path = Path('/app/memory/neetlive/LEDGER_P23.csv')
    with path.open('w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['pattern', 'file', 'line', 'text', 'status', 'why'])
        w.writerows(rows)
    c = {}
    for r in rows:
        c[r[4]] = c.get(r[4], 0) + 1
    print('rows', len(rows), c)
    for r in rows:
        if r[4] == 'open':
            print('OPEN', r[1], r[2], r[3][:120])


main()
