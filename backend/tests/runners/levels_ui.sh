#!/bin/bash
# TEST-ONLY charan 1e: one fresh bridge (tests/levels_bridge271.py), the browser walk on it, then the bridge is stopped (its test DB is kept).
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge271
: > /root/p2/ui271.log
setsid nohup python tests/levels_bridge271.py 1200 > /root/p2/bridge271.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge271.log && break; pgrep -f "tests/levels_bridge271.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge271.log; then
  python tests/ui_levels271.py desk mob > /root/p2/ui271.log 2>&1
  echo "UI exit $?" >> /root/p2/ui271.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui271.log
fi
pkill -INT -f "tests/levels_bridge271.py"
for i in $(seq 1 60); do pgrep -f "tests/levels_bridge271.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/levels_bridge271.py > /dev/null && echo yes || echo no)" >> /root/p2/ui271.log
