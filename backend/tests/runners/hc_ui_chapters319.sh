#!/bin/bash
# TEST-ONLY iteration 319: one fresh bridge (tests/hc_bridge277.py), the HC chapters/switch/sheet browser walk on it, then the bridge is stopped (its test DB is kept).
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge277
: > /root/p2/ui319.log
setsid nohup python tests/hc_bridge277.py 1200 > /root/p2/bridge277.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge277.log && break; pgrep -f "tests/hc_bridge277.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge277.log; then
  python tests/ui_hc_chapters319.py > /root/p2/ui319.log 2>&1
  echo "UI exit $?" >> /root/p2/ui319.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui319.log
fi
pkill -INT -f "tests/hc_bridge277.py"
for i in $(seq 1 60); do pgrep -f "tests/hc_bridge277.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/hc_bridge277.py > /dev/null && echo yes || echo no)" >> /root/p2/ui319.log
