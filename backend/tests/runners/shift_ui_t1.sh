#!/bin/bash
# TEST-ONLY T1 charan 9: one fresh bridge, the T1 browser walk on it, then the bridge is stopped (its isolated test DB is kept and written down).
cd /app/backend || exit 1
rm -rf /root/p2/uibridge279; mkdir -p /root/p2/uibridge279
: > /root/p2/ui279t1.log
setsid nohup python tests/shift_bridge279.py 1200 > /root/p2/bridge279.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge279.log && break; pgrep -f "tests/shift_bridge279.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge279.log; then
  python tests/ui_shift_adv_t1_279.py > /root/p2/ui279t1.log 2>&1
  echo "UI exit $?" >> /root/p2/ui279t1.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui279t1.log
fi
pkill -INT -f "tests/shift_bridge279.py"
for i in $(seq 1 60); do pgrep -f "tests/shift_bridge279.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/shift_bridge279.py > /dev/null && echo yes || echo no)" >> /root/p2/ui279t1.log
