#!/bin/bash
# TEST-ONLY (T1 iteration 252): run the requested isolated suites one after another under solo.sh's lock.
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/t1_chain303.sh
cd /app/backend || exit 1
for t in matched_held_iso301 matched_held_adv_t1_302 book_publishing_iso170 book_publishing_ext170 book_publishing_rules_iso170 book_reader_regressions178 chapters_iso182; do
  echo "=== $t $(date -u +%T)"
  python -u tests/$t.py > /tmp/t1_$t.log 2>&1
  echo "exit $? : $(grep -E 'TOTAL|passed|PASS [0-9]+' /tmp/t1_$t.log | tail -2 | tr '\n' ' ') FAILS=$(grep -c '^FAIL' /tmp/t1_$t.log)"
done
echo "=== held_ui302 $(date -u +%T)"; bash tests/runners/held_ui302.sh; echo "ui: $(grep -E "TOTAL|passed|UI exit|UIDONE" /root/p2/ui302.log | tail -3 | tr "\n" " ") FAILS=$(grep -c "^FAIL" /root/p2/ui302.log)"
echo "=== CHAIN DONE $(date -u +%T)"
