#!/bin/bash
# TEST-ONLY charan 4: one fresh bridge (tests/series_bridge272.py), the browser walk on it, then the bridge is stopped (its test DB is kept).
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge272
: > /root/p2/ui274.log
setsid nohup python tests/series_bridge272.py 1200 > /root/p2/bridge272.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge272.log && break; pgrep -f "tests/series_bridge272.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge272.log; then
  python tests/ui_mission274.py desk mob > /root/p2/ui274.log 2>&1
  echo "UI exit $?" >> /root/p2/ui274.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui274.log
fi
pkill -INT -f "tests/series_bridge272.py"
for i in $(seq 1 60); do pgrep -f "tests/series_bridge272.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/series_bridge272.py > /dev/null && echo yes || echo no)" >> /root/p2/ui274.log
