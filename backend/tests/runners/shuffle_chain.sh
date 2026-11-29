#!/bin/bash
# TEST-ONLY Student Choice "Random sawaal" chain, strictly one at a time: the new suite, the older Student Choice and Misfire
# Mock suites it stands beside, the QA-cleanup audit, then the new browser walk and the older Student Choice walk.
# Use: setsid nohup bash tests/runners/solo.sh bash tests/runners/shuffle_chain.sh > /root/p2/sh_chain.out 2>&1 < /dev/null &   -> /root/p2/sh_chain.log (CHAINDONE)
cd /app/backend || exit 1
mkdir -p /root/p2
OUT=/root/p2/sh_chain.log
: > "$OUT"
for t in choice_shuffle_iso269 choice_shuffle_adv_t1_270 choice_iso229 choice_adversarial_t1_232 misfire_iso240 misfire_adv_t1_241 db_audit_iso194 "$@"; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 420 python -u "tests/$t.py" > "/root/p2/sh_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/sh_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/sh_$t.log" | cut -c1-600 >> "$OUT"
done
bash tests/runners/shuffle_ui.sh desk mob only
echo "=== ui269 :: $(grep -E '^TOTAL' /root/p2/ui269.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE NOT READY' /root/p2/ui269.log | cut -c1-600 >> "$OUT"
bash tests/runners/choice_ui.sh desk mob
echo "=== ui229 :: $(grep -E '^TOTAL' /root/p2/ui229.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE NOT READY' /root/p2/ui229.log | cut -c1-600 >> "$OUT"
echo "CHAINDONE $(date -u +%T)" >> "$OUT"
