#!/bin/bash
# TEST-ONLY 5 Dec (owner: 2025 / 2026 PYQs are our database, never real papers): the Matched suites and walks after the guard, the
# 15-minute set-aside and the menu change. One at a time, each on its own disposable DB, scripted AI (no paid call).
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/m_pyqdb.sh > /root/p2/m_pyqdb.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/m_pyqdb.log; : > "$OUT"
for t in matched_intake_iso266 matched_intake_adv_t1_267 matched_pairs_iso268 matched_iso246 matched_held_iso301 matched_machine_iso280 \
         matched_students_iso290 bank327 abhyaas1c4 abhyaas_adv_t1_1e; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 900 python -u "tests/$t.py" > "/root/p2/m_pyqdb_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/m_pyqdb_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/m_pyqdb_$t.log" | cut -c1-500 >> "$OUT"
done
for r in matched_ui:ui246 intake_ui:ui266 machine_ui:ui280 held_ui302:ui302 abh_ui1c5:ui1c5 jan_ui_p9:jan_p9; do
  n=${r%%:*}; l=${r##*:}
  echo "=== $n $(date -u +%T)" >> "$OUT"
  timeout 1500 bash "tests/runners/$n.sh" > "/root/p2/m_pyqdb_$n.out" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|BRIDGE NOT READY' "/root/p2/$l.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/$l.log" | cut -c1-400 >> "$OUT"
done
echo "CHAIN DONE $(date -u +%T)" >> "$OUT"
