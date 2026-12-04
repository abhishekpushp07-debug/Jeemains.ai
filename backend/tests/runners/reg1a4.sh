#!/bin/bash
# TEST-ONLY pocket 1A.4 (4 Dec): never-saved Solution / chapter-wise switches count as On. The older suites around the attempt engine,
# High Chance and Matched run again, one at a time, each on its own disposable test DB.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/reg1a4.sh > /root/p2/reg1a4.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/reg1a4.log; : > "$OUT"
for t in solution_adv_t1_328 attempt_iso264 get_ready_iso189 choice_iso229 misfire_iso240 matched_iso246 matched_pairs_iso268 matched_students_iso290 \
         matched_held_iso301 t200_iso306 chapter_time244 hc_cw320_t1 hc_cov321 hc_mine322 hc_chapters319_t1 hc_label324 hc_tagbank324 hc_fix328 \
         question_names256 question_names_edge258 bank327 app_pack328 bank327; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 600 python -u "tests/$t.py" > "/root/p2/reg1a4_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|[0-9]+/[0-9]+ passed|passed$|^RESULT|^OK|^ALL ' "/root/p2/reg1a4_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/reg1a4_$t.log" | cut -c1-500 >> "$OUT"
done
echo "REGDONE $(date -u +%T)" >> "$OUT"
