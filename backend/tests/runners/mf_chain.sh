#!/bin/bash
# TEST-ONLY Misfire Mock chain, strictly one at a time: the Misfire Mock suite, Student Choice suites, QA-cleanup audit, then the browser walk.
# Use: setsid nohup bash /root/p2/solo.sh bash /root/p2/mf_chain.sh > /root/p2/mf_chain.out 2>&1 < /dev/null &   -> /root/p2/mf_chain.log (CHAINDONE)
cd /app/backend || exit 1
OUT=/root/p2/mf_chain.log
: > "$OUT"
for t in misfire_iso240 misfire_adv_t1_241 choice_iso229 choice_adversarial_t1_232 db_audit_iso194 "$@"; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 420 python -u "tests/$t.py" > "/root/p2/mf_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/mf_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/mf_$t.log" | cut -c1-600 >> "$OUT"
done
bash /root/p2/mf_ui.sh desk admin mob extra
echo "=== ui :: $(grep -E '^TOTAL' /root/p2/ui240.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE FAILED' /root/p2/ui240.log | cut -c1-600 >> "$OUT"
echo "CHAINDONE $(date -u +%T)" >> "$OUT"
