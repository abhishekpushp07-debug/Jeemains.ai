#!/bin/bash
# P136 round 3: Emergent key only (REQ-13601). One chapter per fresh process (litellm leaks threads per asyncio.run), niced,
# memory-capped. OPENAI/ANTHROPIC keys are unset for the child so nothing can fall back to them. Pause: touch /tmp/p136_pause.
L=/app/backend/.runlogs; mkdir -p $L
cd /app/backend && set -a && . ./.env && set +a
unset OPENAI_API_KEY ANTHROPIC_API_KEY
export P136_WRITER=${P136_WRITER:-claude-opus-5-5}
for i in $(seq 1 300); do
  while [ -f /tmp/p136_pause ]; do sleep 20; done
  (ulimit -v 12000000; nice -n 10 python3 -m features.match.neet134b run1 >> $L/p136_run.log 2>&1)
  st=$(python3 -c "import json;s=json.load(open('/app/memory/product/phase134b/work/status.json'));print(s.get('state'), '|', s.get('reason') or '', '|', s.get('paused') or '')")
  echo "$(date +%T) $st" >> $L/p136_loop.log
  case "$st" in running*"fresh process"*) continue;; running*) sleep 30; continue;; *) break;; esac
done
