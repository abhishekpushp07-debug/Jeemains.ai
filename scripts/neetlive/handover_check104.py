"""LOCAL Phase 104 Q-93: HANDOVER.md completeness cross-check (no network, no DB).
Every switch in SWITCH_LIST_P103.md, every boolean site flag, every OWNER_TASKS_P102 task, every PENDING_OWNER top-list item and every REGRESSION_SET + p62_guards EXTRA suite must appear in HANDOVER.md.
Run: python scripts/neetlive/handover_check104.py [--write]   (--write refreshes the generated suite list at the end of HANDOVER.md first)"""
import json, re, sys
from pathlib import Path

M = Path(__file__).resolve().parents[2] / 'memory' / 'neetlive'
A = Path(__file__).resolve().parents[2]
H = M / 'HANDOVER.md'
MARK = '<!-- SUITES (generated from REGRESSION_SET.txt by handover_check104.py --write) -->'
suites = [l.split('\t')[0].strip() for l in (M / 'REGRESSION_SET.txt').read_text().splitlines() if l.strip() and not l.startswith('#')]
extra = (A / 'scripts/neetlive/p62_guards.sh').read_text().split('EXTRA="', 1)[1].split('"', 1)[0]
suites += ['backend/' + l.split('\t')[0].strip() for l in extra.splitlines() if l.strip() and 'backend/' + l.split('\t')[0].strip() not in suites]
if '--write' in sys.argv:
    head = H.read_text().split(MARK)[0]
    H.write_text(head + MARK + '\n' + '\n'.join(f'- `{s}`' for s in suites) + '\n')
hv = H.read_text(); hl = hv.lower()
missing = {}
sw = [r.split('|')[1].strip() for r in (M / 'SWITCH_LIST_P103.md').read_text().splitlines() if r.startswith('|') and not r.startswith('|---') and 'Switch' not in r.split('|')[1]]
missing['switches'] = [s for s in sw if not s.startswith('Site flags') and s.lower() not in hl]
flags = {k for f in (A / 'backend/assets/exams/site.json', A / 'frontend/src/exam-site.json') for k, v in json.loads(f.read_text()).items() if isinstance(v, bool)}
missing['site_flags'] = sorted(f for f in flags if f'`{f}`' not in hv)
tasks = re.findall(r'^\| (\d+) \| ([^|]+) \| (\w+) \|', (M / 'OWNER_TASKS_P102.md').read_text(), re.M)
missing['owner_tasks'] = [t[1].strip() for t in tasks if t[1].strip().lower() not in hl or t[2] not in hv]
po = (M / 'PENDING_OWNER.md').read_text().split('## Purana record')[0]
items = re.findall(r'^\| (\d+) \| ', po, re.M)
sec5 = hv.split('## 5.')[1].split('## 6.')[0]
missing['open_items'] = [n for n in items if not re.search(rf'^\| {n} \| ', sec5, re.M)]
missing['suites'] = [s for s in suites if f'`{s}`' not in hv]
n = sum(len(v) for v in missing.values())
print(json.dumps({'counted': {'switches': len(sw), 'site_flags': len(flags), 'owner_tasks': len(tasks), 'open_items': len(items), 'suites': len(suites)}, 'missing': missing}, indent=1))
print(f'HANDOVER CHECK missing {n} · ' + ('PASS' if n == 0 else 'FAIL'))
sys.exit(0 if n == 0 else 1)
