#!/bin/bash
# Every earlier check, one after another (browser checks never side by side), at 390 and at 340.
# Nothing real is written: each browser check answers the website inside the browser (see each file's header).
#   bash tests/regress_all.sh > /tmp/regress.log 2>&1 &      then: grep -E "^(==|SUITE)" /tmp/regress.log
cd /app
mkdir -p /tmp/regress_logs
run() {  # name, command...   (the full output of each suite: /tmp/regress_logs/<name>.log)
  local name="$1"; shift
  echo "== $name"
  local out; out=$("$@" 2>&1); local code=$?
  echo "$out" > "/tmp/regress_logs/$(echo "$name" | tr -c 'a-zA-Z0-9_\n' '_').log"
  echo "$out" | grep -E "^FAIL|FAILED" | head -8
  echo "$out" | tail -4
  local line; line=$(echo "$out" | grep -E "passed|RESULT|failed" | tail -1)
  echo "SUITE $name exit=$code :: $line"
}
run "node solution_state" node tests/solution_state_check.js
run "node ready_clock" node tests/ready_clock_check.js
run "node my_tests_kinds" node tests/my_tests_kinds_check.js
run "backend matched+tags+namune+shots" python3 -m pytest -q backend/tests/test_matched.py backend/tests/test_matched_pipeline_ready.py backend/tests/test_matched_sync.py backend/tests/test_matched_whole_bank.py backend/tests/test_matched_v7.py backend/tests/test_question_tags.py backend/tests/test_question_tags_t1_extra.py backend/tests/test_website_namune.py backend/tests/test_preview_shots.py backend/tests/test_t1_phase1_edges.py
run "preview_shots 390+340" python3 tests/preview_shots_check.py
run "backend shared cache (speed S5)" python3 -m pytest -q backend/tests/test_shared_cache.py backend/tests/test_shared_cache_pool_t1.py backend/tests/test_shared_cache_blocking_pool_t1.py backend/tests/test_iter190_smoke_no_redis.py
run "backend stories config (stories P1)" python3 -m pytest -q backend/tests/test_stories_public_t1.py backend/tests/test_stories_config.py
run "dream backfill (speed S3 fix)" python3 tests/t1_iter191_dream_backfill_check.py inject 390
run "home warm-up 390 (speed S3/S4)" python3 tests/t1_iter190_home_warm_check.py 390
run "home warm-up 340 (speed S3/S4)" python3 tests/t1_iter190_home_warm_check.py 340
run "stories viewer 390 (stories P2)" python3 tests/stories_viewer_check.py 390
run "stories viewer 340 (stories P2)" python3 tests/stories_viewer_check.py 340
run "stories slides 390 (stories P3)" python3 tests/stories_slides_check.py 390
run "stories slides 340 (stories P3)" python3 tests/stories_slides_check.py 340
run "stories rail 390 (stories P4)" python3 tests/stories_rail_check.py 390
run "stories rail 340 (stories P4)" python3 tests/stories_rail_check.py 340
run "stories ring 390 (SR1)" python3 tests/stories_ring_check.py 390
run "stories ring 340 (SR1)" python3 tests/stories_ring_check.py 340
run "arena direct play desktop (RF1-RF3)" python3 tests/arena_direct_play_check.py desktop ai
run "arena direct play iphone (RF1-RF3)" python3 tests/arena_direct_play_check.py iphone solo
run "arena direct play android (RF1-RF3)" python3 tests/arena_direct_play_check.py android ai
run "arena guard desktop (iteration 193 note)" python3 tests/t1_arena_devices_check.py desktop guard
for W in 390 340; do
  run "arena gate $W (iteration 194: typed paths, unknown path, route list)" python3 tests/t1_arena_gate_check.py $W
  run "app untouched by arena gate $W" python3 tests/t1_app_gate_untouched_check.py $W
done
run "t1_stories_iter192 390 (stories, independent)" python3 tests/t1_stories_iter192.py 390 all
run "t1_stories_iter192 340 (stories, independent)" python3 tests/t1_stories_iter192.py 340 all
run "t1_my_tests_saved_kind" python3 tests/t1_my_tests_saved_kind_check.py
run "matched_bank_look 390+340" python3 tests/matched_bank_look_check.py
for W in 390 340; do
  run "matched_v7 $W (pockets 1-${POCKET:-3})" python3 tests/matched_v7_check.py $W ${POCKET:-3}
  run "my_tests_counts $W" python3 tests/my_tests_counts_check.py $W
  run "t1_matched_edges $W" python3 tests/t1_matched_edges_check.py $W
  run "t1_my_tests_edges $W" python3 tests/t1_my_tests_edges_check.py $W
done
for W in 390 340; do
  run "solution_stage_a $W" python3 tests/solution_stage_a_check.py $W
  run "solution_stage_b $W" python3 tests/solution_stage_b_check.py $W
  run "solution_result $W" python3 tests/solution_result_check.py $W
  run "t1_solution_edge $W" python3 tests/t1_solution_edge_check.py $W
  run "t1_solution_choice $W" python3 tests/t1_solution_choice_check.py $W
  run "get_ready_30 $W" python3 tests/get_ready_30_check.py $W
  run "t1_get_ready_edge $W" python3 tests/t1_get_ready_edge_check.py $W
  run "hc_cw $W" python3 tests/hc_cw_check.py $W
  run "t1_hc_cw_edge $W" python3 tests/t1_hc_cw_edge_check.py $W
done
echo "ALL DONE"
