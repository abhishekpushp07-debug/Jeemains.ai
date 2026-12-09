# Phase 14 independent verification (JRN-136 grep, JRN-137 sample, JRN-140 totals)
import csv, re, random, sys
from collections import Counter
from pathlib import Path
ROOT = Path('/app')
rows = list(csv.DictReader(open(ROOT / 'memory/neetlive/COLOUR_MAP.csv')))
keys = {(r['file'], r['line'], r['literal'].lower()) for r in rows}

# JRN-136 independent grep (naive comment stripping, hex + rgb/hsl only)
LIT = re.compile(r'(?<![\w&])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])|\b(?:rgba?|hsla?)\([^)]*\d[^)]*\)')
def strip(t, kind):
    blank = lambda m: re.sub(r'[^\n]', ' ', m.group(0))
    if kind in ('css', 'js'):
        t = re.sub(r'/\*.*?\*/', blank, t, flags=re.S)
    if kind == 'js':
        t = re.sub(r'(?m)(?<![:"\'`\\/])//[^\n]*$', blank, t)
    if kind == 'py':
        t = re.sub(r'(?m)#(?![0-9a-fA-F]{3,8}\b)[^\n]*$', blank, t)
    if kind == 'html':
        t = re.sub(r'<!--.*?-->', blank, t, flags=re.S)
    return t
for f in sys.argv[1:]:
    p = ROOT / f; kind = {'.css': 'css', '.js': 'js', '.py': 'py', '.html': 'html'}[p.suffix]
    t = strip(p.read_text(), kind); miss = []; n = 0
    for m in LIT.finditer(t):
        lit = m.group(0)
        if not re.search(r'\d', lit.split('(')[-1]) and lit.startswith(('rgb', 'hsl')):
            continue
        if lit.lower().startswith(('rgb', 'hsl')) and re.search(r'var\(|calc', lit):
            continue
        n += 1; line = str(t.count('\n', 0, m.start()) + 1)
        if (f, line, lit.strip().lower()) not in keys:
            miss.append((line, lit))
    print(f'GREP {f}: literals {n}, csv rows {sum(1 for r in rows if r["file"]==f)}, not in csv {len(miss)} {miss[:8]}')

# JRN-140
print('phase counts', Counter(r['phase'] for r in rows), 'total', len(rows))
print('class counts', Counter(r['class'] for r in rows))
# JRN-137 sample seed 2026
pool = [r for r in rows if r['jeelive_red'] == 'yes' and r['class'] in ('brand-action', 'danger-wrong')]
print('pool', len(pool))
random.seed(2026)
for r in random.sample(pool, 15):
    src = (ROOT / r['file']).read_text(errors='ignore').split('\n')[int(r['line']) - 1]
    i = src.find(r['literal']); s = src[max(0, i - 110): i + 40] if i >= 0 else src[:150]
    print(f"\n{r['file']}:{r['line']} [{r['class']}] sel={r['selector_or_component'][-90:]} prop={r['property']} lit={r['literal']}\n  reason={r['reason'][:110]}\n  src=…{s.strip()}")
