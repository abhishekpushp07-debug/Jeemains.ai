#!/bin/bash
# TEST-ONLY T1 iteration 321: one fresh bridge (tests/hc_bridge_t1_321.py), the T1 chapter-wise exploration walk, then the bridge is stopped (its test DB is kept).
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge277
: > /root/p2/ui321t1.log
setsid nohup python tests/hc_bridge_t1_321.py 1200 > /root/p2/bridge_t1_321.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge_t1_321.log && break; pgrep -f "tests/hc_bridge_t1_321.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge_t1_321.log; then
  python tests/ui_hc_cw_t1_321.py > /root/p2/ui321t1.log 2>&1
  echo "UI exit $?" >> /root/p2/ui321t1.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui321t1.log
fi
pkill -INT -f "tests/hc_bridge_t1_321.py"
for i in $(seq 1 60); do pgrep -f "tests/hc_bridge_t1_321.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/hc_bridge_t1_321.py > /dev/null && echo yes || echo no)" >> /root/p2/ui321t1.log
