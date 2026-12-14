"""TEST-ONLY Phase 66: under the JeeLive (MACHINE default) profile the Score reader / checker / admin keep their old values byte-for-byte
(75 slots, 2-digit positions, 24 mocks, the "JEE Main 2027 Practice" marker, the old ID / header patterns, one 75-row page). No database.
Run: cd /app/backend && set -a && . ./.env && set +a && python tests/t200_jee_same_iso66.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('MONGO_URL', 'mongodb://127.0.0.1:1'); os.environ.setdefault('DB_NAME', 'tejas_isolated_none')
import tejas.exam_site as E  # noqa: E402
E.SITE.clear(); E.SITE.update(E.load('/nonexistent/site.json'))   # the JeeLive default (no LOCAL site file)
from tejas import t200_admin as A, t200_check as C, t200_meta as M, t200_read as R  # noqa: E402

CASES = [('sizes 75 / 2-digit / 24 mocks / JEE marker', (R.PAPER, R.POS, R.MOCKS, R.PRACTICE), (75, 2, 24, 'JEE Main 2027 Practice')),
         ('question ID pattern', R.ID.pattern, r'\b(BL|WF)-(\d{2})-(\d{2})\b'),
         ('header pattern', R.HEAD.pattern, r'^(BL|WF)-(\d{2})-(\d{2}) Question (\d{1,2}) (\d{1,2}(?:\.\d+)?)/85 · (Single-correct MCQ|Numerical response)\s*$'),
         ('DNA ID pattern', M.ID.pattern, r'^(BL|WF)-\d{2}-\d{2}$'), ('admin page', A.PAGE, 75),
         ('chapter-family floors', C.FAMILIES, {'Physics': 14, 'Chemistry': 16, 'Mathematics': 16})]
bad = 0
for name, got, want in CASES:
    ok = got == want; bad += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {got!r}'))
print(f'TOTAL {len(CASES)} PASS {len(CASES) - bad} FAIL {bad}')
