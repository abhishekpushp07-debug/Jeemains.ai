#!/bin/bash
# P139 round 4 driver: one chapter per process; stops at $STOP_AFTER chapters (pilot gate) or when the plan is done / paused
cd /app/backend && set -a && . ./.env && set +a
n=0
while [ $n -lt ${STOP_AFTER:-99} ]; do
  out=$(timeout 3000 python3 -m features.match.neet139r4 next 2>/dev/null)
  echo "$(date -u +%H:%M:%S) $out" | tr '\n' ' ' >> /tmp/r4.log; echo >> /tmp/r4.log
  echo "$out" | grep -q '"state": "done"' && break
  n=$((n+1))
done
echo "LOOP END" >> /tmp/r4.log
