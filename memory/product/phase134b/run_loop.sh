#!/bin/bash
# P134b writer: one chapter per fresh process (the LLM client leaks threads inside one long process), niced, memory-capped.
# Stops when status.json says done / paused (cap, credit, key) / blocked. Pause for lab runs: touch /tmp/p134b_pause.
cd /app/backend && set -a && . ./.env && set +a
for i in $(seq 1 200); do
  while [ -f /tmp/p134b_pause ]; do sleep 20; done
  (ulimit -v 12000000; nice -n 19 python3 -m features.match.neet134b run1 >> /tmp/p134b_run.log 2>&1)
  st=$(python3 -c "import json;s=json.load(open('/app/memory/product/phase134b/work/status.json'));print(s.get('state'), '|', s.get('reason') or '', '|', s.get('paused') or '')")
  echo "$(date +%T) $st" >> /tmp/p134b_loop.log
  case "$st" in running*"fresh process"*) continue;; running*) sleep 30; continue;; *) break;; esac
done
