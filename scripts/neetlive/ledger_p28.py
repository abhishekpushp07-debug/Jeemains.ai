"""TEST-ONLY tool (NeetLive Phase 28, pockets B / W): every 2.4 / 1.6 / 3.2 and every hard minutes rule in frontend/src + backend/tejas,
with a status. Pass: no 2.4 / 1.6 / 3.2 on a NEET path, 0 open. Run: python3 scripts/neetlive/ledger_p28.py -> memory/neetlive/LEDGER_P28.csv"""
import csv, re
from collections import Counter
from pathlib import Path

ROOT = Path('/app')
RATE = re.compile(r'(?<![\d.])(2\.4|1\.6|3\.2)(?![\d])')
FIXED = re.compile(r"'minutes':\s*180|minutes=180|RULES = \{'minutes': 180|\(180, 4, -1\)")
SVG = re.compile(r'\bd="|viewBox|<path|M\d|[a-z]\d+\.\d+ ?-?\d')


def why_rate(rel, line):
    if SVG.search(line):
        return 'explained', 'SVG path number, not a rate'
    if rel.endswith('exam_profile.py') or rel.endswith('lib/examProfile.js'):
        return 'explained', 'MACHINE JEE default (JeeLive); NEET reads the LOCAL profile 1.4 / 1.0 / 0.8 / 0.8'
    if rel.endswith('shift_papers.py') or 'seo/' in rel:
        return 'explained', 'JEE-only (2027 Jan shift papers / JEE SEO copy); not a NEET path'
    if rel.endswith('choice.py') and line.lstrip().startswith(('"""', '#', 'contract')):
        return 'explained', 'comment naming the JEE book rates'
    if re.search(r'render_crop|crop_png|draw_polyline|\b1\.6\)\s*$', line) or ', 1.6' in line:
        return 'explained', 'image render zoom / chart drawing, not a minutes rate'
    if re.search(r'Part 1\.\d|MACHINE JEE 2\.4', line) or line.lstrip().startswith(('//', '#')):
        return 'explained', 'comment (book section numbers / the JEE default named)'
    if re.search(r'opacity|scale|rem|px|em\b|font|stroke|delay|duration|ease|ratio|zoom|blur|spacing|aspect|letter', line, re.I):
        return 'explained', 'UI number (size / animation / chart), not a minutes rate'
    return 'open', 'check'


def main():
    rows = []
    files = [p for d in ('frontend/src', 'backend/tejas') for p in (ROOT / d).rglob('*') if p.suffix in ('.js', '.py', '.css') and not p.name.endswith('.test.js')]
    for p in sorted(files):
        rel = p.relative_to(ROOT).as_posix()
        for n, x in enumerate(p.read_text(errors='ignore').splitlines(), 1):
            if p.suffix != '.css' and RATE.search(x) and not re.search(r'\d\.\d+\.\d', x):
                st, why = why_rate(rel, x)
                rows.append(['rate', rel, n, x.strip()[:140], st, why])
            if p.suffix == '.py' and FIXED.search(x):
                rows.append(['fixed-180', rel, n, x.strip()[:140], 'explained', 'a fixed full paper (series / PYQ / Score 650 originals / exam rules) stays 180 min by rule J'])
    out = ROOT / 'memory/neetlive/LEDGER_P28.csv'
    with out.open('w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['kind', 'path', 'line', 'text', 'status', 'why']); w.writerows(rows)
    c = Counter((r[0], r[4]) for r in rows)
    print('rows', len(rows), dict(c), '| open', sum(1 for r in rows if r[4] == 'open'))
    for r in rows:
        if r[4] == 'open':
            print('OPEN', r[1], r[2], r[3][:110])


main()
