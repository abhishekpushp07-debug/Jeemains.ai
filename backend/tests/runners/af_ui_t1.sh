#!/bin/bash
# TEST-ONLY T1 App-first guard probe: one fresh bridge (isolated DB, left in place), the walk on it, then the bridge is stopped.
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/af_ui.sh [android tablet signed owner apple desk off]   -> /root/p2/ui314_t1.log (UIDONE)
cd /app/backend || exit 1
rm -rf /tmp/uibridge314; mkdir -p /tmp/uibridge314 /root/p2
: > /root/p2/ui314_t1.log
setsid nohup python tests/af_bridge314.py 900 > /root/p2/bridge314.log 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" /root/p2/bridge314.log && break; pgrep -f "tests/af_bridge314.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge314.log; then
  python tests/ui_af314_t1.py > /root/p2/ui314_t1.log 2>&1
  echo "UI exit $?" >> /root/p2/ui314_t1.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui314_t1.log
fi
pkill -INT -f "tests/af_bridge314.py"
for i in $(seq 1 60); do pgrep -f "tests/af_bridge314.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/af_bridge314.py > /dev/null && echo yes || echo no)" >> /root/p2/ui314_t1.log
