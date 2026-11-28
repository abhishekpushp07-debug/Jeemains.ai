#!/bin/bash
# TEST-ONLY JLive Command tracking chain, one at a time: backend suites, then both browser walks (each with its own fresh bridge).
# Use: setsid nohup bash /root/p2/solo.sh bash /root/p2/jl_chain.sh > /root/p2/jl_chain.out 2>&1 < /dev/null &  -> /root/p2/jl_chain.log (CHAINDONE)
cd /app/backend || exit 1
OUT=/root/p2/jl_chain.log
: > "$OUT"
for t in jl_track242 jl_adv_t1_243 "$@"; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 420 python -u "tests/$t.py" > "/root/p2/jlc_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "/root/p2/jlc_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/jlc_$t.log" | cut -c1-600 >> "$OUT"
done
bash /root/p2/jl_ui.sh
echo "=== ui242 :: $(grep -E '^TOTAL' /root/p2/ui242.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE FAILED' /root/p2/ui242.log | cut -c1-600 >> "$OUT"
bash /root/p2/jl_ui_t1.sh
echo "=== ui243_t1 :: $(grep -E '^TOTAL' /root/p2/ui243_t1.log | tail -n 1)" >> "$OUT"
grep -E '^FAIL|BRIDGE FAILED' /root/p2/ui243_t1.log | cut -c1-600 >> "$OUT"
echo "CHAINDONE $(date -u +%T)" >> "$OUT"
