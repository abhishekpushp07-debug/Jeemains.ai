#!/bin/bash
# TEST-ONLY Phase 1 (charan 1-4) chain: the three isolated backend suites, then the four browser walks, one after another.
# Every suite and bridge uses its own isolated tejas_isolated_* DB (kept; names in /root/p2/kept_test_dbs.txt). Start it through the lock:
#   setsid nohup bash tests/runners/solo.sh bash tests/runners/phase1_chain.sh > /root/p2/phase1_chain.out 2>&1 < /dev/null &
cd /app/backend || exit 1
LOG=/root/p2/phase1_chain.log
: > $LOG
for s in levels_iso271 series_board_iso272 account_iso273; do
  python -u tests/$s.py > /root/p2/$s.out 2>&1
  echo "$s $(grep '^TOTAL' /root/p2/$s.out | tail -1)" >> $LOG
done
for r in levels_ui:ui271 series_ui:ui272 account_ui:ui273 mission_ui:ui274; do
  bash tests/runners/${r%%:*}.sh > /dev/null 2>&1
  echo "${r%%:*} $(grep '^TOTAL' /root/p2/${r##*:}.log | tail -1)" >> $LOG
done
echo "CHAINDONE $(date -u +%T)" >> $LOG
