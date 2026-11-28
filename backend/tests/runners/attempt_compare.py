#!/usr/bin/env python3
"""TEST-ONLY: the re-run of the older suites after the 2027 Jan Attempt work (/root/p2/at_reg_*.log) held against the newest earlier log of
the same suite (from before this work). Reads logs only. Says, suite by suite, whether the failing lines are the very same lines."""
import glob
import os
import re

P = '/root/p2/'
TOTAL = re.compile(r'^TOTAL (\d+) PASS (\d+) FAIL (\d+)', re.M)
PASSED = re.compile(r'^(\d+)/(\d+) passed', re.M)
RANDOM = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')   # a request id is new on every run
BEFORE = os.path.getmtime(P + 'attempt264.log') - 6 * 3600   # anything older than this work


def line(text):
    return RANDOM.sub('<id>', text)[:300]


def read(path):
    if not path or not os.path.exists(path):
        return None
    text = open(path, errors='replace').read()
    fails = sorted({line(x) for x in text.split('\n') if x.startswith('FAIL')})
    m, p = TOTAL.findall(text), PASSED.findall(text)
    if m:
        checks = tuple(int(x) for x in m[-1])
    elif p:
        checks = (int(p[-1][1]), int(p[-1][0]), int(p[-1][1]) - int(p[-1][0]))
    else:
        checks = (text.count('\nPASS ') + len(fails), text.count('\nPASS '), len(fails))
    return checks, fails, 'Traceback (most recent call last)' in text and not (m or p)


def earlier(name):
    logs = [f for f in glob.glob(f'{P}*_{name}.log') if not os.path.basename(f).startswith('at_') and os.path.getmtime(f) < BEFORE]
    return max(logs, key=os.path.getmtime) if logs else None


names = [x.split()[1] for x in open(P + 'at_regress.log') if x.startswith('=== ')]
tot, new, same, clean, fresh = [0, 0, 0], [], [], [], []
for n in names:
    now, was = read(f'{P}at_reg_{n}.log'), read(earlier(n))
    if now is None:
        new.append((n, 'no log'))
        continue
    (c, p, f), fails, broke = now
    tot = [tot[0] + c, tot[1] + p, tot[2] + f]
    if broke or not c:
        new.append((n, 'did not reach its total'))
    elif not fails and not f:
        (clean if was else fresh).append((n, c))
    elif was is None:
        new.append((n, f'{f} failing, no earlier log to hold it against: ' + ' | '.join(fails)[:400]))
    else:
        extra = [x for x in fails if x not in was[1]]
        worse = f > was[0][2]
        (new if extra or worse else same).append((n, f'{f} failing' + (': NEW: ' + ' | '.join(extra)[:500] if extra else ': more than before' if worse else ', the same lines as before')))
print(f'suites {len(names)} | checks {tot[0]} | pass {tot[1]} | fail {tot[2]}')
print(f'all pass, also run before: {len(clean)} | all pass, no earlier log: {len(fresh)} -> ' + ', '.join(f'{n} {c}/{c}' for n, c in fresh))
print('failing with the very same lines as before this work:')
for n, d in same:
    print('  ', n, '::', d)
print('NEW or unexplained:' + ('' if new else ' none'))
for n, d in new:
    print('  ', n, '::', d)
print('DONE' if any(x.startswith('REGDONE') for x in open(P + 'at_regress.log')) else 'NOT FINISHED YET')
