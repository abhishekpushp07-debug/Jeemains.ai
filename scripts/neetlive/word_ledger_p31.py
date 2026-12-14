"""TEST-ONLY tool (NeetLive Phase 31, pockets B / X): the student word ledger. Every banned word (word map) in frontend/src and in backend
messages, each fixed or kept with a reason; code-only identifiers listed with their reason. Pass: 0 open.
Run: python3 scripts/neetlive/word_ledger_p31.py [--open] -> memory/neetlive/WORD_LEDGER_P31.csv"""
import csv, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path('/app')
BAN = re.compile(r"JeeLive|Jee[ -]Live|\bJ[ -]?Live\b|JEE[ -]?Live|\bJEE\b|jee-main|\bMaths\b|Mathematics|\bnumerical\b|\bshifts?\b|\bIITs?\b|\bNITs?\b|JoSAA|BITSAT|COMEDK|percentile|"
                 r"\bteeno?n? subjects?|three subjects|3 subjects", re.I)
AI = re.compile(r"(?<![.\w])AI\b")   # the word "AI" (case-sensitive; the .ai in NeetLive.ai is the brand domain)
STR = re.compile(r"`(?:[^`\\]|\\.)*`|'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"")
# Screens only the owner / staff open (Studio, Master, Super Admin): not student words (owner Hinglish untouched).
OWNER = ('features/admin/', 'components/admin/', 'components/master/', 'components/studio/', 'features/Studio', 'features/ChapterBook', 'components/books/',
         'features/owner', 'components/owner', 'features/Owner', 'components/highchance/Hc', 'features/admin', 'features/BookPublishing', 'components/library/', 'components/questions/')
# JeeLive-only screens, not reachable on NeetLive (the reason is proven by series/route guards in tests/words_iso31.py).
JEE_ONLY = {
    'features/BitsatHub.js': 'BITSAT exam hub: ExamHub opens it only for the bitsat exam, which NeetLive does not seed (exam 404)',
    'features/JeeMainHub.js': 'JEE Main exam hub: ExamHub opens it only for jee-main, not seeded on NeetLive (exam 404)',
    'components/results/BitsatBranchView.js': 'BITSAT branch result view: only for bitsat attempts (none on NeetLive)',
    'features/PyqPublic.js': 'JeeLive public PYQ pages: not routed on NeetLive (old /jee-main/pyq/* redirect to /neet-ug/pyq)',
    'seo/pyqMarkup.js': 'markup for the JeeLive public PYQ pages (PyqPublic, not routed on NeetLive)',
    'seo/pyqPrint.js': 'print view of the JeeLive public PYQ pages (not routed on NeetLive)',
    'seo/pyqTry.js': 'try-a-question of the JeeLive public PYQ pages (not routed on NeetLive)',
    'features/JeeRank.js': 'JeeLive rank tools (JoSAA / CSAB / BITSAT / COMEDK data): Rank shows NeetRank on NeetLive',
    'features/ShiftPapers.js': 'JEE shift papers: jee-main only',
    'seo/redirects.json': 'Phase 89: the old JeeLive addresses (keys) mapped to their NEET pages for the build redirect files; never shown to a student',
}
EXPLAIN = [   # (file end, text in line, reason): kept on purpose
    ('lib/exams.js', "slug:'jee-main'", 'MACHINE built-in exam record (JeeLive); NeetLive seeds only neet-ug (site.json builtin), so never listed'),
    ('lib/exams.js', "slug:'bitsat'", 'MACHINE built-in exam record (JeeLive); not seeded on NeetLive'),
    ('lib/exams.js', "slug:'comedk'", 'MACHINE built-in exam record (JeeLive); not seeded on NeetLive'),
    ('lib/exams.js', 'JEE_SERIES_CFG', 'the series constant: MACHINE JEE default; NeetLive reads SITE.series'),
    ('lib/examProfile.js', 'const JEE = {', 'MACHINE JEE profile default; NeetLive reads SITE.profile (NEET UG)'),
    ('lib/examProfile.js', 'paper: 75', 'MACHINE JEE profile default (numerical flags); NeetLive profile is MCQ only'),
    ('lib/examProfile.js', 'export const TINY', 'subject short-name lookup keyed by subject (Mathematics only for JeeLive subjects)'),
    ('components/results/SolutionNavigator.js', 'subjectIcons', 'icon lookup keyed by subject (Mathematics key used only by JeeLive)'),
    ('lib/colours.js', 'const SUBJECT', 'colour lookup keyed by subject'),
    ('features/ExamSection.js', 'subject-choice-grid', 'icon lookup keyed by subject (Mathematics key used only by JeeLive)'),
    ('components/home/HomeParts.js', "slug:'jee-main", 'BUILT_JEE cards: shown only when the home exam is jee-main (NeetLive shows its NEET cards)'),
    ('features/ExamHub.js', "examSlug===", 'JeeLive exam hubs: these exams are not seeded on NeetLive (404 before this line)'),
    ('features/score200/Score200Hub.js', 'BITSAT', 'inside BitsatCard, which returns null when the bitsat exam is absent (NeetLive)'),
    ('features/score200/Score200Hub.js', 'BitsatCard', 'BITSAT card returns null when the bitsat exam is absent (NeetLive)'),
    ('features/score200/Score200Hub.js', 's2-hub-bitsat', 'BITSAT card returns null when the bitsat exam is absent (NeetLive)'),
    ('features/Misfire.js', 'const KIND=', "kind label lookup; the 'shift' kind exists only for JEE shift papers"),
    ('lib/matched.js', 'Shift ${m[4]}', 'JEE shift-id format (YYYY-MM-DD-Sn); NEET Matched shows the paper words instead'),
    ('features/AttemptPapers.js', '', 'JEE Jan attempt page: routed only while jee-main is not retired (NeetLive: /exams/neet-ug/neet-2027 uses ExamSection)'),
    ('features/PyqCatalogue.js', '', 'JEE PYQ catalogue: routed only while jee-main is not retired (NeetLive PYQ opens in ExamSection)'),
    ('features/Info.js', 'official percentile', "NTA's own term, in a 'not an official percentile' disclaimer"),
    ('components/results/ResultsAnalyticsWorkspace.js', 'real-exam percentile', "NTA's own term, in a 'cannot be substituted' disclaimer"),
    ('features/Results.js', 'not a percentile', "NTA's own term, in a 'not a percentile' disclaimer"),
    ('components/results/LearningMeters.js', 'Source percentile', 'JeeLive historical rank view (JEE reference data); NEET has no reference dataset, view not shown'),
    ('components/analysis/explain.js', "percentile: '100", 'the percentile explanation: shown only with the percentile tile (PCT_WORDS, off on NeetLive)'),
]
JEE_DIRS = {'components/rank/': 'JeeLive rank tools (JoSAA / BITSAT / COMEDK data): on NeetLive /rank renders NeetRank, these panels are not mounted',
            'components/bitsat/': 'BITSAT-only components (no bitsat exam on NeetLive)'}


def code_only(line, m):
    """The hit sits outside every string literal (an identifier, import, class or test id)."""
    spans = [x.span() for x in STR.finditer(line)]
    if any(a <= m.start() < b for a, b in spans):
        return False
    a, b = m.start(), m.end()
    before, after = line[a - 1:a] if a else '', line[b:b + 1]
    # part of an identifier / property / css class / test id token; JSX text between tags is NOT code-only
    return bool(re.match(r"[\w$.]", before) or re.match(r"[\w$(]", after) or re.match(r"\s*(import|export)\b", line)
                or (m.group(0).islower() and re.match(r"\s*[=.\[(,)]", line[b:])))


def key_like(line, m):
    for x in STR.finditer(line):
        a, b = x.span()
        if a <= m.start() < b:
            v = x.group(0)[1:-1]
            pre = line[:a].rstrip()
            if re.search(r"(label|title|text|sub|heading|name|placeholder|alt|aria-label)\s*[=:]\s*\{?$", pre):
                return False
            return bool(re.fullmatch(r"\s*[\w./:@#?=&{}$*-]+\s*", v)) and (bool(re.search(r"[-/._:]", v)) or v.strip() == v.strip().lower())
    return False


def why(rel, line, m):
    t = line.strip()
    if t.startswith(('//', '#', '*', '/*', '"""', '{/*')):
        return 'explained', 'comment'
    for k, v in JEE_ONLY.items():
        if rel.endswith(k):
            return 'explained', v
    for k, v in JEE_DIRS.items():
        if k in rel:
            return 'explained', v
    if any(o in rel for o in OWNER):
        return 'explained', 'owner / staff screen (not a student word)'
    for f, txt, r in EXPLAIN:
        if rel.endswith(f) and txt in line:
            return 'explained', r
    if 'PCT_WORDS' in line:
        return 'explained', 'percentile words behind PCT_WORDS (off on NeetLive: marks and rank lead)'
    if re.search(r"=\s*/\^\\/|\[/\^\\/", line):
        return 'explained', 'route-matching regex (paths, not words)'
    if re.search(r"MCQ_ONLY|PROFILE\.|HOME_SUBJECTS|===?\s*'integer'|\.shift\s*\?|numerical\s*\?|===\s*'(JEE Main|BITSAT|COMEDK|bitsat|jee-main)'", line):
        return 'explained', 'JEE branch of a profile / question-type switch: NEET (MCQ only, no shift, 4 subjects) shows the other branch'
    if code_only(line, m):
        return 'explained', 'code-only identifier (name, import, class, test id): never shown'
    if key_like(line, m):
        return 'explained', 'code-only key / slug / path in a string (compared or routed, not shown)'
    w = m.group(0).lower()
    if w == 'percentile' and re.search(r'NTA', line):
        return 'explained', "NTA's own term (NEET scores are NTA percentile-scored for ties); kept where NTA's wording is quoted"
    return 'open', 'check'


def rows_for(files, base):
    out = []
    for f in files:
        rel = str(f.relative_to(base))
        if rel.endswith(('.test.js', 'setupTests.js')):
            continue
        for i, line in enumerate(f.read_text(errors='ignore').splitlines(), 1):
            for m in [*BAN.finditer(line), *AI.finditer(line)]:
                st, w = why(rel, line, m)
                out.append({'file': rel, 'line': i, 'word': m.group(0), 'status': st, 'why': w, 'text': line.strip()[:150]})
    return out


OWNER_DEP = re.compile(r"Depends\((owner|staff|super|reviewer|admin|content_staff|require_owner|owner_only|studio)", re.I)
MSG = re.compile(r"HTTPException\(|'(message|reason|why|hint|detail|text|label|title)':|raise .*Error\(")


def backend_rows():
    """Backend messages a student can read: HTTPException texts and message fields in routes without an owner / staff dependency."""
    out = []
    for f in sorted((ROOT / 'backend/tejas').glob('*.py')):
        rel, sig = str(f.relative_to(ROOT)), ''
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if re.match(r"\s*(async )?def ", line) or re.match(r"@router\.", line):
                sig = line if re.match(r"@router\.", line) else sig + line
            if re.match(r"(async )?def ", line):
                sig = line
            if not MSG.search(line):
                continue
            for m in [*BAN.finditer(line), *AI.finditer(line)]:
                if not any(a <= m.start() < b for a, b in (x.span() for x in STR.finditer(line))):
                    continue
                mod = rel.split('/')[-1][:-3]
                if key_like(line, m):
                    st, w = 'explained', 'code-only key / field name in a string'
                elif mod in B_JEE:
                    st, w = 'explained', B_JEE[mod]
                elif mod.startswith(B_OWNER):
                    st, w = 'explained', 'owner / staff message (Studio, Matched desk, Bank, imports, checks)'
                elif OWNER_DEP.search(sig) or re.search(r"/(admin|studio|owner|master)", sig):
                    st, w = 'explained', 'owner / staff route message (not a student word)'
                elif re.search(r"mcq_only\(|exam_key\(|profile\(", line):
                    st, w = 'explained', 'profile switch: NEET reads the other branch'
                else:
                    st, w = BACKEND_KEEP.get((rel.split('/')[-1], m.group(0).lower()), ('open', 'check'))
                out.append({'file': rel, 'line': i, 'word': m.group(0), 'status': st, 'why': w, 'text': line.strip()[:150]})
    return out


BACKEND_KEEP = {}
# Modules whose messages only the owner / staff read (Studio, Matched desk, Bank, imports, books, Score check, guides upload).
B_OWNER = ('bank_', 'chapter_book', 'chapter_books', 'matched_ai', 'matched_engine', 'matched_intake', 'matched_pairs', 'matched_publish',
           'matched_review', 'smart_imports', 'manual_solutions', 'written', 'pyq_import', 'hc_fix', 'hc_label', 'high_chance', 't200_engine', 't200_papers',
           'exam_cards', 'jee_chapter_parser', 'abhyaas')
# JeeLive-only data (JEE / BITSAT rank tables and the JEE series constant default): never read on NeetLive.
B_JEE = {'historical_rank': 'JEE Main / BITSAT historical rank sources (JeeLive rank tools; NeetLive Rank shows NeetRank)',
         'bitsat_branches': 'BITSAT branch cut-offs (bitsat exam not seeded on NeetLive)',
         'series_const': 'MACHINE JEE series default (NeetLive reads site.json series)',
         'series_admin': 'MACHINE JEE series seed (seeded only when jee-main is built in: JeeLive)',
         'cohorts': 'JEE national-rank scenario (409 for every NEET attempt before any of these words)',
         'attempt_papers': "JEE Jan attempt shift words (SITE['shifts'] off on NeetLive; NEET 2027 asks no shift)"}


def main():
    fe = ROOT / 'frontend/src'
    rows = rows_for([*fe.rglob('*.js'), *fe.rglob('*.json')], ROOT) + backend_rows()
    out = ROOT / 'memory/neetlive/WORD_LEDGER_P31.csv'
    with out.open('w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=['file', 'line', 'word', 'status', 'why', 'text'])
        wr.writeheader(); wr.writerows(rows)
    c = Counter(r['status'] for r in rows)
    print('rows', len(rows), dict(c), '| open', c.get('open', 0))
    if '--open' in sys.argv:
        by = Counter(r['file'] for r in rows if r['status'] == 'open')
        for f, n in by.most_common():
            print(n, f)
    if '--lines' in sys.argv:
        for r in rows:
            if r['status'] == 'open' and (len(sys.argv) < 4 or sys.argv[3] in r['file']):
                print(r['file'], r['line'], r['word'], '|', r['text'][:130])


if __name__ == '__main__':
    main()
