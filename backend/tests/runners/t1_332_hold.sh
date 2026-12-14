#!/bin/bash
# TEST-ONLY (T1, iteration 332): holds ONE fresh analysis_bridge196 (disposable DB) on 127.0.0.1:8783 for $1 seconds (default 1500)
# so several walk scripts can run against it; the bridge drops only its own test DB on exit.
# Use: cd /app/backend && setsid nohup bash tests/runners/solo.sh bash tests/runners/t1_332_hold.sh 1500 > /root/p2/t1_332_hold.out 2>&1 < /dev/null &
cd /app/backend || exit 1
export BRIDGE_OUT=/tmp/uibridge260 BRIDGE_PORT=8783
rm -rf "$BRIDGE_OUT"; mkdir -p "$BRIDGE_OUT"
python tests/analysis_bridge196.py "${1:-1500}" > /root/p2/bridge_t1_332.log 2>&1 < /dev/null
echo "HOLD_DONE $(date -u +%T)"
