#!/bin/bash
# TEST-ONLY (6 Dec 2026): one fresh bridge (a signed-in student, disposable DB), the header's Rapid Fire walked at 767-1024 px on laptops,
# iPads (WebKit), Android tablets and sideways Android phones; then the bridge is stopped (it drops only its own test DB).
# Use: cd /app/backend && bash tests/runners/rapid_mid_ui.sh
cd /app/backend || exit 1
export BRIDGE_OUT=/tmp/uibridge_rf_mid BRIDGE_PORT=8789 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers
LOG=/root/p2/rfmid.log BLOG=/root/p2/bridge_rf_mid.log
rm -rf "$BRIDGE_OUT"; mkdir -p "$BRIDGE_OUT"
: > "$LOG"
setsid nohup python tests/analysis_bridge196.py 900 > "$BLOG" 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" "$BLOG" && break; pgrep -f "tests/analysis_bridge196.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" "$BLOG"; then
  python tests/ui_rapid_mid.py > "$LOG" 2>&1
  echo "UI exit $?" >> "$LOG"
else
  echo "BRIDGE NOT READY" > "$LOG"
fi
pkill -INT -f "tests/analysis_bridge196.py"
for i in $(seq 1 60); do pgrep -f "tests/analysis_bridge196.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/analysis_bridge196.py > /dev/null && echo yes || echo no)" >> "$LOG"
