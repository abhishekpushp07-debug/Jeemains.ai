#!/bin/bash
# TEST-ONLY (NeetLive Phase 4): one fresh tests/signin_bridge.py (disposable DB), then the given script(s), then the bridge is stopped (drops its own DB).
# Use: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/bridge_run.sh scripts/neetlive/before_pictures.py [more.py]
cd /app/backend || exit 1
export BRIDGE_OUT=/tmp/uibridge_p4 BRIDGE_PORT=8791 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND
BLOG=/root/p2/bridge_p4.log
rm -rf "$BRIDGE_OUT"; mkdir -p "$BRIDGE_OUT"
setsid nohup python tests/signin_bridge.py 3000 > "$BLOG" 2>&1 < /dev/null &
for i in $(seq 1 420); do grep -q "^READY" "$BLOG" && break; sleep 1; done
export BRIDGE_DB=$(grep "^READY" "$BLOG" | awk '{print $2}')
echo "BRIDGE $BRIDGE_DB"
for s in "$@"; do echo "=== $s $(date -u +%T)"; python -u "/app/$s"; echo "exit $?"; done
pkill -INT -f "tests/signin_bridge.py 3000"
for i in $(seq 1 60); do pgrep -f "tests/signin_bridge.py 3000" > /dev/null || break; sleep 1; done
grep "^dropped" "$BLOG"
