#!/bin/bash
# TEST-ONLY 2027 Jan Attempt regression: the 54 older suites (the list of /root/p2/c1_regress.log) and the newer feature suites once more,
# strictly one at a time. Each suite drops only its own disposable test DB. Read the result with tests/runners/attempt_compare.py
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/attempt_regress.sh > /root/p2/at_regress.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/at_regress.log; : > "$OUT"
NEWER="choice_iso229 choice_adversarial_t1_232 misfire_iso240 misfire_adv_t1_241 matched_iso246 jl_track242 chapter_time244 chapter_time_edge_245 catalogue262 one_account259 question_names256 question_names_edge258 pyq_pictures263"
for t in $(grep -o "^=== [^ ]*" /root/p2/c1_regress.log | cut -d' ' -f2) $NEWER; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 420 python "tests/$t.py" > "/root/p2/at_reg_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|[0-9]+/[0-9]+ passed|passed$|^RESULT|^OK|^ALL ' "/root/p2/at_reg_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/at_reg_$t.log" | cut -c1-600 >> "$OUT"
done
echo "REGDONE $(date -u +%T)" >> "$OUT"
