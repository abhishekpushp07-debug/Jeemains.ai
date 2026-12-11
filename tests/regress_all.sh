#!/bin/bash
# Every earlier check, one after another (browser checks never side by side), at 390 and at 340.
# Nothing real is written: each browser check answers the website inside the browser (see each file's header).
#   bash tests/regress_all.sh > /tmp/regress.log 2>&1 &      then: grep -E "^(==|SUITE)" /tmp/regress.log
cd /app
mkdir -p /tmp/regress_logs
# The older checks see the owner's Witcircle switches off (tests/_wc_harness/sitecustomize.py); the Witcircle checks
# (env -u WC_OFF) set the switches they test themselves.
export WC_OFF=1 PYTHONPATH=/app/tests/_wc_harness${PYTHONPATH:+:$PYTHONPATH}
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
run "backend partner app (feed + panel + shared students, 10 Dec)" python3 -m pytest -q -p no:cacheprovider backend/tests/test_partner_feed.py backend/tests/test_partner_panel.py backend/tests/test_partner_share.py
run "backend witcircle part 1 (type, old builds, switches)" python3 -m pytest -q -p no:cacheprovider backend/tests/test_witcircle_base.py
run "witcircle part 1 in the app 390+340 (build mark, type to account)" python3 tests/witcircle_p1_check.py
run "backend witcircle parts 4-8 (NEET quiz, rank tables, control room)" python3 -m pytest -q -p no:cacheprovider backend/tests/test_wc_neet.py backend/tests/test_wc_rank.py backend/tests/test_wc_control.py
run "backend witcircle v6 part 2 (card reports, holds, fixes, review)" python3 -m pytest -q -p no:cacheprovider backend/tests/test_wc_cards.py backend/tests/test_t1_wc_v6p2_cards.py backend/tests/test_t1_wc_v6p2_history.py backend/tests/test_t1_wc_v6p2_repeat.py backend/tests/test_t1_wc_v6p2_weak.py
run "backend V8 card factory (pilot held, pictures, owner routes, sourced first)" python3 -m pytest -n 0 -q -p no:cacheprovider backend/tests/test_wc_factory_v8.py backend/tests/test_t1_wc_factory_v8_iter212.py
run "witcircle part 2 in the app 390+340 (exam and class choice)" env -u WC_OFF python3 tests/witcircle_p2_check.py
run "witcircle part 3 in the app 390+340 (NEET Blue, restarts, safe mode)" env -u WC_OFF python3 tests/witcircle_p3_check.py
run "witcircle part 4 in the app 390+340 (NEET quiz, preview switch for the run)" env -u WC_OFF python3 tests/witcircle_p4_check.py
run "witcircle parts 5+6 in the app 390+340 (NEET rank, home, tests, stories)" env -u WC_OFF python3 tests/witcircle_p56_check.py
run "witcircle parts 7+8 in the app 390+340 (logo, control room)" env -u WC_OFF python3 tests/witcircle_p78_check.py
run "backend witcircle gates (iteration 204: switches, 410s, owner routes, control page)" python3 -m pytest -q -p no:cacheprovider backend/tests/test_witcircle_gates.py
run "t1 witcircle iteration 204 390+340 (default, brand, paint, signed)" env -u WC_OFF python3 tests/t1_witcircle_iter204.py
run "t1 V8 card factory in the app 390+340 (iteration 212: picture cards, source, reveal)" env -u WC_OFF python3 tests/t1_iter212_factory_ui.py
run "t1 V8 control room card factory (iteration 212, owner calls mocked)" env -u WC_OFF python3 tests/t1_iter212_control_factory_ui.py
run "witcircle v6 part 1 in the app 390+340 (everything on, control room, name, arena)" env -u WC_OFF python3 tests/witcircle_v6_p1_check.py
run "witcircle v6 part 2 in the app 390+340 (report a card, NCERT line, control room cards)" env -u WC_OFF python3 tests/witcircle_v6_p2_check.py
run "witcircle v6 part 2 sprint review 390+340 (iteration 207)" env -u WC_OFF python3 tests/t1_wc_v6p2_review_ui.py
run "witcircle v6 part 2 match review 390+340 (iteration 207)" env -u WC_OFF python3 tests/t1_wc_v6p2_duel_ui.py
run "backend witcircle v6 part 3 (NEET cups, Cup Night, challenges, leagues per exam)" env -u WC_OFF python3 -m pytest -q -p no:cacheprovider backend/tests/test_wc_v6_part3.py
run "witcircle v6 part 3 in the app 390+340 (class order, PCB, NEET Cup Night, league calls)" env -u WC_OFF python3 tests/witcircle_v6_p3_check.py
run "backend held NEET card repair (iterations 208-209) + figure kinds" env -u WC_OFF python3 -m pytest -q -p no:cacheprovider backend/tests/test_t1_wc_v6p3_repair.py backend/tests/test_t1_wc_v6p3_retest.py backend/tests/test_t1_wc_fix_recovery.py backend/tests/test_diagram_kinds_match_app.py
run "witcircle v6 NEET figure cards in a sprint 390 (iteration 209)" env -u WC_OFF python3 tests/t1_iter209_figure_ui.py
run "backend witcircle v6 part 3: guest play moves at sign-in, bot practice, card files in order" env -u WC_OFF bash -c "cd backend && python3 -m pytest -q -n 0 -p no:cacheprovider tests/test_wc_guest_move.py tests/test_wc_guest_move_fraud.py tests/test_wc_guest_move_iter211.py tests/test_wc_fix_files_order.py"
run "witcircle v8 part 3 in the app 390+340 (guest moved card, figure pictures, NEET share card; iterations 210-211)" env -u WC_OFF bash -c "python3 tests/t1_iter211_ui.py && python3 tests/t1_iter211_share.py && python3 tests/t1_iter211_counts.py"
run "node ready_clock" node tests/ready_clock_check.js
run "node my_tests_kinds" node tests/my_tests_kinds_check.js
run "backend matched+tags+namune+shots" python3 -m pytest -q backend/tests/test_matched.py backend/tests/test_matched_pipeline_ready.py backend/tests/test_matched_sync.py backend/tests/test_matched_whole_bank.py backend/tests/test_matched_v7.py backend/tests/test_question_tags.py backend/tests/test_question_tags_t1_extra.py backend/tests/test_website_namune.py backend/tests/test_preview_shots.py backend/tests/test_t1_phase1_edges.py
run "preview_shots 390+340" python3 tests/preview_shots_check.py
run "backend shared cache (speed S5)" python3 -m pytest -q backend/tests/test_shared_cache.py backend/tests/test_shared_cache_pool_t1.py backend/tests/test_shared_cache_blocking_pool_t1.py backend/tests/test_iter190_smoke_no_redis.py
run "backend stories config (stories P1 + 2.0 editions)" python3 -m pytest -q backend/tests/test_stories_public_t1.py backend/tests/test_stories_config.py backend/tests/test_stories_cards.py backend/tests/test_stories_art_owner.py backend/tests/test_stories_taps.py backend/tests/test_stories_edition.py backend/tests/test_stories_dates_art.py
run "dream backfill (speed S3 fix)" python3 tests/t1_iter191_dream_backfill_check.py inject 390
run "home warm-up 390 (speed S3/S4)" python3 tests/t1_iter190_home_warm_check.py 390
run "home warm-up 340 (speed S3/S4)" python3 tests/t1_iter190_home_warm_check.py 340
run "stories viewer 390 (stories P2)" python3 tests/stories_viewer_check.py 390
run "stories viewer 340 (stories P2)" python3 tests/stories_viewer_check.py 340
run "stories slides 390 (stories P3)" python3 tests/stories_slides_check.py 390
run "stories slides 340 (stories P3)" python3 tests/stories_slides_check.py 340
run "stories buttons 390 (Stories 2.0 P3)" python3 tests/stories_buttons_check.py 390
run "stories buttons 340 (Stories 2.0 P3)" python3 tests/stories_buttons_check.py 340
run "stories owner cards 390 (Stories Phase 2)" python3 tests/stories_cards_check.py 390
run "stories owner cards 340 (Stories Phase 2)" python3 tests/stories_cards_check.py 340
run "stories owner page cards 390+340 (Stories Phase 2)" python3 tests/stories_owner_cards_ui.py
run "stories owner page pictures 390+340 (Stories Phase 2)" python3 tests/stories_owner_art_ui.py
run "stories mocks on 390 (Stories Phase 2)" python3 tests/stories_mocks_check.py 390
run "stories mocks on 340 (Stories Phase 2)" python3 tests/stories_mocks_check.py 340
run "stories taps counted 390 (Stories Phase 2)" python3 tests/stories_taps_check.py 390
run "stories taps counted 340 (Stories Phase 2)" python3 tests/stories_taps_check.py 340
run "stories jewel-box 390 (Stories 2.0 P4)" python3 tests/stories_jewel_check.py 390
run "stories jewel-box 340 (Stories 2.0 P4)" python3 tests/stories_jewel_check.py 340
run "stories coming soon 390 (Stories 2.0 P5)" python3 tests/stories_soon2_check.py 390
run "stories coming soon 340 (Stories 2.0 P5)" python3 tests/stories_soon2_check.py 340
run "stories card width 390 (iteration 199)" python3 tests/t1_stories_iter199_cardwidth.py 390 844 normal
run "stories card width 340 (iteration 199)" python3 tests/t1_stories_iter199_cardwidth.py 340 720 normal
run "stories browser Back 390 (iteration 199)" python3 tests/t1_stories_iter199_back.py
run "rank story visit 390 (iteration 194 #3)" python3 tests/rank_visit_check.py 390
run "rank story visit 340 (iteration 194 #3)" python3 tests/rank_visit_check.py 340
run "t1_iter194 rank return 390" python3 tests/t1_iter194_rank_return.py 390
run "t1_iter194 soon layout 340x667" python3 tests/t1_iter194_soon_layout.py 340 667
run "t1_iter195 rank answer kept 390" python3 tests/t1_iter195_rank_answer_kept.py 390
run "t1_iter195 rank answer kept 340" python3 tests/t1_iter195_rank_answer_kept.py 340
run "t1_iter195 rank return in-app 390" python3 tests/t1_iter195_rank_return_inapp.py 390
run "t1_iter195 rank return in-app 340" python3 tests/t1_iter195_rank_return_inapp.py 340
run "t1_iter195 late data hero 390" python3 tests/t1_iter195_late_data.py 390 hero 3.5
run "t1_iter195 late data rank 340" python3 tests/t1_iter195_late_data.py 340 rank 6
run "t1_iter195 soon box 340x667" python3 tests/t1_iter195_soon_box.py 340 667
run "t1_iter195 soon box 390x844" python3 tests/t1_iter195_soon_box.py 390 844
run "t1_iter194 soon layout 390x667" python3 tests/t1_iter194_soon_layout.py 390 667
run "t1_iter194 soon dates 390" python3 tests/t1_iter194_soon_fallback.py 390 dates
run "t1_iter194 late data 390" python3 tests/t1_iter194_soon_fallback.py 390 slow
run "stories rail 390 (stories P4)" python3 tests/stories_rail_check.py 390
run "stories rail 340 (stories P4)" python3 tests/stories_rail_check.py 340
run "stories ring 390 (SR1)" python3 tests/stories_ring_check.py 390
run "stories ring 340 (SR1)" python3 tests/stories_ring_check.py 340
run "stories editions 390 (Stories 2.0 P1)" python3 tests/stories_edition_check.py 390
run "stories editions 340 (Stories 2.0 P1)" python3 tests/stories_edition_check.py 340
run "stories seen before the first answer 390 (wrong phone clock)" python3 tests/stories_seen_early_check.py 390
run "stories seen before the first answer 340 (wrong phone clock)" python3 tests/stories_seen_early_check.py 340
run "rank opens on a tool + exam 390 (Stories 2.0 P2)" python3 tests/rank_ask_check.py 390
run "rank opens on a tool + exam 340 (Stories 2.0 P2)" python3 tests/rank_ask_check.py 340
run "arena direct play desktop (RF1-RF3)" python3 tests/arena_direct_play_check.py desktop ai
run "arena direct play iphone (RF1-RF3)" python3 tests/arena_direct_play_check.py iphone solo
run "arena direct play android (RF1-RF3)" python3 tests/arena_direct_play_check.py android ai
run "arena guard desktop (iteration 193 note)" python3 tests/t1_arena_devices_check.py desktop guard
run "backend rf guests (Rapid Fire bina sign-in P1)" python3 -m pytest -q backend/tests/test_rf_guest.py
run "backend contacts + CEO + legal (Contacts A1-A4)" python3 -m pytest -q backend/tests/test_contacts.py backend/tests/test_contacts_ceo.py backend/tests/test_iter50_legal_public_authgate.py -k "not native_launch"
run "backend CEO v2 rapid fire + surface label (10 Dec)" python3 -m pytest -q backend/tests/test_ceo_rf_v2.py backend/tests/test_surface_header.py backend/tests/test_ceo_v2_public_iter198.py backend/tests/test_stories_iter199_t1.py
run "pdf agreement website vs app (TEST B, 10 Dec)" python3 tests/pdf_agreement_check.py
run "backend rf guests live (iteration 195)" bash -c "cd backend && python3 -m pytest -q -n 0 tests/test_rf_guest_e2e_t1.py"
run "backend rf website (silent login, website contract v2)" bash -c "cd backend && python3 -m pytest -q -n 0 tests/test_rf_website.py"
run "backend rf numbers (Rapid Fire Phase 3: guests and players)" bash -c "cd backend && python3 -m pytest -q -n 0 tests/test_rf_numbers.py"
run "backend contacts A1 (Dost dhundo: yes, batch, friends, stop)" bash -c "cd backend && python3 -m pytest -q -n 0 tests/test_contacts.py"
run "rf numbers owner page 390 (Rapid Fire Phase 3)" python3 tests/rf_numbers_owner_ui.py 390
run "rf numbers owner page 340 (Rapid Fire Phase 3)" python3 tests/rf_numbers_owner_ui.py 340
for W in 390 340; do
  run "rf website $W (silent login: one bounce, website sign-out -> guest in 30 s)" python3 tests/rf_website_check.py $W
done
run "rf website desktop 1280" python3 tests/rf_website_check.py 1280
run "backend rf website edges, public URL (iteration 195 #2)" bash -c "cd backend && python3 -m pytest -q -n 0 tests/test_rf_website_edges_public.py"
run "rf website edges: guest 340 (iteration 195 #2)" python3 tests/t1_rf_website_edges_ui.py guest 340
run "rf website edges: no test pass 340" python3 tests/t1_rf_website_edges_ui.py nocookie 340
run "rf website edges: student + arena account 390" python3 tests/t1_rf_website_edges_ui.py student 390
run "rf website edges: website sign-out 340" python3 tests/t1_rf_website_edges_ui.py webout 340
run "rf website edges: phone app untouched 390" python3 tests/t1_rf_website_edges_ui.py phone 390
run "rf website edges: arena name and sign-out note 340" python3 tests/t1_rf_website_edges_ui.py name 340
for W in 390 340; do
  run "rf guest app $W (Quiz key, Guest N, students-only doors)" python3 tests/rf_guest_check.py $W
  run "rf guest arena $W (browser opens as Guest N)" python3 tests/rf_guest_arena_check.py $W
done
run "rf guest arena desktop 1280" python3 tests/rf_guest_arena_check.py 1280
run "t1 rf guest doors 390 (iteration 195)" python3 tests/t1_rf_guest_doors.py 390 844
run "t1 rf guest doors 340 (iteration 195)" python3 tests/t1_rf_guest_doors.py 340 667
run "t1 rf guest games 390 (iteration 195)" python3 tests/t1_rf_guest_games.py 390 844
run "t1 rf guest games 340 (iteration 195)" python3 tests/t1_rf_guest_games.py 340 667
for W in 390 340; do
  run "arena gate $W (iteration 194: typed paths, unknown path, route list)" python3 tests/t1_arena_gate_check.py $W
  run "app untouched by arena gate $W" python3 tests/t1_app_gate_untouched_check.py $W
done
run "t1_stories_iter192 390 (stories, independent)" python3 tests/t1_stories_iter192.py 390 all
run "t1_stories_iter192 340 (stories, independent)" python3 tests/t1_stories_iter192.py 340 all
run "t1_my_tests_saved_kind" python3 tests/t1_my_tests_saved_kind_check.py
run "matched_bank_look 390+340" python3 tests/matched_bank_look_check.py
run "aits analysis button 390 (9 Dec: steady, Shine layer)" python3 tests/aits_button_check.py 390 844
run "aits analysis button 340 (9 Dec)" python3 tests/aits_button_check.py 340 720
run "player fit 390 (9 Dec: Previous, options two a row)" python3 tests/player_fit_check.py gate 390 844
run "player fit 340 (9 Dec)" python3 tests/player_fit_check.py gate 340 720
run "quiz glass card 390 (9 Dec: sign-in Quiz)" python3 tests/quiz_glass_check.py gate 390 844
run "quiz glass card 340 (9 Dec)" python3 tests/quiz_glass_check.py gate 340 667
run "glass+pairs entry 340 (iteration 196)" python3 tests/t1_iter196_glass_check.py entry 340 720
run "glass+pairs aits 884 (iteration 196: foldable)" python3 tests/t1_iter196_glass_check.py aits 884 1000
run "glass+pairs paper 390 (iteration 196)" python3 tests/t1_iter196_glass_check.py paper 390
run "glass+pairs paper 340 (iteration 196)" python3 tests/t1_iter196_glass_check.py paper 340
run "contacts card 390 (Contacts A3)" python3 tests/contacts_card_check.py 390
run "contacts card 340 (Contacts A3)" python3 tests/contacts_card_check.py 340
run "contacts extra (iteration 197)" python3 tests/t1_contacts_extra_check.py
run "home glass 390 (9 Dec)" python3 tests/home_glass_check.py 390 844
run "home glass 340 (9 Dec)" python3 tests/home_glass_check.py 340 720
run "home glass 884 (9 Dec: foldable)" python3 tests/home_glass_check.py 884 1000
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
