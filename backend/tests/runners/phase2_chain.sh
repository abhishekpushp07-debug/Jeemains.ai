#!/bin/bash
# TEST-ONLY Phase 2 (charan 5-8) chain: the five isolated backend suites, then the four browser walks, one after another.
# Every suite and bridge uses its own isolated tejas_isolated_* DB (kept; names in /root/p2/kept_test_dbs.txt). Start it through the lock:
#   setsid nohup bash tests/runners/solo.sh bash tests/runners/phase2_chain.sh > /root/p2/phase2_chain.out 2>&1 < /dev/null &
cd /app/backend || exit 1
LOG=/root/p2/phase2_chain.log
: > $LOG
for s in chapter_iso275 choice_six_iso276 high_chance_iso277 changed150_iso278 organic_pdf_iso278; do
  python -u tests/$s.py > /root/p2/$s.out 2>&1
  echo "$s $(grep '^TOTAL' /root/p2/$s.out | tail -1)" >> $LOG
done
for r in chapter_ui:ui275 six_ui:ui276 hc_ui:ui277 changed_ui:ui278; do
  bash tests/runners/${r%%:*}.sh > /dev/null 2>&1
  echo "${r%%:*} $(grep '^TOTAL' /root/p2/${r##*:}.log | tail -1)" >> $LOG
done
echo "CHAINDONE $(date -u +%T)" >> $LOG
