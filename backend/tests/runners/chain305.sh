#!/bin/bash
# TEST-ONLY iteration 305: the older suites these pockets touch, one after another (run under solo.sh). One log a suite in /root/p2/chain305/.
cd /app/backend || exit 1
mkdir -p /root/p2/chain305
: > /root/p2/chain305/summary.txt
for t in "$@"; do
  timeout 900 python -u "tests/$t.py" > "/root/p2/chain305/$t.log" 2>&1
  echo "$t exit=$? $(grep -E '^TOTAL|passed|failed' /root/p2/chain305/$t.log | tail -n 1)" >> /root/p2/chain305/summary.txt
done
echo "CHAINDONE $(date -u +%T)" >> /root/p2/chain305/summary.txt
