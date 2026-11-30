#!/bin/bash
# TEST-ONLY charan 5: one fresh bridge (tests/chapter_bridge275.py), the browser walk on it, then the bridge is stopped (its test DB is kept).
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge275
: > /root/p2/ui275.log
setsid nohup python tests/chapter_bridge275.py 1200 > /root/p2/bridge275.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge275.log && break; pgrep -f "tests/chapter_bridge275.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge275.log; then
  python tests/ui_chapter275.py desk mob > /root/p2/ui275.log 2>&1
  echo "UI exit $?" >> /root/p2/ui275.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui275.log
fi
pkill -INT -f "tests/chapter_bridge275.py"
for i in $(seq 1 60); do pgrep -f "tests/chapter_bridge275.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/chapter_bridge275.py > /dev/null && echo yes || echo no)" >> /root/p2/ui275.log
