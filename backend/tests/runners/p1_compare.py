#!/usr/bin/env python3
"""TEST-ONLY: the Phase 1 re-run of the older suites (/root/p2/suites_p1k6.log + /root/p2/out_<suite>.log) held against the 71-suite run of
28 Nov (/root/p2/in_regress_71.log). Reads logs only. Says, suite by suite, whether the failing lines are the very same lines.
Use: python3 tests/runners/p1_compare.py"""
import re

P = '/root/p2/'
RANDOM = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|\d{10}\.\d+|[0-9a-f]{32}|tejas_isolated_\w+|\d+\.\d+s')


def norm(x):
    return RANDOM.sub('<id>', x)[:140]


base, cur = {}, None
for line in open(P + 'in_regress_71.log', errors='replace'):
    if line.startswith('=== '):
        cur = line.split()[1]
        base[cur] = set()
    elif cur and line.startswith('FAIL'):
        base[cur].add(norm(line.strip()))
tot, same, new, gone = [0, 0, 0], [], [], []
for line in open(P + 'suites_p1k6.log'):
    if line.startswith('ALLDONE'):
        continue
    name = line.split()[0]
    m = re.search(r'TOTAL (\d+) PASS (\d+) FAIL (\d+)', line)
    if m:
        for i in range(3):
            tot[i] += int(m.group(i + 1))
    fails = {norm(x.strip()) for x in open(f'{P}out_{name}.log', errors='replace') if x.startswith('FAIL')}
    old = base.get(name, set())
    if fails - old:
        new.append((name, sorted(fails - old)))
    elif fails:
        same.append(name)
    if old - fails:
        gone.append((name, len(old - fails)))
print('checks', tot[0], 'pass', tot[1], 'fail', tot[2])
print('same old fails:', same)
print('fixed since:', gone)
for n, f in new:
    print('NEW FAIL', n)
    for x in f:
        print('   ', x)
