#!/bin/bash
# TEST-ONLY 2027 Jan Attempt: one fresh bridge, the browser walk on it, then the bridge is stopped (it drops only its own disposable test DB).
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/attempt_ui.sh   -> /root/p2/ui264.log (UIDONE)
cd /app/backend || exit 1
rm -rf /tmp/uibridge264; mkdir -p /tmp/uibridge264 /root/p2
: > /root/p2/ui264.log
setsid nohup python tests/attempt_bridge264.py 900 > /root/p2/bridge264.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge264.log && break; pgrep -f "tests/attempt_bridge264.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge264.log; then
  python tests/ui_attempt264.py > /root/p2/ui264.log 2>&1
  echo "UI exit $?" >> /root/p2/ui264.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui264.log
fi
pkill -INT -f "tests/attempt_bridge264.py"
for i in $(seq 1 60); do pgrep -f "tests/attempt_bridge264.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/attempt_bridge264.py > /dev/null && echo yes || echo no)" >> /root/p2/ui264.log
