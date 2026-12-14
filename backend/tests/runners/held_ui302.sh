#!/bin/bash
# TEST-ONLY Matched machine (charan 10): one fresh bridge, the browser walk on it, then the bridge is stopped (it drops only its own
# disposable test DB).
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/machine_ui.sh [desk] [mob]   -> /root/p2/ui302.log (UIDONE)
cd /app/backend || exit 1
rm -rf /tmp/uibridge302; mkdir -p /tmp/uibridge302 /root/p2
: > /root/p2/ui302.log
setsid nohup python tests/matched_held_bridge302.py 900 > /root/p2/bridge302.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge302.log && break; pgrep -f "tests/matched_held_bridge302.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge302.log; then
  BRIDGE_OUT=/tmp/uibridge302 python tests/ui_matched_held302.py "$@" > /root/p2/ui302.log 2>&1
  echo "UI exit $?" >> /root/p2/ui302.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui302.log
fi
pkill -INT -f "tests/matched_held_bridge302.py"
for i in $(seq 1 60); do pgrep -f "tests/matched_held_bridge302.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/matched_held_bridge302.py > /dev/null && echo yes || echo no)" >> /root/p2/ui302.log
