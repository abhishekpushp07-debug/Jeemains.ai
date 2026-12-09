#!/bin/bash
# Gate status in one line; with "wait" it polls up to ~280 s for ALL DONE.
L=/tmp/regress.log
if [ "$1" = "wait" ]; then for i in $(seq 1 56); do grep -q "^ALL DONE" $L 2>/dev/null && break; sleep 5; done; fi
[ -f $L ] || { echo "no gate log"; exit 0; }
echo "$(grep -c '^SUITE' $L) suites, $(grep -c '^FAIL' $L) FAIL, $(pgrep -fc regress_all.sh) running, last: $(tail -1 $L | cut -c1-60)"
grep -n "^FAIL" $L | head -5 | cut -c1-220
grep "^SUITE" $L | grep -E "exit=[1-9]| [1-9][0-9]* (failed|fail)\b" | head -5 | cut -c1-200
