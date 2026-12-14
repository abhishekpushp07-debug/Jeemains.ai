#!/bin/bash
# TEST-ONLY (6 Dec 2026): one fresh sol_bridge328 (isolated test DB), the website's main journeys walked in Safari's engine (WebKit) on
# iPhone 15, iPhone SE, a new iPad and Mac Safari; then the bridge is stopped and THIS run's test DB is dropped (that bridge keeps it).
# Use: cd /app/backend && bash tests/runners/ios_journeys_ui.sh
cd /app/backend || exit 1
export BRIDGE_OUT=/root/p2/uibridge328 BRIDGE_PORT=8806 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers
LOG=/root/p2/iosj.log BLOG=/root/p2/bridge_iosj.log
mkdir -p "$BRIDGE_OUT"; rm -f "$BRIDGE_OUT/bridge.json"
: > "$LOG"
setsid nohup python tests/sol_bridge328.py 1500 > "$BLOG" 2>&1 < /dev/null &
for i in $(seq 1 600); do grep -q "^READY" "$BLOG" && break; pgrep -f "tests/sol_bridge328.py" > /dev/null || break; sleep 1; done
if grep -q "^READY" "$BLOG"; then
  python tests/ui_ios_journeys.py > "$LOG" 2>&1
  echo "UI exit $?" >> "$LOG"
else
  echo "BRIDGE NOT READY" > "$LOG"
fi
pkill -INT -f "tests/sol_bridge328.py"
for i in $(seq 1 60); do pgrep -f "tests/sol_bridge328.py" > /dev/null || break; sleep 1; done
DB=$(grep -o "^READY tejas_isolated_[a-z0-9_]*" "$BLOG" | cut -d' ' -f2)
python3 - "$DB" >> "$LOG" 2>&1 <<'EOF'
import asyncio, os, sys
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import dotenv_values
name = sys.argv[1] if len(sys.argv) > 1 else ''
async def m():
    if not name.startswith('tejas_isolated_'):
        print('no test DB to drop'); return
    c = AsyncIOMotorClient(os.environ.get('MONGO_URL') or dotenv_values('/app/backend/.env')['MONGO_URL'])
    await c.drop_database(name); print('dropped', name, 'still there:', name in await c.list_database_names())
asyncio.run(m())
EOF
echo "UIDONE $(date -u +%T) bridge alive: $(pgrep -f tests/sol_bridge328.py > /dev/null && echo yes || echo no)" >> "$LOG"
