#!/bin/bash
# TEST-ONLY chapter-wise time: one fresh bridge, the browser walk on it, then the bridge is stopped (it drops only its own disposable test DB).
cd /app/backend || exit 1
rm -rf /tmp/uibridge244; mkdir -p /tmp/uibridge244
: > /root/p2/ui244.log
setsid nohup python tests/chapter_time_bridge244.py 900 > /root/p2/bridge244.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge244.log && break; pgrep -f "tests/chapter_time_bridge244.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge244.log; then
  python tests/ui_chapter_time244.py "$@" > /root/p2/ui244.log 2>&1
  echo "UI exit $?" >> /root/p2/ui244.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui244.log
fi
pkill -INT -f "tests/chapter_time_bridge244.py"
for i in $(seq 1 60); do pgrep -f "tests/chapter_time_bridge244.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/chapter_time_bridge244.py > /dev/null && echo yes || echo no)" >> /root/p2/ui244.log
