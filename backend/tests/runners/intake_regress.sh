#!/bin/bash
# TEST-ONLY Pocket 4 regression: the older suites of what Pocket 4 stands on (Matched, the 2027 Jan Attempt, the 15-minute run, the Jod,
# the Library, Master, written mocks, Student Choice), strictly one at a time, then the two older browser walks, each on its own bridge.
# Each suite drops only its own disposable test DB.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/intake_regress.sh > /root/p2/in_regress.out 2>&1 < /dev/null &
#      -> /root/p2/in_regress.log (REGDONE)
cd /app/backend || exit 1
OUT=/root/p2/in_regress.log; : > "$OUT"
LIST="${*:-matched_iso246 attempt_iso264 attempt_pdf_iso265 storage_stuck_edge232 test_integrity176_isolated question_records_iso254 choice_iso229 misfire_iso240 written_live244 master_iso181 library_aits_iso180 picture_hold245 pyq_pictures263 catalogue262}"
for t in $LIST; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 420 python "tests/$t.py" > "/root/p2/in_reg_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|[0-9]+/[0-9]+ passed|passed$|^RESULT|^OK|^ALL ' "/root/p2/in_reg_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/in_reg_$t.log" | cut -c1-600 >> "$OUT"
done
bash tests/runners/matched_ui.sh
echo "=== ui246 :: $(grep -E '^TOTAL' /root/p2/ui246.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE NOT READY' /root/p2/ui246.log | cut -c1-600 >> "$OUT"
bash tests/runners/attempt_ui.sh
echo "=== ui264 :: $(grep -E '^TOTAL' /root/p2/ui264.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE NOT READY' /root/p2/ui264.log | cut -c1-600 >> "$OUT"
echo "REGDONE $(date -u +%T)" >> "$OUT"
