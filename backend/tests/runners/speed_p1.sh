#!/bin/bash
# TEST-ONLY speed plan Phase 1 (5 Dec): the whole end-of-Phase-1 chain (reg1e: every suite, then the browser walks) plus what the speed
# pockets touched: the series leaderboard and the AITS schedule suites, the shared-cache stand-in, the D-look walks and the Guides walk.
# One at a time, each on its own disposable test DB; nothing is written to the preview DB; no paid AI.
# Use: cd /app/backend && setsid nohup bash /root/p2/solo.sh bash tests/runners/speed_p1.sh > /root/p2/speed_p1.out 2>&1 < /dev/null &
#      -> /root/p2/speed_p1.log (REGDONE, UIDONE, SPEEDDONE)
cd /app/backend || exit 1
OUT=/root/p2/speed_p1.log; : > "$OUT"
for t in solution326 hc_cw320 hc_chapters319 bank_resume1b3 yaad_night1b4 yaad_cost1c1 yaad_limit1c2 abhyaas1c4 abhyaas_adv_t1_1e bank_list1d1 hc_day1d2 \
         solution_adv_t1_328 attempt_iso264 get_ready_iso189 choice_iso229 misfire_iso240 matched_iso246 matched_pairs_iso268 matched_students_iso290 \
         matched_held_iso301 matched_intake_iso266 matched_intake_adv_t1_267 storage_stuck_edge232 t200_iso306 chapter_time244 hc_cw320_t1 hc_cov321 \
         hc_mine322 hc_chapters319_t1 hc_label324 hc_tagbank324 hc_fix328 hc_whole322 question_names256 question_names_edge258 app_pack328 bank327 \
         t200_fill1e t200_limit_p3 sol_pdf_p3 hc_near_p3 hc_memory_p3 analysis_iso195 levels_iso271 high_chance_iso277 \
         series_board_iso272 phase1_adv_t1_275 pockets_iso305 account_iso273 library_aits_iso180 master_jee_series_iso181 series_dates_iso187 guides_iso; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  timeout 600 python -u "tests/$t.py" > "/root/p2/sp1_$t.log" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|[0-9]+/[0-9]+ passed|passed$|^RESULT|^OK|^ALL ' "/root/p2/sp1_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/sp1_$t.log" | cut -c1-500 >> "$OUT"
done
for t in test_integrity176_isolated test_iter105_live_series_isolated; do
  echo "=== $t $(date -u +%T)" >> "$OUT"
  (cd tests && timeout 300 python -u "$t.py" > "/root/p2/sp1_$t.log" 2>&1)
  echo "exit $? :: $(grep -E '^TOTAL [0-9]|passed|failed' "/root/p2/sp1_$t.log" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "/root/p2/sp1_$t.log" | cut -c1-500 >> "$OUT"
done
echo "=== shared_cache_standin $(date -u +%T)" >> "$OUT"
timeout 120 python -u tests/perf/shared_cache_standin.py > /root/p2/sp1_shared_cache.log 2>&1
echo "exit $? :: $(grep -E '^TOTAL' /root/p2/sp1_shared_cache.log)" >> "$OUT"
grep -E '^FAIL' /root/p2/sp1_shared_cache.log >> "$OUT"
echo "REGDONE $(date -u +%T)" >> "$OUT"
run() {   # runner, its log
  echo "=== UI $1 $(date -u +%T)" >> "$OUT"
  : > "$2"
  timeout 1800 bash "tests/runners/$1.sh" > "/root/p2/sp1_$1.out" 2>&1
  echo "exit $? :: $(grep -E '^TOTAL [0-9]' "$2" | tail -n 1)" >> "$OUT"
  grep -E '^FAIL' "$2" | cut -c1-400 >> "$OUT"
}
run abh_ui1c5 /root/p2/ui1c5.log
run sol_ui328 /root/p2/ui328.log
run attempt_ui /root/p2/ui264.log
run choice_ui /root/p2/ui229.log
run mf_ui /root/p2/ui240.log
run hc_ui /root/p2/ui277.log
run hc_ui_cw321 /root/p2/ui321.log
run t200_ui /root/p2/ui306.log
echo "UIDONE $(date -u +%T)" >> "$OUT"
run d_look_reg /root/p2/d_look_reg.log
run guides_g1 /root/p2/guides_g1.log
echo "SPEEDDONE $(date -u +%T)" >> "$OUT"
