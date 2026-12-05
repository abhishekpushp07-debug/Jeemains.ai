#!/bin/bash
# TEST-ONLY JEE Guides (5 Dec): one fresh bridge (tests/guides_bridge.py: one owner + TEST guides in a disposable DB), the browser walk
# tests/ui_guides_g1.py at 390 and 1920 px, then the bridge is stopped (it drops its own test DB).
# Use: cd /app/backend && setsid nohup bash /root/p2/solo.sh bash tests/runners/guides_g1.sh > /root/p2/guides_g1.out 2>&1 < /dev/null &
cd /app/backend || exit 1
export BRIDGE_OUT=/tmp/uibridge_g1 BRIDGE_PORT=8784
rm -rf "$BRIDGE_OUT"; mkdir -p "$BRIDGE_OUT"
: > /root/p2/guides_g1.log
setsid nohup python tests/guides_bridge.py 900 > /root/p2/bridge_g1.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge_g1.log && break; pgrep -f "tests/guides_bridge.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge_g1.log; then
  python tests/ui_guides_g1.py > /root/p2/guides_g1.log 2>&1
  echo "UI exit $?" >> /root/p2/guides_g1.log
else
  echo "BRIDGE NOT READY" > /root/p2/guides_g1.log
fi
pkill -INT -f "tests/guides_bridge.py"
for i in $(seq 1 60); do pgrep -f "tests/guides_bridge.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/guides_bridge.py > /dev/null && echo yes || echo no)" >> /root/p2/guides_g1.log
