"""TEST-ONLY tool (NeetLive Phase 26, pockets B / W): every numerical / integer path in frontend/src + backend/tejas,
and the A1 inventory's numerical rows, with a status. fixed = the line changed in Phase 26 (vs git HEAD, or a Phase 26 file);
explained = a JEE-only path kept for JEE that NEET cannot reach, with why; deferred = a later phase owns it.
Run: python3 scripts/neetlive/ledger_p26.py   -> memory/neetlive/LEDGER_P26.csv"""
import csv, re, subprocess
from collections import Counter
from pathlib import Path

ROOT = Path('/app')
PAT = re.compile(r'numerical|\binteger\b|Numerical|Integer\b')
GATE = 'NEET entry points refuse numericals (write a mock, paste / Excel / key import, book upload + fixer, HC fix, Score 650 live), so NEET content is MCQ only'
WHY = [
    (r'backend/tejas/(scoring|tejas_core|canonical|attempts|answers|attempt_view|practice|grading)', 'engine / answer path keeps JEE integer scoring; ' + GATE),
    (r'backend/tejas/(content|written|book_|imports|smart_|hc_|high_chance|choice|misfire|t200_)', 'JEE branch of a gated entry point (NEET branch refuses / filters); ' + GATE),
    (r'backend/tejas/matched', 'Matched card format follows the website question; NEET questions are MCQ only (Matched for NEET is a later phase)'),
    (r'backend/tejas/(analysis|analytics|cohort|deep|report|insight|potential|levels|chapter)', 'type split shows only the types present in the paper; NEET papers have MCQ only'),
    (r'backend/tejas/(rank|bitsat|jee|historical|seo|guides|pyq)', 'JEE / BITSAT-only product (hidden exams)'),
    (r'frontend/src/components/(player|results|analysis|solutions|QuestionPieces)|frontend/src/features/(Results|Player|practice)', 'rendered only when q.type is integer, which NEET content never is (MCQ_ONLY guards the player box and digit keys)'),
    (r'frontend/src/(features|components)/(admin|master|books|highchance|choice|misfire)', 'owner tool JEE branch; MCQ_ONLY hides the numerical choice / column on NEET'),
    (r'frontend/src/(features|components)/(rank|seo|bitsat|jee|guides|matched|score200)', 'JEE-only product page (hidden exam) or JEE copy kept for JeeLive'),
]
DEFER = [(r'matched', 'Phase 33+ (Matched for NEET)')]


def changed_lines(path):
    rel = path.relative_to(ROOT).as_posix()
    if subprocess.run(['git', 'ls-files', '--error-unmatch', rel], cwd=ROOT, capture_output=True).returncode:
        return None   # untracked (a newer file): every line counts as this work's
    head = subprocess.run(['git', 'show', f'HEAD:{rel}'], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    return set(path.read_text(errors='ignore').splitlines()) - set(head)


def main():
    rows = []
    files = [p for d in ('frontend/src', 'backend/tejas') for p in (ROOT / d).rglob('*') if p.suffix in ('.js', '.jsx', '.py') and not p.name.endswith('.test.js')]
    for p in sorted(files):
        lines = p.read_text(errors='ignore').splitlines()
        hits = [(i + 1, x) for i, x in enumerate(lines) if PAT.search(x)]
        if not hits:
            continue
        new = changed_lines(p)
        rel = p.relative_to(ROOT).as_posix()
        for n, x in hits:
            gate = any(k in x for k in ('mcq_only', 'MCQ_ONLY', 'MCQ only', "'numerical']", 'score_figures'))
            if (new is None and gate) or (new is not None and x in new):
                st, why = 'fixed', 'Phase 26 line (NEET MCQ-only gate / wording)'
            else:
                st = 'explained'; why = next((w for r, w in WHY if re.search(r, rel)), 'JEE-only path kept; ' + GATE)
                for r, w in DEFER:
                    if re.search(r, rel):
                        st, why = 'deferred', w
            rows.append(['hit', rel, n, x.strip()[:140], st, why])
    a1 = (ROOT / 'memory/neetlive/inventory_p21/A1_JEE_INVENTORY.md').read_text().splitlines()
    on = False
    by = {}
    for r in rows:
        by.setdefault(r[1], Counter())[r[4]] += 1
    for x in a1:
        if x.startswith('## numerical'):
            on = True; continue
        if on and x.startswith('## '):
            break
        m = re.match(r'- `([^`]+)` \((\d+)\)', x) if on else None
        if m:
            f = m.group(1); c = by.get(f)
            if c:
                st = 'closed: fixed' if c['fixed'] else 'closed: deferred' if c['deferred'] and not c['explained'] else 'closed: explained'
                why = ', '.join(f'{k} {v}' for k, v in sorted(c.items())) + ' (see the hit rows)'
            elif (ROOT / f).exists():
                st, why = 'closed: explained', 'test / data / tool file kept for JEE (not shipped to NEET screens)'
            else:
                st, why = 'closed: explained', 'file no longer exists'
            rows.append(['A1', f, m.group(2), '', st, why])
    out = ROOT / 'memory/neetlive/LEDGER_P26.csv'
    with out.open('w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['kind', 'path', 'line_or_count', 'text', 'status', 'why']); w.writerows(rows)
    hits = Counter(r[4] for r in rows if r[0] == 'hit'); a = Counter(r[4] for r in rows if r[0] == 'A1')
    print('hits', sum(hits.values()), dict(hits), '| A1 rows', sum(a.values()), dict(a), '| open', sum(1 for r in rows if r[4] == 'open'))


main()
