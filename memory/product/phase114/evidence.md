# Phase 114 · RF JEE verification + the W12 reserve pass: evidence (27 Dec)

## Root decision 1: Match W12, last 674 sets ($4.80 from launch-reserve)
- Approval row in wc_spend. Spent **$4.32**. **Every live JEE Match set now has a verdict (100 %)**: 2,328 W12 verdicts, 535 fail.
- Fixes, same rules: 1 more rewrite planned (it failed the recheck and was dropped), 7+ tiles dropped, 22+ sets quarantined, 528 q4 conflict pairs. Totals now: **183 quarantined, 4,088 live**. Smallest chapter: 14 sets (minimum 9), so no "Coming soon".
- Incident: /tmp/w12 was wiped mid-run (the container restarted). The 1,752 earlier verdicts came back from the Object Storage backup. 864 sets were sent again before I caught it; identical prompts come back from the response cache. Verdict files are now backed up to Object Storage every few minutes.

## Root decision 3: /api/rf/daily
`features/daily/daily.py` takes the 3-field pool rows. Regression test `tests/test_phase114_daily.py` (2-field and 3-field rows) passes.

## P114 · RF JEE ($30 bucket launch-rf-jee: spent $16.57)
| | |
|---|---|
| Calibration (REQ-11401) | `verify114.py calibrate`: 60 items: 30 known-good verified + 30 seeded faults (wrong key, two right options, wrong value/unit, explanation mismatch). **Flash: 30/30 caught, 0/30 good flagged** → the cheapest checker that passes ≥ 90 %. Picture items: calibrated separately WITH the figure (marks drawn as in the app): 40/40 caught, 4/40 good flagged. |
| Residual check | Pro re-checked 120 random Flash passes: **2 flagged (1.7 %)**. |
| Order (REQ-11402) | Most-played chapters first (rf_sessions picks). |
| Result | **9,219 verdicts: 9,003 verified, 101 quarantined** (two right 29, wrong key/value, ambiguous, notation). Quarantine = wc.served false + reason, kept. No fix is written without a quoted verified source, so every flagged item is quarantined (REQ-11403). The 116 picture questions were checked with their figure. |
| Minimum (REQ-11404) | All 125 JEE chapters have ≥ 20 verified. 3D Geometry: 59/65 (class 11) and 305/305 (class 12). |
| Offline (REQ-11405) | The phone bank marks verified cards (`v: 1`) and deals verified-first when a chapter has ≥ 20 verified (the server's rule). Test added. |
| Release (REQ-11406) | `p114-rf-jee` + `p114-rf-jee-pic` (logs + student notes in `phase110/releases/`). Revert: `python3 -m content_build.quality revert <release>`. |
| Independent test | Iteration 100: all passed. |

## Suites
- Targeted: tests/test_phase114_daily.py 3/3, test_phase113 5/5, test_phase111 4/4, goldens 86/86 (test_match_v2_rounds), test_match_phase91 boundary, test_phase110, test_neet_state_public, test_phase102_p2 bank byte-identity: green.
- 7 tests asserted behaviour that root's decisions changed. I updated them: phase98 (a duplicate finish is now 200 duplicate:true, not 409), neet_state_public (MH + BR on), phase110 (the reserve now has an approval), phase91 (w12.py is an offline tool like w10; verify114 no longer imports the Match package), phase102_p2 (bank cards carry v:1).
- The full backend folder (185 files, 1,834 tests) under xdist: 60 failed, 103 errors. Run sequentially, the remaining failures are in Wit Cards content checks (flora78 `_{in}` formulas, iter78 favourites, b71 statistics/sets collision, iter11 chapter counts), a missing `.runlogs` NCERT file (ovary79), stateful old-phase tests (phase13–19 cups and rank, beacon rate limit), and `test_phase19::test_midnight`, which hangs. None of them touch content_cards verification, Match sets or the files changed in P113–P115.

## Speed Score (same hour, median of 3)
P113b build **68** → P115 build **70** (no drop). The pod was slower this hour: the same P113b build scored 75 earlier.
