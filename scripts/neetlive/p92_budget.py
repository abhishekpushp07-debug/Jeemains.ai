"""TEST-ONLY Phase 92 (pocket T): the page-weight budget guard. Reads a measurement made by p92_weight.py (WEIGHT_P92_<tag>.json) and the
budgets in memory/neetlive/WEIGHT_BUDGET.json. Per route (cold visit, 390 px slow 4G, CPU 4×): JS kB, CSS kB and the screen time stay within
budget, and no Super Admin / Studio code is ever loaded on a student or public route.
A scratch build with an oversized import fails here and names the route (JRN-432: see WEIGHT_P92.md).
Run: cd /app/backend && python ../scripts/neetlive/p92_weight.py --build --tag check && python ../scripts/neetlive/p92_budget.py check"""
import json
import sys

tag = sys.argv[1] if len(sys.argv) > 1 else 'after'
m = json.load(open(f'/app/memory/neetlive/WEIGHT_P92_{tag}.json'))['routes']
b = json.load(open('/app/memory/neetlive/WEIGHT_BUDGET.json'))['routes']
bad = []
for route, lim in b.items():
    got = m.get(route, {}).get('cold')
    if not got:
        if '--partial' not in sys.argv:   # --partial: a measurement of some routes only (p92_weight --only)
            bad.append((route, 'not measured'))
        continue
    for k in ('js_kb', 'css_kb', 'screen_ms'):
        if got.get(k) is None or got[k] > lim[k]:
            bad.append((route, k, got.get(k), lim[k]))
    if got['admin_code_chunks']:
        bad.append((route, 'Super Admin / Studio code loaded', got['admin_code_chunks']))
for b_ in bad:
    print('OVER', b_)
print(f'BUDGET {"PASS" if not bad else "FAIL"} ({len(b)} routes, {len(bad)} over)')
sys.exit(1 if bad else 0)
