#!/bin/bash
# TEST-ONLY D0 (5 Dec): one fresh bridge (tests/analysis_bridge196.py: a signed-in student in a disposable DB), the picture-only walk
# tests/ui_look_d0.py at 390 px, then the bridge is stopped (it drops only its own disposable test DB).
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/look_d0.sh > /root/p2/look_d0.out 2>&1 < /dev/null &
cd /app/backend || exit 1
export BRIDGE_OUT=/tmp/uibridge260 BRIDGE_PORT=8783
rm -rf "$BRIDGE_OUT"; mkdir -p "$BRIDGE_OUT"
: > /root/p2/look_d0.log
setsid nohup python tests/analysis_bridge196.py 900 > /root/p2/bridge_d0.log 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" /root/p2/bridge_d0.log && break; pgrep -f "tests/analysis_bridge196.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge_d0.log; then
  python "${LOOK_SCRIPT:-tests/ui_look_d0.py}" > /root/p2/look_d0.log 2>&1
  echo "UI exit $?" >> /root/p2/look_d0.log
else
  echo "BRIDGE NOT READY" > /root/p2/look_d0.log
fi
pkill -INT -f "tests/analysis_bridge196.py"
for i in $(seq 1 60); do pgrep -f "tests/analysis_bridge196.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/analysis_bridge196.py > /dev/null && echo yes || echo no)" >> /root/p2/look_d0.log
