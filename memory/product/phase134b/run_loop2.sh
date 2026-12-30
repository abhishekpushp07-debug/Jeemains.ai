#!/bin/bash
# P134b round 2 (Change 2, OpenAI): one chapter per fresh process, niced, memory-capped; OPENAI_API_KEY comes from the backend
# process via r2_env.sh (never printed). Stops on done / paused (cap, quota, key, OpenAI failure) / blocked. Pause: touch /tmp/p134b_pause.
L=/app/backend/.runlogs
for i in $(seq 1 300); do
  while [ -f /tmp/p134b_pause ]; do sleep 20; done
  (ulimit -v 12000000; /app/memory/product/phase134b/r2_env.sh python3 -m features.match.neet134b run1 >> $L/p134b_r2_run.log 2>&1)
  st=$(python3 -c "import json;s=json.load(open('/app/memory/product/phase134b/work/status.json'));print(s.get('state'), '|', s.get('reason') or '', '|', s.get('paused') or '')")
  echo "$(date +%T) $st" >> $L/p134b_r2_loop.log
  case "$st" in running*"fresh process"*) continue;; running*) sleep 30; continue;; *) break;; esac
done
