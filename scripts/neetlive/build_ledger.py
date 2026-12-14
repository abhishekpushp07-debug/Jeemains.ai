"""TEST-ONLY tooling (NeetLive): build memory/neetlive/suite_ledger.csv from a6_index.csv + the run results of a phase.
Use: python3 /app/scripts/neetlive/build_ledger.py phase2
Columns: suite, module, pass, fail, status (PASS/FAIL/SKIP/OBSOLETE), class (none/defect/needs content/harness/environment), reason, log."""
import csv, json, re, sys
from pathlib import Path

PHASE = sys.argv[1]
IDX = list(csv.DictReader(open('/app/memory/neetlive/a6_index.csv')))
RES = {}
for l in Path(f'/root/p2/{PHASE}_results.jsonl').read_text().splitlines():
    r = json.loads(l); RES[r['suite']] = r          # a later line (re-run) wins
JUDGED = json.load(open(f'/app/memory/neetlive/{PHASE}_judged.json')) if Path(f'/app/memory/neetlive/{PHASE}_judged.json').exists() else {}
NOTRUN = Path(f'/app/memory/neetlive/logs/{PHASE}/_not_run.txt')


def counts(r):
    p, f = r['pass'], r['fail']
    full = Path(r['full_log']).read_text(errors='replace') if Path(r['full_log']).exists() else ''
    m = re.findall(r'TOTAL(?:\s+\d+)?\s+PASS\s+(\d+)\s+FAIL\s+(\d+)', full)
    if m and r['kind'] != 'pytest':
        p, f = map(int, m[-1])
    if p == 0 and f == 0 and 'pytest' in r['kind']:
        p = sum(int(x) for x in re.findall(r'(\d+) passed', full[-3000:])); f = sum(int(x) for x in re.findall(r'(\d+) (?:failed|error)', full[-3000:]))
    if p == 0 and f == 0:
        p, f = len(re.findall(r'^\s*✅', full, re.M)), len(re.findall(r'^\s*❌', full, re.M))
    return p, f


def not_run(x):
    s = Path('/app/' + x['suite']).read_text(errors='ignore')
    live = re.search(r'REACT_APP_BACKEND_URL|preview\.emergentagent\.com|localhost:8001|127\.0\.0\.1:8001|BASE_URL', s)
    bridge = re.search(r'127\.0\.0\.1:8[0-9]{3}|bridge', s, re.I)
    if x['kind'] == 'ui':
        return 'SKIP', 'harness', 'browser walk (Playwright) against a disposable bridge; runs in the Phase 4 walk harness'
    if x['kind'] == 'bridge':
        return 'SKIP', 'harness', 'bridge server for browser walks / bridge API tests, not a suite itself (Phase 4 walk harness)'
    if x['kind'] == 'helper':
        return 'SKIP', 'harness', 'helper / fixture / one-off script imported or driven by other suites, not a suite itself'
    if x['module'] == 'legacy' and live:
        return 'OBSOLETE', 'harness', 'root legacy test from JeeLive\'s first weeks: calls a running server (REACT_APP_BACKEND_URL/localhost) and its real DB; never pointed at DB_NAME'
    if live:
        return 'SKIP', 'harness', 'calls a running server (preview URL/localhost) instead of an isolated DB; would touch the real DB'
    if bridge:
        return 'SKIP', 'harness', 'API test against a running bridge port (no runner script); Phase 4 walk harness'
    return 'SKIP', 'harness', 'not isolated (no tejas_isolated_* DB); not run to keep DB_NAME untouched'


rows = []
for x in IDX:
    if x['phase'] != PHASE:
        continue
    r = RES.get(x['suite'])
    if r:
        p, f = counts(r)
        ok = r['exit'] == 0 and f == 0 and p > 0
        st, cl, why = ('PASS', 'none', f'{p} checks passed in {r["secs"]} s') if ok else ('FAIL', '', '')
        j = JUDGED.get(x['suite'])
        if j:
            st, cl, why = j['status'], j['class'], j['reason']
        elif not ok:
            cl, why = 'UNJUDGED', f'exit {r["exit"]}: {r["tail"][-160:]}'
        if r['real_db_changed']:
            why += f' | REAL DB COUNTS CHANGED {r["real_db_changed"]}'
        rows.append([x['suite'], x['module'] or x['engine'], p, f, st, cl, why, r['log']])
    elif x['suite'] in JUDGED:
        j = JUDGED[x['suite']]
        rows.append([x['suite'], x['module'] or x['engine'], 0, 0, 'SKIP' if j['status'] == 'FAIL' else j['status'], j['class'], j['reason'] + ' (not run)', str(NOTRUN)])
    else:
        st, cl, why = not_run(x)
        rows.append([x['suite'], x['module'] or x['engine'], 0, 0, st, cl, why, str(NOTRUN)])
NOTRUN.parent.mkdir(parents=True, exist_ok=True)
NOTRUN.write_text('Suites in scope that were not run in ' + PHASE + ' (reason per row in suite_ledger.csv):\n' +
                  '\n'.join(f'{r[0]}\t{r[4]}\t{r[6]}' for r in rows if r[4] in ('SKIP', 'OBSOLETE')) + '\n')
out = Path('/app/memory/neetlive/suite_ledger.csv')
old = [l for l in csv.reader(open(out))][1:] if out.exists() else []
keep = [l for l in old if l and l[-1] != PHASE and l[0] not in {r[0] for r in rows}]
with open(out, 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['suite', 'module', 'pass', 'fail', 'status', 'class', 'reason', 'log', 'phase'])
    w.writerows(keep + [r + [PHASE] for r in rows])
import collections
print('rows', len(rows), dict(collections.Counter(r[4] for r in rows)), 'FAIL by class', dict(collections.Counter(r[5] for r in rows if r[4] == 'FAIL')),
      'unjudged', sum(r[5] == 'UNJUDGED' for r in rows))
