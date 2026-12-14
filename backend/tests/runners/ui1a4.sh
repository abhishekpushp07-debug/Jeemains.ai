#!/bin/bash
# TEST-ONLY pocket 1A.4 (4 Dec): the older browser walks that open the player on JEE Main papers run again now that a never-saved
# Solution switch counts as Everyone, plus the chapter-wise walk and the Solution walk. Each runner starts its own isolated bridge.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/ui1a4.sh > /root/p2/ui1a4.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/ui1a4.log; : > "$OUT"
run() {   # runner, its log
  echo "=== $1 $(date -u +%T)" >> "$OUT"
  : > "$2"
  timeout 1500 bash "tests/runners/$1.sh" > "/root/p2/ui1a4_$1.out" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "$2" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "$2" | cut -c1-400 >> "$OUT"
}
run attempt_ui /root/p2/ui264.log
run choice_ui /root/p2/ui229.log
run mf_ui /root/p2/ui240.log
run hc_ui /root/p2/ui277.log
run hc_ui_cw321 /root/p2/ui321.log
run t200_ui /root/p2/ui306.log
run sol_ui328 /root/p2/ui328.log
echo "UIDONE $(date -u +%T)" >> "$OUT"
