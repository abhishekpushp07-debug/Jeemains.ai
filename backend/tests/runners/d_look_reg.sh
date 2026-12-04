#!/bin/bash
# TEST-ONLY D-look regression (5 Dec): the app-look pockets touched My Tests, the analysis report card, the Home Misfire card.
# One fresh tests/analysis_bridge196.py (a signed-in student in a disposable DB, 127.0.0.1:8773), then on it: the Analysis 2.0
# walk (mobile + desktop), the Home Misfire / student walk and the Misfire empty states; the bridge is stopped (it drops only its
# own test DB). Then the account / Profile walk on its own bridge (account_ui.sh). No paid AI, nothing written to the preview DB.
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/d_look_reg.sh   -> /root/p2/d_look_reg.log (DREG_DONE)
cd /app/backend || exit 1
unset BRIDGE_OUT BRIDGE_PORT
LOG=/root/p2/d_look_reg.log; : > "$LOG"
rm -rf /tmp/uibridge196; mkdir -p /tmp/uibridge196
setsid nohup python tests/analysis_bridge196.py 1500 > /root/p2/bridge196_d.log 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" /root/p2/bridge196_d.log && break; pgrep -f "tests/analysis_bridge196.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge196_d.log; then
  for run in "ui_analysis2_t1.py mobile" "ui_analysis2_t1.py desktop" "ui_student217.py" "ui_misfire_empty217.py"; do
    echo "=== $run" >> "$LOG"
    PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python tests/$run >> "$LOG" 2>&1
    echo "=== exit $? ($run)" >> "$LOG"
  done
else
  echo "BRIDGE 196 NOT READY" >> "$LOG"
fi
pkill -INT -f "tests/analysis_bridge196.py"
for i in $(seq 1 60); do pgrep -f "tests/analysis_bridge196.py" > /dev/null || break; sleep 1; done
echo "=== account_ui.sh" >> "$LOG"
bash tests/runners/account_ui.sh desk mob
cat /root/p2/ui273.log >> "$LOG"
echo "DREG_DONE $(date -u +%T) bridge196 alive: $(pgrep -f tests/analysis_bridge196.py > /dev/null && echo yes || echo no)" >> "$LOG"
