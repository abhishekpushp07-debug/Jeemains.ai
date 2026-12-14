"""TEST-ONLY tool (NeetLive Phase 29, pockets B / W): every JEE-ism on a High Chance path (Mathematics / MAT- / JEE Main / jee-main,
the 3-subject assumption) in backend/tejas/hc_* + high_chance*.py and the High Chance frontend, with a status. Pass: 0 open.
Run: python3 scripts/neetlive/ledger_p29.py -> memory/neetlive/LEDGER_P29.csv"""
import csv, re
from collections import Counter
from pathlib import Path

ROOT = Path('/app')
HIT = re.compile(r"Mathematics|\bMAT\b|MAT-|JEE Main|jee-main|Maths|MATHS")
FILES = [*ROOT.glob('backend/tejas/hc_*.py'), *ROOT.glob('backend/tejas/high_chance*.py'), *ROOT.glob('frontend/src/components/highchance/*.js'),
         ROOT / 'frontend/src/features/HighChance.js', ROOT / 'frontend/src/features/admin/AdminHighChance.js', ROOT / 'frontend/src/lib/highChance.js',
         ROOT / 'frontend/src/lib/hcChapterwise.js', ROOT / 'frontend/src/lib/misfireMock.js']


def why(rel, line, in_doc):
    t = line.strip()
    if in_doc or t.startswith(('#', '//', '/*', '*', '"""')) or re.search(r'\s#\s|//\s', line) and not re.search(r"['\"`][^'\"`]*(JEE Main|Mathematics)", line.split('#')[0].split('//')[0]):
        return 'explained', 'comment / docstring (history or the JEE default named)'
    if rel.endswith('hc_syllabus.py'):
        return 'explained', 'MACHINE JEE_UNITS / JEE_LABELS default (JeeLive); NEET reads NEET_UNITS_MAP / NEET_LABELS'
    if "subject==='Mathematics'?'Maths'" in line:
        return 'explained', 'file name short form only when the subject is Mathematics (JeeLive); NEET subjects pass through'
    if re.search(r"Literal\['Physics'|^\s*Mathematics: (bool|int)", line):
        return 'explained', 'request model keeps every exam subject (JEE compat); checked against the home exam SUBJECTS, so Mathematics is refused on NEET'
    if 'jee-main:mocks' in line:
        return 'explained', 'browser cache key name, not an exam call'
    if re.search(r"HOME_EXAM|EXAM\b|exam_key|profile", line):
        return 'explained', 'reads the home exam / profile'
    return 'open', 'check'


def main():
    rows = []
    for f in FILES:
        rel, doc = str(f.relative_to(ROOT)), False
        for i, line in enumerate(f.read_text().splitlines(), 1):
            q = line.count('"""')
            if HIT.search(line):
                st, w = why(rel, line, doc)
                rows.append({'file': rel, 'line': i, 'kind': 'hc-jee-word', 'status': st, 'why': w, 'text': line.strip()[:140]})
            if q % 2:
                doc = not doc
    rows.append({'file': 'backend/tejas/hc_syllabus.py', 'line': 0, 'kind': 'units', 'status': 'fixed', 'why': 'NEET units: NMC P20 / C20 / B8 / Z8, 82 chapters once (hc_units_iso29)', 'text': ''})
    rows.append({'file': 'backend/tejas/hc_label_read.py', 'line': 0, 'kind': 'labels', 'status': 'fixed', 'why': 'MAT- / unknown / other-subject label holds every row with a reason', 'text': ''})
    rows.append({'file': 'frontend/src (13 High Chance files)', 'line': 0, 'kind': 'exam-slug', 'status': 'fixed', 'why': "hard-coded 'jee-main' calls (404 on NEET) now use HOME_EXAM", 'text': ''})
    rows.append({'file': 'backend/tejas/hc_coverage.py', 'line': 0, 'kind': 'coverage', 'status': 'fixed', 'why': 'student coverage per NEET unit (units[s] beside subjects)', 'text': ''})
    rows.append({'file': 'frontend/src/features/SetDetail.js', 'line': 0, 'kind': 'set-page', 'status': 'fixed', 'why': 'HC / Choice / PYQ / Matched descriptions name PROFILE.key (iteration 384)', 'text': ''})
    out = ROOT / 'memory/neetlive/LEDGER_P29.csv'
    with out.open('w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['file', 'line', 'kind', 'status', 'why', 'text'])
        w.writeheader(); w.writerows(rows)
    c = Counter((r['kind'], r['status']) for r in rows)
    print('rows', len(rows), dict(c), '| open', sum(r['status'] == 'open' for r in rows))
    for r in rows:
        if r['status'] == 'open':
            print('OPEN', r['file'], r['line'], r['text'])


if __name__ == '__main__':
    main()
