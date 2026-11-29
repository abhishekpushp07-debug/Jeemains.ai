#!/bin/bash
# TEST-ONLY Matched count v2, pocket 1 (named pairs with %): one fresh bridge (the Pocket 4 one), the browser walk on it, then the
# bridge is stopped (it drops only its own disposable test DB).
# Use: cd /app/backend && bash tests/runners/solo.sh bash tests/runners/pairs_ui.sh [desk] [mob]   -> /root/p2/ui268.log (UIDONE)
cd /app/backend || exit 1
rm -rf /tmp/uibridge266; mkdir -p /tmp/uibridge266 /root/p2
: > /root/p2/ui268.log
setsid nohup python tests/matched_intake_bridge266.py 900 > /root/p2/bridge266.log 2>&1 < /dev/null &
for i in $(seq 1 300); do grep -q "^READY" /root/p2/bridge266.log && break; pgrep -f "tests/matched_intake_bridge266.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" /root/p2/bridge266.log; then
  python tests/ui_matched_pairs268.py "$@" > /root/p2/ui268.log 2>&1
  echo "UI exit $?" >> /root/p2/ui268.log
else
  echo "BRIDGE NOT READY" > /root/p2/ui268.log
fi
pkill -INT -f "tests/matched_intake_bridge266.py"
for i in $(seq 1 60); do pgrep -f "tests/matched_intake_bridge266.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/matched_intake_bridge266.py > /dev/null && echo yes || echo no)" >> /root/p2/ui268.log
