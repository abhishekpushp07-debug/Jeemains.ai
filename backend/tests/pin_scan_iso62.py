"""TEST-ONLY Phase 62 F1 (JRN-349): the g5_accounts 116/117 flake. The suite looked for the PIN '4826' as a bare substring in
the sign-up answer, the delete record, the audit rows and every DEBUG log line. Ids, times, durations and phone numbers there are random,
so now and then they contain 4826 and the check failed with no leak. The suite now matches the PIN as a value only.
Run: cd /app/backend && python -u tests/pin_scan_iso62.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import g5_accounts_iso43 as G  # noqa: E402

INNOCENT = ['{"id": "0b6f2c1e-4826-4a1b-9c3d-77e1a0f2b9d1"}', "{'created_at': 1796482613.21}", 'durationMS 12.4826',
            "{'phone': '9148265531'}", 'requestId 1482673', 'started 2026-12-14T09:48:26Z'.replace('T09:48:26', 'T094826')]
LEAKS = ['{"pin": "4826"}', "pin=4826", "PIN 4826 was wrong", "{'confirm_pin': '4826'}"]
bad = 0
for s in INNOCENT:
    old, new = G.PIN in s, G.leaks(s)
    ok = old and not new
    bad += not ok
    print(('PASS ' if ok else 'FAIL ') + f'innocent {s!r}: old substring check flagged={old}, new check flagged={new}')
for s in LEAKS:
    ok = G.leaks(s)
    bad += not ok
    print(('PASS ' if ok else 'FAIL ') + f'real leak {s!r} is still caught={ok}')
n = len(INNOCENT) + len(LEAKS)
print(f'TOTAL {n} PASS {n - bad} FAIL {bad}')
