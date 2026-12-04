#!/bin/bash
# TEST-ONLY iteration 328: the older suites over the attempt engine, Matched publish and High Chance, after the Solution button and
# the whole-database Matched were added. One at a time; each suite uses its own disposable test DB.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/reg328.sh > /root/p2/reg328.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/reg328.log; : > "$OUT"
for t in test_iter116_jee_attempt_flow_isolated attempt_iso264 get_ready_iso189 choice_iso229 misfire_iso240 matched_iso246 matched_pairs_iso268 \
         matched_students_iso290 matched_held_iso301 t200_iso306 chapter_time244 hc_label324 hc_tagbank324 hc_label_real324 solution326 bank327; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 600 python -u "tests/$t.py" > "/root/p2/reg328_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|[0-9]+/[0-9]+ passed|passed$|^RESULT|^OK|^ALL ' "/root/p2/reg328_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/reg328_$t.log" | cut -c1-500 >> "$OUT"
done
echo "REGDONE $(date -u +%T)" >> "$OUT"
