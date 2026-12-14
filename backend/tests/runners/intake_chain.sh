#!/bin/bash
# TEST-ONLY Pocket 4 (Matched takes the attempt papers in), strictly one at a time: the backend suite (and any suite named after it),
# then the browser walk on its own fresh bridge. Each suite drops only its own disposable test DB.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/intake_chain.sh > /root/p2/in_chain.out 2>&1 < /dev/null &
#      -> /root/p2/in_chain.log (CHAINDONE)
cd /app/backend || exit 1
OUT=/root/p2/in_chain.log; : > "$OUT"
for t in matched_intake_iso266 "$@"; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 600 python -u "tests/$t.py" > "/root/p2/in_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/in_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/in_$t.log" | cut -c1-700 >> "$OUT"
done
bash tests/runners/intake_ui.sh
echo "=== ui266 :: $(grep -E '^TOTAL' /root/p2/ui266.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE NOT READY' /root/p2/ui266.log | cut -c1-700 >> "$OUT"
echo "CHAINDONE $(date -u +%T)" >> "$OUT"
