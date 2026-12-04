#!/bin/bash
# TEST-ONLY iteration 328: one fresh bridge (tests/sol_bridge328.py), the Solution / Mere mocks / Matched owner walk on it, then the bridge
# is stopped (its test DB is kept). Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/sol_ui328.sh > /root/p2/ui328.out 2>&1 < /dev/null &
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge328
: > /root/p2/ui328.log
setsid nohup python tests/sol_bridge328.py 1500 > /root/p2/bridge328.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge328.log && break; pgrep -f "tests/sol_bridge328.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge328.log; then
  python tests/ui_sol328.py > /root/p2/ui328.log 2>&1
  echo "UI exit $?" >> /root/p2/ui328.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui328.log
fi
pkill -INT -f "tests/sol_bridge328.py"
for i in $(seq 1 60); do pgrep -f "tests/sol_bridge328.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/sol_bridge328.py > /dev/null && echo yes || echo no)" >> /root/p2/ui328.log
