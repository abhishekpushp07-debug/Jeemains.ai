#!/bin/bash
# TEST-ONLY iteration 305: one fresh bridge (tests/pockets_bridge305.py on 127.0.0.1:8805), the given browser walk on it, then the bridge
# is stopped (its test DB is kept). Run under the lock: bash tests/runners/solo.sh bash tests/runners/pockets_ui305.sh tests/<walk>.py [args]
cd /app/backend || exit 1
mkdir -p /root/p2/uibridge305
: > /root/p2/ui305.log
setsid nohup python tests/pockets_bridge305.py 1500 > /root/p2/bridge305.log 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" /root/p2/bridge305.log && break; pgrep -f "tests/pockets_bridge305.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge305.log; then
  BRIDGE_OUT=/root/p2/uibridge305 BRIDGE_PORT=8805 python "$@" > /root/p2/ui305.log 2>&1
  echo "UI exit $?" >> /root/p2/ui305.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui305.log
fi
pkill -INT -f "tests/pockets_bridge305.py"
for i in $(seq 1 60); do pgrep -f "tests/pockets_bridge305.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/pockets_bridge305.py > /dev/null && echo yes || echo no)" >> /root/p2/ui305.log
