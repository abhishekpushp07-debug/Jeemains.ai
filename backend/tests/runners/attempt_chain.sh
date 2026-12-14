#!/bin/bash
# TEST-ONLY 2027 Jan Attempt (pockets 1-3), strictly one at a time: the two backend suites, then the browser walk on its own fresh bridge.
# Each suite drops only its own disposable test DB.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/attempt_chain.sh > /root/p2/at_chain.out 2>&1 < /dev/null &
#      -> /root/p2/at_chain.log (CHAINDONE)
cd /app/backend || exit 1
OUT=/root/p2/at_chain.log; : > "$OUT"
for t in attempt_iso264 attempt_pdf_iso265 "$@"; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 600 python -u "tests/$t.py" > "/root/p2/at_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/at_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/at_$t.log" | cut -c1-700 >> "$OUT"
done
bash tests/runners/attempt_ui.sh
echo "=== ui264 :: $(grep -E '^TOTAL' /root/p2/ui264.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE NOT READY' /root/p2/ui264.log | cut -c1-700 >> "$OUT"
echo "CHAINDONE $(date -u +%T)" >> "$OUT"
