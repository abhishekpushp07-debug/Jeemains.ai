"""Phase 103b R (REQ-652, Q-88): every route's cold JS + CSS weight now vs WEIGHT_P92_final3.json (the P92 close), ≤ P92 per route (0.5 KB rounding).
Run after: cd /app/backend && python ../scripts/neetlive/p92_weight.py --build --tag p103b   → then: python ../scripts/neetlive/weight_compare103b.py"""
import json, sys
from pathlib import Path
M = Path('/app/memory/neetlive')
was, now = json.loads((M / 'WEIGHT_P92_final3.json').read_text())['routes'], json.loads((M / 'WEIGHT_P92_p103b.json').read_text())['routes']
rows, bad = [], []
for k, v in was.items():
    a, b = v['cold'], (now.get(k) or {}).get('cold') or {}
    wa, wb = round(a['js_kb'] + a['css_kb'], 1), round(b.get('js_kb', 1e9) + b.get('css_kb', 0), 1)
    rows.append({'route': k, 'p92_js_css_kb': wa, 'now_js_css_kb': wb, 'delta_kb': round(wb - wa, 1)})
    if wb > wa + 0.5:
        bad.append(k)
(M / 'WEIGHT_P103B.json').write_text(json.dumps({'rows': rows, 'over': bad}, indent=1))
for r in rows:
    print(r)
print(f'WEIGHT103B routes {len(rows)} · over P92 {len(bad)} {bad} · ' + ('PASS' if not bad else 'FAIL'))
sys.exit(0 if not bad else 1)
