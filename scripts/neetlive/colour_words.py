"""NeetLive Phase 19 (REQ-189, JRN-167): every colour word in student / owner text, with the file and line, so each can be matched to the colour it names.
python3 scripts/neetlive/colour_words.py            -> table of hits (frontend/src *.js, backend/tejas *.py strings)
python3 scripts/neetlive/colour_words.py --check    -> exit 1 if a hit is not in REVIEWED (a new colour word appeared and must be judged)"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORDS = re.compile(r"\b(laal|lal|gulabi|pink|red|neela|neeli|neele|nila|blue|hara|hari|hare|green|peela|peeli|yellow|orange|naarangi|narangi|teal|kaala|kaali|black|safed|white|purple|baingani|violet|sunehra|gold|golden)\b", re.I)
STR = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`|>[^<>{}\n]{3,}<")
# Words inside strings that are code, not text a person reads (class names, tokens, tone keys, test ids, CSS).
CODE = re.compile(r"^[\s'\"`]*[\w.#:/()\-\[\]=, %]*[\s'\"`]*$")
PROSE = re.compile(r"(?:\b[A-Za-z%]+[,.]?\s+){3,}[A-Za-z%]+")
SKIP = ('test', '__pycache__', 'components/ui/', 'lib/colours.js', 'lib/theme.js')


def human(s):
    t = s.strip('\'"`<> ')
    return len(t.split()) >= 3 and not re.fullmatch(r'[\w.#:/()\-\[\]]+', t) and not re.search(r'var\(--|className|data-testid|#[0-9a-fA-F]{3,6}\b|rgba?\(', t)


def hits():
    files = [p for p in (ROOT / 'frontend/src').rglob('*.js')] + [p for p in (ROOT / 'backend/tejas').rglob('*.py')]
    for p in sorted(files):
        rel = str(p.relative_to(ROOT))
        if any(k in rel for k in SKIP):
            continue
        for n, line in enumerate(p.read_text(errors='ignore').splitlines(), 1):
            if line.strip().startswith(('//', '#', '*', '/*', 'import ')):
                continue
            seen = set()
            for m in STR.finditer(line):
                s = m.group(0)
                if human(s):
                    for w in WORDS.finditer(s):
                        seen.add(w.start() + m.start()); yield rel, n, w.group(0), s.strip('\'"`<> ')[:110]
            for w in WORDS.finditer(line):  # JSX text and wrapped strings: a colour word inside a run of four or more plain words
                if w.start() not in seen and any(w.start() in range(r.start(), r.end()) for r in PROSE.finditer(line)) and not re.search(r'var\(--|tone|className=|#[0-9a-fA-F]{3,6}', line[max(0, w.start() - 12):w.end() + 12]):
                    yield rel, n, w.group(0), line.strip()[:110]


# Judged in Phase 19: (file, word) -> what the colour on screen is, and the verdict.
REVIEWED = {
    ('backend/tejas/analysis_pdf.py', 'white'): 'comment (not rendered)',
    ('backend/tejas/analysis_pdf.py', 'green'): 'code names (not rendered)', ('backend/tejas/analysis_pdf.py', 'blue'): 'code names (not rendered)',
    ('backend/tejas/analysis_pdf.py', 'hara'): 'PDF legend: correct = brand_palette correct #0E7C45 green - matches',
    ('backend/tejas/analysis_pdf.py', 'laal'): 'PDF legend: wrong = brand_palette wrong #B0121B royal red - matches',
    ('backend/tejas/bank_api.py', 'green'): 'docstring (not rendered)', ('backend/tejas/bank_api.py', 'hari'): 'owner message: the five checks are success green - matches',
    ('backend/tejas/bank_pick.py', 'red'): 'docstring / dict key (not rendered)', ('backend/tejas/bank_pick.py', 'green'): 'docstring (not rendered)',
    ('backend/tejas/bank_pick.py', 'laal'): 'owner note: Same-chapter rung is a danger (royal red) check - matches',
    ('backend/tejas/book_pdf_worker.py', 'white'): 'docstring (not rendered)', ('backend/tejas/duplicates.py', 'red'): 'docstring (not rendered)',
    ('backend/tejas/storage_health.py', 'yellow'): 'docstring (not rendered)', ('backend/tejas/storage_health.py', 'red'): 'docstring (not rendered)',
    ('frontend/src/components/analysis/Overview.js', 'neela'): 'Phase 19: was "Laal column"; your column is --a-fill royal blue - matches',
    ('frontend/src/components/analysis/explain.js', 'neela'): 'Phase 19: was "Laal column"; royal blue - matches',
    ('frontend/src/components/analysis/QsByQs.js', 'neeli'): 'class-rate strip is --a-info blue - matches',
    ('frontend/src/components/master/SourceRepaint.js', 'safed'): 'owner text about white paint on question pictures - matches',
    ('frontend/src/components/rank/CollegeSheets.js', 'hara'): 'in range = --rk-safe green - matches',
    ('frontend/src/components/rank/CollegeSheets.js', 'orange'): 'Phase 19: was "peela"; part of range = --rk-border --ui-amber orange - matches',
    ('frontend/src/components/rank/CutoffList.js', 'hara'): 'clear = --rk-safe green - matches',
    ('frontend/src/components/rank/CutoffList.js', 'orange'): 'Phase 19: was "Peela"; edge = --ui-amber orange - matches',
    ('frontend/src/components/rank/RankUi.js', 'neeli'): 'Phase 19: was "laal patti"; closing-rank bar = --subj-physics royal blue - matches',
    ('frontend/src/components/results/ResultAnalysis.js', 'blue'): 'Phase 19: was "Red bar"; your band = --blue - matches',
    ('frontend/src/features/admin/matched/MatchedBank.js', 'laal'): 'red check = danger royal red - matches',
    ('frontend/src/features/admin/matched/MatchedJanuary.js', 'laal'): 'red check = danger royal red - matches',
    ('backend/tejas/book_replace.py', 'white'): 'describes the real white margin of a question picture - matches',
    ('frontend/src/components/analysis/Overview.js', 'hara'): 'Question map legend: correct cells --a-good green - matches',
    ('frontend/src/components/analysis/Overview.js', 'laal'): 'Question map legend: wrong cells danger red (pale red ground, red mark) - matches',
    ('frontend/src/components/series/JourneyCard.js', 'pink'): 'CSS class name sh-glow-pink (code, not rendered text)',
    ('frontend/src/features/admin/matched/MatchedBank.js', 'hari'): 'five checks in success green - matches',
    ('frontend/src/features/admin/matched/MatchedSettings.js', 'laal'): 'a mock below the floor gets the failed / refused badge, danger royal red - matches',
}


def main():
    rows = list(hits())
    for r in rows:
        print(f'{r[0]}:{r[1]}  [{r[2]}]  {r[3]}')
    print('hits', len(rows))
    if '--check' in sys.argv:
        new = [r for r in rows if (r[0], r[2].lower()) not in REVIEWED]
        for r in new:
            print('  NOT REVIEWED', r[0], r[1], r[2])
        print('not reviewed', len(new))
        return 1 if new else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
