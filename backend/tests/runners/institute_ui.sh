#!/bin/bash
# TEST-ONLY: one fresh tests/institute_bridge.py (disposable DB), one walk, then the bridge is stopped (it drops only its own DB).
# Use: cd /app/backend && bash tests/runners/institute_ui.sh ui_institute_p1
cd /app/backend || exit 1
WALK=$1
export BRIDGE_OUT=/tmp/instbridge_$WALK BRIDGE_PORT=8791 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers
mkdir -p /root/p2
LOG=/root/p2/$WALK.log BLOG=/root/p2/bridge_$WALK.log
rm -rf "$BRIDGE_OUT"; mkdir -p "$BRIDGE_OUT"
: > "$LOG"
setsid nohup python tests/institute_bridge.py 1500 > "$BLOG" 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" "$BLOG" && break; pgrep -f "tests/institute_bridge.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" "$BLOG"; then
  python tests/$WALK.py > "$LOG" 2>&1
  echo "UI exit $?" >> "$LOG"
else
  echo "BRIDGE NOT READY" > "$LOG"
fi
pkill -INT -f "tests/institute_bridge.py"
for i in $(seq 1 60); do pgrep -f "tests/institute_bridge.py" > /dev/null || break; sleep 1; done
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/institute_bridge.py > /dev/null && echo yes || echo no) $(grep '^dropped' $BLOG)" >> "$LOG"
