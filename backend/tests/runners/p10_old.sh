#!/bin/bash
# TEST-ONLY plan12 phase 10 (5 Dec): the old failing suites as they stand today. The nine with the 20 old lines, the iteration
# 135-137 pytest group and the AI-pause pair. One at a time, each on its own disposable DB, no paid AI.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/p10_old.sh > /root/p2/p10.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/p10.log; : > "$OUT"
for t in media_cdn_iso198 media_warm_iso217 get_ready_iso188 get_ready_iso189 publish_fail_iso211 master_jee_series_iso181 \
         book_publishing_iso170 book_publishing_rules_iso170 book_scale_iso171; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 900 python -u "tests/$t.py" > "/root/p2/p10_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|passed|^RESULT' "/root/p2/p10_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/p10_$t.log" | cut -c1-500 >> "$OUT"
done
echo "=== iter135-137 pytest $(date -u +%T)" >> "$OUT"
(cd tests && timeout 1200 python -m pytest test_iter135_canonical_regression_isolated.py test_iter135_hardening_isolated.py \
   test_iter136_db_clock_release_isolated.py test_iter137_db_window_matrix_isolated.py -n0 -p no:cacheprovider -q > /root/p2/p10_iter135.log 2>&1)
echo "exit $? :: $(tail -n 1 /root/p2/p10_iter135.log)" >> "$OUT"
grep -E '^FAILED|^ERROR' /root/p2/p10_iter135.log | cut -c1-300 >> "$OUT"
echo "=== test_ai_pause pytest $(date -u +%T)" >> "$OUT"
(cd tests && timeout 900 python -m pytest test_ai_pause.py -n0 -p no:asyncio -p no:cacheprovider -q > /root/p2/p10_pause.log 2>&1)
echo "exit $? :: $(tail -n 1 /root/p2/p10_pause.log)" >> "$OUT"
grep -E '^FAILED|^ERROR' /root/p2/p10_pause.log | cut -c1-300 >> "$OUT"
echo "CHAIN DONE $(date -u +%T)" >> "$OUT"
