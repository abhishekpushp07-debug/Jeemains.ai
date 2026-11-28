#!/bin/bash
# TEST-ONLY Matched: one fresh bridge, the browser walk on it, then the bridge is stopped (it drops only its own disposable test DB).
cd /app/backend || exit 1
rm -rf /tmp/uibridge246; mkdir -p /tmp/uibridge246 /root/p2
: > /root/p2/ui246.log
setsid nohup python tests/matched_bridge246.py 900 > /root/p2/bridge246.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge246.log && break; pgrep -f "tests/matched_bridge246.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge246.log; then
  python tests/ui_matched246.py "$@" > /root/p2/ui246.log 2>&1
  echo "UI exit $?" >> /root/p2/ui246.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui246.log
fi
pkill -INT -f "tests/matched_bridge246.py"
for i in $(seq 1 60); do pgrep -f "tests/matched_bridge246.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/matched_bridge246.py > /dev/null && echo yes || echo no)" >> /root/p2/ui246.log
