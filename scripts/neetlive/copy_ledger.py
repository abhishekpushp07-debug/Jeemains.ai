"""TEST-ONLY tooling (NeetLive Phase 11, REQ-134): the copy ledger. Every place the JeeLive brand name is still written in words
(frontend/src, frontend/scripts, frontend/public/index.html, backend/tejas), for Phase 31 (in-sentence words). Not counted: CSS class /
storage-key names (jeelive-button, jeelive-tab, jeelive-theme …), which are code names, not words. Writes memory/neetlive/COPY_LEDGER.csv.
Usage: python3 scripts/neetlive/copy_ledger.py"""
import csv, re
from collections import Counter
from pathlib import Path

ROOT = Path('/app')
SCAN = [('frontend/src', ('.js', '.jsx', '.json')), ('frontend/scripts', ('.js',)), ('frontend/public', ('.html', '.json')), ('backend/tejas', ('.py',))]
WORD = re.compile(r'JEELIVE(?:\.AI)?|Jee[Ll]ive(?:\.ai)?|jeelive\.ai|\bjeelive\b(?![-_])')
CODE_NAME = re.compile(r'jeelive[-_][a-z0-9_-]+')


def kind(rel, text):
    t = text.strip()
    if t.startswith(('//', '#', '/*', '*')) or '"""' in t:
        return 'comment'
    if 'title' in t.lower():
        return 'title'
    return 'words'


rows = []
for d, exts in SCAN:
    for p in sorted((ROOT / d).rglob('*')):
        if p.suffix not in exts or 'node_modules' in p.parts or p.name.endswith('.test.js'):
            continue
        rel = str(p.relative_to(ROOT))
        for n, line in enumerate(p.read_text(errors='ignore').splitlines(), 1):
            plain = CODE_NAME.sub('', line)
            if WORD.search(plain):
                m = WORD.search(plain)
                rows.append({'file': rel, 'line': n, 'kind': kind(rel, line), 'text': plain[max(0, m.start() - 50): m.end() + 60].strip()[:140], 'phase': '31'})
out = ROOT / 'memory/neetlive/COPY_LEDGER.csv'
with out.open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['file', 'line', 'kind', 'text', 'phase']); w.writeheader(); w.writerows(rows)
print('rows', len(rows), 'files', len({r['file'] for r in rows}), dict(Counter(r['kind'] for r in rows)))
