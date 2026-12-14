#!/bin/bash
# TEST-ONLY Misfire Mock browser walk: fresh bridge (tests/misfire_bridge240.py, 127.0.0.1:8784, disposable DB), the walk, bridge stopped.
# Use: bash /root/p2/solo.sh bash /root/p2/mf_ui.sh [desk admin mob]  -> /root/p2/ui240.log, screenshots /app/.screenshots/ui240
cd /app/backend || exit 1
pkill -INT -f tests/misfire_bridge240.py 2>/dev/null; sleep 2
rm -rf /tmp/uibridge240 && mkdir -p /tmp/uibridge240
python -u tests/misfire_bridge240.py 1200 > /root/p2/bridge240.log 2>&1 &
for i in $(seq 1 60); do sleep 3; grep -q READY /root/p2/bridge240.log && break; done
grep -q READY /root/p2/bridge240.log || { echo "BRIDGE FAILED" > /root/p2/ui240.log; tail -n 30 /root/p2/bridge240.log >> /root/p2/ui240.log; exit 1; }
timeout 600 python -u tests/ui_misfire240.py ${@:-desk admin mob extra} > /root/p2/ui240.log 2>&1
pkill -INT -f tests/misfire_bridge240.py
for i in $(seq 1 20); do sleep 2; grep -q dropped /root/p2/bridge240.log && break; done
