#!/bin/bash
# TEST-ONLY Student Choice "Random sawaal": one fresh bridge, the browser walk on it, then the bridge is stopped
# (it removes only its own disposable test DB).
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/shuffle_ui.sh [desk] [mob] [only]   -> /root/p2/ui269.log (UIDONE)
cd /app/backend || exit 1
rm -rf /tmp/uibridge269; mkdir -p /tmp/uibridge269 /root/p2
: > /root/p2/ui269.log
setsid nohup python tests/choice_shuffle_bridge269.py 900 > /root/p2/bridge269.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge269.log && break; pgrep -f "tests/choice_shuffle_bridge269.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge269.log; then
  python tests/ui_choice_shuffle269.py "$@" > /root/p2/ui269.log 2>&1
  echo "UI exit $?" >> /root/p2/ui269.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui269.log
fi
pkill -INT -f "tests/choice_shuffle_bridge269.py"
for i in $(seq 1 60); do pgrep -f "tests/choice_shuffle_bridge269.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/choice_shuffle_bridge269.py > /dev/null && echo yes || echo no)" >> /root/p2/ui269.log
