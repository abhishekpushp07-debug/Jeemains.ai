#!/bin/sh
# usage: runall.sh "check1 check2 ..." — 4 at a time; logs in /tmp/p73/logs, one summary line per check
mkdir -p /tmp/p73/logs; : > /tmp/p73/logs/_summary.txt
echo "$1" | tr ' ' '\n' | xargs -P4 -I{} sh -c 'timeout 280 node /app/memory/product/phase73a/tools/runcheck.mjs {} > /tmp/p73/logs/{}.log 2>&1; tail -1 /tmp/p73/logs/{}.log >> /tmp/p73/logs/_summary.txt'
echo ALLDONE >> /tmp/p73/logs/_summary.txt
