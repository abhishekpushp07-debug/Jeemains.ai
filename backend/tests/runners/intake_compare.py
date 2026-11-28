#!/usr/bin/env python3
"""TEST-ONLY: the re-run of the older suites after Pocket 4 (/root/p2/in_reg_*.log) held against the run of the same suite from before
Pocket 4 (/root/p2/at_reg_*.log or at_*.log, written before tejas/matched_intake.py existed). Reads logs only. Says, suite by suite,
whether the failing lines are the very same lines.
Use: python3 tests/runners/intake_compare.py"""
import os
import re

P = '/root/p2/'
TOTAL = re.compile(r'^TOTAL (\d+) PASS (\d+) FAIL (\d+)', re.M)
RANDOM = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|\d{10}\.\d+|[0-9a-f]{32}')   # ids and clock times are new on every run


def read(path):
    if not os.path.exists(path):
        return None
    text = open(path, errors='replace').read()
    fails = sorted({RANDOM.sub('<id>', x)[:160] for x in text.split('\n') if x.startswith('FAIL')})
    m = TOTAL.findall(text)
    checks = tuple(int(x) for x in m[-1]) if m else (text.count('\nPASS ') + len(fails), text.count('\nPASS '), len(fails))
    return checks, fails, 'Traceback (most recent call last)' in text and not m


def before(name):
    return next((r for r in (read(f'{P}at_reg_{name}.log'), read(f'{P}at_{name}.log')) if r), None)


names = [x.split()[1] for x in open(P + 'in_regress.log') if x.startswith('=== ') and '::' not in x]
tot, new, same, clean, first, broke = [0, 0, 0], [], [], [], [], []
for n in names:
    now = read(f'{P}in_reg_{n}.log')
    if not now:
        broke.append(n + ' (no log)')
        continue
    tot = [a + b for a, b in zip(tot, now[0])]
    if now[2]:
        broke.append(n + ' (stopped with a traceback)')
    old = before(n)
    if not old:
        first.append(f'{n} {now[0][1]}/{now[0][0]}')
    elif now[1] == old[1] and now[0] == old[0]:
        (same if now[1] else clean).append(f'{n} {now[0][1]}/{now[0][0]}')
    else:
        new.append((n, old[0], now[0], [x for x in now[1] if x not in old[1]], [x for x in old[1] if x not in now[1]]))
print(f'{len(names)} suites; {tot[0]} checks; {tot[1]} pass; {tot[2]} fail')
print(f'\nSame as before Pocket 4, all passing ({len(clean)}): ' + ', '.join(clean))
print(f'\nSame as before Pocket 4, with the very same failing lines ({len(same)}): ' + ', '.join(same))
print(f'\nNo earlier log to hold against ({len(first)}): ' + ', '.join(first))
print(f'\nDIFFERENT from before Pocket 4 ({len(new)}):')
for n, was, now, added, gone in new:
    print(f'  {n}: was {was}, now {now}')
    for x in added:
        print('    new failing line: ' + x)
    for x in gone:
        print('    no longer failing: ' + x)
print(f'\nDid not finish ({len(broke)}): ' + ', '.join(broke))
