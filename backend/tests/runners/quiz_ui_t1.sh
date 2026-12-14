#!/bin/bash
# TEST-ONLY quiz button: one fresh bridge (an upcoming AITS day on an isolated DB), the browser walk on it, then the bridge is stopped
# (it drops only its own disposable test DB).
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/quiz_ui_t1.sh -> /root/p2/ui313_t1.log
cd /app/backend || exit 1
rm -rf /tmp/uibridge309; mkdir -p /tmp/uibridge309 /root/p2
: > /root/p2/ui313_t1.log
setsid nohup python tests/tp_bridge309.py 900 > /root/p2/bridge309.log 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" /root/p2/bridge309.log && break; pgrep -f "tests/tp_bridge309.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge309.log; then
  python tests/ui_quiz_t1_313.py "$@" > /root/p2/ui313_t1.log 2>&1
  echo "UI exit $?" >> /root/p2/ui313_t1.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui313_t1.log
fi
pkill -INT -f "tests/tp_bridge309.py"
for i in $(seq 1 60); do pgrep -f "tests/tp_bridge309.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/tp_bridge309.py > /dev/null && echo yes || echo no)" >> /root/p2/ui313_t1.log
