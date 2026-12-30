#!/bin/bash
# Phase 135 pocket 2 (pool refresh) window: J3 interleaved (build B, backend 8041 vs 8042), then load 2 runs per side after a 125 s quiet.
cd /app/memory/product/phase135
APORT=8041 BPORT=8042 ./abrun135.sh p2 /tmp/p135/B /tmp/p135/B 6 J3
for r in 1 2; do for side in A B; do
  P=8041; [ $side = B ] && P=8042
  sleep 125; python3 load135.py $P p2_${side}${r} 20 60 | cut -c1-400
done; done
