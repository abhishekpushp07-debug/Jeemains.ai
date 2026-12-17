#!/bin/bash
# TEST-ONLY Phase 103b U: JeeLive-profile suites on this tree vs the 103e-closed tree (/root/p2/wt105A); prints one result line per suite per tree.
MAIN="exam_pack_check.py master_jee_series_iso181.py t200_jee_same_iso66.py witcircle_feed_iso83.py"
PYT="test_iter116_jee_attempt_flow_isolated.py test_iter121_jee_transfer_isolated.py test_iter122_jee_transfer_isolated.py test_iter123_jee_lock_guard_isolated.py"
for T in /root/p2/wt105A/backend /app/backend; do
  cd "$T" || exit 1
  for s in $MAIN; do r=$(timeout 900 python tests/jee_site_run.py tests/$s 2>&1 | grep -aE "TOTAL|passed|failed" | tail -1); echo "$T $s :: $r"; done
  for s in $PYT; do r=$(timeout 900 python tests/jee_pytest_run.py tests/$s 2>&1 | grep -aE "passed|failed|error" | tail -1); echo "$T $s :: $r"; done
done
