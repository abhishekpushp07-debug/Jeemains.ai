#!/bin/bash
# TEST-ONLY plan12 phase 10 (5 Dec): the six old suites after their test files were brought to today's rules (four-option MCQs, review
# pictures after submit for the picture pilot, a crop failure that stays, the 9 Dec - 27 Jan series, an upload names its exam and type),
# plus the Matched set-aside suite after the null-date fix. One at a time, disposable DBs, no paid AI.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/p10_again.sh > /root/p2/p10b.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/p10b.log; : > "$OUT"
for t in media_cdn_iso198 media_warm_iso217 get_ready_iso188 publish_fail_iso211 master_jee_series_iso181 book_scale_iso171 matched_intake_adv_t1_267 \
         publish_progress_iso217 book_publishing_iso170 book_publishing_rules_iso170 get_ready_iso189; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 900 python -u "tests/$t.py" > "/root/p2/p10b_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/p10b_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/p10b_$t.log" | cut -c1-500 >> "$OUT"
done
echo "CHAIN DONE $(date -u +%T)" >> "$OUT"
