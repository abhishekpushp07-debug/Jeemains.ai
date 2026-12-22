
## Test hygiene (S1): legacy non-Match suite failures (logged in phase 99, 22 Dec)
The full backend suite during 99c gave 33 failed, 1,599 passed and 21 errors. On a quiet rerun of the failing files, 44 non-Match failures and errors remain. All of them are in legacy RF/auth/content/kit tests, and none touches features/match. Root: leave them for now and fix the test hygiene in S1.
- **Stale test PINs / login fixtures:** 401 "Wrong mobile number or PIN", then KeyError 'token' in the fixtures. Files: test_phase16 (6), test_iter28_gang_filter (8), test_phase3, test_phase4, test_phase13, test_phase14, test_phase14_merge, test_phase18, test_iter19_weak_revision_rival, test_iter78_owned_figs_aliases.
- **Rate-limit / guest-cap state left in the shared DB:** expected 429 but got 200, and "Guest ready … limited: true". Files: test_iter11_quick (3), test_phase71_retest (7), test_phase71_idfix_pinreset.
- **Outdated expected text:** the PIN reset now adds "Leaderboard and battle rewards are on hold for 24 h." Files: test_phase71_retest, test_phase71_idfix_pinreset.
- **Renamed content ids and counts:** wc-math11-s-v3-* "unexpected prefix"; set/card counts drifted (63≠80, 104<117, 0≠30). Files: test_b71_collision_recovery, test_phase61_data (4), test_phase60_engine, test_phase37c, test_phase34a_stories, test_tex77, test_flora78.
- **Kit render tests error under DB load:** pymongo timeouts. Files: test_phase62_kit_chem, test_phase62_kit_thermo, test_phase62_math_bio_kit, test_phase62_iter90_gates.
- Logs: phase102/full_suite_99c.log (full run) and phase102/triage_99c.log (rerun).
