#!/bin/bash
# TEST-ONLY (7 Dec 2026): SEO PYQ fixture build + walks in one go. Bridge (isolated DB, dropped at the end) on 8791, same-origin static
# server on 8792 -> 8791, a production build of the current frontend in /root/p2/rffe made against 8792, then the given test commands.
# Usage: bash tests/runners/seo_pyq_build_walk.sh "<cmd1>" "<cmd2>" ...   (each cmd runs from /app/backend; BASE and BUILD are exported)
set -u
export PLAYWRIGHT_BROWSERS_PATH=/pw-browsers BASE=http://127.0.0.1:8792 BUILD=/root/p2/rffe/build
cd /app/backend
BRIDGE_PORT=8791 python tests/seo_pyq_bridge.py 1500 > /root/p2/seo_bridge.log 2>&1 &
BP=$!
for i in $(seq 1 60); do grep -q READY /root/p2/seo_bridge.log && break; sleep 2; done
grep READY /root/p2/seo_bridge.log || { echo "bridge not ready"; kill -INT $BP; exit 1; }
python3 /root/p2/pyq_static.py /root/p2/rffe/build 8792 8791 > /root/p2/pyq_static.log 2>&1 &
SP=$!
rsync -a --delete /app/frontend/src/ /root/p2/rffe/src/ && rsync -a --delete /app/frontend/public/ /root/p2/rffe/public/ \
  && rsync -a --delete /app/frontend/scripts/ /root/p2/rffe/scripts/ && cp /app/frontend/package.json /app/frontend/craco.config.js /root/p2/rffe/
(cd /root/p2/rffe && REACT_APP_BACKEND_URL=$BASE yarn build > /root/p2/seo/build_walk.log 2>&1)
echo "BUILD exit $? :: $(grep 'prerender:' /root/p2/seo/build_walk.log)"
for c in "$@"; do echo "=== $c"; timeout 280 bash -c "$c" 2>&1 | grep -v '^PASS' | tail -12; done
kill $SP; kill -INT $BP; wait $BP 2>/dev/null
tail -1 /root/p2/seo_bridge.log
