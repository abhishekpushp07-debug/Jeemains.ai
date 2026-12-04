#!/bin/bash
# TEST-ONLY iteration 324: backend regression chain for new Phase 1 (one suite at a time, isolated DBs)
cd /app/backend || exit 1
OUT=/root/p2/reg324.log
: > $OUT
for t in hc_label324 hc_whole322 hc_ai_read322 hc_remove318 hc_machine308 hc_upload311 hc_mine322 hc_chapters319 hc_cw320 hc_gaps320 hc_weight320 hc_cov321 hc_where317 book_publishing_iso170; do
  timeout 900 python -u tests/$t.py > /root/p2/reg324_$t.log 2>&1
  echo "$t: $(grep -E '^TOTAL' /root/p2/reg324_$t.log | tail -1) exit $?" >> $OUT
done
timeout 300 python -m pytest -q tests/test_hc_whole_review_t1_323.py > /root/p2/reg324_pytest.log 2>&1
echo "pytest t1_323: $(tail -1 /root/p2/reg324_pytest.log)" >> $OUT
echo "REGDONE $(date -u +%T)" >> $OUT
