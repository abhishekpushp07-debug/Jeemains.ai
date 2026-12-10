#!/bin/bash
# TEST-ONLY (NeetLive Phase 22): one fresh tests/neet_bridge22.py (disposable NEET DB), then the given script(s), then the bridge is stopped (drops its own DB).
# Use: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/p22_walk.py
cd /app/backend || exit 1
export BRIDGE_OUT=/tmp/neetbridge22 BRIDGE_PORT=8792 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND
BLOG=/root/p2/neet_bridge22.log
rm -rf "$BRIDGE_OUT"; mkdir -p "$BRIDGE_OUT"
setsid nohup python tests/neet_bridge22.py 1500 > "$BLOG" 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" "$BLOG" && break; sleep 1; done
export BRIDGE_DB=$(grep "^READY" "$BLOG" | awk '{print $2}')
echo "BRIDGE $BRIDGE_DB"
for s in "$@"; do echo "=== $s $(date -u +%T)"; python -u "/app/$s"; echo "exit $?"; done
pkill -INT -f "tests/neet_bridge22.py 1500"
for i in $(seq 1 60); do pgrep -f "tests/neet_bridge22.py 1500" > /dev/null || break; sleep 1; done
grep "^dropped" "$BLOG"
