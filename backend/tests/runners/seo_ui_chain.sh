#!/bin/bash
# TEST-ONLY plan12 phase 8 (5 Dec): seo2.pdf acceptance 5 on the front end after the SEO pages: Rapid Fire, App-first (Android doors),
# login / signup / account, the series page and the 2027 attempt walk, one after another, each on its own fresh bridge and disposable DB.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/seo_ui_chain.sh > /root/p2/seo_ui.out 2>&1 < /dev/null &
cd /app/backend || exit 1
OUT=/root/p2/seo_ui.log; : > "$OUT"
for r in rapid_ui:ui260 af_ui:ui314 account_ui:ui273 series_ui:ui272 attempt_ui:ui264; do
  n=${r%%:*}; l=${r##*:}
  echo "=== $n $(date -u +%T)" >> "$OUT"
  timeout 1500 bash "tests/runners/$n.sh" > "/root/p2/seo_ui_$n.out" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/$l.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/$l.log" | cut -c1-400 >> "$OUT"
done
echo "CHAIN DONE $(date -u +%T)" >> "$OUT"
