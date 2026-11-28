#!/bin/bash
# TEST-ONLY JLive Command tracking browser walk: fresh bridge (tests/jl_bridge242.py, 127.0.0.1:8785, disposable DB, collector mocked), the walk, bridge stopped.
# Use: bash /root/p2/solo.sh bash /root/p2/jl_ui.sh [desk returning mob]  -> /root/p2/ui242.log, screenshots /app/.screenshots/ui242
cd /app/backend || exit 1
pkill -INT -f tests/jl_bridge242.py 2>/dev/null; sleep 2
rm -rf /tmp/uibridge242 && mkdir -p /tmp/uibridge242
python -u tests/jl_bridge242.py 900 > /root/p2/bridge242.log 2>&1 &
for i in $(seq 1 60); do sleep 3; grep -q READY /root/p2/bridge242.log && break; done
grep -q READY /root/p2/bridge242.log || { echo "BRIDGE FAILED" > /root/p2/ui242.log; tail -n 30 /root/p2/bridge242.log >> /root/p2/ui242.log; exit 1; }
timeout 600 python -u tests/ui_jl242.py ${@:-desk returning staff mob} > /root/p2/ui242.log 2>&1
pkill -INT -f tests/jl_bridge242.py
for i in $(seq 1 20); do sleep 2; grep -q dropped /root/p2/bridge242.log && break; done
