#!/bin/bash
# TEST-ONLY iteration 304: one fresh bridge (tests/tags_bridge304.py), the browser walk on it, then the bridge is stopped (its test DB is kept).
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge304
: > /root/p2/ui304.log
setsid nohup python tests/tags_bridge304.py 1200 > /root/p2/bridge304.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge304.log && break; pgrep -f "tests/tags_bridge304.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge304.log; then
  python tests/ui_tags304.py desk mob > /root/p2/ui304.log 2>&1
  echo "UI exit $?" >> /root/p2/ui304.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui304.log
fi
pkill -INT -f "tests/tags_bridge304.py"
for i in $(seq 1 60); do pgrep -f "tests/tags_bridge304.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/tags_bridge304.py > /dev/null && echo yes || echo no)" >> /root/p2/ui304.log
