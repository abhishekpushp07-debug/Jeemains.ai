#!/bin/bash
# TEST-ONLY charan 8: one fresh bridge, the browser walk on it, then the bridge is stopped (its isolated test DB is kept and written down).
cd /app/backend || exit 1
rm -rf /root/p2/uibridge278; mkdir -p /root/p2/uibridge278
: > /root/p2/ui278_t1.log
setsid nohup python tests/changed_bridge278.py 1200 > /root/p2/bridge278.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge278.log && break; pgrep -f "tests/changed_bridge278.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge278.log; then
  python tests/ui_changed_adv_t1_278.py desk mob > /root/p2/ui278_t1.log 2>&1
  echo "UI exit $?" >> /root/p2/ui278_t1.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui278_t1.log
fi
pkill -INT -f "tests/changed_bridge278.py"
for i in $(seq 1 60); do pgrep -f "tests/changed_bridge278.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/changed_bridge278.py > /dev/null && echo yes || echo no)" >> /root/p2/ui278_t1.log
