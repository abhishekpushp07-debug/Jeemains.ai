#!/bin/bash
# TEST-ONLY Score 200: one fresh bridge (real Bloodline pipeline on an isolated DB), the browser walk on it, then the bridge is stopped
# (it drops only its own disposable test DB).
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/t200_ui.sh [desk] [mob]   -> /root/p2/ui306.log (UIDONE)
cd /app/backend || exit 1
rm -rf /tmp/uibridge306; mkdir -p /tmp/uibridge306 /root/p2
: > /root/p2/ui306.log
setsid nohup python tests/t200_bridge306.py 900 > /root/p2/bridge306.log 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" /root/p2/bridge306.log && break; pgrep -f "tests/t200_bridge306.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge306.log; then
  python tests/ui_t200_306.py "$@" > /root/p2/ui306.log 2>&1
  echo "UI exit $?" >> /root/p2/ui306.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui306.log
fi
pkill -INT -f "tests/t200_bridge306.py"
for i in $(seq 1 60); do pgrep -f "tests/t200_bridge306.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/t200_bridge306.py > /dev/null && echo yes || echo no)" >> /root/p2/ui306.log
