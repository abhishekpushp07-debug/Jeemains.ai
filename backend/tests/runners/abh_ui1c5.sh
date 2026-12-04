#!/bin/bash
# TEST-ONLY pocket 1C.5 (4 Dec): one fresh bridge (tests/abh_bridge1c5.py), the Yaad cost / Abhyaas owner walk on it, then the bridge is
# stopped (its test DB is kept). Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/abh_ui1c5.sh > /root/p2/ui1c5.out 2>&1 < /dev/null &
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge1c5
: > /root/p2/ui1c5.log
setsid nohup python tests/abh_bridge1c5.py 900 > /root/p2/bridge1c5.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge1c5.log && break; pgrep -f "tests/abh_bridge1c5.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge1c5.log; then
  python tests/ui_abh1c5.py > /root/p2/ui1c5.log 2>&1
  echo "UI exit $?" >> /root/p2/ui1c5.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui1c5.log
fi
pkill -INT -f "tests/abh_bridge1c5.py"
for i in $(seq 1 60); do pgrep -f "tests/abh_bridge1c5.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/abh_bridge1c5.py > /dev/null && echo yes || echo no)" >> /root/p2/ui1c5.log
