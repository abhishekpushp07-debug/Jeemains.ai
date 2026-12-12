# G6 "All India NEET series end to end" — gate record (Phases 55, 62), Dec 2026

## Phase 55 (accepted by root, iteration 405)
- 55a DB-backed date editor = the one source of truth (`tejas/series_days.py`, `SeriesDateEditor.js`): every series surface reads it; first save clears TBC; after the start only future days move; every save audited. Phase 30's date-edit refusal replaced (root decision).
- 55b live window for 180-minute papers (series_window_iso55 12/12, streak by series days), 1,000-start preview rush on a TEST copy (rush_iso55 6/6; capacity in `CAPACITY_P55.md`, no 10M claim).
- 55c hub → test pass walk (`p55_series_walk.py`, 340 / 390 / laptop × light + dark).

## Phase 62 F1: the g5_accounts 116/117 flake (JRN-349)
- 10 runs of the old suite: 10/10 green (117/117), so the failure is rare. The Phase 55 guard log kept only the TOTAL line, not the check name.
- Root cause: four checks in `g5_accounts_iso43.py` looked for the TEST PIN `4826` as a bare substring (sign-up answer, delete record, audit rows, every DEBUG log line). Those strings carry random ids, times, durations and phone numbers, so now and then they contain `4826` with no PIN leak and the check fails. The most exposed is "REQ-353 no PIN in the server logs of the delete" (57 DEBUG lines a run). It is the only random-dependent check in the suite.
- Fix: the PIN is matched as a value only (`(?<![\w.\-])4826(?![\w.\-])`), so it is still caught in `"pin": "4826"`, `pin=4826`, `PIN 4826`, but not inside an id or number. Red/green proof `tests/pin_scan_iso62.py` 10/10 (6 innocent strings the old check flagged, 4 real leaks still caught).
- 10 runs after the fix: 10/10 green, 117/117 each.
- So a flake is never anonymous again, `scripts/neetlive/p62_guards.sh` now prints every FAIL line under its suite.

## Phase 62 proof run (JRN-350)
- Guards `p62_guards.sh` (91 lines; the Phase 55 series suites and pin_scan added): all green except the recorded inherited baselines, unchanged: matched_iso246 14/15 (missing pack.zip), test_iter105 42 passed / 11 failed, test_iter135 4 failed (JeeLive-era harness; identical before NeetLive changes, NEETLIVE_GATES Phase 25).
- Series: series_dates_iso55 25/25, series_dates_adversarial_iso55 27/27, series_window_iso55 12/12, rush_iso55 6/6, series_neet_iso30 35/35, series_dates_iso187 47/47, master_iso181 124/124, master_jee_series_iso181 17/17.
- G3–G5 proofs: g3_proof_iso32 18/18, g4_proof_iso42 259/259, g5_accounts_iso43 117/117, g5_journey_iso46 60/60, key_latest_iso46 22/22, board_basis_iso54 17/17, site_url_iso54 23/23.
- 3 series walks: `P55 SERIES WALK OK 0` ×3 (NEET bridge, TEST copy).
- Routes 498 / 542 (t1_routecount_p23 on the NEET site). Hinglish diff 0. No frontend or runtime backend code changed in Phase 62 (tests, scripts and records only), so the build is the Phase 55 one (exit 0).
- Speed, interleaved ×5 against the old code (p50 medians): run 1 health +6.2 % (1.6 → 1.7 ms, one 0.1 ms tick) / catalogue −25.8 / start +2.1 / save +1.1 / submit 0.0 / result −3.3 %; run 2 health 0.0 / catalogue −31.4 / start −2.1 / save +2.2 / submit −2.5 / result −5.6 %. Both runs pooled (×10): health 1.7 → 1.7 ms (0.0 %), catalogue −26 %, start −0.7 %, save +1.7 %, submit −2.1 %, result −4.8 %.

## Phase 62 preview fixture (JRN-351, REQ-376)
- `scripts/neetlive/seed_preview_g6.py` (idempotent; `--remove`). Hidden TEST series `TEST-neet-g6-series`, 3 days from 2026-12-11; day 1 open today with the TEST 180-question paper `c04c3145-…` (audience restricted to TEST phones).
- Visibility used: the owner preview path (the code cannot show a series hub to TEST students only). The paper itself is TEST-only (an outsider TEST account is refused, 404).
- Checked: a TEST student start → `series_live`, 180 min, 180 questions; the owner sees the 3 days in Master. The real series `all-india-neet-2026-27` is hidden, first date 2027-02-01, placeholder dates: unchanged before / after.
- Details and accounts: `memory/test_credentials.md` → "Phase 62 G6 fixtures". G5 fixtures refreshed (`seed_preview_g5.py`).

## Open (not blocking G6)
- Real series dates and going Live: the owner's step (`G6_OWNER_SUMMARY.md`).
- Capacity beyond 1,000 starts: Phase 91 on the real servers.
